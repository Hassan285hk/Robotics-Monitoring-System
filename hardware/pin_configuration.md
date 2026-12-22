# Pin Configuration

All pin assignments below are extracted directly from the actual firmware source files in `firmware/`.

---

## 1. Motor Controller — ESP32-WROOM ↔ L298N

**Source:** [`firmware/esp32_motor_controller/motor_controller.ino`](../firmware/esp32_motor_controller/motor_controller.ino)  
*(Identical GPIO mapping is also used in the alternate Wi-Fi sketch [`wifi_motor_controller.ino`](../firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino).)*

| ESP32-WROOM Pin | L298N Pin | Function | L298N Channel | Controlled Output | PWM / Signal Notes |
|---|---|---|---|---|---|
| `GPIO 25` | `ENA` | Enable / Speed A | Channel A | Steering Motor (`OUT1` / `OUT2`) | `ledcAttach(ENA, 1000, 8)` — 1000 Hz, 8-bit PWM, default `200` |
| `GPIO 26` | `IN1` | Direction A1 | Channel A | Steering Motor (`OUT1` / `OUT2`) | Digital `HIGH` / `LOW` |
| `GPIO 27` | `IN2` | Direction A2 | Channel A | Steering Motor (`OUT1` / `OUT2`) | Digital `HIGH` / `LOW` |
| `GPIO 18` | `IN3` | Direction B1 | Channel B | Drive Motors (`OUT3` / `OUT4`) | Digital `HIGH` / `LOW` |
| `GPIO 19` | `IN4` | Direction B2 | Channel B | Drive Motors (`OUT3` / `OUT4`) | Digital `HIGH` / `LOW` |
| `GPIO 23` | `ENB` | Enable / Speed B | Channel B | Drive Motors (`OUT3` / `OUT4`) | `ledcAttach(ENB, 1000, 8)` — 1000 Hz, 8-bit PWM, default `255` |
| `GND` | `GND` | Common Ground | Shared | Logic Reference | Electrically required so PWM/direction signals share a reference |

> **Hardware Tip:** Remove the physical jumpers on `ENA` and `ENB` on the L298N board so `GPIO 25` and `GPIO 23` can control speed via PWM.

### Channel Logic Truth Table (From Source Code)

| Command | Action | `IN1` | `IN2` | `ENA` | `IN3` | `IN4` | `ENB` |
|---|---|---|---|---|---|---|---|
| `F` | Forward | `LOW` | `LOW` | `0` | `HIGH` | `LOW` | `driveSpeed` |
| `B` | Backward | `LOW` | `LOW` | `0` | `LOW` | `HIGH` | `driveSpeed` |
| `L` | Steer Left | `HIGH` | `LOW` | `steeringSpeed` | `LOW` | `LOW` | `0` |
| `R` | Steer Right | `LOW` | `HIGH` | `steeringSpeed` | `LOW` | `LOW` | `0` |
| `G` | Forward + Left | `HIGH` | `LOW` | `steeringSpeed` | `HIGH` | `LOW` | `driveSpeed` |
| `I` | Forward + Right | `LOW` | `HIGH` | `steeringSpeed` | `HIGH` | `LOW` | `driveSpeed` |
| `H` | Backward + Left | `HIGH` | `LOW` | `steeringSpeed` | `LOW` | `HIGH` | `driveSpeed` |
| `J` | Backward + Right | `LOW` | `HIGH` | `steeringSpeed` | `LOW` | `HIGH` | `driveSpeed` |
| `S` | Stop All | `LOW` | `LOW` | `0` | `LOW` | `LOW` | `0` |

### Speed Commands (Bluetooth & Alternate Wi-Fi)

| Command | `driveSpeed` (8-bit PWM) | Notes |
|---|---|---|
| `1` | `100` | Low speed (~39% duty cycle) |
| `3` | `180` | Medium speed (~71% duty cycle) |
| `9` | `255` | High speed (100% duty cycle — boot default) |

*Steering speed (`steeringSpeed`) is fixed at `200` (~78% duty cycle) in both motor controller sketches.*

---

## 2. Camera Board — AI Thinker ESP32-CAM ↔ OV2640

**Source:** [`firmware/esp32_camera/esp32_camera.ino`](../firmware/esp32_camera/esp32_camera.ino)

These are **onboard internal traces** between the ESP32 chip and the OV2640 camera connector — no manual jumper wiring is required for the camera ribbon.

| Signal Macro | ESP32-CAM GPIO | Description |
|---|---|---|
| `PWDN_GPIO_NUM` | `32` | Camera power-down control |
| `RESET_GPIO_NUM` | `-1` | Not connected / software reset |
| `XCLK_GPIO_NUM` | `0` | External master clock (`20 MHz`) |
| `SIOD_GPIO_NUM` | `26` | SCCB (I²C-like) data line (`SDA`) |
| `SIOC_GPIO_NUM` | `27` | SCCB (I²C-like) clock line (`SCL`) |
| `Y9_GPIO_NUM` | `35` | Camera data bit `D7` |
| `Y8_GPIO_NUM` | `34` | Camera data bit `D6` |
| `Y7_GPIO_NUM` | `39` | Camera data bit `D5` |
| `Y6_GPIO_NUM` | `36` | Camera data bit `D4` |
| `Y5_GPIO_NUM` | `21` | Camera data bit `D3` |
| `Y4_GPIO_NUM` | `19` | Camera data bit `D2` |
| `Y3_GPIO_NUM` | `18` | Camera data bit `D1` |
| `Y2_GPIO_NUM` | `5` | Camera data bit `D0` |
| `VSYNC_GPIO_NUM` | `25` | Vertical sync |
| `HREF_GPIO_NUM` | `23` | Horizontal reference |
| `PCLK_GPIO_NUM` | `22` | Pixel clock |

### External ESP32-CAM Pins

| Pin | Purpose | Status |
|---|---|---|
| `5V` | Regulated `5 V` DC power input | Confirmed via USB programmer board; **buck-converter feed UNVERIFIED** |
| `GND` | Power & signal ground | Confirmed via USB programmer board; **common field ground UNVERIFIED** |

---

## 3. Power Distribution Summary

| Path | From | To | Status |
|---|---|---|---|
| Camera test power | USB Programmer Board (`ESP32-CAM-MB`) | ESP32-CAM header (`5V`, `GND`) | **Confirmed working** |
| Camera field power | Power Supply → Buck Converter (`OUT+`, `OUT-`) | ESP32-CAM (`5V`, `GND`) | **UNVERIFIED / TO BE TESTED** |
| Motor power | Battery / Power Supply | L298N (`VMS`, `GND`) | **Voltage & rating TBD** |
| Controller power | USB or regulated `5 V` | ESP32-WROOM | **Exact field source TBD** |
| Ground reference | ESP32-WROOM `GND` | L298N `GND` | **Electrically required** |

Visual diagrams (300 DPI PNG, editable SVG). Full pin-to-pin wiring tables: [`diagrams/README.md`](diagrams/README.md)
- Fig. 1 — [`diagrams/motor_controller_circuit.png`](diagrams/motor_controller_circuit.png) (editable: [`.svg`](diagrams/motor_controller_circuit.svg))
- Fig. 2 — [`diagrams/esp32_camera_circuit.png`](diagrams/esp32_camera_circuit.png) (editable: [`.svg`](diagrams/esp32_camera_circuit.svg))
- Fig. 3 — [`diagrams/complete_hardware_wiring.png`](diagrams/complete_hardware_wiring.png) (editable: [`.svg`](diagrams/complete_hardware_wiring.svg))
- Fig. 4 — [`diagrams/system_communication_architecture.png`](diagrams/system_communication_architecture.png) (editable: [`.svg`](diagrams/system_communication_architecture.svg))

![Figure 1 — ESP32-WROOM Motor Controller Circuit](diagrams/motor_controller_circuit.png)
