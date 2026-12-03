# Ghidra wolfBoot Tools

* `extension-status.ps1`
* `ghidra-defaults.conf`
* `ghidra-environment.ps1`
* `ghidra-environment.sh`
* `inspect-wolfboot.ps1`
* `inspect-wolfboot.sh`
* `README.md`
* `rebuild.ps1`
* `rebuild.sh`
* `test-gradle-native-access.ps1`
* `test-gradle-native-access.sh`
* `test-headless.ps1`
* `test-headless.sh`
* `test-parser.ps1`
* `test-parser.sh`

## Local rebuild

Use `bash tools/rebuild.sh` on Linux/WSL or `.\tools\rebuild.ps1` in Windows
PowerShell from the extension root. The rebuild and headless helpers share `ghidra-defaults.conf` and the
platform-specific environment resolver. The Windows extension status helper
uses the same installation default. See the [extension README](../README.md#uninstall-and-update)
for path overrides, installation and follow-up testing.

## Common installation defaults

Edit `ghidra-defaults.conf` once for both shells. The default installation
path is the platform root plus `ghidra_<default.version>_<release>`. The
`jdk.<major.minor>` entries select the JDK major from the actual installation's
version. Configuration values are literal text, not executable shell code.

Explicit path arguments take priority over `GHIDRA_INSTALL_DIR` and
`JAVA_HOME`. Without an explicit JDK, a compatible `JAVA_HOME`, PATH JDK,
or a standard native JDK installation is used. Incompatible `JAVA_HOME`
values are skipped during discovery. No installations or permanent
user/system environment changes are made.

The same file configures Gradle launcher native access on JDK 24+:
`gradle.nativeaccess.minimumjdk=24` and `gradle.nativeaccess.modules=ALL-UNNAMED`.
The rebuild helpers temporarily append `--enable-native-access=ALL-UNNAMED`
to `GRADLE_OPTS` only while Gradle runs, preserving existing options. The
headless tools and standalone Java commands do not receive this added option.
Set `gradle.nativeaccess.modules=none` to opt out. See the extension README
for direct Gradle invocations and the reason for the JEP 472 authorization.
Run `bash tools/test-gradle-native-access.sh` or
`.\tools\test-gradle-native-access.ps1` from the extension root to test
the policy with a mock launcher (no Ghidra or JDK required).

Run `bash tools/test-headless.sh` or `.\tools\test-headless.ps1` after
installing the rebuilt extension. Both accept the same path options as
rebuild (`--ghidra-install-dir`, `--java-home` or `-GhidraInstallDir`,
`-JavaHome`). The existing signed-fixture and log options remain supported.
