<!--
security-inspector.md

Copyright (C) 2026 gojimmypi
SPDX-License-Identifier: GPL-3.0-or-later
-->

# wolfBoot Security Inspector

The wolfBoot Security Inspector is a dockable, read-only CodeBrowser window.
It displays the original imported manifest and the loader's recorded security
results. No additional firmware file or key is needed to use the window.

## Enable the inspector

Build the extension for the installed Ghidra version and install the generated
archive using File > Install Extensions in the Ghidra project manager. Restart
Ghidra. Open a program in CodeBrowser and select File > Configure. In the
configuration dialog, select Extensions > Configure and enable
`WolfBootSecurityInspectorPlugin` (wolfBoot Security Inspector). The red
warning triangle indicates the plugin's development status. Close the
configuration dialogs. The inspector automatically opens the first time a
recognized wolfBoot program is activated in a CodeBrowser tool session. It
can also be reopened manually from Window > wolfBoot Security Inspector.
Save the CodeBrowser tool configuration to retain the enabled plugin and
layout. The inspector can be docked, moved, or closed independently of the
Listing.

Use Ghidra 12.1.x with JDK 21 or Ghidra 12.2.x with JDK 25. Build a separate
extension archive for each version. Do not reuse a newer program database
in an older Ghidra version.

## Inspect an imported image

Open a program imported by the wolfBoot plaintext or encrypted loader.
Programs imported using Raw Binary are not recognized by this inspector.
Previously imported wolfBoot programs can be inspected when their original
file-backed manifest and payload blocks are still present.

| Tab | Contents |
| --- | --- |
| Overview | Firmware version, header and payload sizes, partition, declared algorithms, encryption provenance, recorded security statuses. |
| Header | Magic, payload length, TLV type, length, value location, end marker and padding. Unknown TLVs are retained. |
| Security | Recorded digest and signature statuses, digest values, key digest, signature location, original hash input ranges, parser warnings and trust limitations. |
| Memory | Manifest and payload sizes, mapped addresses and R/W/X permissions. |

Click a mapped row, or select it with the keyboard and press Enter, to navigate
to its first byte using Ghidra's navigation service. The Listing cursor and
connected Byte Viewer can follow normal Ghidra navigation. A cursor location
or byte selection in the connected Listing highlights intersecting inspector
rows. Other tabs retain the corresponding row selections; switch to the Header
tab to see individual TLV fields. Informational rows without a byte address
cannot be navigated. Scroll horizontally to see all address columns. The
Overview, Security and Memory tables use light row tints to distinguish
recorded success, cautionary states and mappings more quickly. Green denotes
recorded MATCH/VERIFIED; amber denotes NOT CHECKED/UNAVAILABLE and device
authorization; red denotes MISMATCH, KEY_MISMATCH, INVALID_SIGNATURE,
INTEGRITY_FAILED, ERROR or UNSUPPORTED; blue denotes Memory mapping rows.
Selected rows use the table selection color. These tints are distinct from
Listing byte coverage and value colors; no color establishes key trust.

File offsets are relative to the original imported plaintext snapshot. Header
addresses are in the manifest overlay, not the target runtime address space.
The payload uses its actual mapped address. Inclusive Ghidra address ranges
are derived from half-open file ranges. Click Refresh after changing the memory
map or manifest comments. If the original mapping is no longer available,
the inspector declines navigation rather than guessing addresses.

## Interpret the security results

The displayed digest and authenticity statuses are historical, editable
import records read from the manifest plate comment. The inspector parses the
original stored header using the same parser as the loader. It does not
recompute a digest or verify a signature, and it does not establish that the
recorded status has not been modified. A missing or ambiguous status is shown
as UNAVAILABLE. Use an independent verification of the original firmware and
trusted public key for security decisions.

- MATCH means that the recorded hash comparison matched the embedded digest;
  it does not establish origin or authorization.
- VERIFIED means the loader recorded a successful signature verification
  against a supplied public key. The inspector does not establish key trust.
- Device boot authorization is always NOT CHECKED. The device's actual trusted
  key, partition policy, anti-rollback policy and bootloader configuration are
  outside the inspector's scope.
- Plaintext import does not establish whether the image was encrypted earlier.
  For an encrypted-loader import the ranges refer to decrypted plaintext.
- Changing bytes in the Listing does not update historical verification results.
  Refresh updates the displayed snapshot and mapping; it is not re-verification.

## Protect sensitive data

Encrypted-loader imports store decrypted firmware in the Ghidra program even
when a separate plaintext file is not exported. The inspector displays a
persistent warning and a dismissible non-modal notice the first time an
encrypted program is inspected in a tool session. The Security notice button
opens the notice again. The notice text is wrapped so it remains readable in a
normal desktop layout. Keep projects, backups, exports and keys protected.
Never supply a private signing key to a public-key signature verifier.
The inspector does not load, retain, display or export private or symmetric
keys, and deliberately does not display arbitrary unknown TLV values or
unfiltered manifest comment text. Navigating to bytes still reveals the
underlying firmware in the Listing/Byte Viewer.

## Regression checks

The 2026-12-03 Windows Ghidra 12.2/JDK 25 checkpoint passed 377 standalone
checks and all 16 headless inspector snapshot cases. Signed Blinky GUI
observations covered all four tabs, bidirectional navigation and notice
display. The new inspector is still UNSTABLE; full GUI acceptance and
new-inspector testing on 12.1.3/Linux remain outstanding.

From `ghidra/wolfBoot`, run the standalone regression harness, which includes
the inspector model checks. The Gradle `parserTest` task (also run by `check`)
executes the same harness.

Ubuntu / WSL Bash:

```bash
bash tools/test-parser.sh build/fixtures
```

Windows PowerShell:

```powershell
.\tools\test-parser.ps1
```

Confirm the output includes `PASS: 85 wolfBoot inspector model checks`. The
standalone harnesses do not require JUnit; the standard Gradle `test` task
excludes these classes so it can remain available for future framework-based
tests.

After rebuilding, installing the current ZIP and restarting Ghidra, run the
existing headless test helper (`tools/test-headless.ps1` in Windows PowerShell,
`bash tools/test-headless.sh` in Ubuntu / WSL Bash). The helper also executes
`CheckWolfBootInspector.java` on the synthetic, unsupported digest, architecture,
signature and native encrypted imports. It checks all four tabs' data, expected
recorded digest and signature statuses, encryption provenance, mapped address
ranges and the authorization boundary. Each such import must emit the inspector
PASS marker as well as the original loader PASS marker. No additional Ghidra
launches are required. These checks exercise the shared Ghidra snapshot adapter,
not Swing docking, menu actions or cursor synchronization.

In CodeBrowser, Window > Script Manager also allows running
`CheckWolfBootInspector.java` on the current program without arguments.
The standalone script checks the snapshot and mapping, and reports when a
non-wolfBoot program is ignored. It does not open the inspector window.

GUI acceptance checks (repeat with separate builds for each supported Ghidra
version):

1. Enable the plugin and open a fresh signed firmware import with its trusted
   public key. Confirm Overview and Security match the loader's import log.
2. Click firmware version, digest and signature rows. Confirm the Listing
   navigates to their original TLV values in the manifest overlay.
3. Select a range within a TLV in the Listing. Confirm intersecting Header
   rows are selected. Select a payload byte and check the Memory and Security
   rows. Open Byte Viewer and confirm its normal connected navigation.
4. Open an import without a key, an invalid signature fixture and a digest
   mismatch fixture. Confirm the inspector does not promote any of those
   results to VERIFIED. Boot authorization remains NOT CHECKED.
5. Open an encrypted import. Confirm the notice can be dismissed without
   blocking analysis and the plaintext warning remains visible.
6. Switch to an unrelated program and close the wolfBoot program. Confirm
   previous firmware values are cleared. Reopen a saved wolfBoot program and
   confirm the original recorded results are displayed.
7. Edit mapped bytes in a disposable project, then refresh. Confirm the
   inspector identifies the values as original import records, not live checks.
8. Confirm first-use auto-open, close/reopen via Window, and no unexpected
   reopening in the same CodeBrowser session. Check long values and address
   columns in narrow layouts, selected and unselected row colors in light
   and dark themes, and notice wrapping at larger display scaling.
