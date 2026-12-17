# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `scripts/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 130

Total bytes: 1197803

## Verification

```bash
(cd scripts && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `README.md` | 63262 | `52eec8f203aebf75ffb98f89429a8d477a9894279ce4a5beccd0e41b37d8a864` | REVIEW | Markdown documentation |
| `apply-doom-noncombat.py` | 6775 | `3a8062684727b572d903c3a53ef729d64438b6f3c2bdfdd5c426bfe5bec08658` | REVIEW | File |
| `build-coremark.sh` | 7696 | `bf3456ab3951439cde96e6301f961526893f80e51e02ca5d19f0de933008e2f6` | REVIEW | Shell script |
| `build-doom-noncombat.sh` | 5708 | `1a904b485825762b1502ede99245f64db1121e3d8a3d2fee944fad9a08218b23` | REVIEW | Shell script |
| `build-ecp5-bitstream-common.sh` | 35855 | `5162cc2a9d88ef36503d07006951946f7c18514e8a30130f753f9a0262183d24` | REVIEW | Shell script |
| `build-supercon10-wad.py` | 6988 | `9d69e095203df153dad20f839f8ce049ef62b4433521f4c1804938043c751da6` | REVIEW | File |
| `build-ulx3s-12f-bitstream.sh` | 1611 | `c3ca7d2f9538a5f3daf10f7e8ad67a3d5c3032e5922ad95876b9522edf2d5bdd` | REVIEW | Shell script |
| `build-ulx3s-12f-doom.sh` | 10967 | `4d571997082c8d249c1861db46b547aa3352f0129a9a0a5fd8de979d84f48ddd` | REVIEW | Shell script |
| `build-ulx3s-12f-sweep_summary.md` | 17055 | `362d4a903b43a1965f4306bec2d3a65dc83a843cb6eaeb3dcc2cf708b11834bf` | REVIEW | Markdown documentation |
| `build-ulx3s-45f-sweep_summary.md` | 8853 | `93439e9f0bf6e54606c934bacce381d43082a201b22b218dabf94e1b2793110c` | REVIEW | Markdown documentation |
| `build-ulx3s-85f-bitstream.sh` | 1538 | `9b5586386fa461ed236a18e6ebee549d91b70bc44fdcdac8176eec655cc21a5c` | REVIEW | Shell script |
| `build-ulx3s-85f-doom.sh` | 9541 | `9039cecf05945f5619d5c7e512bf8f3bf763b1e34d262d633715dec47ce066b2` | REVIEW | Shell script |
| `build-ulx3s-85f-sweep_summary.md` | 17023 | `14d68179181cfac33ac5405dde42a804b7c6ee37488bcff557cbb80446f245bd` | REVIEW | Markdown documentation |
| `build-ulx4m-ld-bitstream.sh` | 1544 | `79f607d5031939d1bc08374ce26b7cc5d14aba6eac19459e76bbd622a5a03305` | REVIEW | Shell script |
| `build-ulx4m-ld-doom.sh` | 9172 | `7b0e548a1e337b0c3b58422df593d246a17d5321dcf7c5a355f2cb8886ae1001` | REVIEW | Shell script |
| `build-ulx4m-ld-sweep_summary.md` | 19373 | `91a71a50363bbdd093a97ebefd94a36570a6f8a234a0c07b09ebfc5a6cb0dd5e` | REVIEW | Markdown documentation |
| `build-ulx5m-gs-bitstream.sh` | 5120 | `8db0db74888d666f5d8c63cc9d0c65d98e8f07e854920001a6684ce824342b97` | REVIEW | Shell script |
| `build-ulx5m-gs-bootloader.sh` | 5300 | `922ce9fbf7cdea328150bf724070e2b592cc887c39b92acdd03e24c1837e3729` | REVIEW | Shell script |
| `build-ulx5m-gs-doom.sh` | 5334 | `fcefba116f18be5f1b2d79d6b975598cd9337fba195eb2dc08a13954ea7b5622` | REVIEW | Shell script |
| `build-ulx5m-gs-sweep_summary.md` | 15073 | `6cc010df2db46fc0e8ccd3a9275f0b600e547bdfef2f1f17c335636b10f734d3` | REVIEW | Markdown documentation |
| `build-xpack.cmd` | 9704 | `8672fbf2aab466a9478fdc2cc93f01604659d1ad302243d82307204db43a66b3` | REVIEW | File |
| `build.sh` | 6086 | `571499aede44acc30c59e8403aac1d5975e44c33c68d6ceb23438502433cbb48` | REVIEW | Shell script |
| `check-elf-segments.py` | 5335 | `850ddd5aa66a33e986fe615a4243e02d19338bc12bfe60888f83fe0ae433fa7d` | REVIEW | File |
| `check-executable.sh` | 3297 | `1317c862f081f22633d205ba10f3249e15810e3489c6948a8bb8761ca9ffae8b` | REVIEW | Shell script |
| `check-nettype.sh` | 4540 | `f20f1011753d02d0c618baab5998c4ae6c4403cc7b2df46177ff6c5584468ef2` | REVIEW | Shell script |
| `check-system-requirements.sh` | 6871 | `02422db7b932b6d2e36646be4d0822df497d0c5ad8b93dbba02a3a56b51cb3fc` | REVIEW | Shell script |
| `check-ulx5m-oss-cad-suite.sh` | 1273 | `9a7c42da768168d2bb46aae06e3fc98286bb262e0b115b3b77f095ba8a583159` | REVIEW | Shell script |
| `check-windows-visualgdb.ps1` | 8640 | `ff4326dbf7d9e4399b46dd8e981476a3ed3e6ce489eadeb239ae77c0f2b93d28` | REVIEW | File |
| `check-wsl-visualgdb.ps1` | 8483 | `45c44a693c87952b3a1cc2859804eb08b74ee6b34ded685c99f0aedaee062a1b` | REVIEW | File |
| `check_submodules.bat` | 10617 | `8f05a6d9f9738ddea8ebc84f4b4cdef7df848824a0b5d971e0a9a5f4675cc98b` | REVIEW | File |
| `dev-prompt.cmd` | 3874 | `1159bbdaf78a2e185ec8cf0d41b2fe836274c0d32ff9aa0c550f203cb42bbab5` | REVIEW | File |
| `doomgeneric-version.sh` | 1591 | `e461166288862ba39a5d5bbd4237b696ccb11153038ba3011665ad636c917971` | REVIEW | Shell script |
| `ecp5-board-defaults.sh` | 11285 | `ec416936263335c29849b10320df8efa668bd111b8a282199e2950f1aa1790ce` | REVIEW | Shell script |
| `factory-install-ulx5m-bootloader.py` | 13349 | `1d7ae7a5f10227c33af03bbfa5f2cb14fef139cd38af20ef13215a4513e5e848` | REVIEW | File |
| `fix-hazard3-symlink.ps1` | 2274 | `32cdc98247b98b9aeb0ac9b5a6bca1ec8f34d9cc455b27744ea49c5c4bda3654` | REVIEW | File |
| `flash-ulx3s-persistent.sh` | 2500 | `dd42cfef70be760312f31bb7ae4de1273814e3d586d0c1f4b9c2c0efbddb9c7c` | REVIEW | Shell script |
| `full-clean.sh` | 6201 | `2e167df0d07e94a30dbb12b489ed27154f17f6117e67352ff62b18559c9fef8e` | REVIEW | Shell script |
| `full-install.sh` | 17697 | `f7570a38533aa7e7712abd857f0fd310a2aa2947c198bfa4f127bad7bc1d0099` | REVIEW | Shell script |
| `gatemate-board-defaults.sh` | 931 | `aa65e8162e5051cb1652ff1b918d3264a5c6486e85e07f8e5f5a99989df84ae8` | REVIEW | Shell script |
| `gdb/load-ulx3s-12f-monitor.gdb` | 1166 | `3688da0d54a699aada2fd37ace0d6480232d7c1adec7d26e841847c88b9a6d3a` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/load-ulx3s-85f-monitor.gdb` | 1086 | `dc1647c8a34c072b6d0367ae13ae7ca3acdf9d4e14bfaffa2326f42a697bd249` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/load-ulx4m-ld-85f-monitor.gdb` | 1238 | `670bea99fe8f94ec55d669ff1580b3c3d84f3abd607d92aa4fb842d162f27f73` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/sao-probe.gdb` | 2086 | `4133bf62ae717eb5d49c7dccf283a90d0fa5267d9262aefdbcb150aa10be4eac` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/sao-scan.gdb` | 2288 | `fc220edfff82d934267000aa4ead2fb7df72a6b4044c48c5010d8be5826dc6aa` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/sao-touchwheel-led-off.gdb` | 1506 | `cc4b5f9124b2c935f35a1bfc72c393c00fad7110055150e3447bd9404b651a4a` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `gdb/sao-touchwheel-test.gdb` | 4547 | `13097de76e5acccbab3439a62ab2cd808d9b6b4b01b7288b2f8eb3db0ac07ff4` | xPack GNU RISC-V Embedded GCC/GDB runtime | File |
| `generate-ecp5-seed-matrix.py` | 3264 | `5cf6e9acc2f98f9e106ed33cbe4ed842690d02fc161717ca72a0c59bcd0d449c` | REVIEW | File |
| `generate-sbom.py` | 36154 | `1f8e03201d140814e0245ecc9bd12cc3f9f9d5e0e9e696de6720e724c60368db` | REVIEW | File |
| `git-exe-recurse.sh` | 2797 | `32b7231ffc4350ea4070654c1aae54410296b45ceaaf2e293ed311512a732ae9` | REVIEW | Shell script |
| `git-exe.sh` | 2054 | `5b8657761147e4bc8ba3b0d736f642576fb9dc1e0e8b6bac82089ebac7ce8611` | REVIEW | Shell script |
| `hazard3-debug.gdb` | 1181 | `38a49cf5e41db070c8c21402e7b797c0d0e56f7d50d15de0dfdfbef39a4ac4a3` | REVIEW | File |
| `hazard3-doom-source-status.sh` | 22308 | `c6703e4db0945c13f3d9aa8846ec710c25787608cd6f5610e617a070404daef7` | REVIEW | Shell script |
| `hazard3-submodule.sh` | 8734 | `c090ec89d12d69360dd26592c6baf913279a15718c852747254f3dae0eb0d3bd` | REVIEW | Shell script |
| `install-cmake.sh` | 1607 | `7105517e156b7338d3e6a7a930866794084e18e67d706ab11c2731da63ba34f0` | REVIEW | Shell script |
| `install-nextpnr-ecp5.sh` | 12590 | `393bb252cb2ee649796de7d1d2b2facf90c36aae8127e71f3dcc0f7580c4aa59` | REVIEW | Shell script |
| `install-optional-tools.sh` | 4166 | `318a255637deee605003778dbbe4235c7712ac8b343d5b58c4b051910e0d24b4` | REVIEW | Shell script |
| `install-oss-cad-suite.sh` | 10391 | `4c2e831d0d4b2b77f40ab510d3fdf2136033cb905a2f2338092ff235ae4140aa` | REVIEW | Shell script |
| `install-riscv-toolchain.sh` | 7289 | `23aa7c22b9298fd52ad9db6c7697bf73adfb56aa1a7cefc71c7c3b4f36ea90ec` | REVIEW | Shell script |
| `install-ulx5m-runtime.py` | 15600 | `1c1cafed52e80f426f0cd46cd64c48238a2880c02a7e854f1a6643a291828bb7` | REVIEW | File |
| `install-yosys.sh` | 8872 | `80324337142dc1305b74ee38ed69ba1328a4e554b22f003ed77f0e2f923a19f0` | REVIEW | Shell script |
| `inventory.sh` | 22843 | `91b545777577357a2dc6af6a7e7eecb9c29a84efd0df7fb7c77d65bde66eb16d` | Hazard3-Doom repository | Shell script |
| `load-firmware-12f.sh` | 5005 | `cb8b0ec2524e760b63656af0cd894459ec5015b37f14d88f4eba4283da87cc66` | REVIEW | Shell script |
| `load-firmware-direct-verify.py` | 6691 | `3092a9b9a8447ba83ea325863e1d6b8ac4583b7580aef24465de1934d0af48f5` | REVIEW | File |
| `load-firmware.bat` | 3233 | `3a8f6a2cb06ae93ae85db245320b9834547d96dc33c3967fe4106e0d524e5de5` | REVIEW | File |
| `load-firmware.sh` | 9161 | `43d48fe57fa8e91bdb993413e891198b6191d74c4e75cec380ec512bf4fbfb5b` | REVIEW | Shell script |
| `load-fpga-bitstream.bat` | 2682 | `b353e67ed74dcaf90b2edb349ab58dfcb5e9ee484b28f3ca031c8cf5599ed957` | REVIEW | File |
| `make-boot-hex.py` | 2775 | `1f0eb80ad684ed1303fca182eec9b0160c8e20cd165dc8cf710a5c38ec2696f2` | REVIEW | File |
| `merge-sweep-history.py` | 1464 | `9e83ea5aaa7093ad67ebed3659ff18f34045d3e6caaa3622acbf0f97a8107fb4` | REVIEW | File |
| `openfpgaloader_defaults.py` | 1527 | `1a6c2f69467d025e4c8fea14d8af5480c765f2714d8ab8b97be97902457e56ca` | REVIEW | File |
| `oss-cad-suite-defaults.sh` | 1016 | `9798d616ea1cf41a4d831826f807b2b55d2dd40b2ccb3f399ae740b1bdd06683` | REVIEW | Shell script |
| `peek-elf.sh` | 25041 | `d6893ccbb714025037dd4f416f455e9d49cd94d8732b6fec6eb82736b6223113` | REVIEW | Shell script |
| `persistent-boot.sh` | 1783 | `6da366ecb4c43432ea35243c2b993e15b506afaa958a1405160d92f053c2247b` | REVIEW | Shell script |
| `preview-docs-server.py` | 3878 | `fb05ef159913bbe03838e6005a863c717f6b6abca330b3626fa9303901b6d370` | REVIEW | File |
| `preview-docs.sh` | 3484 | `faccb927d4d45d5848813d85ef7321bf95be4405deb9bafb8c154cc743ca4c31` | REVIEW | Shell script |
| `publish-check.sh` | 3069 | `917f7ad508e708a54a886b7599f26d54436d20501194de122f4e235090876178` | REVIEW | Shell script |
| `qualify-ulx5m-gmpack-handoff.sh` | 4826 | `382489542fa9f24c15891a32eb4a4be317a777f3606ab9a50e1d1683a377a4f9` | REVIEW | Shell script |
| `refresh-version.sh` | 4480 | `18418ed6f45af6bef901313e6a2dfbc51c8b6ff59a1038d4a9a793ece455e875` | REVIEW | Shell script |
| `report-monthly-sweep-history.py` | 26278 | `3236ea60efef8a6e703663063de28504c4a625dc308fa982d25f1cba43261ac9` | REVIEW | File |
| `requirements-check.sh` | 37829 | `2ae6ddb8e0d3b65bc4e0f78a84d4a21a52bb99cb4785e080189d5d00ecd5a15a` | REVIEW | Shell script |
| `restart-from-monitor.py` | 2180 | `62fafcba0da53b21b5704f221c655c63eb5520f2def0fbe7312005a65c59dd2d` | REVIEW | File |
| `restore-hazard3-symlinks.sh` | 2211 | `af4108196cb57ca8a83241075cf534dd341a78318a97a3a82f483d928d8e714d` | REVIEW | Shell script |
| `return-to-monitor.py` | 2144 | `0214047d05bf37b06453388892bc8c5a13a49af1154f962e1680eaa644316ceb` | REVIEW | File |
| `riscv-doom-runtime.sh` | 9656 | `d4cd4f8b28e07bc93e6225772831906e2745e7017361cffd942a8a6382cdd961` | REVIEW | Shell script |
| `run-coremark.sh` | 5353 | `beeafffbc6ae911170dfcf44a5bc12796da180780ae1cb9b37e283017ac3d366` | REVIEW | Shell script |
| `setup-doomgeneric.sh` | 3963 | `1006e21f497f6553eb8bf30009cf0c75b57dd54f4720c7b6d172a874b6236560` | REVIEW | Shell script |
| `setup-submodules.sh` | 2697 | `50ab220e349763a8af70edc8228832d2f49ce39645e61a1ac4eb69142f3b8023` | REVIEW | Shell script |
| `setup-xpack-riscv-gcc.cmd` | 4527 | `4ebeb6512881634e17c5d18e5424112f142bf651d35f07b8ed197c20f43f108e` | REVIEW | File |
| `start-openocd.bat` | 8333 | `da858356e9981d5b44447ea17b0f276bc0823848acdf20440c4a19f577b95e21` | REVIEW | File |
| `start-openocd.sh` | 10021 | `2d08c7ec39d6724f1e28976a09d9d119ad97797a426ba6cc1d85c697f2f3125a` | REVIEW | Shell script |
| `summarize-ecp5-sweep.py` | 21999 | `aea7c8bde6d6202c7b3cf98a69faa0b4cbb4a11d0ea7bc3465b7cb967832944f` | REVIEW | File |
| `sweep-ecp5-clocks.py` | 13537 | `ce66a0bf04d1358d081b4f25a984e08e0a9c7b5a4266d16a47e7311773416c42` | REVIEW | File |
| `sweep-ecp5-common.sh` | 20742 | `0c27aad108f8a3b005416fd7aa73cd8fb5ee8eff10c69327f6e5fd33338086aa` | REVIEW | Shell script |
| `sweep-ecp5.sh` | 5034 | `92c47513d74441beb816e863c80da6b6681cfbb648dd9a19c85041066dc02ab1` | REVIEW | Shell script |
| `sweep-peek-ulx3s-12f-best-peek.sh` | 1898 | `fc15e3672a893cc2abe7e292956a4d84437521b286d83224a764cdabf1e6d73e` | REVIEW | Shell script |
| `sweep-peek-ulx3s-12f.sh` | 11810 | `e58458c8205feaab3f51668207797217980ad014d77837bd78b89a15352bbc21` | REVIEW | Shell script |
| `sweep-peek.sh` | 13873 | `193994301e9496dac649ecf1ab8c3d4da73e0a455110f30552582cefe0605b33` | REVIEW | Shell script |
| `sweep-ulx3s-12f.sh` | 907 | `02c3d4c4aa3f5998251f5b7af2e9daa20293b137bbca7ac357d42363e6d6cffc` | REVIEW | Shell script |
| `sweep-ulx3s-45f.sh` | 891 | `408ba215f382fb9683f2635352f5b3390598d170ad2eb9cf75237f8548cf4bab` | REVIEW | Shell script |
| `sweep-ulx3s-85f.sh` | 907 | `d4d2785cb1413b5d9ee4c4a9d911f98865106c85328689ba4c46bd01775c7479` | REVIEW | Shell script |
| `sweep-ulx3s-common.sh` | 35001 | `395e25c17ecb7d994924e629fa117634915705d3580492c3d105d6c69b958bd3` | REVIEW | Shell script |
| `sweep-ulx4m-ld.sh` | 19346 | `1d6d57e1308ec4b2c3ce5baf4148e9c6aefd01d69b91e5b1ce0ceb67d8613dd5` | REVIEW | Shell script |
| `sweep-ulx5m-bootloader-ci.py` | 12374 | `5138fde6539f428c14073627cbab754871b8bf07a8e1d825519945857e10799d` | REVIEW | File |
| `sweep-ulx5m-bootloader.sh` | 11279 | `f8408e91ca24c251fe2618da7de5a7dfa2996a331a0e6ad859dc90192839f775` | REVIEW | Shell script |
| `sweep-ulx5m-gs.sh` | 12485 | `2bcc7ecc92e3c90889710a068e71b5a2dc95fbde6e00db79afa0e0a3a666c5e3` | REVIEW | Shell script |
| `sweep-ulx5m-spi-secondary.sh` | 7163 | `8a8b7466f12802cb0483159a2c22f6012a005d42d505df5278202bafec9ce95d` | REVIEW | Shell script |
| `sweep.sh` | 980 | `0ea3290a5ef9f6fe7a386d46add42cf7bb0e217023beb2b79713a463aa92f9d6` | REVIEW | Shell script |
| `test-fixtures/README.md` | 355 | `a1465152a02ae3ee9733b878fbffc777a8aca897792ce3c7563cc2a0ed2ba7f2` | REVIEW | Markdown documentation |
| `test-fixtures/fpga-regression/actionlint.sh` | 350 | `933fc6ebf9e7fdc83f320a925a64da42575ad6a0b55a9c44d5cf6ff8023b66a0` | REVIEW | Shell script |
| `test-fixtures/fpga-regression/build.sh` | 294 | `11349ff6b3803be5e1cef23ce20a83b28d2b645a817eef6ea3ca191846a4b76c` | REVIEW | Shell script |
| `test-fixtures/fpga-regression/make-boot-hex.sh` | 151 | `d12eb4ee99699ad23eb779ed8ca4b994cfdc63ec76cf3e4b79b35cf5f5bd9c6c` | REVIEW | Shell script |
| `test-fixtures/fpga-regression/noop.py` | 114 | `d3c8ca4b8ad255d0acc880d5eed9d2a7d10439d0401ba61e95c385cc625fb0e7` | REVIEW | File |
| `test-fixtures/fpga-regression/noop.sh` | 110 | `f0f75cc31e449aa3cca285d033b30f32e68e6d41f22581341b5e92ebd5a4591b` | REVIEW | Shell script |
| `test-fixtures/fpga-regression/sweep-ecp5.sh` | 1420 | `a8e6f3dc8258fca472aee240423540631965f2344e97942ae1b0a2c74645d3ed` | REVIEW | Shell script |
| `test-fixtures/fpga-regression/test-scripts.sh` | 135 | `0f69241a5527b42134442e6c4376dbc1c382e78992f33d0c3ca788be85927568` | REVIEW | Shell script |
| `test-fpga-regression.py` | 8243 | `0c587745bb71ade0d2897c85d30035f2e38fa1b91d7f23e9eb7bd213daa3f1d4` | REVIEW | File |
| `test-fpga-regression.sh` | 16276 | `ff2bb6eddaa6a25d92bab1f7829516e87de487de2922c54d6387c93ab0a0eaf7` | REVIEW | Shell script |
| `test-install-ulx5m-runtime.py` | 18377 | `8c48d99422495ada8519bbb070354ba747b36c7e0a710d16b17cea4ac2d3c8cd` | REVIEW | File |
| `test-readthedocs.sh` | 15479 | `8057f8885ab56dac5aa359e7e32c4a3f6386376b59290cff8913ed3b846693cc` | REVIEW | Shell script |
| `test-scripts.sh` | 31008 | `05c73cab50be85b0f4a650402cd2a480510d8f93b1d6249fb9c1546009760068` | REVIEW | Shell script |
| `test-sweep-ecp5-clocks.py` | 20431 | `ba68ea2aac4f08cae1bb8c49e041d1149ef9272a9f96512a1c994a54132e0df9` | REVIEW | File |
| `test-sweep-reporting.py` | 32369 | `700393008da4ba680a1a54a3827573248085b20fc034d9708dc30a48a402cb7d` | REVIEW | File |
| `test-ulx5m-gs-bootloader-toolchain.py` | 5948 | `7c9e5cb32c20e19922d063f5a21399568f181dbd14f948edb7b9a53d88350939` | REVIEW | File |
| `test-ulx5m-serv-hardware.ps1` | 3240 | `eb028cda2d499010ce857758ee7353a3eb03e14204574e527fb7e5ad2b14846b` | REVIEW | File |
| `test-ulx5m-serv.sh` | 9383 | `6a67e8680fbbf9b724941b0670609135e520f78b135c9044c396faa1a07d736b` | REVIEW | Shell script |
| `test-ulx5m-usb-maintenance.py` | 8903 | `51f1b7d1c3c150c3098c55914a91212928fda4fd4fc7180a119f053c38b5e20c` | REVIEW | File |
| `test-ulx5m-usb-primary-install.py` | 9159 | `3eb2e8b4fdec6ebe93891ff2988bdaaba15f50978af8a1cbcd2eee6abedc5c09` | REVIEW | File |
| `ulx4m-bootloader.sh` | 30139 | `70842c33881cf42c62d4a290084effed82128d686c71ae957f56347a5e92a8f1` | REVIEW | Shell script |
| `ulx5m-usb-maintenance.py` | 12982 | `e4f86b25ff98733aa6754e6db8d8a108f47c5b383e34c1ed17ec20b8867b710c` | REVIEW | File |
| `ulx5m-usb-primary-install.py` | 14974 | `de18a231ad56b50c10517c0367236f6188b9f26277b61c63eadd9d7e910e1f54` | REVIEW | File |
| `watch-ecp5-sweep-results.sh` | 20327 | `9b191ede106531e262de48dcc9fd2645ae70f21bf0d129e25ca7eb6517a37f1e` | REVIEW | Shell script |
