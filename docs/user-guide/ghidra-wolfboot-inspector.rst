wolfBoot Security Inspector
===========================

The wolfBoot Security Inspector is a read-only, dockable CodeBrowser window.
It displays the original imported manifest and recorded verification results.
It needs no additional firmware or key file. It is independent of the target
architecture and supports both plaintext and encrypted wolfBoot loader imports.

Enable and open the window
--------------------------

#. Build and install the extension for the installed Ghidra version using
   :doc:`ghidra-wolfboot`, then restart Ghidra.
#. Open a program in CodeBrowser. If Ghidra displays **New Plugins Found!**,
   select Yes, check ``WolfBootSecurityInspectorPlugin`` and select OK.
   Otherwise select **File > Configure > Extensions > Configure** and enable
   that plugin. The red triangle identifies its development status.
#. The window opens on the first recognized wolfBoot program in each CodeBrowser
   tool session. If hidden, select **Window > wolfBoot Security Inspector** in
   CodeBrowser (not the project manager). Save the tool configuration to retain
   the enabled plugin and layout. After closing the window, reopen it from the
   Window menu; it does not automatically reopen again in the same tool session.

Existing wolfBoot imports can be inspected without reimporting if the original
file-backed manifest and payload blocks remain intact. Raw Binary and unrelated
ELF imports are not recognized. The window can be docked, moved or closed.

Inspect the four tabs
---------------------

The tab strip is directly below the firmware filename, above the table.

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Tab
     - Contents
   * - Overview
     - Version, header and payload sizes, partition, declared algorithms,
       encryption provenance, recorded integrity and authenticity, warnings.
   * - Header
     - Magic, payload length, TLV types, lengths, values, padding and end marker
       when present. Long or unknown TLV values are inspected in the Listing.
   * - Security
     - Recorded statuses, embedded and recorded computed digest, key digest,
       signature location, hash input ranges and trust limitations.
   * - Memory
     - Manifest and payload file ranges, Ghidra addresses and R/W/X permissions.
       The manifest is an overlay, not a target runtime address.

Click a mapped row or press Enter to navigate to its first byte. Moving the
Listing cursor or selecting bytes highlights intersecting rows, including rows
on other tabs. Several rows can refer to the same bytes. Informational rows
have no mapped address. Scroll horizontally or resize the columns to see the
full value and Ghidra address. Refresh reloads the original snapshot and recorded
metadata; it is not a cryptographic recheck.

Interpret the colors
--------------------

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Inspector row tint
     - Meaning
   * - Light green
     - Recorded MATCH or VERIFIED, not device authorization.
   * - Light amber
     - NOT CHECKED, UNAVAILABLE or device boot authorization.
   * - Light red
     - MISMATCH, KEY_MISMATCH, INVALID_SIGNATURE, INTEGRITY_FAILED, ERROR or
       UNSUPPORTED (the status text distinguishes a failed check from an
       unsupported check).
   * - Light blue
     - Manifest and payload mapping rows on the Memory tab.

Selected rows use the ordinary Ghidra selection color instead. These row tints
are distinct from Listing byte colors: blue/amber hash input coverage, lavender
matching stored digest and green/red signature value results. Read the status
text; color alone is not security evidence.

.. warning::

   Recorded verification is editable import metadata, not live verification of
   current memory. MATCH is not authenticity; VERIFIED refers to the supplied
   public key and does not establish key trust. Device boot authorization is
   always NOT CHECKED. Plaintext import does not establish prior encryption.
   Encrypted imports store decrypted bytes in the project even without an
   export file. Protect projects, backups, exports and keys. Never supply a
   private signing key to a public-key verifier. The **Security notice** button
   displays a dismissible, wrapped notice; encrypted imports also show a
   persistent plaintext warning and a notice on first visible encrypted inspection
   in the tool session.

Blinky exercise
---------------

Use the signed example from :doc:`ghidra-wolfboot-import`. For the documented
158-byte version-1 build, expect a 256-byte header and payload mapped at
``0x20400000`` through ``0x2040009D``. With the correct public key, Overview
and Security report MATCH and VERIFIED; authorization remains NOT CHECKED.
In this image click Firmware version (file offset ``0x0C``), Recorded integrity
(``0x58``) and Recorded authenticity (``0x80``). In Header, select a TLV value;
then move the Listing cursor into the stored digest to see the corresponding
rows highlighted. In Memory, select Payload to navigate to its runtime start.
Offsets are specific to this image, not universal TLV offsets.

Validation and development status
---------------------------------

The December 3, 2026 Windows Ghidra 12.2/JDK 25 build passed 377 standalone
checks (including 85 inspector model checks) and 16 headless snapshot cases.
All four tabs, navigation in both directions and the notice were demonstrated
in the GUI. The plugin remains marked UNSTABLE pending broader GUI acceptance
and testing of the new inspector on Ghidra 12.1.3 and Linux. Headless tests
exercise the snapshot adapter, not the Swing window. See
``ghidra/wolfBoot/docs/security-inspector.md`` for the full acceptance procedure.
