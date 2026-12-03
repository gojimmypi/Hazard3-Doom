/* CheckWolfBootImport.java
 *
 * Validate the synthetic wolfBoot fixture memory layout and payload in
 * Ghidra.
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

// Verify the synthetic fixture import; not a cryptographic verification script.
// @category wolfBoot
import java.awt.Component;
import java.awt.Container;
import java.util.List;
import java.util.Objects;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JComboBox;
import javax.swing.JTextField;
import javax.swing.SwingUtilities;
import ghidra.app.script.GhidraScript;
import ghidra.app.util.Option;
import ghidra.app.util.OptionsEditorPanel;
import wolfboot.loader.WolfBootLoader;
import wolfboot.loader.WolfBootEncryptedLoader;
import ghidra.app.util.viewer.listingpanel.PropertyBasedBackgroundColorModel;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.listing.CommentType;

public class CheckWolfBootImport extends GhidraScript {
    @Override public void run() throws Exception {
        String[] args = getScriptArgs();
        boolean unsupported = args.length == 1 && args[0].equals("unsupported");
        if (args.length != 0 && !unsupported) throw new IllegalArgumentException("Unexpected script arguments");
        MemoryBlock manifest = currentProgram.getMemory().getBlock("wolfboot_manifest");
        MemoryBlock payload = currentProgram.getMemory().getBlock("wolfboot_payload");
        if (manifest == null || payload == null || manifest.getSize() != 256 ||
                payload.getSize() != 8 || manifest.isExecute() || !payload.isExecute() ||
                !manifest.getStart().getAddressSpace().isOverlaySpace() ||
                payload.getStart().getOffset() != 0x10000L) {
            throw new IllegalStateException("Unexpected wolfBoot memory layout");
        }
        byte[] actual = new byte[8];
        currentProgram.getMemory().getBytes(payload.getStart(), actual);
        if (!java.util.Arrays.equals(actual, new byte[] {0x13,0,0,0,0x6f,0,0,0})) {
            throw new IllegalStateException("Payload does not match fixture");
        }
        String plate = currentProgram.getListing().getComment(CommentType.PLATE, manifest.getStart());
        if (plate == null || !plate.contains(unsupported ? "Integrity: UNSUPPORTED (SHA-384)" : "Integrity: MISMATCH (SHA-256)") ||
                !plate.contains("Authenticity: NOT CHECKED") || !plate.contains("Boot authorization: NOT CHECKED")) {
            throw new IllegalStateException("Unexpected synthetic digest metadata");
        }
        if (!plate.contains("Stored digest value color: none") ||
                !plate.contains("Signature value color: none")) {
            throw new IllegalStateException("Unexpected cryptographic field legend");
        }
        var colors = currentProgram.getIntRangeMap(PropertyBasedBackgroundColorModel.COLOR_PROPERTY_NAME);
        if (unsupported) {
            if ((colors != null && !colors.getAddressSet().isEmpty()) ||
                    !plate.contains("Digest coverage colors: none (no completed hash)")) {
                throw new IllegalStateException("Unsupported digest must not have coverage colors");
            }
            println("PASS: wolfBoot unsupported digest has no coverage colors");
            return;
        }
        int rgb = 0xfff5d7a3;
        if (colors == null) throw new IllegalStateException("Missing digest coverage colors");
        var covered = colors.getAddressSet(rgb);
        if (!covered.contains(manifest.getStart(), manifest.getStart().addNoWrap(0x21)) ||
                !covered.contains(payload.getStart(), payload.getEnd()) ||
                covered.getNumAddresses() != 0x22 + 8 ||
                colors.getAddressSet().getNumAddresses() != covered.getNumAddresses() ||
                colors.getValue(manifest.getStart().addNoWrap(0x22)) != null ||
                !plate.contains("Digest coverage colors: amber (MISMATCH)")) {
            throw new IllegalStateException("Unexpected synthetic digest coverage colors");
        }
        checkOptions();
        println("PASS: wolfBoot synthetic fixture layout and payload");
    }

    // Exercise the same editor panel as Import > Options, including copied options.
    private void checkOptions() throws Exception {
        Runnable test = () -> {
            checkOptions(new WolfBootLoader(), false);
            checkOptions(new WolfBootEncryptedLoader(), true);
        };
        if (SwingUtilities.isEventDispatchThread()) test.run();
        else SwingUtilities.invokeAndWait(test);
        println("PASS: wolfBoot plaintext and encrypted import option editors and arguments");
    }

    private static void checkOptions(WolfBootLoader loader, boolean encrypted) {
        // Null provider/spec exercises generic defaults without image-specific settings.
        boolean modern = ghidra.framework.Application.getApplicationVersion().matches("12\\.2(?:\\..*)?");
        String headerDefault = modern && encrypted ? "256" : "auto";
        List<Option> defaults = loader.getDefaultOptions(null, null, null, false, false);
        List<Option> copies = defaults.stream().map(Option::copy).toList();
        OptionsEditorPanel panel = new OptionsEditorPanel(copies, null);
        checkText(panel, copies, "headerSize", headerDefault, "512", false);
        checkText(panel, copies, "payloadAddress", "", "0x10000", false);
        checkText(panel, copies, "entryAddress", "", "0x10000", false);
        checkText(panel, copies, "publicKey", "", "public key.bin", encrypted || modern);
        Option executable = findOption(copies, "executable");
        JCheckBox checkbox = (JCheckBox) namedEditor(panel, executable.getName());
        require(Boolean.FALSE.equals(executable.getValue()), "Executable default changed");
        checkbox.setSelected(true);
        require(Boolean.TRUE.equals(executable.getValue()), "Checkbox did not update option");
        checkArgument(executable, "false", false);
        if (modern) {
            Option remember = findOption(copies, "remember");
            require(Boolean.FALSE.equals(remember.getValue()), "Remember must be opt-in");
            checkArgument(remember, "true", true);
            require(copies.stream().noneMatch(o -> "-loader-approveProfilePaths".equals(o.getArg())),
                "Obsolete companion approval option must not be present");
            require(hasLayout(panel, "PairLayout") && !hasLayout(panel, "TwoColumnPairLayout"),
                "Importer must use Ghidra's single-column option layout");
        }
        if (encrypted) {
            Option mode = findOption(copies, "decryptMode");
            JComboBox<?> selector = (JComboBox<?>) namedEditor(panel, mode.getName());
            require((modern ? "auto" : "").equals(mode.getValue()), "Encryption mode default changed");
            selector.setSelectedItem("aes256");
            require("aes256".equals(mode.getValue()), "Encryption selector did not update option");
            checkArgument(mode, "chacha20", "chacha20");
            checkText(panel, copies, "decryptKey", "", "symmetric key.bin", true);
            checkText(panel, copies, "decryptedImage", "", "exported image.bin", true);
        }
        // Edits to the copied dialog options must not mutate the originals.
        require(headerDefault.equals(findOption(defaults, "headerSize").getValue()), "Original option changed");
        require(Boolean.FALSE.equals(findOption(defaults, "executable").getValue()), "Original checkbox changed");
    }

    private static void checkText(OptionsEditorPanel panel, List<Option> options,
            String arg, String initial, String edited, boolean browse) {
        Option option = findOption(options, arg);
        Component editor = namedEditor(panel, option.getName());
        JTextField field = findChild(editor, JTextField.class);
        require(field != null && initial.equals(field.getText()), "Incorrect text field: " + arg);
        require((findChild(editor, JButton.class) != null) == browse, "Incorrect Browse control: " + arg);
        field.setText(edited);
        require(edited.equals(option.getValue()), "Text did not update option: " + arg);
        require(option.getStateKey() == null, "Option must not persist in project settings: " + arg);
        checkArgument(option, edited + "-cli", edited + "-cli");
    }

    private static void checkArgument(Option option, String argument, Object expected) {
        Option copy = option.copy();
        require(copy.parseAndSetValueByType(argument, null) && Objects.equals(expected, copy.getValue()),
            "Headless argument failed: " + option.getArg());
    }

    private static Option findOption(List<Option> options, String arg) {
        return options.stream().filter(o -> ("-loader-" + arg).equals(o.getArg())).findFirst()
            .orElseThrow(() -> new IllegalStateException("Missing loader argument: " + arg));
    }

    private static boolean hasLayout(Component component, String layoutName) {
        if (component instanceof Container container) {
            if (container.getLayout() != null &&
                    layoutName.equals(container.getLayout().getClass().getSimpleName())) return true;
            for (Component child : container.getComponents()) {
                if (hasLayout(child, layoutName)) return true;
            }
        }
        return false;
    }

    private static Component namedEditor(Component component, String name) {
        if (name.equals(component.getName())) return component;
        if (component instanceof Container container) {
            for (Component child : container.getComponents()) {
                Component result = namedEditor(child, name);
                if (result != null) return result;
            }
        }
        return null;
    }

    private static <T extends Component> T findChild(Component component, Class<T> type) {
        if (type.isInstance(component)) return type.cast(component);
        if (component instanceof Container container) {
            for (Component child : container.getComponents()) {
                T result = findChild(child, type);
                if (result != null) return result;
            }
        }
        return null;
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
    }
}
