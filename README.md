# Kova

Kova is a mini desk buddy that sits on your desk instead of your phone. It runs off an ESP32-S3 module for full Wi-Fi connectivity and also uses USB-HID to communicate with your PC.

## Why I Built This

I made this primarily for 3 reasons. My desk has one problem: I have too many devboards lying around doing nothing, so I have this one device that acts as an emulation playground. Problem... it's too chunky. So I decided, why not make a smaller one? Then I thought... my phone is also pretty dang distracting, but what if I miss something important like a ballistic missile alert? Okay, so I guess I'll make an app for that on my screen. Now I don't like it taking up space, so let me just put it in this experimental device. Now finally, I have a problem where I also have a Stream Deck. So I said, screw this, throw it on there too, and you know what, make it a picture frame and clock while I'm at it. And that's how KOVA was born.

---

## Images

### Assembled 3D Model

![Assembled 3D Model](images/assembled_3d.png)

### 3D PCB Renders

| Top View | Bottom View |
|---|---|
| ![PCB Top](images/pcb_top.png) | ![PCB Bottom](images/pcb_bottom.png) |

### PCB Layout

![PCB Layout](images/pcb_layout.svg)

### Schematics

- [Top-Level Schematic](images/Kova.svg)
- [Core / ESP32-S3 & Display](images/Kova-Core.svg)
- [Power / USB-C & 3.3V Buck](images/Kova-power.svg)
- [Sensors (BME688, LSM6DSL, MiCS-5524)](images/Kova-Sensor.svg)
- [Audio (ICS-43434 Mic + MAX98357A Amp)](images/Kova-Audio.svg)

![Top-Level Schematic](images/Kova.svg)

---

## Code Execution Flow

```mermaid
flowchart TD
    USB["USB (5V Power & Firmware Upload)"] --> ESP["ESP32-S3-WROOM-1 (Bootloader / Flash)"]
    ESP --> CONT["Runtime Container (MicroPython + LVGL in firmware/main.py)"]
    CONT --> INIT["Peripheral & Bus Init (SPI, I2C, I2S, ADC)"]
    INIT --> LOOP["Main Execution Loop (Poll, Process, lv_tick)"]
    LOOP --> GPIO["GPIO & Bus Outputs (Pin / SPI / I2S / Display Flush)"]
    GPIO --> LOOP
```

---

## Off-Board Connections

### `J4` — 4.0" 480x320 SPI TFT LCD (`ST7796`, mates 1:1)

| Pin | PCB Net | Display Pin |
|---|---|---|
| 1 | `/Core/Touch_IRQ` | `T_IRQ` |
| 2 | `/Core/LCD_MISO` | `T_DO` |
| 3 | `/Core/LCD_MOSI` | `T_DIN` |
| 4 | `/Core/Touch_CS` | `T_CS` |
| 5 | `/Core/LCD_SCK` | `T_CLK` |
| 6 | `NC` | `SDO` (unconnected) |
| 7 | `/Core/LCD_BL` | `LED` |
| 8 | `/Core/LCD_SCK` | `SCK` |
| 9 | `/Core/LCD_MOSI` | `SDI` |
| 10 | `/Core/LCD_DC` | `DC / RS` |
| 11 | `/Core/LCD_RST` | `RESET` |
| 12 | `/Core/LCD_CS` | `CS` |
| 13 | `GND` | `GND` |
| 14 | `+3.3V` | `VCC` |

### `J2` — Speaker Pads (Solder directly)

| Pad | Net | Connection |
|---|---|---|
| 1 | `SPK OUT+` (`U6 MAX98357A`) | Speaker `+` lead |
| 2 | `SPK OUT-` (`U6 MAX98357A`) | Speaker `-` lead |

### `J3` — Expansion Header (`1x13` 2.54mm Right-Angle Socket)

`1:+3.3V`, `2:GND`, `3-5:IO`, `6:GND`, `7-9:IO`, `10:+3.3V`, `11:GND`, `12-13:IO`

---

## Repository Structure

```text
Kova/
├── BOM.csv            # Consolidated Bill of Materials (parts, links, shipping, total)
├── README.md          # Project overview, images, code flow, connections, and BOM
├── cad/               # STEP / STL / F3D models (PCB & enclosure assembly)
├── firmware/          # Device firmware (main.py)
├── images/            # Renders, schematics, and PCB layout
└── pcb/               # KiCad project, schematics, PCB layout, 3D models, gerbers.zip
```

---

## Bill of Materials

Full machine-readable spreadsheet: [BOM.csv](BOM.csv)

| Designator | Qty | Value | Package | Voltage | Manufacturer | MPN | Supplier Part | Unit (USD) | Total (USD) | Link |
|---|---|---|---|---|---|---|---|---|---|---|
| C1,C2,C6,C10 | 4 | 10uF | C_0805_2012Metric | +5V / +3.3V | Murata Electronics | GRM21BR61E106KA73L | 490-5523-1-ND | $0.17 | $0.68 | [DigiKey](https://www.digikey.com/en/products/detail/murata-electronics/GRM21BR61E106KA73L/2691506) |
| C2-C4 | 1 | 10uF | C_0603_1608Metric | +3.3V | Samsung Electro-Mechanics | CL10A106MA8NRNC | 1276-1869-1-ND | $0.32 | $0.32 | [DigiKey](https://www.digikey.com/en/products/detail/samsung-electro-mechanics/CL10A106MA8NRNC/3889141) |
| C11 | 1 | 1uF | C_0603_1608Metric | +3.3V (EN) | KEMET | C0603C105K4PACTU | 399-C0603C105K4PACTUCT-ND | $0.18 | $0.18 | [DigiKey](https://www.digikey.com/en/products/detail/kemet/C0603C105K4PACTU/2198083) |
| C3,C4,C5,C7,C8,C9 | 10 | 100nF (6 used, 10-pk) | C_0603_1608Metric | +5V / +3.3V | KEMET | C0603C104K3RACTU | 399-C0603C104K3RACTUCT-ND | $0.073 | $0.73 | [DigiKey](https://www.digikey.com/en/products/detail/kemet/C0603C104K3RACTU/2159800) |
| D1,D2,D3 | 3 | LED Green 574nm | LED_0402_1005Metric | +5V / +3.3V | Kingbright | APHHS1005CGCK | 754-1101-1-ND | $0.26 | $0.78 | [DigiKey](https://www.digikey.com/en/products/detail/kingbright/APHHS1005CGCK/2813136) |
| J1 | 1 | USB-C Receptacle 16P | USB_C_Receptacle_HRO_TYPE-C-31-M-12 | +5V / USB 2.0 | GCT | USB4105-GF-A | 2073-USB4105-GF-ACT-ND | $0.80 | $0.80 | [DigiKey](https://www.digikey.com/en/products/detail/gct/USB4105-GF-A/10489950) |
| J2 | 1 | Bare Solder Pads (1x2, 2.54mm) | TestPoint_2Pads_Pitch2.54mm | SPK OUT | N/A | DNP / Bare PCB Pads | Included on PCB | $0.00 | $0.00 | — |
| J3 | 1 | 1x13 RA Female Socket 2.54mm | PinSocket_1x13_P2.54mm_Horizontal | +3.3V / GPIO | Sullins Connector Solutions | PPPC131LGBN-RC | S5488-ND | $1.36 | $1.36 | [DigiKey](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPPC131LGBN-RC/810146) |
| J4 | 1 | 1x14 Vert Female Socket 2.54mm | PinSocket_1x14_P2.54mm_Vertical | +3.3V / SPI TFT | Sullins Connector Solutions | PPTC141LFBN-RC | S7012-ND | $0.87 | $0.87 | [DigiKey](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPTC141LFBN-RC/8101416) |
| L1 | 1 | 2.2uH Inductor | L_Taiyo-Yuden_NR-40xx | 5V -> 3.3V SW | Taiyo Yuden | NRS4018T2R2MDGJ | 587-2890-1-ND | $0.20 | $0.20 | [DigiKey](https://www.digikey.com/en/products/detail/taiyo-yuden/NRS4018T2R2MDGJ/2678635) |
| MK1 | 1 | ICS-43434 (I2S MEMS Mic) | Knowles_SPH0645LM4H-6 | +3.3V | TDK InvenSense | ICS-43434 | 1428-1066-1-ND | $3.92 | $3.92 | [DigiKey](https://www.digikey.com/en/products/detail/tdk-invensense/ICS-43434/6131433) |
| R1 | 1 | 45.3k Ohm 1% | R_0603_1608Metric | +3.3V FB | Vishay Dale | CRCW060345K3FKEA | 541-45.3KHCT-ND | $0.10 | $0.10 | [DigiKey](https://www.digikey.com/en/products/detail/vishay-dale/CRCW060345K3FKEA/1199344) |
| R2,R10,R13 | 3 | 10k Ohm 1% | R_0603_1608Metric | +3.3V | Vishay Dale | CRCW060310K0FKEA | 541-10.0KHCT-ND | $0.10 | $0.30 | [DigiKey](https://www.digikey.com/en/products/detail/vishay-dale/CRCW060310K0FKEA/1199341) |
| R11 | 1 | 1M Ohm 1% | R_0603_1608Metric | +5V | Yageo | RC0603FR-071ML | 311-1.00MHRCT-ND | $0.10 | $0.10 | [DigiKey](https://www.digikey.com/en/products/detail/yageo/RC0603FR-071ML/727289) |
| R12 | 1 | 100k Ohm 1% | R_0603_1608Metric | +3.3V | Vishay Dale | CRCW0603100KFKEA | 541-100KHCT-ND | $0.10 | $0.10 | [DigiKey](https://www.digikey.com/en/products/detail/vishay-dale/CRCW0603100KFKEA/1217032) |
| R14,R15,R16 | 3 | 1k Ohm 1% | R_0603_1608Metric | +5V / +3.3V | Yageo | RC0603FR-071KL | 311-1.00KHRCT-ND | $0.10 | $0.30 | [DigiKey](https://www.digikey.com/en/products/detail/yageo/RC0603FR-071KL/726843) |
| R3,R4 | 2 | 5.1k Ohm 1% | R_0603_1608Metric | 5V USB-C CC | Yageo | RC0603FR-075K1L | 311-5.10KHRCT-ND | $0.10 | $0.20 | [DigiKey](https://www.digikey.com/en/products/detail/yageo/RC0603FR-075K1L/726671) |
| R5,R6,R7,R8 | 10 | 4.7k Ohm 1% (4 used, 10-pk) | R_0603_1608Metric | +3.3V I2C | Vishay Dale | CRCW06034K70FKEA | 541-4.70KHCT-ND | $0.032 | $0.32 | [DigiKey](https://www.digikey.com/en/products/detail/vishay-dale/CRCW06034K70FKEA/1195670) |
| R9 | 1 | 82 Ohm 1% | R_0805_2012Metric | +5V Heater | Yageo | RC0805FR-0782RL | 311-82.0CRCT-ND | $0.10 | $0.10 | [DigiKey](https://www.digikey.com/en/products/detail/yageo/RC0805FR-0782RL/5934520) |
| SW1,SW2 | 2 | SPST Tactile Switch | SW_SPST_TL3342 | +3.3V | E-Switch | TL3342F160QG/TR | EG2531CT-ND | $0.59 | $1.18 | [DigiKey](https://www.digikey.com/en/products/detail/e-switch/TL3342F160QG-TR/1632617) |
| U1 | 1 | TLV62569PDDC | SOT-23-6 | 5V -> 3.3V | Texas Instruments | TLV62569PDDCR | 296-47087-1-ND | $0.25 | $0.25 | [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/TLV62569PDDCR/8568434) |
| U2 | 1 | USBLC6-2P6 | SOT-666 | 5V / 3.3V Data | STMicroelectronics | USBLC6-2P6 | 497-5026-1-ND | $0.65 | $0.65 | [DigiKey](https://www.digikey.com/en/products/detail/stmicroelectronics/USBLC6-2P6/1007440) |
| U3 | 1 | LSM6DSLTR (6-Axis IMU) | LGA-14_3x2.5mm | +3.3V | STMicroelectronics | LSM6DSLTR | 497-16705-1-ND | $4.20 | $4.20 | [DigiKey](https://www.digikey.com/en/products/detail/stmicroelectronics/LSM6DSLTR/7041793) |
| U4 | 1 | MiCS-5524 | Sensortech_MiCS_5x7mm | +5V / +3.3V | Amphenol SGX Sensortech | MICS-5524 | 6739-MICS-5524CT-ND | $7.07 | $7.07 | [DigiKey](https://www.digikey.com/en/products/detail/amphenol-sgx-sensortech/mics-5524/10467772) |
| U5 | 1 | BME688 (4-in-1 Air Sensor) | Bosch_LGA-8_3x3mm | +3.3V | Bosch Sensortec | BME688 | 828-BME688CT-ND | $9.89 | $9.89 | [DigiKey](https://www.digikey.com/en/products/detail/bosch-sensortec/BME688/13953767) |
| U6 | 1 | MAX98357A | TQFN-16-1EP_3x3mm | +5V / +3.3V | Analog Devices / Maxim | MAX98357AETE+T | MAX98357AETE+TCT-ND | $4.11 | $4.11 | [DigiKey](https://www.digikey.com/en/products/detail/maxim-integrated/MAX98357AETE-T/4936122) |
| U7 | 1 | ESP32-S3-WROOM-1-N8R2 | ESP32-S3-WROOM-1 | +3.3V | Espressif Systems | ESP32-S3-WROOM-1-N8R2 | 5407-ESP32-S3-WROOM-1-N8R2CT-ND | $5.88 | $5.88 | [DigiKey](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-WROOM-1-N8R2/16812836) |
| LCD1 | 1 | 4.0" 480x320 SPI TFT LCD (ST7796 Touch) | 14-pin 2.54mm | 3.3V / 5V | Elecrow | DLS25040B | DLS25040B | $14.50 | $14.50 | [Elecrow](https://www.elecrow.com/4-inch-480-320-spi-tft-lcd-module-with-st7796-driver.html) |
| PCB1 | 1 | Kova Custom 2-Layer Black PCB (5 pcs) | 107.0 x 62.0 mm | 5V / 3.3V | JLCPCB | Kova-Rev1-Gerbers | Kova-2L-Black | $7.30 | $7.30 | [JLCPCB](https://cart.jlcpcb.com/quote) |
| SHIP-DK | 1 | DigiKey US Shipping (USPS Ground) | — | — | DigiKey | SHIPPING-USPS | SHIPPING-USPS | $4.99 | $4.99 | [DigiKey Shipping](https://www.digikey.com/en/help-support/delivery-information/shipping-rates) |
| SHIP-EC | 1 | Elecrow Shipping (DDP Economy Express ZT) | — | — | Elecrow | SHIPPING-DDP-ZT | SHIPPING-DDP-ZT | $7.47 | $7.47 | [Elecrow](https://www.elecrow.com/4-inch-480-320-spi-tft-lcd-module-with-st7796-driver.html) |
| SHIP-JLC | 1 | JLCPCB Shipping Charge | — | — | JLCPCB | JLC-SHIPPING | JLC-SHIPPING | $33.52 | $33.52 | [JLCPCB](https://cart.jlcpcb.com/quote) |
| TAX-JLC | 1 | JLCPCB Customs Duties & Taxes | — | — | JLCPCB | JLC-DUTIES | JLC-DUTIES | $2.00 | $2.00 | [JLCPCB](https://cart.jlcpcb.com/quote) |
| FEE-JLC | 1 | JLCPCB Duty & Tax Disbursement Fee | — | — | JLCPCB | JLC-DISBURSEMENT | JLC-DISBURSEMENT | $7.52 | $7.52 | [JLCPCB](https://cart.jlcpcb.com/quote) |
| **TOTAL** | — | **All-In Total (Components + LCD + PCB + Shipping & Fees)** | — | — | — | — | — | — | **$121.89** | — |
