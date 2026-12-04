/* WolfBootSecurityInspectorPlugin.java
 *
 * Provide a dockable, program-aware wolfBoot security inspector.
 *
 * Copyright (C) 2026 gojimmypi
 *
 * This file is part of ghidra-wolfBoot.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 *
 * ghidra-wolfBoot is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 3 of the License, or
 * (at your option) any later version.
 *
 * ghidra-wolfBoot is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program. If not, see <https://www.gnu.org/licenses/>.
 */

package wolfboot.inspector;

import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Dimension;
import java.awt.event.ActionEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import javax.swing.*;
import javax.swing.table.AbstractTableModel;
import javax.swing.table.DefaultTableCellRenderer;

import docking.WindowPosition;
import ghidra.app.CorePluginPackage;
import ghidra.app.plugin.ProgramPlugin;
import ghidra.app.services.GoToService;
import ghidra.framework.plugintool.ComponentProviderAdapter;
import ghidra.framework.plugintool.PluginInfo;
import ghidra.framework.plugintool.PluginTool;
import ghidra.framework.plugintool.util.PluginStatus;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.listing.Program;
import ghidra.program.util.ProgramLocation;
import ghidra.program.util.ProgramSelection;
import wolfboot.format.WolfBootInspectorModel.Row;
import wolfboot.format.WolfBootInspectorModel.Tab;

/** No verification, key access, file export, or program mutation is performed here. */
@PluginInfo(status = PluginStatus.UNSTABLE, packageName = CorePluginPackage.NAME,
    category = "Analysis", shortDescription = "wolfBoot Security Inspector",
    description = "Dockable read-only view of wolfBoot manifests and historical import results.",
    servicesRequired = {GoToService.class})
public final class WolfBootSecurityInspectorPlugin extends ProgramPlugin {
    private final InspectorProvider provider;

    public WolfBootSecurityInspectorPlugin(PluginTool tool) {
        super(tool);
        provider = new InspectorProvider(tool);
        provider.addToTool();
    }

    @Override protected void programActivated(Program program) { provider.refresh(program); }
    @Override protected void programDeactivated(Program program) { provider.refresh(null); }
    @Override protected void locationChanged(ProgramLocation location) {
        provider.sync(location, currentSelection);
    }
    @Override protected void selectionChanged(ProgramSelection selection) {
        provider.sync(currentLocation, selection);
    }
    @Override protected void dispose() {
        provider.closeWarning();
        provider.removeFromTool();
        super.dispose();
    }

    private final class InspectorProvider extends ComponentProviderAdapter {
        private final JPanel panel = new JPanel(new BorderLayout(4, 4));
        private final JLabel context = new JLabel("No wolfBoot program selected");
        private final JTextArea note = new JTextArea(3, 40);
        private final JTabbedPane tabs = new JTabbedPane();
        private final EnumMap<Tab, JTable> tables = new EnumMap<>(Tab.class);
        private final EnumMap<Tab, RowModel> models = new EnumMap<>(Tab.class);
        private Program program;
        private WolfBootInspectorSnapshot snapshot;
        private boolean warnedEncrypted;
        private boolean autoShown;
        private JDialog warning;

        InspectorProvider(PluginTool tool) {
            super(tool, "wolfBoot Security Inspector", WolfBootSecurityInspectorPlugin.this.getName());
            setDefaultWindowPosition(WindowPosition.RIGHT);
            context.putClientProperty("html.disable", Boolean.TRUE);
            panel.setPreferredSize(new Dimension(700, 440));

            JPanel top = new JPanel(new BorderLayout());
            top.add(context, BorderLayout.CENTER);
            JPanel actions = new JPanel();
            JButton refresh = new JButton("Refresh");
            refresh.setToolTipText("Reload the current wolfBoot snapshot from the active program.");
            refresh.addActionListener(e -> refresh(currentProgram));
            JButton safety = new JButton("Security notice");
            safety.setToolTipText("Show handling guidance for sensitive firmware and key material.");
            safety.addActionListener(e -> showWarning());
            actions.add(refresh);
            actions.add(safety);
            top.add(actions, BorderLayout.EAST);
            panel.add(top, BorderLayout.NORTH);

            for (Tab tab : Tab.values()) {
                RowModel model = new RowModel();
                JTable table = new JTable(model);
                configureTable(table, model, tab);
                models.put(tab, model);
                tables.put(tab, table);
                String name = tab.name().toLowerCase(Locale.ROOT);
                tabs.addTab(Character.toUpperCase(name.charAt(0)) + name.substring(1), new JScrollPane(table));
            }
            tabs.setToolTipTextAt(Tab.OVERVIEW.ordinal(),
                "High-level summary of manifest properties and recorded results.");
            tabs.setToolTipTextAt(Tab.HEADER.ordinal(),
                "wolfBoot header and TLV layout with file offsets and lengths.");
            tabs.setToolTipTextAt(Tab.SECURITY.ordinal(),
                "Recorded integrity, signature and evidence-scope details.");
            tabs.setToolTipTextAt(Tab.MEMORY.ordinal(),
                "Manifest and payload file ranges, mappings and permissions.");
            tabs.addChangeListener(e -> {
                if (tabs.getSelectedIndex() < 0) return;
                JTable table = tables.get(Tab.values()[tabs.getSelectedIndex()]);
                if (table != null && table.getSelectedRow() >= 0) {
                    table.scrollRectToVisible(table.getCellRect(table.getSelectedRow(), 0, true));
                }
            });
            panel.add(tabs, BorderLayout.CENTER);

            note.setEditable(false);
            note.setLineWrap(true);
            note.setWrapStyleWord(true);
            note.setOpaque(false);
            note.setBorder(BorderFactory.createEmptyBorder(4, 4, 4, 4));
            note.setToolTipText("Context and safety guidance for the currently displayed wolfBoot import record.");
            note.setText("Click a mapped row or press Enter to navigate. Results are historical, not live verification.");
            panel.add(note, BorderLayout.SOUTH);
        }

        private void configureTable(JTable table, RowModel model, Tab tab) {
            table.setSelectionMode(ListSelectionModel.MULTIPLE_INTERVAL_SELECTION);
            table.setFillsViewportHeight(true);
            table.setAutoResizeMode(JTable.AUTO_RESIZE_OFF);
            table.setDefaultRenderer(Object.class, new InspectorRenderer(model, tab));
            table.getTableHeader().setReorderingAllowed(false);
            table.putClientProperty("terminateEditOnFocusLost", Boolean.TRUE);
            table.setRowHeight(Math.max(table.getRowHeight(), 20));
            table.getColumnModel().getColumn(0).setPreferredWidth(210);
            table.getColumnModel().getColumn(1).setPreferredWidth(340);
            table.getColumnModel().getColumn(2).setPreferredWidth(130);
            table.getColumnModel().getColumn(3).setPreferredWidth(170);
            table.addMouseListener(new MouseAdapter() {
                @Override public void mouseClicked(MouseEvent e) {
                    if (SwingUtilities.isLeftMouseButton(e)) {
                        navigate(model, table.rowAtPoint(e.getPoint()));
                    }
                }
            });
            table.getInputMap().put(KeyStroke.getKeyStroke("ENTER"), "wolfbootNavigate");
            table.getActionMap().put("wolfbootNavigate", new AbstractAction() {
                @Override public void actionPerformed(ActionEvent e) {
                    navigate(model, table.getSelectedRow());
                }
            });
        }

        @Override public JComponent getComponent() { return panel; }
        @Override public void componentShown() { refresh(currentProgram); }
        @Override public void componentHidden() { closeWarning(); }

        void refresh(Program selected) {
            if (program != selected) closeWarning();
            program = selected;
            snapshot = null;
            for (RowModel model : models.values()) model.setRows(List.of());
            if (!WolfBootInspectorSnapshot.supports(selected)) {
                context.setText("No wolfBoot program selected");
                note.setText("Open a program imported using a wolfBoot loader.");
                closeWarning();
                return;
            }

            context.setText(selected.getName() + " | " + selected.getLanguageID());
            if (!autoShown) {
                autoShown = true;
                setVisible(true);
            }
            boolean encrypted = selected.getExecutableFormat().startsWith("wolfBoot Encrypted Firmware Image");
            if (encrypted && isVisible() && !warnedEncrypted) {
                warnedEncrypted = true;
                showWarning();
            }
            try {
                snapshot = WolfBootInspectorSnapshot.read(selected);
                for (Tab tab : Tab.values()) {
                    models.get(tab).setRows(snapshot.rows().stream().filter(r -> r.tab() == tab).toList());
                }
                note.setText("Original imported file bytes. Recorded verification is editable and is not a live check. " +
                    "Device boot authorization is NOT CHECKED. Click a mapped row or press Enter to navigate." +
                    (snapshot.encrypted() ? " WARNING: decrypted plaintext is stored in this Ghidra project." : ""));
            }
            catch (Exception e) {
                // Do not echo exceptions that could contain local paths or sensitive values.
                context.setText("wolfBoot snapshot unavailable");
                note.setText("Original file mapping is missing or invalid. Reimport the original image to inspect it." +
                    (encrypted ? " WARNING: decrypted plaintext may be stored in this Ghidra project." : ""));
            }
        }

        void navigate(RowModel model, int index) {
            if (snapshot == null || program != currentProgram || index < 0 || index >= model.rows.size()) return;
            AddressRange range = snapshot.range(model.rows.get(index));
            if (range == null) return;
            if (!snapshot.mappingStillValid(program)) {
                refresh(program);
                tool.setStatusInfo("wolfBoot mapping changed; select a refreshed row.");
                return;
            }
            GoToService service = tool.getService(GoToService.class);
            if (service == null || !service.goTo(range.getMinAddress(), program)) {
                tool.setStatusInfo("Could not navigate to wolfBoot field.");
            }
        }

        void sync(ProgramLocation location, ProgramSelection selection) {
            if (snapshot == null || program != currentProgram) return;
            if (location != null && location.getProgram() != program) return;
            if (!snapshot.mappingStillValid(program)) {
                refresh(program);
                return;
            }
            boolean hasSelection = selection != null && !selection.isEmpty();
            Address cursor = location == null ? null : location.getByteAddress();
            if (cursor == null && location != null) cursor = location.getAddress();
            if (cursor == null && !hasSelection) {
                tables.values().forEach(JTable::clearSelection);
                return;
            }
            for (Tab tab : Tab.values()) {
                JTable table = tables.get(tab);
                table.clearSelection();
                List<Row> rows = models.get(tab).rows;
                int first = -1;
                table.getSelectionModel().setValueIsAdjusting(true);
                try {
                    for (int i = 0; i < rows.size(); i++) {
                        AddressRange range = snapshot.range(rows.get(i));
                        if (range == null) continue;
                        boolean match = hasSelection ? selection.intersects(range.getMinAddress(), range.getMaxAddress()) :
                            range.contains(cursor);
                        if (match) {
                            table.addRowSelectionInterval(i, i);
                            if (first == -1) first = i;
                        }
                    }
                }
                finally {
                    table.getSelectionModel().setValueIsAdjusting(false);
                }
                if (first >= 0 && tabs.getSelectedIndex() == tab.ordinal()) {
                    table.scrollRectToVisible(table.getCellRect(first, 0, true));
                }
            }
        }

        void showWarning() {
            closeWarning();
            JTextArea text = new JTextArea(
                "Firmware may contain sensitive data. Decrypted firmware is stored in the Ghidra project, " +
                "even when no separate file is exported. Protect projects, backups, exports and any key files. " +
                "Never provide a private signing key to an offline signature verifier. Use only authorized firmware " +
                "and public verification keys. A matching digest or signature does not establish device boot authorization.");
            text.setWrapStyleWord(true);
            text.setLineWrap(true);
            text.setEditable(false);
            text.setOpaque(false);
            text.setColumns(72);
            text.setRows(6);
            text.setBorder(BorderFactory.createEmptyBorder(4, 4, 4, 4));
            JOptionPane pane = new JOptionPane(text, JOptionPane.WARNING_MESSAGE, JOptionPane.DEFAULT_OPTION);
            warning = pane.createDialog(panel, "wolfBoot Security Notice");
            warning.setModal(false);
            warning.pack();
            warning.setVisible(true);
        }

        void closeWarning() {
            if (warning != null) {
                warning.dispose();
                warning = null;
            }
        }

        private Color rowTint(Row row) {
            String name = row.name();
            String value = row.value() == null ? "" : row.value();
            if ((name.contains("integrity") || name.contains("authenticity")) && value.equals("MATCH")) {
                return new Color(0xE7F6EA);
            }
            if ((name.contains("integrity") || name.contains("authenticity")) && value.equals("VERIFIED")) {
                return new Color(0xE7F6EA);
            }
            if (value.equals("NOT CHECKED") || value.equals("UNAVAILABLE") || name.equals("Device boot authorization")) {
                return new Color(0xFFF4D6);
            }
            if (value.equals("MISMATCH") || value.equals("KEY_MISMATCH") || value.equals("INVALID_SIGNATURE") ||
                value.equals("INTEGRITY_FAILED") || value.equals("ERROR") || value.equals("UNSUPPORTED")) {
                return new Color(0xFDE7E9);
            }
            if (row.mapped() && row.tab() == Tab.MEMORY) {
                return new Color(0xEAF2FD);
            }
            return null;
        }

        private final class RowModel extends AbstractTableModel {
            private static final long serialVersionUID = 1L;
            private List<Row> rows = List.of();
            void setRows(List<Row> next) { rows = next; fireTableDataChanged(); }
            @Override public int getRowCount() { return rows.size(); }
            @Override public int getColumnCount() { return 4; }
            @Override public String getColumnName(int col) {
                return switch (col) {
                    case 0 -> "Field";
                    case 1 -> "Value";
                    case 2 -> "File offset / length";
                    default -> "Ghidra address";
                };
            }
            @Override public Object getValueAt(int index, int col) {
                Row row = rows.get(index);
                AddressRange range = snapshot == null ? null : snapshot.range(row);
                return switch (col) {
                    case 0 -> row.name();
                    case 1 -> row.value() + (row.tab() == Tab.MEMORY && snapshot != null ?
                        " | " + (row.offset() == 0 ? snapshot.headerPermissions() : snapshot.payloadPermissions()) : "");
                    case 2 -> row.mapped() ? String.format("0x%X / %d", row.offset(), row.length()) : "-";
                    default -> range == null ? "-" : range.getMinAddress() + " .. " + range.getMaxAddress();
                };
            }
        }

        private final class InspectorRenderer extends DefaultTableCellRenderer {
            private static final long serialVersionUID = 1L;
            private final RowModel model;
            private final Tab tab;

            InspectorRenderer(RowModel model, Tab tab) {
                this.model = model;
                this.tab = tab;
            }

            @Override public Component getTableCellRendererComponent(JTable table, Object value, boolean isSelected,
                    boolean hasFocus, int row, int column) {
                Component c = super.getTableCellRendererComponent(table, value, isSelected, hasFocus, row, column);
                if (row >= 0 && row < model.rows.size()) {
                    Row data = model.rows.get(row);
                    String tip = data.mapped()
                        ? "Click or press Enter to navigate to the mapped bytes for this field."
                        : "Informational row; no direct byte mapping is available.";
                    if (c instanceof JComponent jc) jc.setToolTipText(tip);
                    if (!isSelected) {
                        Color tint = rowTint(data);
                        c.setBackground(tint == null ? Color.WHITE : tint);
                    }
                }
                else if (!isSelected) {
                    c.setBackground(Color.WHITE);
                }
                return c;
            }
        }
    }
}
