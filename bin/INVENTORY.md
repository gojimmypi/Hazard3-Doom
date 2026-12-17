# Hazard3-Doom Inventory

This manifest identifies every Git-tracked file under `bin/`,
except the generated `INVENTORY.*` manifest files themselves.
Ignored and untracked local files are intentionally not inventoried.

It is intended to support integrity verification, reproducibility, release
auditing, and exact identification of tracked artifacts. A hash identifies
the bytes in a file; it does not by itself establish provenance or intent.

Project version: v0.2.1

Git source: current index (`git ls-files --cached`)

Files inventoried: 42

Total bytes: 66525533

## Verification

```bash
(cd bin && sha256sum -c INVENTORY.sha256)
```

The `component` column is an identification aid. Any entry marked `REVIEW`
should be identified before a public release.

| Path | Bytes | SHA-256 | Component | Kind |
|---|---:|---|---|---|
| `README.md` | 17000 | `1d6890f46f84e48a0cc31acf81cb80b33be451ccf50de0da12b12edd8b425f4b` | REVIEW | Markdown documentation |
| `dfu-prefix.exe` | 178765 | `96f1d24e00d1772e2c2721e100d86da4f7489af82fef1481819705bd0636d42e` | REVIEW | Windows executable |
| `dfu-suffix.exe` | 179276 | `22946fa4cea2fd1396d5716af43b40e89e0096245135ae8080a09309880e4f0c` | REVIEW | Windows executable |
| `dfu-util-static.exe` | 799602 | `1f4687d0f11f0eede72d582fb5174537d5820de515862a8041ac9506b4a6fa1e` | REVIEW | Windows executable |
| `dfu-util.exe` | 290852 | `e27acab246d0c806033110bfd4330709bc3f0dbebc6440baada667f94fa54839` | REVIEW | Windows executable |
| `fpga_ulx3s_12f.bit` | 309906 | `da68d4c3049fb1ee2ded4a3da8ac81c9e5d7efc646b162075f0464b1dc094084` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx3s_85f-25MHz-640x480.bit` | 881177 | `1b191ec18b5c12e9098ac6b3e3952e00f81971707c564cba2ae1eab49cf212f2` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx3s_85f.bit` | 981156 | `9a7265336898e8aa52c627bb3ce84b46f65a56b420299d3f091237cb091bf125` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx4m_ld.bit` | 993246 | `1e7be30f31f6aefc4c4c3aff67b6614b27221e627012404cd9863a7b531badb7` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit` | 361610 | `67276add53f7f57c8976efa83724aece4a5ad7c28b54b810f4e773ede9ccd627` | Hazard3-Doom project output | SRAM-only FWPM maintenance writer |
| `fpga_ulx5m_gs_blinky.bit` | 7096 | `25334f8fb384c413ee192d1ceab8b4940604eb53972217fbb232baba33e507f5` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_bootloader.bit` | 357524 | `449bedd8475ca2f0f9c5d2ad528fcd975bca8fe0ae1d899195b41166f0c938a4` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_bringup.bit` | 9868 | `dc28bb1ea52a979e285bd498cac8ec9cef7c413123c5be0c6ae98e02195e9be1` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_flash_data.bit` | 58769 | `9523c0e752424faeb59551dda812ef8b3250f066f9a49a33de52f2731bbd7f69` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_flash_jedec.bit` | 27396 | `27fe241b5bbe0879e59168297d3d97a6e1850355f8dd1cf116c737181c928556` | Hazard3-Doom project output | FPGA bitstream |
| `fpga_ulx5m_gs_runtime.bit` | 297018 | `285ebc693b9625e605240e5e917b0b5aeeb144859db3d361fc9fe3c62b7c7e0d` | Hazard3-Doom project output | FPGA bitstream |
| `fujprog-v48-win64.exe` | 212992 | `376be3f349c5cac35496f6cb8eaf75867e7f1ab3d8ecf7e5ddb43040eec272d5` | fujprog | Windows executable |
| `gdb/README.md` | 217 | `2b83faba2c959cf9cc8180176279792e1185723f120bbfaeb54d9689eeb58f47` | xPack GNU RISC-V Embedded GCC/GDB runtime | Markdown documentation |
| `gdb/libgcc_s_seh-1.dll` | 184227 | `61252331a388c1092649b561555f815e3a93175f8c33f819f6e09a1f0e3039c7` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libgmp-10.dll` | 653118 | `ab27b24fbb7d7c7d479433f4d60109bfe688f36e7f8535c44a9c6f3fb64d7d49` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libmpc-3.dll` | 129298 | `48c0c3beb7b42776f6e8ae276220903df714bfcfe90a38734b8fd248f6be41ed` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libmpfr-6.dll` | 2843593 | `71f3f7e25bba07f9ff5d6824b7feb8e3c98cf218a368f487148ca273e3be3e92` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libncursesw6.dll` | 434679 | `fb1cb5b72a291a953b73b41c627739dc5421b0b786b20189d899caff4182c589` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libstdc++-6.dll` | 2331374 | `4aaf37ca1d39eba1da2a100f769e6348dd166f7485038401f9c6f056c9469d04` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/libzstd.dll` | 1172128 | `8146fc49b033d69051d8a4625a794737e20fe6cdc37dea825c13528946d02aaf` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows DLL |
| `gdb/riscv-none-elf-gdb.exe` | 8753822 | `2a7082b0401e55b21d175e1239c64044a8956513414b141ae928c5933fbffeb4` | xPack GNU RISC-V Embedded GCC/GDB runtime | Windows executable |
| `ghidra-v12.1.3-wolfboot.zip` | 192984 | `827f1add49ee2e1a30dacfd77b444ddf23b5a0d9db5a44cd51b4e644e713a71a` | Ghidra v12.1.3 wolfBoot Extension | zip (install) |
| `ghidra-v12.2-wolfboot.zip` | 302369 | `535887e6302e12cef0fb7866a93a7e942f10bd6bff85bb22393617f97f2dab4c` | Ghidra v12.2 wolfBoot Extension | zip (install) |
| `hazard3-boot-monitor-ulx3s-12f.elf` | 317652 | `a4bcdf28a17d054255477ee771b8895fa684545c5db1e913d0f161c9bbbb630f` | Hazard3-Doom project output | ELF image |
| `hazard3-doom-ulx3s-12F.h3img` | 591008 | `e6f56e479ee47948ea5787034fadf37e54f0db640ca772733ad8e3d3cf56baa2` | Hazard3-Doom project output | Hazard3-Doom image |
| `hazard3-doom-ulx3s-85F.h3img` | 591008 | `d89a94f250619d6b6cc7c7d8eee4945479f832722d83f79d6ddd98e247567de8` | Hazard3-Doom project output | Hazard3-Doom image |
| `hazard3-doom-ulx4m-ld.h3img` | 591008 | `b750a50829717871f71363eabe368cfc0b515640f17de8d73a61ad8f971c1707` | Hazard3-Doom project output | Hazard3-Doom image |
| `libftdi1.dll` | 272504 | `a78e1a41e18ae01b1a8e78dd16bfb6ed21a2b35809f18dec65a888ccede093ac` | libftdi | Windows DLL |
| `libusb-1.0.dll` | 234930 | `e811df196a8e4e2ee18bcd224d7f6421736fafc78fe20419d76165692668926b` | libusb | Windows DLL |
| `openFPGALoader-v1.1.1.exe` | 6967851 | `88f6755a08fea726204002c0c47e275c3f322092e633142e7fe5360c3de52519` | REVIEW | Windows executable |
| `openFPGALoader-v1.2.0-ulx5m-rxfix.1.exe` | 7039645 | `04ce92d82d72ae1072e4495aff064a4b933b939d6cb2c0daa97d4ee0a0ffab85` | REVIEW | Windows executable |
| `openFPGALoader-v1.2.0.exe` | 7039645 | `9be9dcdb6e00e6d473f1031a459658561c95630584b1a5739aa2b8788237adea` | REVIEW | Windows executable |
| `openFPGALoader.exe` | 7781550 | `563ec775697d5cfb02bc8ab51ac5ed7db33e21487c0e231691c4fe62dd6a82c1` | openFPGALoader | Windows executable |
| `openocd.exe` | 4490254 | `10567f01d37c66a0975537960d66e61f7b4e2a17eb2c9637e2c2cbc569f70c79` | OpenOCD | Windows executable |
| `putty.exe` | 1647912 | `fc6f9dbdf4b9f8dd1f5f3a74cb6e55119d3fe2c9db52436e10ba07842e6c3d7c` | PuTTY | Windows executable |
| `usbview.exe` | 842072 | `0e3fc15abc73d204b9b72e4bc286b14992f7d8726075aa19126d48801423d818` | REVIEW | Windows executable |
| `zadig-2.5.exe` | 5157432 | `78a1a26854fbc848284588a62c7fbec9c652f6a3218ba543783d369265df00d6` | Zadig/libwdi | Windows executable |
