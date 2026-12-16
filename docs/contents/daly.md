# DALY BMS  

## 1.1 Overview

The **Daly Smart Battery Management System (BMS)** is a microcontroller-based protection and monitoring unit designed for multi-cell lithium battery packs (LiFePO4, Li-ion/NMC, and LTO). It continuously monitors individual cell voltages, pack current, and NTC thermistor temperatures to prevent over-voltage, under-voltage, over-current, short-circuit, and thermal runaway events.

In addition to hardware MOSFET switching and passive/active cell balancing, Smart models expose real-time telemetry and configuration registers over serial interfaces (UART, RS232, RS485, CAN, and Bluetooth Low Energy) for integration with external displays, PC diagnostic tools, and microcontrollers.

This note describes UART interface details, command formats, and related aspects based on information sourced from the DALY website, internet sources, and data captured using a serial sniffer. The tested BMS is: `Li-ion 3S 12V 30A`, model `R05T1-*-JD10`.

![Image of BMS](../images/Daly_BMS.png) 

## 1.2 Connector Details

Daly BMS has 5 connectors, labeled as J1, J2, J3, J4, J5 from left to right for clarity. Pins are numbered `left to right`.BMS boards use JST PH Series (2.0 mm pitch) shrouded right-angle/side-entry PCB headers:

| Connector | Function		 | Pin Count | Part No. 	| Mating Part No. |Crimp Contact  |
| -------- | ------------- | -------- | ----------- | -------------- | ------------- |
| J1		| Cell balancing | 4-Pin	 | S4B-PH-K-S	| PHR-4			  |SPH-002T-P0.5S |
| J2		| Thermistor	 | 3-Pin	 | S3B-PH-K-S	| PHR-3			  |SPH-002T-P0.5S |
| J3		| Accessory		 | 8-Pin	 | S8B-PH-K-S	| PHR-8			  |SPH-002T-P0.5S |
| J4		| UART			 | 6-Pin	 | S6B-PH-K-S	| PHR-6			  |SPH-002T-P0.5S |
| J5		| CAN			 | 5-Pin	 | S5B-PH-K-S	| PHR-5			  |SPH-002T-P0.5S |

```{Note}
DALY uses Chinese-manufactured equivalents (such as CJT or HR), which are fully intermateable with genuine JST series connectors.
```

### J1. Balance Connector (No name)
| Pin  | Function             |
| ---- | -------------------- |
| 1    | Cell 3 Positive (+V) |
| 2    | Cell 2 Positive (+V) |
| 3    | Cell 1 Positive (+V) |
| 4    | Battery Negative (–) |


Table 1.1: J1 Balance Connector Pinout

### J2. Thermistor Connector (NTC)
| Pin  | Function |
| ---- | -------- |
| 1    | NTC2     |
| 2    | GND      |
| 3    | NTC1     |

Table 1.2: J2 thermistor Connector Pinout

### J3. Accessory Connector (LED 12V)
| Pin  | Function                |      |
| ---- | ----------------------- | ---- |
| 1    | Reserved                | -    |
| 2    | Reserved                | -    |
| 3    | Rx (Receive)            | IN   |
| 4    | Tx (Transmit)           | OUT  |
| 5    | Reserved                | -    |
| 6    | S1 (Light board Button) | IN   |
| 7    | 12V Output              | OUT  |
| 8    | GND                     | -    |

Table 1.3: J3 Accessory Connector Pinout

### J4. Communication Connector (UART)
| Pin  | Signal         | Description   |
| ---- | -------------- | ------------- |
| 1    | Rx             | UART Receive  |
| 2    | Tx             | UART Transmit |
| 3    | S1 Lamp Button | IN            |
| 4    | 12V            | OUT           |
| 5    | 3.3V           | OUT           |
| 6    | GND            | -             |

Table 1.4: J4 UART Connector

```{Note}
If you are using a standard RC Li-Po battery pack with a JST-XH (2.50 mm pitch) balance plug (XHP-4), it will not plug directly into J1 without a JST-XH 4P to JST-PH 4P adapter cable).
```

Across open-source repositories and solar hardware forums, the community has reverse-engineered two distinct communication protocols used by Daly Smart BMS and battery monitor units. Depending on your hardware generation, your monitor communicates over UART/RS485 (9600 bps, 8N1) or Bluetooth Low Energy (BLE) using either the Classic 0xA5 Protocol (13-byte frames, common on J/T/A/U/W/ND series) or the Newer 0xD2 Modbus Protocol (8-byte request frames, common on H/K/M/S series and newer active balancers).

## 1.3 UART Physical Interface & Serial Parameters

The BMS unit communicates with a host controller ("Upper Computers") via an Universal Asynchronous Serial port (3.3V TTL UART).

* **Baud Rate:** `9600 bps`
* **Data Framing:** `8-N-1` (8 data bits, no parity, 1 stop bit)
* **Byte Order:** Big-Endian (Most Significant Byte first)
* **Physical Pinout (Standard 4-pin JST UART / Bluetooth Port):**
  * **Pin 1:** `GND` (Ground reference)
  * **Pin 2:** `RX` (BMS Receive — connect to Host `TX`)
  * **Pin 3:** `TX` (BMS Transmit — connect to Host `RX`)
  * **Pin 4:** `VCC` (`3.3V` / `5V` auxiliary supply for Bluetooth dongle)

*(Note: On models equipped with an RJ12 RS232 jack, the UART bus shares the same internal serial lines through an RS232 transceiver; therefore, the external LCD screen and RS232/UART host cannot transmit simultaneously.)*

On Daly Smart BMS and battery monitor hardware, the RS232 port uses the exact same binary protocol and framing as the UART port, differing only in physical voltage levels (RS232 transceiver levels vs. 3.3V/5V TTL UART).

### Command–Response Protocol

The DALY BMS UART serial protocol is a deterministic, **master–slave request–response** binary protocol. The PC host acts as the sole bus master and initiates every exchange by transmitting a **13-byte fixed-length frame** to a target BMS board (`0x40` for board 1, computed as `0x3F + BoardNo`, supporting boards `1`–`32`), while the BMS responds with one or more 13-byte frames echoing the requested command ID:

#### Frame Structure

`[Start: 0xA5]` `[Host Addr]` `[Cmd ID]` `[Len: 0x08]` `[D0 D1 D2 D3 D4 D5 D6 D7]` `[Checksum]`

Every standard frame begins with start byte `0xA5`, followed by the module/host address (`TX: 0x40..0x5F`, `RX: 0x01..0x20`, or `0xFF` in bootloader mode), the 1-byte Command ID (`CMD`), payload length byte `0x08`, an 8-byte data payload (`D[0]..D[7]`), and a 1-byte additive checksum (`sum(bytes[0..11]) & 0xFF`).

- **Command Families:**
  - **READ Commands (`0x50`–`0x6A`, `0x90`–`0x99`, `0xD8`, `0xE0`–`0xE5` with `A5 5A`):** The host sends zero-padded read requests (`SendReadCmd` / `SendSearchCmd`). The BMS replies with either a single 13-byte telemetry/parameter frame or a numbered multi-frame burst (`D[0] = 1..N`).
  - **WRITE Commands (`0x00`–`0x27`, `0xD4`–`0xDD`, `0xE0`–`0xE5` with `5A A5` / timestamp, plus `.bin` Modbus `0x10 0x0F`):** The host sends configuration values, or firmware upgrade commands to the BMS. Most parameter writes return an acknowledgment frame with `D[0] = 0x01` indicating success, whereas `0x00`, `0x06`, `0xD7`, and `0xD8` (write) are fire-and-forget.

```{info}
When a reply needs fewer than 8 bytes, the BMS overwrites only the bytes it needs in its previous reply and sends the rest unchanged. 
```

** Standard 13-Byte Daly UART Frame **

| Byte Index | Field        				| Request      				| Response          		|
| --------- | --------------------------	| -----------------------	| -----------------------	|
| 0          | Start Flag   				| 0xA5         				| 0xA5              		|
| 1          | Address      				| `0x3F + BoardNo` 			| `BoardNo`         		|
| 2          | Command ID (`CMD`)			| 0x00–0xFF    				| Echoes Command ID 		|
| 3          | Length (`LEN`) 				| 0x08 (Fixed) 				| 0x08 (Fixed)      		|
| 4-11       | Data Payload (`D[0]..D[7]`)	| 0x00 (Read) 				| Payload Data      		|
| 12         | Checksum (`CHK`)				| sum(D[0] .. D[11]) & 0xFF	| sum(D[0] .. D[11]) & 0xFF	|


```{note}
"Upper Computer" (a literal translation of the Chinese industrial term 上位机, shàngwèijī) refers to the host device — your PC, microcontroller, Raspberry Pi, or script — that initiates and sends the commands.
```

In industrial serial protocols (like Daly's), devices are split into two roles:

* Upper Computer (0x40 or 0x80): The host device (your computer, ESP32, or phone app) that queries data and sends configuration commands.
* Lower Computer (0x01): The target device (the Daly BMS or battery monitor itself) that executes commands and sends back replies.

• 0x40 (PC Upper Computer): Used by Daly's Windows desktop diagnostic software (BMS Monitor). Because the PC app has full engineering access to change protection thresholds, firmware settings, and the RTC, the BMS firmware checks for 0x40 before accepting extended commands (0x50–0x69, 0x10–0x21, and 0xE0–0xE3).
• 0x80 (Bluetooth App / Display): Used by the mobile app and external LCD screen. The BMS restricts 0x80 mostly to basic read-only telemetry (0x90–0x98) and MOSFET toggles (0xD9/0xDA), ignoring low-level parameter writes if 0x80 is used instead of 0x40.
So when your script or microcontroller acts as the host, setting Byte 1 to 0x40 tells the Daly monitor to treat your device as the privileged PC diagnostic tool.

## Daly BMS Command Reference

### Key Implementation Nuances & Discrepancies Verified in `PCMaster.exe`

1. **Multi-byte Endianness:** All 16-bit and 32-bit integers are **big-endian** (`D[0]` is MSB).
2. **Stale Buffer Reuse:** Unlike `SendReadCmd`, parameter setters (`0x11`, `0x1E`, `0x1F`, `0x20`, `0x22`, `0x24`, `0x25`, `0x26`, `0xD4`, `0xD5`, `0x00`, `0x06`, `0xD7`, `0xD8`) do **not** clear unused trailing bytes in before sending; unused TX bytes in the examples below are shown as `00`.
3. **Extended Feature Read/Write Pattern (`0xE0`–`0xE5`):** READ (`A5 5A`) and WRITE (`5A A5`) share the same command ID and ACK parser (`CheckRead0xE*Ack`), except `0xE3` write (`SendSet0xE3Cmd`) puts `DateTime.Now` directly in `D[0..5]` + `08 08`, `0xE4` has no UI write path, and `CheckRead0xE5Ack` does not reset `m_RealSearchStep = 1` on `0x5A` write ACKs.
7. **Password `20211115` Verification (`AdminForm`):** `PCMaster.MultiLanguage..cctor` sets `CheckPassword = "20211115"` (and `DefaultPassword = "000000"`). `AdminForm::Btn_Ok_Click` checks `tb_Password.Text.Trim() == CheckPassword` in plaintext to call `FrmMain::SetRunMode(true)` (enabling Admin UI buttons/tabs). It is strictly a PC-side UI lock; no password bytes are sent over serial.

---

## 2. Consolidated Command Reference

### 2.1 READ Commands (`0x50` – `0x54`, `0x56`, `0x57`, `0x59`– `0x6A`, `0x90`– `0x99`, `0xD8`)

| Command | Description | Response |
| :--- | :--- | :--- |
| [0x50](#command-0x50-type-read) | Rated Capacity & Rated Pack Voltage | 1 Frame |
| [0x51](#command-0x51-type-read) | BMU Count & Per-BMU Cell/Temperature Counts | 1 Frame |
| [0x52](#command-0x52-type-read) | Cumulative Total Charge & Discharge Ah | 1 Frame |
| [0x53](#command-0x53-type-read) | Battery Type, Operation Mode, Date, Sleep Time, Current Wave | 1 Frame |
| [0x54](#command-0x54-type-read) | Firmware Index / Hardware Number (8 ASCII chars) | 1 Frame |
| [0x56](#command-0x56-type-read) | IP | 7 Frames |
| [0x57](#command-0x57-type-read) | Battery Pack Code, 32 ASCII chars across 5 frames | 5 Frames |
| [0x59](#command-0x59-type-read) | Cell Over-Voltage & Under-Voltage L1/L2 Thresholds | 1 Frame |
| [0x5A](#command-0x5a-type-read) | Pack Sum Over-Voltage & Under-Voltage L1/L2 Thresholds | 1 Frame |
| [0x5B](#command-0x5b-type-read) | Charge & Discharge Overcurrent L1/L2 Thresholds | 1 Frame |
| [0x5C](#command-0x5c-type-read) | Charge & Discharge High/Low Temperature L1/L2 Thresholds | 1 Frame |
| [0x5D](#command-0x5d-type-read) | SOC High & Low L1/L2 Thresholds | 1 Frame |
| [0x5E](#command-0x5e-type-read) | Cell Voltage Difference & Temperature Difference L1/L2 Thresholds | 1 Frame |
| [0x5F](#command-0x5f-type-read) | Balancing Start Voltage & Balance Open Diff Voltage | 1 Frame |
| [0x60](#command-0x60-type-read) | Short-Circuit Protection Current & Sampling Resistor | 1 Frame |
| [0x61](#command-0x61-type-read) | BMS Real-Time Clock (RTC) | 1 Frame |
| [0x62](#command-0x62-type-read) | BMS Software Version & WNT Software Version | 2/4 Frames |
| [0x63](#command-0x63-type-read) | BMS Hardware Version & WNT Hardware Version | 2/4 Frames |
| [0x64 ](#command-0x64-type-read) | Fault history Records (`D[0]=0x01` Read; `0x00` Stop; `0x02` Erase) | Multiple |
| [0x65](#command-0x65-type-read) | Board Number & Parallel Slave Count | 1 Frame |
| [0x66](#command-0x66-type-read) | Heating/Fan Temps, Key Logic, TC Protocol & Self-Consumption | 1 Frame |
| [0x67](#command-0x67-type-read) | Active Balance Switch Status | 1 Frame |
| [0x68](#command-0x68-type-read) | Active Balance Cell Serial Count & Set Balance Current | 1 Frame |
| [0x69](#command-0x69-type-read) | Inverter Manager Protocol & Communication Type | 1 Frame |
| [0x6A](#command-0x6a-type-read) | Product / Customer SN Code | 5 Frames |
| [0x90](#command-0x90-type-read) | Pack Sum Voltage, Sampled Voltage (unused), Current, SOC | 1 Frame |
| [0x91](#command-0x91-type-read) | Max/Min Cell Voltage & Cell Number | 1 Frame |
| [0x92](#command-0x92-type-read) | Max/Min Temperature & Sensor Number | 1 Frame |
| [0x93](#command-0x93-type-read) | Charge/Discharge MOS State, BMS Life Counter, Remaining Ah | 1 Frame |
| [0x94](#command-0x94-type-read) | Cell Count, NTC Count, DI/DO Bitmask, Cycle Count, Fan/MOS Temp | 1 Frame |
| [0x95](#command-0x95-type-read) | Individual Cell Voltages (up to 48 cells) | 1–16 Frames |
| [0x96](#command-0x96-type-read) | Individual NTC Temperatures (up to 16 sensors) | 1–3 Frames |
| [0x97](#command-0x97-type-read) | Passive Cell Balancing Status Bitmask (Cells 1–48) | 1 Frame |
| [0x98](#command-0x98-type-read) | BMS Fault & Alarm Flags (52 bit flags + 1 fault code byte) | 1 Frame |
| [0x99](#command-0x99-type-read) | Active Equalizer Status, Current, Position & Sub-version | 1 Frame |
| [0xD8](#command-0xd8-type-read) | Wakeup Sources & Relay Switch Status (polled in monitor loop) (???) | 1 Frame |

### 2.2 READ Commands with D[0]=0xA5 D[1]=0x5A (`0xE0` – `0xE5`)

| Command                                       | Description                               | Response |
| :-------------------------------------------- | :---------------------------------------- | :------- |
| [0xE0](#command-0xe0-d00xa5-d10x5a-type-read) | Read CADC Function Enable/Disable State   | 1 Frame  |
| [0xE1](#command-0xe1-d00xa5-d10x5a-type-read) | Read Current Limiting Module Enable State | 1 Frame  |
| [0xE2](#command-0xe2-d00xa5-d10x5a-type-read) | Read Short-Circuit Function Enable State  | 1 Frame  |
| [0xE3](#command-0xe3-d00xa5-d10x5a-type-read) | Read / Probe Extended RTC Sync (???)      | ACK Only |
| [0xE4](#command-0xe4-d00xa5-d10x5a-type-read) | Read Extended Hardware Version            | 1 Frame  |
| [0xE5](#command-0xe5-d00xa5-d10x5a-type-read) | Read Heating Module Control State         | 1 Frame  |

### 2.3 WRITE Commands (`0x00`, `0x06`, `0x10` – `0x14`, `0x16`, `0x17`, `0x19`– `0x27`, `0xD4`– `0xDD`, `0xE3`)

| Command                          | Description                                                  | Response  |
| :------------------------------- | :----------------------------------------------------------- | :-------- |
| [0x00](#command-0x00-type-write) | Enter Sleep Mode                                             | None      |
| [0x06](#command-0x06-type-write) | Restart / Reboot BMS                                         | None      |
| [0x10](#command-0x10-type-write) | Set Rated Capacity & Rated Pack Voltage                      | Yes (ACK) |
| [0x11](#command-0x11-type-write) | Set BMU Count & Per-BMU Cell/Temp Counts                     | Yes (ACK) |
| [0x12](#command-0x12-type-write) | Set Cumulative Total Charge & Discharge Ah                   | Yes (ACK) |
| [0x13](#command-0x13-type-write) | Set Battery Type, Production Date, Sleep Time, Current Wave  | Yes (ACK) |
| [0x14](#command-0x14-type-write) | Set Firmware Index / Hardware Number (8 ASCII chars)         | Yes (ACK) |
| [0x16](#command-0x16-type-write) | Set Board / Battery Identifier (up to 48 ASCII chars, 7 TX frames) | Yes (ACK) |
| [0x17](#command-0x17-type-write) | Set Battery Pack Code (up to 32 ASCII chars, 5 TX frames)    | Yes (ACK) |
| [0x19](#command-0x19-type-write) | Set Cell Over/Under-Voltage L1/L2 Thresholds                 | Yes (ACK) |
| [0x1A](#command-0x1a-type-write) | Set Pack Sum Over/Under-Voltage L1/L2 Thresholds             | Yes (ACK) |
| [0x1B](#command-0x1b-type-write) | Set Charge & Discharge Overcurrent L1/L2 Thresholds          | Yes (ACK) |
| [0x1C](#command-0x1c-type-write) | Set Charge & Discharge High/Low Temperature L1/L2 Thresholds | Yes (ACK) |
| [0x1D](#command-0x1d-type-write) | Set SOC High & Low L1/L2 Thresholds                          | Yes (ACK) |
| [0x1E](#command-0x1e-type-write) | Set Cell Voltage Diff & Temperature Diff L1/L2 Thresholds    | Yes (ACK) |
| [0x1F](#command-0x1f-type-write) | Set Balancing Start Voltage & Balance Diff Voltage           | Yes (ACK) |
| [0x20](#command-0x20-type-write) | Set Short-Circuit Protection Current & Sampling Resistor     | Yes (ACK) |
| [0x21](#command-0x21-type-write) | Set BMS RTC & Set Initial/Calibrated SOC                     | Yes (ACK) |
| [0x22](#command-0x22-type-write) | Set Board Number & Parallel Slave Count                      | Yes (ACK) |
| [0x23](#command-0x23-type-write) | Set Heating/Fan Temps, Key Logic, TC Protocol & Self-Consumption | Yes (ACK) |
| [0x24](#command-0x24-type-write) | Set Active Balance Switch On/Off                             | Yes (ACK) |
| [0x25](#command-0x25-type-write) | Set Active Balance Cell Count & Target Balance Current       | Yes (ACK) |
| [0x26](#command-0x26-type-write) | Set Inverter Manager Protocol & Communication Type           | Yes (ACK) |
| [0x27](#command-0x27-type-write) | Set Product / Customer SN Code                               | Yes (ACK) |
| [0xD4](#command-0xd4-type-write) | Current Load Calibration                                     | Yes (ACK) |
| [0xD5](#command-0xd5-type-write) | Current Sampling / Accuracy Test                             | Yes (ACK) |
| [0xD6](#command-0xd6-type-write) | DO1 Output Control                                           | Yes (ACK) |
| [0xD7](#command-0xd7-type-write) | Restore Factory Defaults                                     | None      |
| [0xD8](#command-0xd8-type-write) | Clear / Reset BMS Action                                     | None      |
| [0xD9](#command-0xd9-type-write) | Discharge MOS Control                                        | Yes (ACK) |
| [0xDA](#command-0xda-type-write) | Charge MOS Control                                           | Yes (ACK) |
| [0xDB](#command-0xdb-type-write) | Active Balance Trigger                                       | ACK Only  |
| [0xDD](#command-0xdd-type-write) | Fan Output Control                                           | Yes (ACK) |
| [0xE3](#command-0xe3-type-write) | Write PC Timestamp                                           | ACK Only  |

### 2.4 WRITE Commands  (`.s19` Firmware download `0x01` – `0x05` & Modbus RTU `.bin` Firmware Upgrade 0x10)

| Command                                                      | Description                                            | Response       |
| :----------------------------------------------------------- | :----------------------------------------------------- | :------------- |
| [0x01](#command-0x01-s19-upgrade-type-write)                 | Request Firmware Upgrade & Check BMS Boot Version      | Yes (Boot ACK) |
| [0x02](#command-0x02-s19-upgrade-type-write)                 | Poll Bootloader Ready Status (Upgrade)                 | Yes (Boot ACK) |
| [0x03](#command-0x03-s19-upgrade-type-write)                 | Erase BMS Application Flash (Upgrade)                  | Yes (Boot ACK) |
| [0x04](#command-0x04-s19-upgrade-type-write)                 | Send One `.s19` Firmware Record Line (Variable Length) | Yes (Boot ACK) |
| [0x05](#command-0x05-s19-upgrade-type-write)                 | Finish `.s19` Firmware Upgrade & Reboot                | Yes (Boot ACK) |
| [0x10 0x0F (.bin)](#command-modbus-0x10-0x0f-bin-upgrade-type-write) | Modbus RTU `.bin` Firmware Upgrade                     | Modbus ACK     |

### 2.5 WRITE Commands with D[0]=0x5A D[1]=0xA5 (`0xE0` – `0xE2`, `0xE5`)

| Command | Description | Response |
| :--- | :--- | :--- |
| [0xE0](#command-0xe0-d00x5a-d10xa5-type-write) | Enable/Disable CADC Function | Yes (ACK) |
| [0xE1](#command-0xe1-d00x5a-d10xa5-type-write) | Enable/Disable Current Limiting Module | Yes (ACK) |
| [0xE2](#command-0xe2-d00x5a-d10xa5-type-write) | Enable/Disable Short-Circuit Function | Yes (ACK) |
| [0xE5](#command-0xe5-d00x5a-d10xa5-type-write) | Turn Heating Module On/Off | Yes (ACK) |

### 2.6 Unimplemented

| Command / Method |
| :--- |
| `0x15`, `0x18`, `0x55`, `0x58`, `0xD0`, `0xD1`, `0xD2` |

---

## 3. Detailed READ Command Specifications (`0x50` – `0xE5`)

### Command: 0x50 Type: READ

| A5 | 40 | 50 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 3D |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[3] | Rated Pack Capacity | `((D[0]<<24) + (D[1]<<16) + (D[2]<<8) + D[3]) / 1000` | Ah |
| D[4] to D[7] | Rated Pack Voltage | `((D[4]<<24) + (D[5]<<16) + (D[6]<<8) + D[7]) / 1000` | V |

---

### Command: 0x51 Type: READ

| A5 | 40 | 51 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 3E |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | BMU Count | `D[0]` | - |
| D[1] | BMU 1 Cell Count | `D[1]` | - |
| D[2] | BMU 2 Cell Count | `D[2]` | - |
| D[3] | BMU 3 Cell Count | `D[3]` | - |
| D[4] | BMU 1 Temp Count | `D[4]` | - |
| D[5] | BMU 2 Temp Count | `D[5]` | - |
| D[6] | BMU 3 Temp Count | `D[6]` | - |
| D[7] | UNUSED | - | - |

---

### Command: 0x52 Type: READ

| A5 | 40 | 52 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 3F |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[3] | Total Charge Ah | `(D[0] << 24) + (D[1] << 16) + (D[2] << 8) + D[3]` | Ah |
| D[4] to D[7] | Total Discharge Ah | `(D[4] << 24) + (D[5] << 16) + (D[6] << 8) + D[7]` | Ah |

---

### Command: 0x53 Type: READ

| A5 | 40 | 53 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 40 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Battery Type | `00` = LiFePO4<br/>`01` = Li-ion<br/>`02` = LTO<br/>`03` = Na-ion | - |
| D[1] | Battery Operation Mode | `01` = Long press,<br />`02` = Short press | - |
| D[2] | Battery Production Year | `2000 + D[2]` | Year |
| D[3] | Battery Production Month | `D[3]` | Month |
| D[4] | Battery Production Day | `D[4]` | Day |
| D[5] & D[6] | Sleep Time | `(D[5] << 8) + D[6]` | s |
| D[7] | Current Wave (???) | `D[7] / 10` | A |

---

### Command: 0x54 Type: READ

| A5 | 40 | 54 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 41 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Hardware / Index Number | 8-byte ASCII string | ASCII |

---

### Command: 0x56 Type: READ

| A5 | 40 | 56 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 43 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number | `1` to `7` | - |
| D[1] to D[7] | IP | Frames `1..6`: 7 ASCII chars each (42) | ASCII |
| D[1] to D[6] | IP | Frame `7`: 6 ASCII chars (42+6=48) | ASCII |
| D[7] | UNUSED in Frame 7 |  | - |

---

### Command: 0x57 Type: READ

| A5 | 40 | 57 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 44 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response (5 Frames)

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number | `1` to `5` | - |
| D[1] to D[7] | Battery Code | Frames `1..4`: 7 ASCII chars each (28) | ASCII |
| D[1] to D[4] | Battery Code | Frame `5`: 4 ASCII chars (28+4=32) | ASCII |
| D[5] to D[7] | UNUSED in Frame 5 |  | - |

---

### Command: 0x59 Type: READ

| A5 | 40 | 59 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 46 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Cell High Voltage Alarm L1 | `((D[0] << 8) + D[1]) / 1000` | V |
| D[2] & D[3] | Cell High Voltage Alarm L2 | `((D[2] << 8) + D[3]) / 1000` | V |
| D[4] & D[5] | Cell Low Voltage Alarm L1 | `((D[4] << 8) + D[5]) / 1000` | V |
| D[6] & D[7] | Cell Low Voltage Alarm L2 | `((D[6] << 8) + D[7]) / 1000` | V |

---

### Command: 0x5A Type: READ

| A5 | 40 | 5A | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 47 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Sum Voltage High L1 | `((D[0] << 8) + D[1]) / 10` | V |
| D[2] & D[3] | Sum Voltage High L2 | `((D[2] << 8) + D[3]) / 10` | V |
| D[4] & D[5] | Sum Voltage Low L1 | `((D[4] << 8) + D[5]) / 10` | V |
| D[6] & D[7] | Sum Voltage Low L2 | `((D[6] << 8) + D[7]) / 10` | V |

---

### Command: 0x5B Type: READ

| A5 | 40 | 5B | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 48 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Charge Current High Alarm L1 | `(30000 - ((D[0] << 8) + D[1])) / 10` | A |
| D[2] & D[3] | Charge Current High Alarm L2 | `(30000 - ((D[2] << 8) + D[3])) / 10` | A |
| D[4] & D[5] | Discharge Current High Alarm L1 | `(((D[4] << 8) + D[5]) - 30000) / 10` | A |
| D[6] & D[7] | Discharge Current High Alarm L2 | `(((D[6] << 8) + D[7]) - 30000) / 10` | A |

---

### Command: 0x5C Type: READ

| A5 | 40 | 5C | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 49 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Charge Over-Temp L1 | `D[0] - 40` | °C |
| D[1] | Charge Over-Temp L2 | `D[1] - 40` | °C |
| D[2] | Charge Under-Temp L1 | `D[2] - 40` | °C |
| D[3] | Charge Under-Temp L2 | `D[3] - 40` | °C |
| D[4] | Discharge Over-Temp L1 | `D[4] - 40` | °C |
| D[5] | Discharge Over-Temp L2 | `D[5] - 40` | °C |
| D[6] | Discharge Under-Temp L1 | `D[6] - 40` | °C |
| D[7] | Discharge Under-Temp L2 | `D[7] - 40` | °C |

---

### Command: 0x5D Type: READ

| A5 | 40 | 5D | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4A |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | SOC High L1 | `((D[0] << 8) + D[1]) / 10` | % |
| D[2] & D[3] | SOC High L2 | `(D[2] << 8) + D[3]) / 10`  | % |
| D[4] & D[5] | SOC Low L1 | `((D[4] << 8) + D[5]) / 10` | % |
| D[6] & D[7] | SOC Low L2 | `((D[6] << 8) + D[7]) / 10` | % |

---

### Command: 0x5E Type: READ

| A5 | 40 | 5E | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4B |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Cell Voltage Diff L1 | `((D[0] << 8) + D[1]) / 1000` | V |
| D[2] & D[3] | Cell Voltage Diff L2 | `((D[2] << 8) + D[3]) / 1000` | V |
| D[4] | Temperature Diff L1  | `D[4]` | °C |
| D[5] | Temperature Diff L2  | `D[5]`            | °C |
| D[6] to D[7] | UNUSED | - | - |

---

### Command: 0x5F Type: READ

| A5 | 40 | 5F | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4C |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Balance Start Voltage     | `((D[0] << 8) + D[1]) / 1000` | V |
| D[2] & D[3] | Balance Open Diff Voltage | `((D[2] << 8) + D[3]) / 1000` | V |
| D[4] to D[7] | UNUSED | - | - |

---

### Command: 0x60 Type: READ

| A5 | 40 | 60 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4D |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Short-Circuit Protection Current | `(D[0] << 8) + D[1]` | A |
| D[2] & D[3] | Sampling Resistor | `((D[2] << 8) + D[3]) / 1000` | mΩ |
| D[4] to D[7] | UNUSED | - | - |

---

### Command: 0x61 Type: READ

| A5 | 40 | 61 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4E |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Year | `2000 + D[0]` | Year |
| D[1] | Month | `D[1]` | Month |
| D[2] | Day | `D[2]` | Day |
| D[3] | Hour | `D[3]` | Hour |
| D[4] | Minute | `D[4]` | Min |
| D[5] | Second | `D[5]` | Sec |
| D[6] to D[7] | UNUSED | - | - |

---

### Command: 0x62 Type: READ

| A5 | 40 | 62 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 4F |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response (4 Frames)

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number | `1` to `4` | - |
| D[1] to D[7] | BMS Software Version<br />WNT Software Version | Frames `1, 2`: 14 ASCII characters<br />Frames `3, 4`: 14 ASCII characters | ASCII |

---

### Command: 0x63 Type: READ

| A5 | 40 | 63 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 50 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response (4 Frames)

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number | `1` to `5` | - |
| D[1] to D[7] | BMS Hardware Version<br />WNT Hardware Version | Frames `1, 2`: 14 ASCII characters<br />Frames `3, 4`: 14 ASCII characters | ASCII |

---

### Command: 0x64 Type: READ

| A5 | 40 | 64 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 52 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Sub-Command Action | `0x01` = Request next history record <br/>`0x00` = Stop history transfer<br/>`0x02` = Erase history logs | - |
| D[1] to D[7] | Fixed Zero Padding | `00 00 00 00 00 00 00` | - |

Response

| Data        | Parameter                                                 | Computation                           | Unit |
| ----------- | --------------------------------------------------------- | ------------------------------------- | ---- |
| **D[0]**    | **Frame 0**                                               | **0x00**                              |      |
| D[1]        | Year                                                      | `2000 + D[1]`                         |      |
| D[2]        | Month                                                     | `D[2]`                                |      |
| D[3]        | Day                                                       | `D[3]`                                |      |
| D[4]        | Hour                                                      | `D[4]`                                |      |
| D[5]        | Minute                                                    | `D[5]`                                |      |
| D[6]        | Second                                                    | `D[6]`                                |      |
| D[7]        | Error ID (???)                                            | `D[7]`                                | -    |
| **D[0]**    | **Frame 1**                                               | **0x01**                              |      |
| D[1]        | Error State (???)                                         | `1`: Occur<br />`else`: Cancel        |      |
| D[2] & D[3] | SumV                                                      | `((D[2] << 8) + D[3]) / 10`           | V    |
| D[4] & D[5] | Current                                                   | `(((D[4] << 8) + D[5]) - 30000) / 10` | A    |
| D[6] & D[7] | SOC                                                       | `((D[6] << 8) + D[7]) / 10`           | %    |
| **D[0]**    | **Frame 2**                                               | **0x02**                              |      |
| D[1]        | b0: Charge MOSFET state, <br />b1: Discharge MOSFET state | `0`: `ON`, <br />`1`: `OFF`           |      |
| D[2] & D[3] | max_cell_v (???)                                          | `((D[2] << 8) + D[3]) / 1000`         | V    |
| D[4]        | max_v_no                                                  |                                       |      |
| D[5] & D[6] | min_cell_v                                                | `((D[5] << 8) + D[6]) / 1000`         | V    |
| D[7]        | min_v_no (???)                                            |                                       |      |
| **D[0]**    | **Frame 3**                                               | **0x03**                              |      |
| D[1]        | Maximum Temperature                                       | `D[1] - 40`                           | °C   |
| D[2]        | Cell Number                                               | `D[2]`                                |      |
| D[3]        | Minimum Temperature                                       | `D[3] - 40`                           | °C   |
| D[4]        | Cell Number (???)                                         | `D[4]`                                |      |
| D[5]        | Error Code (???)                                          |                                       |      |
| D[6] & D[7] | UNUSED                                                    |                                       |      |
| **D[0]**    | **Frame 4** End-of-Record Commit                          | **0x04**                              |      |
| D[1] & D[7] | UNUSED                                                    | -                                     |      |
| **D[0]**    | End-of-History Sentinel                                   | **0xFF**                              |      |
| D[1] & D[7] | UNUSED                                                    | -                                     |      |

---

### Command: 0x65 Type: READ

| A5 | 40 | 65 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 52 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Board Number | `D[0]` | - |
| D[1] | Slave Count | `D[1]` | - |
| D[2] to D[7] | UNUSED | - | - |

---

### Command: 0x66 Type: READ

| A5 | 40 | 66 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 53 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Heating On Temperature | `D[0] - 40` | °C |
| D[1] | Heating Off Temperature | `D[1] - 40` | °C |
| D[2] | Fan On Temperature | `D[2] - 40` | °C |
| D[3] | Fan Off Temperature | `D[3] - 40` | °C |
| D[4] | Key Switch Logic | `0x5A`: index `2`<br />`0xA5`: index `1`<br />`else`: index `0` | - |
| D[5] | TC Protocol | `0xA5`: index `1`<br />`else`: index `0` | - |
| D[6] & D[7] | Self-Consumption | `(D[6] << 8) + D[7]` | Raw / uint16 |

---

### Command: 0x67 Type: READ

| A5 | 40 | 67 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 54 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Active Balance State | `0`: OFF<br />`1`: ON | - |
| D[1] to D[7] | UNUSED |  | - |

---

### Command: 0x68 Type: READ

| A5 | 40 | 68 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 55 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | No. of cells in series | `D[0]` | - |
| D[1] & D[2] | Active Balancing Current | `(D[1] * 256 + D[2]) / 10` | A |
| D[3] to D[7] | UNUSED | - | - |

---

### Command: 0x69 Type: READ

| A5 | 40 | 69 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 56 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Inverter Protocol Index | `00`: `NONE`<br/>`01`: `PYLON`<br/>`02`: `GROWATT`<br/>`03`: `SOFAR`<br/>`04`: `VOLTRONICPOWER`<br/>`05`: `GOODWE`<br/>`06`: `SRNE`<br/>`07`: `MUST`<br/>`08`: `VICTRONENERGY`<br/>`09`: `SMA`<br/>`10`: `DEYE`<br/>`11`: `AISWEI`<br/>`12`: `SACOLAR`<br/>`13`: `SOLARK`<br/>`14`: `XMT`<br/>`15`: `Solis`<br/>`16`: `Luxpowertek`<br/>`17`: `Studer`<br/>`18`: `Sorotec`<br/>`19`: `R2`<br/>`20`: `R3` | - |
| D[1] | Inverter Communication | `00`: `485`<br/>`01`: `CAN` | - |
| D[2] to D[7] | UNUSED | - | - |

---

### Command: 0x6A Type: READ

| A5 | 40 | 6A | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 57 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number | `1` to `5` | - |
| D[1] to D[7] | Serial Number | Frames `1..4`: 28 ASCII characters | ASCII |
| D[1] to D[2] | SN ASCII Chars | Frame `5`: 2 ASCII characters | ASCII |
| D[3] & D[4] | Modbus CRC-16 | Modbus CRC-16 (`30` ASCII characters) | - |
| D[5] to D[7] | UNUSED in Frame 5 |  | - |

---

### Command: 0x90 Type: READ

| A5 | 40 | 90 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 7D |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Cumulative Pack Voltage | `((D[0] << 8) + D[1]) / 10` | V |
| D[2] & D[3] | Acquisition / Sampled Voltage | `((D[2] << 8) + D[3]) / 10` | V |
| D[4] & D[5] | Pack Current | `(((D[4] << 8) + D[5]) - 30000) / 10` | A |
| D[6] & D[7] | State of Charge | `((D[6] << 8) + D[7]) / 10` | % |

(UI bug: displays with `'A'` unit in `lb_afeCurr`) (???)

---

### Command: 0x91 Type: READ

| A5 | 40 | 91 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 7E |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Maximum Cell Voltage | `((D[0] << 8) + D[1]) / 1000` | V |
| D[2] | Max Cell Voltage Number | `D[2]` | - |
| D[3] & D[4] | Minimum Cell Voltage | `((D[3] << 8) + D[4]) / 1000` | V |
| D[5] | Min Cell Voltage Number | `D[5]` | - |
| D[6] to D[7] | UNUSED |  | - |

---

### Command: 0x92 Type: READ

| A5 | 40 | 92 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 7F |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Maximum Temperature | `D[0] - 40` | °C |
| D[1] | Max Temperature Sensor Number | `D[1]` | - |
| D[2] | Minimum Temperature | `D[2] - 40` | °C |
| D[3] | Min Temperature Sensor Number | `D[3]` | - |
| D[4] to D[7] | UNUSED |  | - |

---

### Command: 0x93 Type: READ

| A5 | 40 | 93 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 80 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | UNUSED | - | - |
| D[1] | Charge MOSFET Status | `0`: OFF<br />`1`: ON | - |
| D[2] | Discharge MOSFET Status | `0`: OFF<br />`1`: ON | - |
| D[3] | BMS Life Counter | `D[3]` (0–255 cyclic heartbeat) | - |
| D[4] to D[7] | Remaining Capacity | `((D[4]<<24) + (D[5]<<16) + (D[6]<<8) + D[7]) / 1000` | Ah |

---

### Command: 0x94 Type: READ

| A5 | 40 | 94 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 81 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Battery Cell Count | `D[0]` (sets `cellVoltFrmNum = (D[0] / 3) + (D[0] % 3 != 0 ? 1 : 0)`) | - |
| D[1] | NTC Sensor Count | `D[1]` (sets `ntcFrmNum = (D[1] / 7) + (D[1] % 7 != 0 ? 1 : 0)`) | - |
| D[2] | Charger Status | Stored in `m_s94Data.chgrger_status` — **unused in UI** (`Show0x94Data` never reads it) | - |
| D[3] | Load Status | Stored in `m_s94Data.load_status` — **unused in UI** (`Show0x94Data` never reads it) | - |
| D[4] | DI1–DI4 & DO1–DO4 Bitmask | Bit 0: `di1`<br />Bit 1: `di2`<br />Bit 2: `di3`<br />Bit 3: `di4`<br/>Bit 4: `do1`<br />Bit 5: `do2`<br />Bit 6: `do3`<br />Bit 7: `do4` (`1` = ON, `0` = OFF) | - |
| D[5] & D[6] | Charge/Discharge Cycle Count | `(D[5] << 8) + D[6]` | cycles |
| D[7] | Fan / MOS Temperature | `D[7] - 40` (if `D[7] == 0xFF` -> `215`, UI displays `'--'`) | °C |

---

### Command: 0x95 Type: READ

| A5 | 40 | 95 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 82 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number (`f`) | `1` to `16` (or `0xFF` sentinel); cell index base `idx = (D[0] - 1) * 3` | - |
| D[1] & D[2] | Cell Voltage `idx + 1` | `((D[1] << 8) + D[2]) / 1000` | V |
| D[3] & D[4] | Cell Voltage `idx + 2` | `((D[3] << 8) + D[4]) / 1000` | V |
| D[5] & D[6] | Cell Voltage `idx + 3` | `((D[5] << 8) + D[6]) / 1000` | V |
| D[7] | UNUSED | - | - |

> **Note:** Frames repeat until `D[0] == cellVoltFrmNum`. Trailing slots beyond `bat_serial_num` are ignored in `Show0x95Data`.

---

### Command: 0x96 Type: READ

| A5 | 40 | 96 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 83 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number (`f`) | `1` to `3`; sensor index base `idx = (D[0] - 1) * 7` | - |
| D[1] | Temp Sensor `idx + 1` | `D[1] - 40` | °C |
| D[2] | Temp Sensor `idx + 2` | `D[2] - 40` | °C |
| D[3] | Temp Sensor `idx + 3` | `D[3] - 40` | °C |
| D[4] | Temp Sensor `idx + 4` | `D[4] - 40` | °C |
| D[5] | Temp Sensor `idx + 5` | `D[5] - 40` | °C |
| D[6] | Temp Sensor `idx + 6` | `D[6] - 40` | °C |
| D[7] | Temp Sensor `idx + 7` | `D[7] - 40` | °C |

> **Note:** `m_0x96_tempArr` holds up to 16 values (`ntcFrmNum <= 3`); on frame 3, `D[3]..D[7]` are ignored beyond `ntc_num`.

---

### Command: 0x97 Type: READ

| A5 | 40 | 97 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 84 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Cells 1–8 Balance Bits | Bit `k` (`0..7`): Cell `k + 1` balancing (`1` = Active, `0` = Off) | - |
| D[1] | Cells 9–16 Balance Bits | Bit `k` (`0..7`): Cell `k + 9` balancing | - |
| D[2] | Cells 17–24 Balance Bits | Bit `k` (`0..7`): Cell `k + 17` balancing | - |
| D[3] | Cells 25–32 Balance Bits | Bit `k` (`0..7`): Cell `k + 25` balancing | - |
| D[4] | Cells 33–40 Balance Bits | Bit `k` (`0..7`): Cell `k + 33` balancing | - |
| D[5] | Cells 41–48 Balance Bits | Bit `k` (`0..7`): Cell `k + 41` balancing | - |
| D[6] to D[7] | UNUSED | Not copied into `m_0x97_balanceArr` (`0..47`) | - |

---

### Command: 0x98 Type: READ

| A5 | 40 | 98 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 85 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Voltage Alarms (`0..7`) | b0: Cell High L1, b1: Cell High L2, b2: Cell Low L1, b3: Cell Low L2<br/>b4: Sum High L1, b5: Sum High L2, b6: Sum Low L1, b7: Sum Low L2 | - |
| D[1] | Temp Alarms (`10..17`) | b0: Chg T High L1, b1: Chg T High L2, b2: Chg T Low L1, b3: Chg T Low L2<br/>b4: Dis T High L1, b5: Dis T High L2, b6: Dis T Low L1, b7: Dis T Low L2 | - |
| D[2] | Current & SOC Alarms (`20..27`) | b0: Chg OC L1, b1: Chg OC L2, b2: Dis OC L1, b3: Dis OC L2<br/>b4: SOC High L1, b5: SOC High L2, b6: SOC Low L1, b7: SOC Low L2 | - |
| D[3] | Diff Alarms (`30..33`) + Reserved | b0: Volt Diff L1, b1: Volt Diff L2, b2: Temp Diff L1, b3: Temp Diff L2<br/>**b4–b7 (`34..37`): UNUSED / No alarm strings defined** | - |
| D[4] | MOS Faults (`40..47`) | b0: Chg MOS Overtemp, b1: Dis MOS Overtemp, b2: Chg MOS Sensor Fault, b3: Dis MOS Sensor Fault<br/>b4: Chg MOS Adhesion, b5: Dis MOS Adhesion, b6: Chg MOS Open, b7: Dis MOS Open | - |
| D[5] | Board/System Faults (`50..57`) | b0: AFE Fault, b1: Cell Offline, b2: Temp Sensor Fault, b3: EEPROM Fault<br/>b4: RTC Fault, b5: Precharge Failed, b6: VUC Comm Fault, b7: Internal Comm Fault | - |
| D[6] | Module/Safety Faults (`60..67`) | b0: Curr Module Fail, b1: HVC Detect Fault, b2: Precharge/Short Circuit, b3: Low Volt Forbid Chg<br/>b4: MOS Opened By Switch, b5: Charger Comm Fail, b6: Thermal Runaway, b7: Heating Fault | - |
| D[7] | Fault Code (`error code:{0:d}`) | Raw integer `0..255` (NOT bitmask); displayed directly when `D[7] > 0` | - |

---

### Command: 0x99 Type: READ

| A5 | 40 | 99 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 86 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Active Balance Status (`bal_status`) | `D[0]` (displayed via `lb_ActiveBalStatusSwitch`) | - |
| D[1] & D[2] | Active Balance Current (`bal_current_value`) | `((D[1] * 256 + D[2]) - 30000) / 10` | A |
| D[3] | Balance Cell Location (`bal_location_value`) | `D[3]` | - |
| D[4] to D[5] | UNUSED | - | - |
| D[6] & D[7] | Equalizer Sub-version (`sub_version`) | `(D[6] << 8) + D[7]` | - |

---

### Command: 0xD8 Type: READ

| A5 | 40 | D8 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C5 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Key Wakeup (`key_wakeup`) | `D[0]` (0/1) | - |
| D[1] | Button Wakeup (`button_wakeup`) | `D[1]` (0/1) | - |
| D[2] | RS485 Wakeup (`rs485_wakeup`) | `D[2]` (0/1) | - |
| D[3] | CAN Wakeup (`can_wakeup`) | `D[3]` (0/1) | - |
| D[4] | Current Wakeup (`current_wakeup`) | `D[4]` (0/1) | - |
| D[5] to D[6] | UNUSED | - | - |
| D[7] | Relay Switch Status (`relay_switch_status`) | `D[7]` | - |

> **Note:** `0xD8` also has a fire-and-forget WRITE form (`SendSet0xD8Cmd`) listed under WRITE Commands.

---

### Command: 0xE0 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E0 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | CC |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0xA5`) | Checked for `0xA5` (Read Echo) | - |
| D[1] | Magic Echo (`0x5A`) | Checked for `0x5A` | - |
| D[2] | CADC Status (`m_strCadcIndex`) | `00` = Disabled (`cb_CADC = 0`)<br/>`01` = Enabled (`cb_CADC = 1`) | - |
| D[3] to D[7] | UNUSED | - | - |

---

### Command: 0xE1 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E1 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | CD |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0xA5`) | - | - |
| D[1] | Magic Echo (`0x5A`) | - | - |
| D[2] | Current Limit Status | `00` = Disabled<br/>`01` = Enabled | - |
| D[3] to D[7] | UNUSED |  | - |

---

### Command: 0xE2 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E2 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | CE |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0xA5`) | - | - |
| D[1] | Magic Echo (`0x5A`) | - | - |
| D[2] | Short-Circuit Function | `00` = Disabled<br/>`01` = Enabled | - |
| D[3] to D[7] | UNUSED | - | - |

---

### Command: 0xE3 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E3 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | CF |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | `CheckRead0xE3Ack` verifies header, cmd `0xE3`, and checksum | - |

---

### Command: 0xE4 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E4 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | D0 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0xA5`) |  | - |
| D[1] to D[7] | Hardware Version | 7 ASCII characters | ASCII |

---

### Command: 0xE5 D[0]=0xA5 D[1]=0x5A Type: READ

| A5 | 40 | E5 | 08 | A5 | 5A | 00 | 00 | 00 | 00 | 00 | 00 | D1 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0xA5`) |  | - |
| D[1] | Heater Control | `00` = OFF<br />`01` = ON | - |
| D[2] to D[7] | UNUSED | - | - |


---

## 4. Detailed WRITE Command Specifications (`0x00` – `0xE5` & Modbus `.bin`)

### Command: 0x00 Type: WRITE

| A5 | 40 | 00 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | ED |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED |  | - |

Response: None

---

### Command: 0x01 (.s19 Upgrade) Type: WRITE

| A5 | 40 | 01 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | EE |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Fixed Padding (`ReqUpgradeAry`) | `00 00 00 00 00 00 00 00` (with checksum recalculated over `[0..11]`) | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Header | Bootloader Prefix | `A5 FF 01 08` | - |
| D[0] to D[5] | BMS Boot Version Match | Selected firmware header | ASCII |
| D[0] to D[7] | Full Bootloader Version |  | ASCII |
| D[6] (if 115200) | Baud Rate Indicator | If `D[6] == 'Z'` (`0x5A`) and baud=115200, stored as `0x5A`, else `'1'` (`0x31`); `PostMessage(1027, 0/1)` | - |

---

### Command: 0x02 (.s19 Upgrade) Type: WRITE

| A5 | 40 | 02 | 08 | FF | FF | FF | FF | FF | FF | FF | FF | E7 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Fixed Fill (`BootReadySearchAry`) | `FF FF FF FF FF FF FF FF` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Header | Bootloader Prefix (`BootReadySearchAckAry`) | `A5 FF 02 08` | - |
| D[0] | Ready Flag | `01` = Bootloader ready (proceeds to Erase `0x03`), else fail (`PostMessage(1029, D[0], D[1])`) | - |
| D[1] | Status Sub-code | Forwarded as `lParam` to `PostMessage(1029, D[0], D[1])` | - |
| D[2] to D[7] | UNUSED | - | - |

---

### Command: 0x03 (.s19 Upgrade) Type: WRITE

| A5 | 40 | 03 | 08 | FF | FF | FF | FF | FF | FF | FF | FF | E8 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Fixed Fill (`EraseFlashAry`) | `FF FF FF FF FF FF FF FF` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Header | Bootloader Prefix (`EraseFlashAckAry`) | `A5 FF 03 08` | - |
| D[0] | Erase Result | `01` = Flash erased (proceeds to `0x04`), else fail (`PostMessage(1031, D[0], D[1])`) | - |
| D[1] | Status Sub-code | Forwarded as `lParam` to `PostMessage(1031, D[0], D[1])` | - |
| D[2] to D[7] | UNUSED | - | - |

---

### Command: 0x04 (.s19 Upgrade) Type: WRITE

| A5 | 40 | 04 | LEN | LINE_ASCII[0 .. N-1] | CRC16_Hi | CRC16_Lo | CHK |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| Byte 3 (`LEN`) | Payload Length | Variable (`line_len + 2` up to `265`, buffer max `270`) rather than fixed `0x08` | bytes |
| D[0..N-1] | `.s19` Record ASCII Line | One raw S-record line from the `.s19` file | ASCII |
| D[N..N+1] | Line Checksum / CRC | 2-byte checksum appended before final 1-byte `CalcCheckSum` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Header | Bootloader Prefix (`SendOneFileLineAckAry`) | `A5 FF 04 08` | - |
| D[0] | Line Write Status | `01` = Line accepted (advances `CurrentLineNo`, or transitions to `0x05` after last line); else retries up to `3` times | - |
| D[1] to D[7] | UNUSED | Not checked beyond `CheckFileDataCmdAck` | - |

---

### Command: 0x05 (.s19 Upgrade) Type: WRITE

| A5 | 40 | 05 | 08 | FF | FF | FF | FF | FF | FF | FF | FF | EA |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Fixed Fill (`UpgradeFinishedAry`) | `FF FF FF FF FF FF FF FF` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Header | Bootloader Prefix (`UpgradeFinishedAckAry`) | `A5 FF 05 08` | - |
| D[0] | Finish Status | `01` = Success (`PostMessage(1035)`), resets `m_UpgradeStep = 0` | - |
| D[1] to D[7] | UNUSED | Not checked | - |

---

### Command: 0x06 Type: WRITE

| A5 | 40 | 06 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | F3 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | - | - |

---

### Command: 0x10 Type: WRITE

| A5 | 40 | 10 | 08 | 00 | 01 | 86 | A0 | 00 | 00 | BB | 80 | 5F |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[3] | Rated Pack Capacity | `uint32(Rated_Ah * 1000)` | mAh |
| D[4] to D[7] | Rated Pack Voltage | `uint32(Rated_SumV * 1000)` | mV |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` : Success<br />`00`/else: Fail | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x11 Type: WRITE

| A5 | 40 | 11 | 08 | 01 | 10 | 00 | 00 | 04 | 00 | 00 | 00 | 13 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | BMU Count | `uint8(BmuNum)` | - |
| D[1]..D[3] | BMU 1 / 2 / 3 Cell Count | `uint8` per BMU *(example: `16, 0, 0`)* | - |
| D[4]..D[6] | BMU 1 / 2 / 3 Temp Count | `uint8` per BMU *(example: `4, 0, 0`)* | - |
| D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x12 Type: WRITE

| A5 | 40 | 12 | 08 | 00 | 00 | 03 | E8 | 00 | 00 | 03 | E8 | D5 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[3] | Total Charge Ah | `uint32(ChgTotalAh)` | Ah |
| D[4] to D[7] | Total Discharge Ah | `uint32(DischgTotalAh)` | Ah |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x13 Type: WRITE

| A5 | 40 | 13 | 08 | 00 | 01 | 1A | 0C | 0D | 0E | 10 | 05 | 57 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Battery Type | `00` = LiFePO4<br />`01` = Li-ion<br />`02` = LTO<br />`03` = Na-ion | - |
| D[1] | Operation Mode | Always `01` | - |
| D[2] | Production Year | `Year - 2000` | - |
| D[3] | Production Month | `1..12` | Month |
| D[4] | Production Day | `1..31` | Day |
| D[5] & D[6] | Sleep Time | `uint16(SleepTime)`                                          | s |
| D[7] | Current Wave | `uint8(CurrentWave * 10)` | A |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x14 Type: WRITE

| A5 | 40 | 14 | 08 | 44 | 4C | 2D | 42 | 4D | 53 | 30 | 31 | 01 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | Hardware String | Up to 8 ASCII bytes, `0x00`-padded | ASCII |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x16 Type: WRITE

| A5 | 40 | 16 | 08 | 01 | 44 | 41 | 4C | 59 | 5F | 30 | 31 | EE |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number (`1..7`) | Sent sequentially in 7 frames (`01`..`07`, 50 ms delay between frames) | - |
| D[1] to D[7] | ASCII Chars (Frames 1–6) | 7 ASCII chars per frame, `0x00`-padded beyond string length | ASCII |
| D[1] to D[6] | ASCII Chars (Frame 7) | 6 ASCII chars (`42..47`), `0x00`-padded; Frame 7 `D[7]` is explicitly `0x00` | ASCII |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x17 Type: WRITE

| A5 | 40 | 17 | 08 | 01 | 42 | 41 | 54 | 5F | 30 | 30 | 31 | CC |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number (`1..5`) | Sent sequentially in 5 frames (`01`..`05`) | - |
| D[1] to D[7] | ASCII Chars (Frames 1–4) | 7 ASCII chars per frame, `0x00`-padded | ASCII |
| D[1] to D[4] | ASCII Chars (Frame 5) | Up to 4 remaining ASCII chars, `D[5]..D[7]` padded `0x00` | ASCII |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success (`PostMessage(1079, D[0])`) | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x19 Type: WRITE

| A5 | 40 | 19 | 08 | 0E | 42 | 0E | 74 | 0A | F0 | 0A | 28 | 04 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Cell High Voltage L1 | `uint16(Val_V * 1000)` | mV |
| D[2] & D[3] | Cell High Voltage L2 | `uint16(Val_V * 1000)` | mV |
| D[4] & D[5] | Cell Low Voltage L1 | `uint16(Val_V * 1000)` | mV |
| D[6] & D[7] | Cell Low Voltage L2 | `uint16(Val_V * 1000)` | mV |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1A Type: WRITE

| A5 | 40 | 1A | 08 | 02 | 48 | 02 | 50 | 01 | A4 | 01 | 90 | D9 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Sum Voltage High L1 | `uint16(Val_V * 10)` | 0.1 V |
| D[2] & D[3] | Sum Voltage High L2 | `uint16(Val_V * 10)` | 0.1 V |
| D[4] & D[5] | Sum Voltage Low L1 | `uint16(Val_V * 10)` | 0.1 V |
| D[6] & D[7] | Sum Voltage Low L2 | `uint16(Val_V * 10)` | 0.1 V |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1B Type: WRITE

| A5 | 40 | 1B | 08 | 73 | 3C | 72 | D8 | 79 | 18 | 79 | E0 | EB |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Charge Current L1 | `uint16(30000 - ChgCur1_A * 10)` | 0.1 A (offset 30000) |
| D[2] & D[3] | Charge Current L2 | `uint16(30000 - ChgCur2_A * 10)` | 0.1 A (offset 30000) |
| D[4] & D[5] | Discharge Current L1 | `uint16(30000 + DisCur1_A * 10)` | 0.1 A (offset 30000) |
| D[6] & D[7] | Discharge Current L2 | `uint16(30000 + DisCur2_A * 10)` | 0.1 A (offset 30000) |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1C Type: WRITE

| A5 | 40 | 1C | 08 | 5F | 64 | 28 | 23 | 69 | 6E | 14 | 0F | 11 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0]..D[3] | Chg Over T1/T2, Chg Under T1/T2 | `uint8(Temp_C + 40)` | °C (+40 offset) |
| D[4]..D[7] | Dischg Over T1/T2, Dischg Under T1/T2 | `uint8(Temp_C + 40)` | °C (+40 offset) |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1D Type: WRITE

| A5 | 40 | 1D | 08 | 03 | B6 | 03 | E8 | 00 | 64 | 00 | 32 | 44 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | SOC High L1 | `uint16(SOC_pct * 10)` *(example: `95.0 %` -> `03 B6`)* | 0.1 % |
| D[2] & D[3] | SOC High L2 | `uint16(SOC_pct * 10)` *(example: `100.0 %` -> `03 E8`)* | 0.1 % |
| D[4] & D[5] | SOC Low L1 | `uint16(SOC_pct * 10)` *(example: `10.0 %` -> `00 64`)* | 0.1 % |
| D[6] & D[7] | SOC Low L2 | `uint16(SOC_pct * 10)` *(example: `5.0 %` -> `00 32`)* | 0.1 % |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success (`PostMessage(1085, D[0])`) | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1E Type: WRITE

| A5 | 40 | 1E | 08 | 01 | F4 | 03 | E8 | 0A | 14 | 00 | 00 | 09 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Cell Voltage Diff L1 | `uint16(DiffV1_V * 1000)` | mV |
| D[2] & D[3] | Cell Voltage Diff L2 | `uint16(DiffV2_V * 1000)` | mV |
| D[4] | Temperature Diff L1 | `uint8(DiffT1)` | °C |
| D[5] | Temperature Diff L2 | `uint8(DiffT2)` | °C |
| D[6] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x1F Type: WRITE

| A5 | 40 | 1F | 08 | 0D | 48 | 00 | 1E | 00 | 00 | 00 | 00 | 7F |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Balance Start Voltage | `uint16(Val_V * 1000)` | mV |
| D[2] & D[3] | Balance Diff Voltage | `uint16(Val_V * 1000)` | mV |
| D[4] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x20 Type: WRITE

| A5 | 40 | 20 | 08 | 01 | F4 | 01 | F4 | 00 | 00 | 00 | 00 | F7 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Short-Circuit Current | `uint16(ShortCirCurr)` | A |
| D[2] & D[3] | Sampling Resistor | `uint16(SampRes_mOhm * 1000)` | µΩ |
| D[4] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x21 Type: WRITE

| A5 | 40 | 21 | 08 | 1A | 0C | 0D | 17 | 11 | 30 | 01 | F4 | 8E |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Year | `DateTime.Now.Year - 2000` | Year - 2000 |
| D[1] | Month | `DateTime.Now.Month` | Month |
| D[2] | Day | `DateTime.Now.Day` | Day |
| D[3] | Hour | `DateTime.Now.Hour` | Hour |
| D[4] | Minute | `DateTime.Now.Minute` | Min |
| D[5] | Second | `DateTime.Now.Second` | Sec |
| D[6] & D[7] | Target SOC | `uint16(SOC_pct * 10)` | 0.1 % |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x22 Type: WRITE

| A5 | 40 | 22 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 10 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Board Number | `uint8(BoardNo)` | - |
| D[1] | Slave Count | `uint8(SlaveNum)` | - |
| D[2] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x23 Type: WRITE

| A5 | 40 | 23 | 08 | 28 | 32 | 55 | 5F | 55 | 00 | 00 | 0A | 7D |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Heating On Temp | `uint8(tbHeatOn + 40)` | °C (+40) |
| D[1] | Heating Off Temp | `uint8(SerialUpgrade.heatoff + 40)` *(uses cached value from `0x66` read, NOT a UI textbox!)* | °C (+40) |
| D[2] | Fan On Temp | `uint8(tbFanOn + 40)` | °C (+40) |
| D[3] | Fan Off Temp | `uint8(SerialUpgrade.fanOff + 40)` *(uses cached value from `0x66` read, NOT a UI textbox!)* | °C (+40) |
| D[4] | Key Logic Mode | `index == 2 ? 0x5A : (index == 1 ? 0xA5 : 0x55)` | - |
| D[5] | TC Protocol | `index == 1 ? 0xA5 : 0x00` | - |
| D[6] & D[7] | Self-Consumption | `uint16(tbSelfConsumption)` | Raw / uint16 |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

> **Note:** Read `0x66` before writing `0x23`, otherwise `heatoff` and `fanOff` send stale/default `0 + 40 = 40` (`0x28`).

---

### Command: 0x24 Type: WRITE

| A5 | 40 | 24 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 12 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Active Balance Enable | `0x01`: ON<br />`0x00`: OFF | - |
| D[1] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x25 Type: WRITE

| A5 | 40 | 25 | 08 | 10 | 00 | 14 | 00 | 00 | 00 | 00 | 00 | 36 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Active Balance Cell Count | `uint8(SerialNum)` | - |
| D[1] & D[2] | Target Balance Current | `uint16(Current_A * 10)` (`v / 256`, `v % 256`) *(example: `2.0 A` -> `00 14`)* | 0.1 A |
| D[3] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x26 Type: WRITE

| A5 | 40 | 26 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 14 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Inverter Protocol Index | `00`: `NONE`<br/>`01`: `PYLON`<br/>`02`: `GROWATT`<br/>`03`: `SOFAR`<br/>`04`: `VOLTRONICPOWER`<br/>`05`: `GOODWE`<br/>`06`: `SRNE`<br/>`07`: `MUST`<br/>`08`: `VICTRONENERGY`<br/>`09`: `SMA`<br/>`10`: `DEYE`<br/>`11`: `AISWEI`<br/>`12`: `SACOLAR`<br/>`13`: `SOLARK`<br/>`14`: `XMT`<br/>`15`: `Solis`<br/>`16`: `Luxpowertek`<br/>`17`: `Studer`<br/>`18`: `Sorotec`<br/>`19`: `R2`<br/>`20`: `R3` | - |
| D[1] | Inverter Comm Type | `00`: `485`<br/>`01`: `CAN` | - |
| D[2] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0x27 Type: WRITE

| A5 | 40 | 27 | 08 | 01 | 53 | 4E | 31 | 32 | 33 | 34 | 35 | B5 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

*(Frame 5 example with `buf30` space-padded: `A5 40 27 08 05 20 20 <CRC_Hi> <CRC_Lo> 20 20 20 <CHK>`)*

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Frame Number (`1..5`) | Sent sequentially across 5 frames (`01`..`05`, 50 ms delay) | - |
| D[1] to D[7] | ASCII Chars (Frames 1–4) | 28 chars (`buf30[0..27]`), **space-padded (`0x20`)** instead of `0x00` | ASCII |
| D[1]..D[2] (Frm 5) | Last 2 ASCII Chars | `buf30[28..29]` (spaces `0x20` if string < 29 chars) | ASCII |
| D[3] & D[4] (Frm 5) | Modbus CRC-16 (`FileDialog.ToModbus(buf30, 30)`) | `D[3] = crc[1]`, `D[4] = crc[0]` (CRC over all 30 space-padded bytes) | CRC-16 |
| D[5]..D[7] (Frm 5) | Space Padding | `0x20 0x20 0x20` | ASCII |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Write Result | `01` = Success (`PostMessage(1095, D[0])`) | - |
| D[1] to D[7] | UNUSED | - | - |

> **Note:** Unlike `0x16` and `0x17`, `SendSet0x27Cmd` pads unused characters with ASCII space (`0x20`), appends Modbus CRC-16 over the 30-byte block, and `btn_SetBatSNcode` requires Admin mode unlock (`"20211115"` via `AdminForm`).

---

### Command: 0xD4 Type: WRITE

| A5 | 40 | D4 | 08 | 73 | 3C | 02 | 00 | 00 | 00 | 00 | 00 | 72 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Known Reference Current | `0x01` : 30000<br />`0x02` = `int16(30000 - (int)(I_A * 10))` | A |
| D[2] | Calibration Sub-command | `0x01` = Zero Current Calibration<br />`0x02` = Load Current Calibration | - |
| D[3] to D[7] | UNUSED | Left untouched in `RealSearchBaseAry[7..11]` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Calibration Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0xD5 Type: WRITE

| A5 | 40 | D5 | 08 | 77 | 24 | 00 | 00 | 00 | 00 | 00 | 00 | 5D |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Test Current | `int16((int)(I_A * 10) + 30000)` | 0.1 A (offset 30000) |
| D[2] to D[7] | UNUSED | - | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Test Result | `01` = Success | - |
| D[1] to D[7] | UNUSED | - | - |

> **Note:** `0xD5` adds `+I*10` to `30000`, opposite in sign to `0xD4` (`30000 - I*10`).

---

### Command: 0xD6 Type: WRITE

| A5 | 40 | D6 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C4 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | DO1 Target State | `01`: ON<br />`00`: OFF | - |
| D[1] to D[7] | Fixed Zero Padding | `00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | DO1 Echo (`ControlDO1St`) | `01`: ON<br />`00`: OFF | - |
| D[1] to D[7] | UNUSED | - | - |

> **Note:** `SerialUpgrade` also contains a parameterless `SendSet0xD6Cmd()` overload that leaves `RealSearchBaseAry[4]` untouched (legacy/unused).

---

### Command: 0xD7 Type: WRITE

| A5 | 40 | D7 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C4 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | - | - |

Response: None (`m_RealSearchStep` resets immediately to `1`; `ProcessRcvMsg` has no ACK handler for this write).

---

### Command: 0xD8 Type: WRITE

| A5 | 40 | D8 | 08 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C5 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | - | - |

Response: None (`m_RealSearchStep` resets immediately to `1`; `ProcessRcvMsg` has no ACK handler for this write).

> **Note:** Unlike `0xD8` READ (which polls wakeup/relay states via `SendSearchCmd`), `SendSet0xD8Cmd` resets `m_RealSearchStep = 1` immediately and expects no parsed response.

---

### Command: 0xD9 Type: WRITE

| A5 | 40 | D9 | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C7 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | MOS Target State | `01`: Open/ON<br />`00`: Close/OFF | - |
| D[1] to D[7] | Fixed Zero Padding | `00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Discharge MOS Echo | `01`: ON<br />`00`: OFF | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0xDA Type: WRITE

| A5 | 40 | DA | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C8 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | MOS Target State | `01`: Open/ON<br />`00`: Close/OFF | - |
| D[1] to D[7] | Fixed Zero Padding | `00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Charge MOS Echo | `01`: ON<br />`00`: OFF | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0xDB Type: WRITE

| A5 | 40 | DB | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | C9 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Trigger Flag | `0x01` | - |
| D[1] to D[7] | Fixed Zero Padding | `00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | - | - |

---

### Command: 0xDD Type: WRITE

| A5 | 40 | DD | 08 | 01 | 00 | 00 | 00 | 00 | 00 | 00 | 00 | CB |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Fan Target State | `01` = ON, `00` = OFF | - |
| D[1] to D[7] | Fixed Zero Padding | `00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Fan Echo (`ControlFanSt`) | `01`: ON<br />`00`: OFF | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: 0xE0 D[0]=0x5A D[1]=0xA5 Type: WRITE

| A5 | 40 | E0 | 08 | 5A | A5 | 01 | 00 | 00 | 00 | 00 | 00 | CD |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Write Sub-header | `5A A5` | - |
| D[2] | Target State (`cb_CADC`) | `00`: Disable<br />`01`: Enable | - |
| D[3] to D[7] | Padding | `00 00 00 00 00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0x5A`) | Checked for `0x5A` (Write Echo) | - |
| D[1] | Magic Echo (`0xA5`) | Checked for `0xA5` | - |
| D[2] | Write Result (`m_strCadcIndex`) | `00` / `01` stored to `m_strCadcIndex`; posts `PostMessage(1296, 1)` | - |
| D[3] to D[7] | UNUSED | - | - |

> **Note:** `CheckRead0xE0Ack` stores `D[2]` into `m_strCadcIndex` and posts `PostMessage(1296, 1)` on **both** `A5 5A` (Read) and `5A A5` (Write) replies.

---

### Command: 0xE1 D[0]=0x5A D[1]=0xA5 Type: WRITE

| A5 | 40 | E1 | 08 | 5A | A5 | 01 | 00 | 00 | 00 | 00 | 00 | CE |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Write Sub-header | `5A A5` | - |
| D[2] | Target State (`cb_LimitCur`) | `00` = Disable, `01` = Enable | - |
| D[3] to D[7] | Padding | `00 00 00 00 00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0x5A`) | Checked for `0x5A` | - |
| D[1] | Magic Echo (`0xA5`) | Checked for `0xA5` | - |
| D[2] | Status / ACK (`m_strLimitCurIndex`) | Stored to `m_strLimitCurIndex`; posts `PostMessage(1297, 1)` | - |
| D[3] to D[7] | UNUSED | - | - |

---

### Command: 0xE2 D[0]=0x5A D[1]=0xA5 Type: WRITE

| A5 | 40 | E2 | 08 | 5A | A5 | 01 | 00 | 00 | 00 | 00 | 00 | CF |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Write Sub-header | `5A A5` | - |
| D[2] | Target State (`cb_ShortCur`) | `00` = Disable, `01` = Enable | - |
| D[3] to D[7] | Padding | `00 00 00 00 00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0x5A`) | Checked for `0x5A` | - |
| D[1] | Magic Echo (`0xA5`) | Checked for `0xA5` | - |
| D[2] | Status / ACK (`m_strShortCirIndex`) | Stored to `m_strShortCirIndex`; posts `PostMessage(1298, 1)` | - |
| D[3] to D[7] | UNUSED | - | - |

---

### Command: 0xE3 Type: WRITE

| A5 | 40 | E3 | 08 | 1A | 0C | 0D | 17 | 11 | 30 | 08 | 08 | 6B |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Year | `DateTime.Now.Year - 2000` ** | - |
| D[1] | Month | `DateTime.Now.Month` | - |
| D[2] | Day | `DateTime.Now.Day` | - |
| D[3] | Hour | `DateTime.Now.Hour` | - |
| D[4] | Minute | `DateTime.Now.Minute` | - |
| D[5] | Second | `DateTime.Now.Second` | - |
| D[6] | Fixed Constant | `0x08` | - |
| D[7] | Fixed Constant | `0x08` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] to D[7] | UNUSED | `CheckRead0xE3Ack` only resets `m_RealSearchStep = 1` | - |

> **Note:** Unlike `0xE0..0xE2` and `0xE5`, `SendSet0xE3Cmd()` does **not** use `5A A5` in `D[0..1]`; it writes the raw PC timestamp directly in `D[0..5]` plus `08 08` in `D[6..7]`.

---

### Command: 0xE5 D[0]=0x5A D[1]=0xA5 Type: WRITE

| A5 | 40 | E5 | 08 | 5A | A5 | 01 | 00 | 00 | 00 | 00 | 00 | D2 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Payload (`D[0]`–`D[7]`)

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| D[0] & D[1] | Write Sub-header | `5A A5` | - |
| D[2] | Target Heating State | `01`: Enable Heating<br />`00`: Disable Heating | - |
| D[3] to D[7] | Padding | `00 00 00 00 00` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| D[0] | Mode Echo (`0x5A`) | Checked for `0x5A` | - |
| D[1] to D[7] | UNUSED | - | - |

---

### Command: Modbus 0x10 0x0F (.bin Upgrade) Type: WRITE

| Addr (51..60) | 10 | 0F | SubCmd (01/02/03) | Payload... | CRC16_Lo | CRC16_Hi |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |

Request Frame Layout

| Data | Parameter | Encoding / Computation | Unit |
| --- | --- | --- | --- |
| Byte 0 (`Addr`) | Modbus Target Address | `0x50 + BoardNo` (`0x51`..`0x60`) | - |
| Byte 1–2 | Function & Sub-function | `0x10` (Write Multiple Regs), `0x0F` (Firmware Upgrade) | - |
| Byte 3 = `0x01` | Request `.bin` Upgrade | Sends integrity string/flags + board count + CRC-16 -> verified by `CheckModbusUpgrade0x01Data` | - |
| Byte 3 = `0x02` | Send 256-Byte Data Packet | Packet index + 256-byte `.bin` chunk + CRC-16 -> verified by `CheckModbusUpgrade0x02Data` | - |
| Byte 3 = `0x03` | Finish `.bin` Upgrade | Triggers firmware commit & reset -> verified by `CheckModbusUpgrade0x03Data` | - |

Response

| Data | Parameter | Computation | Unit |
| --- | --- | --- | --- |
| Addr / Func / Sub | Modbus Response Match | `Addr == 0x50 + BoardNo`, Func `0x10`, Sub `0x01/0x02/0x03`, valid Modbus CRC-16 (`FileDialog.ToModbus`) | - |
| Result Byte | Upgrade Stage Result | Updates progress / completes upgrade (`PostMessage(1442..1446)`) | - |



### **How Variable-Length Response Frames Are Managed**

In the Daly BMS serial protocol, every individual packet has a fixed 13-byte wire length, so variable-sized data is transported as a **multi-frame burst** using **`D[0]` as the frame sequence number** (`1..N`, or `0x00..0x04` / `0xFF` for history). For cell and temperature arrays (`0x95`, `0x96`), `PCMaster.exe` first polls **`0x94`** (`CheckReadRealData0x94Ack`), which returns `bat_serial_num` (`D[0]`) and `ntc_num` (`D[1]`), and computes `cellVoltFrmNum = ceil(bat_serial_num / 3.0)` and `ntcFrmNum = ceil(ntc_num / 7.0)` (skipping `0x95` if `bat_serial_num == 0`, or returning to step `1` if `ntc_num == 0`). As each `0x95`/`0x96` frame arrives, the host computes the destination array base from `D[0]` (`(D[0] - 1) * 3` or `(D[0] - 1) * 7`), discards trailing byte slots past `bat_serial_num` or `ntc_num`, posts UI updates per frame (`1061`/`1062`), and advances `m_RealSearchStep` once `D[0] == cellVoltFrmNum` (or `ntcFrmNum`). Other variable responses either terminate on an explicit **`D[0] = 0xFF` sentinel** (`0x64` history records) or emit partial bursts (such as `2` frames instead of `4` on `0x62`/`0x63` from BMS targets without WNT), where `RecvRealDataTimeOutCheck` (`PCMaster.exe`) preserves whatever frames arrived and advances after timeout (`3x` accelerated for `0x62`/`0x63`). See PCMaster_Serial_Protocol.md and PCMaster_Process_Pseudocode.md.

------

### **Commands That Result in Variable / Multi-Frame Responses**

#### **1. Dynamically Variable Response Frame Counts (Depend on Pack Hardware, Records, or Firmware Features)**

| Command                  | Parameter / Data Returned                                    | Frame Count Formula & Structure                              | Stop / Completion Condition                                  |
| ------------------------ | ------------------------------------------------------------ | ------------------------------------------------------------ | ------------------------------------------------------------ |
| **`0x95`**               | Individual Cell Voltages (`m_0x95_cellVoltArr`)              | **`ceil(bat_serial_num / 3)`** (`1–16` frames, up to 48 cells). `D[0]` = frame index (`1..N`); `D[1..6]` = 3 big-endian `mV` cell voltages; `D[7]` unused. | Stops when `D[0] == cellVoltFrmNum` (or `RecvRealDataTimeOutCheck` after 10 ticks). Trailing cells `>= bat_serial_num` are ignored. |
| **`0x96`**               | Individual NTC Temperatures (`m_0x96_tempArr`)               | **`ceil(ntc_num / 7)`** (`1–3` frames, up to 16 sensors in `PCMaster.exe`). `D[0]` = frame index (`1..N`); `D[1..7]` = up to 7 temperatures (`byte - 40 °C`). *(Note: firmware `230_303_ATU...s19` sends 1 frame with 6 hardcoded sensors.)* | Stops when `D[0] == ntcFrmNum` (or timeout). Trailing bytes `>= ntc_num` are ignored. |
| **`0x64`** (`D[0]=0x01`) | Historical Fault / Blackbox Records (`m_s64Data`)            | **Variable (`0` to many records)**: `5` frames per fault record (`D[0] = 0x00..0x04`: timestamp/ID, pack V/I/SOC, MOS & cell extremes, temp extremes & `err_code`, commit) plus `1` end sentinel. | Stops when the BMS sends **`D[0] = 0xFF`** (`read_end = 1`, resets `m_RealSearchStep = 1`). |
| **`0x62`**               | BMS Software Version (`m_strSwVer`) & WNT Software Version (`m_strWntSwVer`) | **`2` or `4` frames** depending on firmware (`2` frames = 14 ASCII chars for Main SW only, e.g., `230_303_ATU...s19`; `4` frames = 14 + 14 ASCII chars when WNT module is present). `D[0]` = `1..4`, `D[1..7]` = 7 ASCII chars/frame. | Advances immediately when `D[0] == 4`; if BMS sends only 2 frames, `RecvRealDataTimeOutCheck` (`m_RealSearchStep == 81`, `3x` timeout speed) finishes cleanly while keeping frames `1..2` displayed. |
| **`0x63`**               | BMS Hardware Version (`m_strHdVer`) & WNT Hardware Version (`m_strWntHdVer`) | **`2` or `4` frames** depending on firmware (`2` frames = 14 ASCII chars for Main HW only; `4` frames = 14 + 14 ASCII chars when WNT is present). `D[0]` = `1..4`, `D[1..7]` = 7 ASCII chars/frame. | Same as `0x62`: completes on `D[0] == 4`, or recovers after `3x` accelerated timeout on 2-frame BMS responses (`m_RealSearchStep == 82`). |

#### **2. Fixed-Size Multi-Frame Responses (Always Fixed Frame Burst Count Using `D[0]`)**

These commands use the same `D[0] = 1..N` multi-frame mechanism to return strings longer than 8 bytes, though their frame counts are fixed in `PCMaster.exe`:

| Command    | Parameter / Data Returned                  | Frame Count & Structure                                      |
| ---------- | ------------------------------------------ | ------------------------------------------------------------ |
| **`0x56`** | Board / Battery Identifier (`m_IP`)        | **`7` frames** (`D[0] = 1..7`): `D[1..7]` holds 7 ASCII chars on frames `1..6` and `D[1..6]` holds 6 ASCII chars on frame `7` (`48` chars total; frame 7 `D[7]` unused). |
| **`0x57`** | Battery Pack Code (`m_strBatCode`)         | **`5` frames** (`D[0] = 1..5`): `D[1..7]` holds 7 ASCII chars on frames `1..4` and `D[1..4]` holds 4 ASCII chars on frame `5` (`32` chars total; frame 5 `D[5..7]` unused). |
| **`0x6A`** | Product / Customer SN Code (`m_strSNcode`) | **`5` frames** (`D[0] = 1..5`): `D[1..7]` holds 7 ASCII chars on frames `1..4` and `D[1..2]` holds 2 ASCII chars on frame `5` (`30` chars total; frame 5 `D[3..7]` unused). |




























































### Command `0x19` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Cell High alarm L1 | `(H << 8) + L` | `mV` |
| **`[3-4]`** | Cell High alarm L2 | `(H << 8) + L` | `mV` |
| **`[5-6]`** | Cell Low alarm L1 | `(H << 8) + L` | `mV` |
| **`[7-8]`** | Cell Low alarm L2 | `(H << 8) + L` | `mV` |

---

### Command `0x1C` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Charge temperature High alarm L1 | `L - 40` | `°C` |
| **`[2]`** | Charge temperature High alarm L2 | `L - 40` | `°C` |
| **`[3]`** | Charge temperature Low alarm L1 | `L - 40` | `°C` |
| **`[4]`** | Charge temperature Low alarm L2 | `L - 40` | `°C` |
| **`[5]`** | Dis-charge temperature High alarm L1 | `L - 40` | `°C` |
| **`[6]`** | Dis-charge temperature High alarm L2 | `L - 40` | `°C` |
| **`[7]`** | Dis-charge temperature Low alarm L1 | `L - 40` | `°C` |
| **`[8]`** | Dis-charge temperature Low alarm L2 | `L - 40` | `°C` |

---

### Command `0x1F` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | CB start voltage | `(H << 8) + L` | `mV` |
| **`[3-4]`** | Maximum ΔV among cells | `(H << 8) + L` | `mV` |

---

### Command `0x21` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Year | `2000 + L` | — |
| **`[2]`** | Month | `L` | — |
| **`[3]`** | Day | `L` | — |
| **`[4]`** | Hour | `L` | — |
| **`[5]`** | Minute | `L` | — |
| **`[6]`** | Second | `L` | — |
| **`[7-8]`** | Battery SOC | `((H << 8) + L) / 1000` | `%` |

---

### Command `0x23` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Heater ON temperature | `L - 40` | `°C` |
| **`[2]`** | `(??)` UNKNOWN | — | — |
| **`[3]`** | Fan ON temperature | `L - 40` | `°C` |
| **`[4]`** | `(??)` UNKNOWN | — | — |
| **`[5]`** | Key control MOS (`0x55`: Disable, `0xA5`: MOS and sleep, `0x5A`: Discharge MOS) | — | — |
| **`[6]`** | TC Can Protocol (`0x00`: Disable, `0xA5`: Enable) | — | — |
| **`[7-8]`** | Self Consumption | `(H << 8) + L` | `mA` |

---

### Command `0x24` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Cell balancing (`0x00`: Disable, `0x01`: Enable) | — | — |

---

### Command `0x25` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Number of cells | `L` | `COUNT` |
| **`[2-3]`** | Balancing current | `L / 10` | `A` |

---

### Command `0x26` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Inverter Type <br />`00`: NONE,<br />`01`: PYLON,<br />`02`: GROWATT,<br />`03`: SOFAR,<br />`04`: VOLTRONICPOWER,<br />`05`: GOODWE,<br />`06`: SRNE,<br />`07`: MUST,<br />`08`: VICTRONENERGY,<br />`09`: SMA,<br />`10`: DEYE,<br />`11`: AISWEI,<br />`12`: SACOLAR,<br />`13`: SOLARK,<br />`14`: XMT,<br />`15`: Solis,<br />`16`: Luxpowertek,<br />`17`: Studer,<br />`18`: Sorotec,<br />`19`: R2,<br />`20`: R3) | — | — |
| **`[2]`** | Interface Type (`00`: 485, `01`: CAN) | — | — |

---

### Command `0x53` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Battery type <br />`00`: LiFePo4 (lithium iron),<br />`01`: Li-Ion (ternary lithium),<br />`02`: LTO (lithium titanate),<br />`03`: Na-Ion) | — | — |
| **`[2]`** | Battery operation mode<br />`01`: long press power on/off,<br />`02`: short press power on/off) | — | — |
| **`[3-5]`** | Battery production date | `YY/MM/DD` | — |
| **`[6-7]`** | Sleep time (s) | `L` | `°C` *(per source)* |
| **`[8]`** | Current wave (A) | `L / 10` | `A` |

---

### Command `0x54` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-8]`** | Firmware Index Number | — | `RAW` |

---

### Command `0x56` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-8]`** | IP | — | `RAW` |

---

### Command `0x57` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Frame Number 1 | `0x01` | — |
| **`[2-8]`** | Battery code 1 | — | `ASCII` |
| **`[9]`** | Frame Number 2 | `0x02` | — |
| **`[10-16]`** | Battery code 2 | — | `ASCII` |
| **`[17]`** | Frame Number 3 | `0x03` | — |
| **`[18-24]`** | Battery code 3 | — | `ASCII` |
| **`[25]`** | Frame Number 4 | `0x04` | — |
| **`[26-32]`** | Battery code 4 | — | `ASCII` |
| **`[33]`** | Frame Number 5 | `0x05` | — |
| **`[34-42]`** | Battery code 5 | — | `ASCII` |

---

### Command `0x59` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Cell High alarm L1 | `(H << 8) + L` | `mV` |
| **`[3-4]`** | Cell High alarm L2 | `(H << 8) + L` | `mV` |
| **`[5-6]`** | Cell Low alarm L1 | `(H << 8) + L` | `mV` |
| **`[7-8]`** | Cell Low alarm L2 | `(H << 8) + L` | `mV` |

---

### Command `0x5A` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Pack High alarm L1 | `((H << 8) + L) / 10` | `mV` |
| **`[3-4]`** | Pack High alarm L2 | `((H << 8) + L) / 10` | `mV` |
| **`[5-6]`** | Pack Low alarm L1 | `((H << 8) + L) / 10` | `mV` |
| **`[7-8]`** | Pack Low alarm L2 | `((H << 8) + L) / 10` | `mV` |

---

### Command `0x5B` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Charge current High alarm L1 | `((H << 8) + L - 3000) / 10` | `A` |
| **`[3-4]`** | Charge current High alarm L2 | `((H << 8) + L - 3000) / 10` | `A` |
| **`[5-6]`** | Dis-charge current High alarm L1 | `((H << 8) + L - 3000) / 10` | `A` |
| **`[7-8]`** | Dis-charge current High alarm L2 | `((H << 8) + L - 3000) / 10` | `A` |

---

### Command `0x5C` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Charge temperature High alarm L1 | `L - 40` | `°C` |
| **`[2]`** | Charge temperature High alarm L2 | `L - 40` | `°C` |
| **`[3]`** | Charge temperature Low alarm L1 | `L - 40` | `°C` |
| **`[4]`** | Charge temperature Low alarm L2 | `L - 40` | `°C` |
| **`[5]`** | Dis-charge temperature High alarm L1 | `L - 40` | `°C` |
| **`[6]`** | Dis-charge temperature High alarm L2 | `L - 40` | `°C` |
| **`[7]`** | Dis-charge temperature Low alarm L1 | `L - 40` | `°C` |
| **`[8]`** | Dis-charge temperature Low alarm L2 | `L - 40` | `°C` |

---

### Command `0x5D` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | SOC High alarm L1 | `((H << 8) + L) / 10` | `%` |
| **`[3-4]`** | SOC High alarm L2 | `((H << 8) + L) / 10` | `%` |
| **`[5-6]`** | SOC Low alarm L1 | `((H << 8) + L) / 10` | `%` |
| **`[7-8]`** | SOC Low alarm L2 | `((H << 8) + L) / 10` | `%` |

---

### Command `0x5E` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Cell ΔV alarm L1 | `(H << 8) + L` | `mV` |
| **`[3-4]`** | Cell ΔV alarm L2 | `(H << 8) + L` | `mV` |
| **`[5]`** | Cell ΔT alarm L1 | `L` | `°C` |
| **`[6]`** | Cell ΔT alarm L1 | `L` | `°C` |

---

### Command `0x5F` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Cell Balancing start voltage | `(H << 8) + L` | `mV` |
| **`[3-4]`** | Allowed ΔV among cell | `(H << 8) + L` | `mV` |

---

### Command `0x61` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Year | `2000 + L` | — |
| **`[2]`** | Month | `L` | — |
| **`[3]`** | Day | `L` | — |
| **`[4]`** | Hour | `L` | — |
| **`[5]`** | Minute | `L` | — |
| **`[6]`** | Second | `L` | — |
| **`[7-8]`** | Battery SOC | `((H << 8) + L) / 10` | `%` |

---

### Command `0x62` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Frame Number 1 | `0x01` | — |
| **`[2-8]`** | BMS Software Version `[1]` | — | `ASCII` |
| **`[9]`** | Frame Number 2 | `0x02` | — |
| **`[10-16]`** | BMS Software Version `[2]` | — | `ASCII` |

---

### Command `0x63` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Frame Number 1 | `0x01` | — |
| **`[2-8]`** | BMS Hardware Version `[1]` | — | `ASCII` |
| **`[9]`** | Frame Number 2 | `0x02` | — |
| **`[10-16]`** | BMS Hardware Version `[2]` | — | `ASCII` |

---

### Command `0x64` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Alarm History | `0x01` | — |
| **`[2-8]`** | Unknown | — | `ASCII` |

---

### Command `0x64` — Erase

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Alarm History | `0x02` | — |
| **`[2-8]`** | Unknown | — | `ASCII` |

---

### Command `0x65` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | BMS Manager Board Number | `L` | `Count` |
| **`[2]`** | BMS Manager Slave Number | `L` | `Count` |

---

### Command `0x66` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Heater ON temperature | `L - 40` | `°C` |
| **`[2]`** | `(??)` UNKNOWN | — | — |
| **`[3]`** | Fan ON temperature | `L - 40` | `°C` |
| **`[4]`** | `(??)` UNKNOWN | — | — |
| **`[5]`** | Key control MOS<br />`0x55`: Disable,<br />`0xA5`: MOS and sleep,<br />`0x5A`: Discharge MOS) | — | — |
| **`[6]`** | TC Can Protocol <br />`0x00`: Disable,<br />`0xA5`: Enable) | — | — |
| **`[7-8]`** | Self Consumption `(???)` | — | `mA` |

---

### Command `0x67` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Cell balancing status<br />`0x00`: Disabled,<br />`0x01`: Enabled) | — | — |

---

### Command `0x68` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | No. of cells | `L` | `Count` |
| **`[2-3]`** | Balancing current | `L / 10` | `A` |

---

### Command `0x6A` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Frame Number 1 | `0x01` | — |
| **`[2-8]`** | BMS Manager Serial Number `[1]` | — | `ASCII` |
| **`[9]`** | Frame Number 2 | `0x02` | — |
| **`[10-16]`** | BMS Manager Serial Number `[2]` | — | `ASCII` |
| **`[17]`** | Frame Number 3 | `0x03` | — |
| **`[18-24]`** | BMS Manager Serial Number `[3]` | — | `ASCII` |
| **`[25]`** | Frame Number 4 | `0x04` | — |
| **`[26-32]`** | BMS Manager Serial Number `[4]` | — | `ASCII` |
| **`[33]`** | Frame Number 5 | `0x05` | — |
| **`[34-42]`** | BMS Manager Serial Number `[5]` | — | `ASCII` |

---

### Command `0xD4` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1-2]`** | Current | `((H << 8) + L - 3000) / 10` | `A` |
| **`[3]`** | Calibration mode<br />`0x01`: QA Calibration,<br />`0x02`: Normal Calibration) | — | — |

---

### Command `0xD6` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | DO1 <br />`0x00`: OFF,<br />`0x01`: ON) | — | — |

---

### Command `0xD7` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[?]`** | Balance testing | — | — |

---

### Command `0xD9` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | DsgControl <br />`0x00`: OFF,<br />`0x01`: ON) | — | — |

---

### Command `0xDA` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | ChgControl <br />`0x00`: OFF,<br />`0x01`: ON) | — | — |

---

### Command `0xDB` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Sleep mode (`0x01`: Enter Sleep Mode) | — | — |

---

### Command `0xDD` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Fan Control <br />`0x00`: OFF,<br />`0x01`: ON) | — | — |

---

### Command `0xE3` — Write
*(No response was seen for this command.)*

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[1]`** | Year (`YY`) | — | — |
| **`[2]`** | Month (`MM`) | — | — |
| **`[3]`** | Day (`DD`) | — | — |
| **`[4]`** | Hour (`HH`) | — | — |
| **`[5]`** | Minute (`MM`) | — | — |
| **`[6]`** | Second (`SS`) | — | — |

---

### Command `0xE0 0xA5 0x5A` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | CADC Status (`0x00`: Disabled, `0x01`: Enabled) | — | — |

---

### Command `0xE0 0x5A 0xA5` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | CADC Control (`0x00`: Disable, `0x01`: Enable) | — | — |

---

### Command `0xE1 0xA5 0x5A` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | Curr-Limit Module Status (`0x00`: Disabled, `0x01`: Enabled) | — | — |

---

### Command `0xE1 0x5A 0xA5` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | Curr-Limit Module Control (`0x00`: Disable, `0x01`: Enable) | — | — |

---

### Command `0xE2 0xA5 0x5A` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | SC Speed Up Status (`0x00`: Disabled, `0x01`: Enabled) | — | — |

---

### Command `0xE2 0x5A 0xA5` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[3]`** | SC Speed Up Control (`0x00`: Disable, `0x01`: Enable) | — | — |

---

### Command `0xE4 0xA5` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[2-7]`** | BMS Manager H Number | — | — |

---

### Command `0xE4 0x5A` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[2-7]`** | BMS Manager H Number | — | — |

---

### Command `0xE5 0xA5` — Read

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[2]`** | Heater Status (`0x00`: OFF, `0x01`: ON) | — | — |

---

### Command `0xE5 0x5A` — Write

| Byte Index | Description | Formula | Unit |
| :--- | :--- | :--- | :--- |
| **`[2]`** | Heater Control (`0x00`: OFF, `0x01`: ON) | — | — |

---

### Additional Notes
* **Application:** `BmsMonitor-V2.4.5` (Engineering model Tab) — admin password: `20211115`
* **Framing for `0xE0` (CADC), `0xE1` (Cur-Limit Module), & `0xE2` (SC Speed Up):**
  * **Read Status Request / Response:** Request sends `[1] = 0xA5`, `[2] = 0x5A`; Response echoes `[1] = 0xA5`, `[2] = 0x5A`, `[3] = Status` (`0x00`: Disabled, `0x01`: Enabled).
  * **Enable/Disable Request / Response:** Request sends `[1] = 0x5A`, `[2] = 0xA5`, `[3] = Status` (`0x00`: Disable, `0x01`: Enable); Response returns `[1] = 0xA5`, `[2] = 0x5A`, `[3] = Requested status` (`0x00` or `0x01`).
