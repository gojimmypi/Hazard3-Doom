| SW1 upper / lower | CFG_MD[3:0] | GateMate configuration |
| ----------------  | ----------- | ---------------------- | 
| `ON  / ON`        | 1100 (0xC)  | JTAG - the mode used throughout development
| `OFF / OFF`       | 0000 (0x0)  | SPI-active - cold boot from onboard flash
| `ON  / OFF`       | 0100 (0x4)  | SPI-passive - not for flash cold boot
| `OFF / ON`        | 1000 (0x8)  | Unsupported


| Signal    | FPGA ball | SW1 contacts | Pull-down |
| --------- | --------- | ------------ | --------- |
| `CFG_MD0` | R5        | None         | R29, 10k  |
| `CFG_MD1` | T5        | None         | R27, 10k  |
| `CFG_MD2` | U4        | 1-4          | R25, 10k  |
| `CFG_MD3` | V4        | 2-3          | R24, 10k  |

![UXL5M SW1 Settings](./images/UXL5M-SW1-Settings.png)