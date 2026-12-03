/* WolfBootOption.java
 *
 * Isolate Ghidra loader option API differences.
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

import java.awt.Component;
import ghidra.app.util.Option;
import ghidra.app.util.AddressFactoryService;
import ghidra.program.model.address.AddressFactory;

/** Option API adapter for Ghidra 12.2; selected at build time. */
abstract class WolfBootOption extends Option {
    WolfBootOption(String name, String value, String arg) {
        super(name, String.class, value, arg, null, null, false, null);
    }

    static boolean modernDefaults() { return true; }

    static Option text(String name, String value, String arg) {
        return Option.newString(name).value(value).commandLineArgument(arg).build();
    }

    static Option bool(String name, boolean value, String arg) {
        return Option.newBoolean(name).value(value).commandLineArgument(arg).build();
    }

    protected abstract Component createEditor();

    @Override public final Component getCustomEditorComponent(AddressFactoryService addressFactoryService) {
        return createEditor();
    }

    @Override public final boolean parseAndSetValueByType(String text, AddressFactory addressFactory) {
        setValue(text);
        return true;
    }

    @Override public abstract Option copy();
}
