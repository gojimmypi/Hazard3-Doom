/* WolfBootConfiguredEncryptedLoader.java
 *
 * Prefer encrypted imports only with explicit local configuration.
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

import java.io.IOException;
import java.util.Collection;
import java.util.List;

import ghidra.app.util.bin.ByteProvider;
import ghidra.app.util.opinion.LoadSpec;

/** Ghidra 12.2 only: opt in to priority above Raw Binary using explicit metadata. */
public final class WolfBootConfiguredEncryptedLoader extends WolfBootEncryptedLoader {
    @Override public String getName() { return super.getName() + " (configured)"; }
    @Override public int getTierPriority() { return 99; }

    @Override
    public Collection<LoadSpec> findSupportedLoadSpecs(ByteProvider provider) throws IOException {
        long size = provider.length();
        if (size <= 8 || size > 0xffffffffL + 15) return List.of();
        // Known plaintext/executable signatures should not be promoted as ciphertext.
        byte[] magic = provider.readBytes(0, 4);
        if ((magic[0] == 'W' && magic[1] == 'O' && magic[2] == 'L' && magic[3] == 'F') ||
            (magic[0] == 0x7f && magic[1] == 'E' && magic[2] == 'L' && magic[3] == 'F') ||
            (magic[0] == 'M' && magic[1] == 'Z')) return List.of();
        var defaults = discoveryDefaults(provider, true);
        if (defaults == null || !defaults.format().equals("encrypted")) return List.of();
        if (size <= Integer.parseInt(defaults.headerSize())) return List.of();
        // Do not promote a profile with an unavailable language/compiler. Both IDs
        // may be omitted for a GUI-only format hint; all languages remain selectable.
        if (!defaults.encryptionAlgorithm().equals("auto") &&
                size % wolfboot.io.WolfBootDecrypt.Mode.parse(defaults.encryptionAlgorithm()).alignment() != 0) {
            return List.of();
        }
        var specs = languageSpecs(defaults);
        if (!defaults.language().isEmpty() && specs.stream().noneMatch(LoadSpec::isPreferred)) return List.of();
        return specs;
    }
}
