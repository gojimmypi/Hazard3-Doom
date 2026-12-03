/* WolfBootFileOption.java
 *
 * Provide a transient path option with a file chooser.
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

package wolfboot.loader;

import java.awt.BorderLayout;
import java.awt.Component;
import java.io.File;
import javax.swing.JButton;
import javax.swing.JFileChooser;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.event.DocumentEvent;
import javax.swing.event.DocumentListener;
import ghidra.app.util.Option;

/** Only a path is held in the options dialog; no key contents or SaveState. */
final class WolfBootFileOption extends WolfBootOption {
    private final boolean output;
    private final File directory;

    WolfBootFileOption(String name, String value, String arg, boolean output) {
        this(name, value, arg, output, null);
    }

    WolfBootFileOption(String name, String value, String arg, boolean output, File directory) {
        super(name, value, arg);
        this.output = output;
        this.directory = directory;
    }

    @Override public Option copy() {
        return new WolfBootFileOption(getName(), (String) getValue(), getArg(), output, directory);
    }

    @Override protected Component createEditor() {
        JPanel panel = new JPanel(new BorderLayout(4, 0));
        JTextField field = new JTextField((String) getValue(), 32);
        field.setToolTipText(field.getText());
        field.getDocument().addDocumentListener(new DocumentListener() {
            private void changed() { setValue(field.getText()); field.setToolTipText(field.getText()); }
            @Override public void insertUpdate(DocumentEvent event) { changed(); }
            @Override public void removeUpdate(DocumentEvent event) { changed(); }
            @Override public void changedUpdate(DocumentEvent event) { changed(); }
        });
        JButton browse = new JButton("Browse...");
        browse.addActionListener(event -> {
            JFileChooser chooser = new JFileChooser(directory);
            chooser.setFileSelectionMode(JFileChooser.FILES_ONLY);
            if (!field.getText().isBlank()) chooser.setSelectedFile(new File(field.getText()));
            int result = output ? chooser.showSaveDialog(panel) : chooser.showOpenDialog(panel);
            if (result == JFileChooser.APPROVE_OPTION) field.setText(chooser.getSelectedFile().getAbsolutePath());
        });
        panel.add(field, BorderLayout.CENTER);
        panel.add(browse, BorderLayout.EAST);
        return panel;
    }
}
