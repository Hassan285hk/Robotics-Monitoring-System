# Hardware Diagrams — Robotics Monitoring System

Four engineering diagrams for the documentation, report and presentation, plus a wiring reference for assembly. Each one comes as an **editable SVG** (vector, grouped into named layers) and a **PNG at 3508 × 2480 px (A4 landscape, 300 DPI)**.

| Fig. | Diagram | SVG | PNG |
|---|---|---|---|
| 1 | ESP32-WROOM Motor Controller Circuit | [`motor_controller_circuit.svg`](motor_controller_circuit.svg) | [`motor_controller_circuit.png`](motor_controller_circuit.png) |
| 2 | AI Thinker ESP32-CAM Circuit | [`esp32_camera_circuit.svg`](esp32_camera_circuit.svg) | [`esp32_camera_circuit.png`](esp32_camera_circuit.png) |
| 3 | Complete Hardware Wiring Diagram | [`complete_hardware_wiring.svg`](complete_hardware_wiring.svg) | [`complete_hardware_wiring.png`](complete_hardware_wiring.png) |
| 4 | System Communication Architecture | [`system_communication_architecture.svg`](system_communication_architecture.svg) | [`system_communication_architecture.png`](system_communication_architecture.png) |

**Sources.** Every connection was checked against:
- [`firmware/esp32_motor_controller/motor_controller.ino`](../../firmware/esp32_motor_controller/motor_controller.ino)
- [`firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino`](../../firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino)
- [`firmware/esp32_camera/esp32_camera.ino`](../../firmware/esp32_camera/esp32_camera.ino)
- [`hardware/components.md`](../components.md)
- [`hardware/pin_configuration.md`](../pin_configuration.md)
- [`documentation/hardware_setup.md`](../../documentation/hardware_setup.md)

Anything not confirmed by those sources is drawn **dashed** and labelled **UNVERIFIED**.

---

## Drawing conventions (same on every diagram)

| Style | Meaning |
|---|---|
| Red solid | Positive power (+) |
| Black solid | Ground (GND) |
| Blue solid | Control signal (ESP32 GPIO → L298N) |
| Orange solid | Motor output (L298N → motor) |
| Green **dotted** with arrow + Bluetooth/Wi-Fi icon | Wireless link. This is a logical connection, **not a wire** |
| Purple thick arrow (Fig. 4) | Video data flow |
| Grey thick (Fig. 2) | Internal OV2640 ↔ ESP32 bus (onboard traces) |
| **Dashed** (any colour) | **UNVERIFIED** connection. Verify or test before wiring |
| Filled dot | Junction (wires are connected) |
| Semicircle bridge | Wires cross but are **not** connected |
| Hatched red callout | Unverified-hardware warning |

---

## Figure 1 — ESP32-WROOM Motor Controller Circuit

![Figure 1 — ESP32-WROOM Motor Controller Circuit](motor_controller_circuit.png)

Shows the ESP32-WROOM DevKit driving the L298N dual H-bridge with six GPIO lines. **Channel A** (`ENA`, `IN1`, `IN2` → `OUT1`/`OUT2`) drives the **steering motor (M1)**. **Channel B** (`IN3`, `IN4`, `ENB` → `OUT3`/`OUT4`) drives the **drive motor(s) (M2)**.

- `ENA` and `ENB` carry 1 kHz, 8-bit PWM (`ledcAttach(pin, 1000, 8)`).
- Drive speed is `100` / `180` / `255` (Bluetooth commands `1` / `3` / `9`). Steering speed is fixed at `200`.
- The phone is shown as a logical endpoint. **Bluetooth Classic SPP, device name `RC_CAR`**, is a dotted wireless link, not a wire.
- The ENA/ENB jumper caps are shown removed, as the docs require for PWM. The **5V-EN jumper** state is marked UNVERIFIED.
- The motor supply → `VMS`, battery − → `GND`, and the ESP32's on-robot power source are dashed (UNVERIFIED).

## Figure 2 — AI Thinker ESP32-CAM Circuit

![Figure 2 — AI Thinker ESP32-CAM Circuit](esp32_camera_circuit.png)

Shows the ESP32-CAM as its own board with the integrated **OV2640** (FPC ribbon).

- **Confirmed power path:** ESP32-CAM-MB USB programmer → `5V` / `GND` (solid lines).
- **Buck converter path:** battery → buck `IN+`/`IN−`, and buck `OUT+`/`OUT−` → ESP32-CAM `5V`/`GND`. This path is drawn **dashed** and labelled **UNVERIFIED – TEST BEFORE USE**.
- The right-hand table lists all 16 internal camera pin assignments taken from `esp32_camera.ino`. These are onboard traces, so no user wiring is needed.
- Wi-Fi (STA mode) to the router/hotspot and on to the browser: the page on port `80` and MJPEG on `:81/stream` (160×120, JPEG quality 25).
- Header pins are drawn in the standard AI Thinker order. Only `5V` and `GND` are used; the rest are greyed out.

## Figure 3 — Complete Hardware Wiring Diagram

![Figure 3 — Complete Hardware Wiring Diagram](complete_hardware_wiring.png)

Shows both subsystems on one sheet as **two separate panels**. **No wire is drawn between the ESP32-WROOM and the ESP32-CAM**, because none exists in the project.

- Subsystem A uses Bluetooth Classic. Subsystem B uses Wi-Fi.
- The grounding note states that the two subsystem grounds are joined only if one battery feeds both the L298N and the buck converter. That configuration is **UNVERIFIED**.

## Figure 4 — System Communication Architecture

![Figure 4 — System Communication Architecture](system_communication_architecture.png)

A block diagram with two lanes:

- **Path 1, control:** user → phone serial RC app → *Bluetooth SPP* → ESP32-WROOM → 6 GPIO → L298N → DC motors. Motor power and ESP32 power feed in from below.
- **Path 2, video:** OV2640 → (internal DVP) → ESP32-CAM → *Wi-Fi* → router/hotspot → *Wi-Fi/LAN* → web dashboard → user. Camera power comes from the ESP32-CAM-MB (confirmed) or the buck converter (UNVERIFIED).

**Alternate HTTP path (grey dashed).** The web dashboard (`dashboard/js/hardware.js`) sends motor commands **only over HTTP** (`GET /cmd?c=…`, `/speed?v=…`). It has **no Bluetooth link** to the primary `motor_controller.ino` firmware. Its drive pad would work only with `wifi_motor_controller.ino`, which has not yet been paired, so the path is drawn dashed and labelled *NOT PAIRED / UNVERIFIED*.

---

## Pin-to-pin wiring tables

The **Verification** column uses these labels:
- **Firmware:** the connection is defined in source code.
- **Documented:** the connection is stated in the hardware docs.
- **Confirmed:** the connection was tested and works.
- **UNVERIFIED:** do not rely on it until you have tested it.

### A. ESP32-WROOM ↔ L298N (control signals)

| Component | Component Pin | Connected To | Wire/Signal Type | Voltage/Notes | Verification |
|---|---|---|---|---|---|
| ESP32-WROOM | `GPIO25` | L298N `ENA` | Control — PWM (blue) | 3.3 V logic; 1000 Hz, 8-bit; steering duty `200` | Firmware (`#define ENA 25`) |
| ESP32-WROOM | `GPIO26` | L298N `IN1` | Control — digital (blue) | 3.3 V logic; direction A1 | Firmware (`#define IN1 26`) |
| ESP32-WROOM | `GPIO27` | L298N `IN2` | Control — digital (blue) | 3.3 V logic; direction A2 | Firmware (`#define IN2 27`) |
| ESP32-WROOM | `GPIO18` | L298N `IN3` | Control — digital (blue) | 3.3 V logic; direction B1 | Firmware (`#define IN3 18`) |
| ESP32-WROOM | `GPIO19` | L298N `IN4` | Control — digital (blue) | 3.3 V logic; direction B2 | Firmware (`#define IN4 19`) |
| ESP32-WROOM | `GPIO23` | L298N `ENB` | Control — PWM (blue) | 3.3 V logic; 1000 Hz, 8-bit; drive duty `100`/`180`/`255` | Firmware (`#define ENB 23`) |
| ESP32-WROOM | `GND` | L298N `GND` | Ground (black) | Common logic reference | Documented (mandatory) |

The same six GPIO definitions appear in both `motor_controller.ino` and `wifi_motor_controller.ino`.

### B. L298N ↔ DC motors and motor power

| Component | Component Pin | Connected To | Wire/Signal Type | Voltage/Notes | Verification |
|---|---|---|---|---|---|
| L298N | `OUT1` / `OUT2` | M1 steering motor terminals | Motor output (orange) | Channel A. Which lead goes to OUT1 is not documented; swap leads if steering is reversed | Documented (channel); polarity UNVERIFIED |
| L298N | `OUT3` / `OUT4` | M2 drive motor(s) terminals | Motor output (orange) | Channel B. Motor count not documented | Documented (channel); count and parallel wiring UNVERIFIED |
| L298N | `ENA` jumper | Removed | Jumper | Lets GPIO25 PWM control speed | Documented |
| L298N | `ENB` jumper | Removed | Jumper | Lets GPIO23 PWM control speed | Documented |
| L298N | `5V-EN` jumper | — | Jumper | Decides whether `+5V` is a regulator output or a 5 V input | **UNVERIFIED** |
| L298N | `+5V` | No verified connection | — | Not used in any documented wiring | **UNVERIFIED** |
| Motor supply | `+` | L298N `VMS` | Power (red, dashed) | Voltage, chemistry and capacity TBD; must match motor and L298N ratings | **UNVERIFIED – VERIFY BEFORE WIRING** |
| Motor supply | `−` | L298N `GND` | Ground (black, dashed) | — | **UNVERIFIED – VERIFY BEFORE WIRING** |
| ESP32-WROOM | USB | PC / USB 5 V source | Power (red) | Bench testing and flashing; on-robot supply TBD | Bench use implied by flashing; field supply **UNVERIFIED** |

### C. ESP32-CAM power

| Component | Component Pin | Connected To | Wire/Signal Type | Voltage/Notes | Verification |
|---|---|---|---|---|---|
| ESP32-CAM-MB | `5V` | ESP32-CAM `5V` | Power (red) | USB 5 V; the CAM plugs onto the MB headers | **Confirmed working** |
| ESP32-CAM-MB | `GND` | ESP32-CAM `GND` | Ground (black) | — | **Confirmed working** |
| Buck input supply | `+` / `−` | Buck `IN+` / `IN−` | Power / ground (dashed) | Source and voltage TBD; possibly the motor battery | **UNVERIFIED – TEST BEFORE USE** |
| Buck converter | `OUT+` | ESP32-CAM `5V` | Power (red, dashed) | Set and measure **5.0 V** before connecting; model and current rating TBD | **UNVERIFIED – TEST BEFORE USE** |
| Buck converter | `OUT−` | ESP32-CAM `GND` | Ground (black, dashed) | — | **UNVERIFIED – TEST BEFORE USE** |

### D. ESP32-CAM ↔ OV2640 (internal; reference only, no user wiring)

| Signal (firmware macro) | ESP32-CAM GPIO | Function | Verification |
|---|---|---|---|
| `PWDN_GPIO_NUM` | 32 | Camera power-down | Firmware |
| `RESET_GPIO_NUM` | −1 | Not connected (software reset) | Firmware |
| `XCLK_GPIO_NUM` | 0 | Master clock (20 MHz) | Firmware |
| `SIOD_GPIO_NUM` | 26 | SCCB data (SDA) | Firmware |
| `SIOC_GPIO_NUM` | 27 | SCCB clock (SCL) | Firmware |
| `Y9`…`Y2_GPIO_NUM` | 35, 34, 39, 36, 21, 19, 18, 5 | Data D7…D0 | Firmware |
| `VSYNC_GPIO_NUM` | 25 | Vertical sync | Firmware |
| `HREF_GPIO_NUM` | 23 | Horizontal reference | Firmware |
| `PCLK_GPIO_NUM` | 22 | Pixel clock | Firmware |

GPIO numbers 18, 19, 23, 25, 26 and 27 appear on both boards. They do not conflict, because they belong to two separate microcontrollers.

### E. Wireless links (logical — not wires)

| From | To | Medium | Details | Verification |
|---|---|---|---|---|
| Phone serial RC app | ESP32-WROOM | Bluetooth Classic SPP | Device `RC_CAR`. Commands `F B L R G I H J S`, speed `1`/`3`/`9` | Firmware; reported working |
| ESP32-CAM | Wi-Fi router / hotspot | Wi-Fi 2.4 GHz, STA mode | DHCP IP (test value `50.0.0.40`) | Firmware; confirmed |
| Browser | ESP32-CAM | HTTP over Wi-Fi/LAN | `http://<IP>/` (port 80), `http://<IP>:81/stream` (MJPEG) | Firmware; confirmed (screenshots in `assets/`) |
| Web dashboard drive pad | ESP32-WROOM | HTTP over Wi-Fi | `GET /cmd?c=…`, `/speed?v=…`. Works **only** with `wifi_motor_controller.ino` | **NOT PAIRED / UNVERIFIED** |

---

## Unverified hardware details (check before field use)

1. Battery / motor supply: chemistry, nominal voltage, capacity, and its wiring to L298N `VMS` / `GND`.
2. Buck converter: model, input range, current rating, and the `OUT+`/`OUT−` → ESP32-CAM `5V`/`GND` feed. Measure **5.0 V** first, then watch the Serial Monitor (115200 baud) for brownout resets while the camera streams.
3. Whether the buck converter and the motor share one battery. This decides whether the two subsystem grounds are common.
4. Whether the ESP32-WROOM is powered on the robot by USB, a power bank, or a regulated 5 V rail.
5. L298N `5V-EN` jumper position and the role of the `+5V` terminal.
6. Number of drive motors, how they are wired if there is more than one, motor voltage and stall current, and which motor lead goes to each terminal.
7. ESP32-CAM header order: confirm it against the silkscreen on your board.
8. Use one 5 V source at a time for the ESP32-CAM (either the MB or the buck converter). This is recommended practice; using both together has not been tested.

## Technical observations from the source review

- The **Bluetooth firmware has no command-timeout stop.** If the Bluetooth link drops while the robot is moving, the last command stays active. `wifi_motor_controller.ino` does have a 700 ms safety stop. Adding a similar timeout to `motor_controller.ino` is recommended before field use.
- The **web dashboard cannot drive the robot under the primary firmware**, because it sends HTTP while the firmware listens on Bluetooth (see Fig. 4).
- ESP32 GPIO outputs are 3.3 V and drive the L298N logic inputs directly. No level shifter is documented.

---

## Regenerating the diagrams

The SVGs are produced by a script, so changes stay consistent across all four sheets:

```bash
python hardware/diagrams/tools/generate_diagrams.py        # writes the 4 SVGs
python hardware/diagrams/tools/render_png.py --check        # 300 DPI PNGs + layout check
```

`render_png.py` uses a locally installed Chrome or Edge in headless mode, with no Python packages needed. With `--check` it also reports overlapping labels, wires running through text, labels crossing box borders, and anything outside the frame.

If you edit an SVG by hand (for example in Inkscape, where each diagram is split into layers: Frame, Components, Wires, Wireless links, Legend, Notes, Title block), re-run `render_png.py` to refresh the PNG. Running the generator again will overwrite hand edits.

The earlier dark-theme diagrams in [`../circuit_diagram/`](../circuit_diagram/) are superseded by this set.
