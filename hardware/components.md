# Hardware Components

Every component listed below is confirmed from the project source code, presentation (`assets/presentation/Agri_Safety_Robot.pptx`), or user-reported test setup. Ratings that are not specified in the codebase or verified on hardware are explicitly marked **`TBD / Unverified`** — no values are guessed.

| # | Component | Purpose | Operating / Supply Voltage | Relevant Pins | Role in System | Verification Status |
|---|---|---|---|---|---|---|
| 1 | **ESP32-WROOM** Dev Board | Main motor controller | Logic: `3.3 V` (board-regulated); input via USB / VIN (`TBD`) | `GPIO 25, 26, 27, 18, 19, 23`, `GND` | Receives Bluetooth Classic commands (`RC_CAR`) and outputs PWM + direction signals to L298N | Signal mapping & firmware confirmed |
| 2 | **AI Thinker ESP32-CAM** | Dedicated wireless camera board | `5 V` pin (module logic `3.3 V`) | `5V`, `GND`, internal DVP camera pins (`GPIO 0, 5, 18, 19, 21, 22, 23, 25, 26, 27, 32, 34, 35, 36, 39`) | Connects to Wi-Fi, runs web dashboard on port `80`, and streams MJPEG video on port `81` | Confirmed working over USB programmer board |
| 3 | **OV2640 Camera Module** | Image sensor on ESP32-CAM | Powered by ESP32-CAM onboard regulators | Ribbon (DVP) interface | Captures QQVGA (`160 × 120`) JPEG frames (quality `25`) | Confirmed working |
| 4 | **L298N Dual H-Bridge Motor Driver** | Motor direction & speed driver | Logic: `5 V`; Motor supply (`VMS`): `TBD` (must match motors) | `ENA, IN1, IN2, IN3, IN4, ENB, OUT1–OUT4, GND, VMS` | Channel A drives steering motor; Channel B drives drive motors via 1000 Hz 8-bit PWM | Pin mapping confirmed in firmware |
| 5 | **DC Steering Motor** | Front wheel left/right steering | `TBD` (not specified in source) | L298N `OUT1`, `OUT2` (Channel A) | Executes `L` / `R` and diagonal steering at default PWM `200` | Channel assignment confirmed in firmware |
| 6 | **DC Drive Motors** | Forward/backward propulsion | `TBD` (count & voltage not specified in source) | L298N `OUT3`, `OUT4` (Channel B) | Executes `F` / `B` and diagonal movement at default PWM `255` (`100` / `180` / `255`) | Channel assignment confirmed in firmware |
| 7 | **ESP32-CAM USB Programmer Board** | Flashing & test power | USB `5 V` | Board header (`5V`, `GND`, UART) | Confirmed power and serial flashing interface during camera tests | Confirmed working |
| 8 | **Buck Converter** | Step-down voltage regulator | Exact model, input range, and current rating: **`TBD`** | `IN+`, `IN-`, `OUT+`, `OUT-` | Planned regulated `5 V` supply for ESP32-CAM (and potentially logic rails) | **UNVERIFIED / TO BE TESTED** |
| 9 | **Power Supply / Battery** | Mobile robot power source | Chemistry, voltage, and capacity (`mAh`): **`TBD`** | `+`, `-` (`GND`) | Powers motor driver and onboard electronics | **UNVERIFIED / TO BE TESTED** |

---

Wiring diagrams and pin-to-pin tables: [`diagrams/README.md`](diagrams/README.md).

## Important Hardware Notes

1. **Two Physically Separate ESP32 Boards:** The ESP32-WROOM motor controller and the AI Thinker ESP32-CAM are completely independent boards. They share no wired GPIO links — motor control runs over Bluetooth Classic (`RC_CAR`) and camera streaming runs over Wi-Fi.
2. **Same GPIO Numbers Do Not Conflict:** Both boards use GPIO numbers `18, 19, 23, 25, 26, 27`, which is completely fine because they are separate microcontrollers.
3. **Buck Converter Warning:** Powering the ESP32-CAM from the buck converter has **not yet been verified**. Always measure the buck converter output voltage with a multimeter and confirm it is regulated to `5.0 V` with sufficient peak current before connecting it to the ESP32-CAM `5V` pin.
4. **Details Still Needed Before Finalizing BOM:**
   - Exact battery type, nominal voltage, and capacity (`mAh`).
   - Exact DC motor count, voltage rating, and stall current.
   - Exact buck converter module model and current rating.
   - Whether the ESP32-WROOM is powered via USB or the buck converter in field operation.
   - L298N `5V` jumper state (onboard regulator enabled vs external `5V`).
