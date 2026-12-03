Ghidra static analysis
======================

The project includes a Ghidra extension for inspecting Hazard3-Doom H3IMG
executables. It provides an H3IMG loader and an analyzer for project-specific
memory-mapped I/O (MMIO) registers. Ghidra performs static analysis; it does
not run the FPGA, monitor, or Doom application.

A separate, architecture-neutral loader for wolfBoot firmware is described in
:doc:`ghidra-wolfboot`. It does not require the H3IMG extension.

Installing Ghidra
-----------------

Install and start Ghidra before building or installing either extension.

* `Official Ghidra repository <https://github.com/NationalSecurityAgency/ghidra>`_
* `Ghidra release downloads <https://github.com/NationalSecurityAgency/ghidra/releases>`_
* `Ghidra installation and troubleshooting guide <https://github.com/NationalSecurityAgency/ghidra/blob/master/GhidraDocs/GettingStarted.md>`_
* `Eclipse Temurin JDK downloads <https://adoptium.net/temurin/releases/>`_

Choose the Ghidra version supported by the extension, then install the
corresponding 64-bit Java Development Kit (JDK), not just a Java Runtime
Environment (JRE):

* Ghidra 12.1.3: JDK 21; validated for the wolfBoot extension.
* Ghidra 12.2: JDK 25; validated for the wolfBoot extension.

The wolfBoot extension selects a version-specific loader option API adapter
when built. Its installation ZIP must match the selected Ghidra version.
This validation does not apply to the independent Hazard3H3IMG extension;
check its own README for supported versions.

.. warning::

   Ghidra program databases are not the original firmware files. A program
   imported or upgraded in 12.2 may not open in 12.1.3 (``File was created
   with a newer version of Ghidra``). Keep separate projects for each version,
   back up existing projects before upgrading, and reimport the original
   firmware in the older version. Reimporting does not retain prior analysis
   or annotations.

Both JDK versions and both Ghidra versions can coexist. Do not overwrite an
existing Ghidra installation. Download the prebuilt release ZIP from the
release's **Assets** section (``ghidra_<version>_<release>_<date>.zip``),
not either of the **Source code** archives.

Windows installation
~~~~~~~~~~~~~~~~~~~~

1. Download the Windows 64-bit JDK installer (for example, the Temurin MSI)
   for the selected Java version. Install it and note the actual JDK home
   directory. The `Temurin Windows installation guide <https://adoptium.net/installation/windows>`_
   describes the optional PATH and JAVA_HOME installer settings.
2. Extract the Ghidra release ZIP, for example to
   ``C:\tools\ghidra_12.2_PUBLIC``. The directory must contain
   ``ghidraRun.bat`` and ``support/launch.properties``.
3. Open a new Windows Command Prompt (CMD) and inspect Java discovery:

   .. code-block:: bat

      where java
      where javac
      java -version
      javac -version
      echo %JAVA_HOME%

   Both version commands should report the selected JDK version. An older
   JDK on PATH or in JAVA_HOME can remain selected after a new installation.
   Ghidra checks JAVA_HOME before PATH.
4. If necessary, locate the JDK and select it explicitly in CMD:

   .. code-block:: bat

      dir /ad /b "C:\Program Files\Eclipse Adoptium"
      dir /ad /b "C:\Program Files\Java"
      set "JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-25"
      set "PATH=%JAVA_HOME%\bin;%PATH%"
      "%JAVA_HOME%\bin\java.exe" -version
      "%JAVA_HOME%\bin\javac.exe" -version

   Replace the example JDK path with the exact installed directory (which
   normally includes the version and build number). For 12.1.3, select
   JDK 21 instead. These settings affect only this CMD session.
5. Start Ghidra from the same CMD session:

   .. code-block:: bat

      cd /d C:\tools\ghidra_12.2_PUBLIC
      ghidraRun.bat

   For 12.1.3, substitute ``C:\tools\ghidra_12.1.3_PUBLIC``. The Ghidra
   project window should open before proceeding to extension installation.

Linux and WSL installation
~~~~~~~~~~~~~~~~~~~~~~~~~~

Download a Linux 64-bit JDK for the selected version from the JDK provider,
install it or extract its archive, and extract the prebuilt Ghidra ZIP into
a separate directory. The following Bash example assumes the archives have
already been extracted to ``$HOME/tools/jdk-25`` and
``$HOME/tools/ghidra_12.2_PUBLIC``. Replace both paths with the actual paths.

.. code-block:: bash

   export JAVA_HOME="$HOME/tools/jdk-25"
   export PATH="$JAVA_HOME/bin:$PATH"
   "$JAVA_HOME/bin/java" -version
   "$JAVA_HOME/bin/javac" -version
   cd "$HOME/tools/ghidra_12.2_PUBLIC"
   ./ghidraRun

For 12.1.3, use JDK 21 and the corresponding Ghidra directory. A Linux GUI
requires a graphical session (for WSL, for example, WSLg on WSL 2 or a
configured X server). If only native Windows Ghidra is installed, launch it
in Windows, not through a Linux launcher. A Linux headless build or analysis
in WSL requires a Linux JDK and a Linux Ghidra installation; it does not
require a graphical session.

Java selection and troubleshooting
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the launcher reports ``JDK 25+ (64-bit) could not be found`` or prompts
for a JDK home directory, installing another JDK alone may not change the
Java used by the launcher. At the prompt, enter the full JDK home directory
(the parent of ``bin``), without quotes, instead of pressing Enter to open
the selection dialog. If ``Opening selection dialog...`` appears to hang,
press Ctrl+C, confirm termination if prompted, and restart with the explicit
JAVA_HOME and PATH settings above. The message alone does not identify why
the dialog is not visible.

To select a JDK separately for each Ghidra installation, edit
``support/launch.properties`` in that installation and set the existing
``JAVA_HOME_OVERRIDE`` property, for example on Windows:

.. code-block:: properties

   JAVA_HOME_OVERRIDE=C:/Program Files/Eclipse Adoptium/jdk-25

Use the actual JDK home path, without quotes or a trailing ``/bin``. On
Linux, use the absolute Linux JDK home path. A compatible JDK must exist at
that location; otherwise Ghidra falls back to automatic discovery. Java
must still be available through JAVA_HOME or PATH to start the launcher.
This override applies to Ghidra, not to Gradle or the standalone tools.
For extension builds, select the required JDK in the build shell as well.

If Ghidra still exits without displaying an error, run the launcher in the
foreground: in ``ghidraRun.bat`` (Windows) or ``ghidraRun`` (Linux), change
the launcher mode from ``bg`` to ``fg`` where the launch script is invoked,
then run it again from the terminal and inspect the reported error.

Source and requirements
-----------------------

The extension source and build instructions are in
`ghidra/Hazard3H3IMG <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/Hazard3H3IMG>`_.
See its ``README.md`` for the supported Ghidra and Java versions, Gradle build
commands, installation procedure, and extension-specific options. Use an
extension built for the installed Ghidra version.

Input files
-----------

Use the packaged ``.h3img`` application image produced by the matching project
build. An H3IMG file has a 64-byte header followed by the loadable payload.
The header supplies the load address, entry address, payload length, and BSS
range. See :doc:`../reference/h3img-format` for the format description.

An H3IMG file is not an ELF file and does not contain ELF symbols or DWARF
debug information. For source-level symbol analysis, retain the corresponding
ELF from the same build. Do not assume addresses or binaries from different
build profiles are interchangeable.

Import an H3IMG image
---------------------

1. Install the Hazard3H3IMG extension according to its ``README.md`` and
   restart Ghidra if required.
2. Create or open a Ghidra project.
3. Select **File > Import File** and choose the ``.h3img`` file.
4. Select the H3IMG loader if it is not selected automatically. Verify the
   detected RISC-V language and memory layout before completing the import.
5. Open the imported program in CodeBrowser and run analysis.
6. Check the entry address, loaded image region, and BSS memory block against
   the H3IMG header.

The loader uses the header to place the payload at its runtime address. It
represents BSS as uninitialized memory for analysis; it does not execute the
monitor or clear BSS at runtime.

MMIO register analysis
----------------------

The MMIO analyzer adds address ranges and register names for the project's
peripherals. Verify that the analyzer is enabled in the analysis options for
the imported program. Its symbols can help identify UART, video, and other
peripheral accesses.

A register label is not proof that Ghidra resolved every access to that
address. RISC-V code may construct addresses using multiple instructions
(for example, ``lui`` followed by an addition or store). Computed and
indirect accesses may require manual inspection and references.

For the register addresses and bit definitions, see
:doc:`../reference/apb-peripherals` and :doc:`../architecture/memory-map`.

Limitations
-----------

* Static analysis does not display runtime register contents or framebuffer
  updates. Use :doc:`jtag-debugging` for live target debugging.
* The extension does not convert the H3IMG payload into an ELF file or recover
  symbols that are absent from the package.
* MMIO names and addresses must match the FPGA design being analyzed. Check
  the selected board and firmware revision if they differ.
* An H3IMG payload contains the executable image, not the separate Doom IWAD.
