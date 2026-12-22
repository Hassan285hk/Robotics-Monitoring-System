# Hardware Setup Guide

Reference diagrams (dashed lines = **UNVERIFIED**; pin-to-pin tables in [`hardware/diagrams/README.md`](../hardware/diagrams/README.md)):
- Fig. 1 — [`motor_controller_circuit.png`](../hardware/diagrams/motor_controller_circuit.png)
- Fig. 2 — [`esp32_camera_circuit.png`](../hardware/diagrams/esp32_camera_circuit.png)
- Fig. 3 — [`complete_hardware_wiring.png`](../hardware/diagrams/complete_hardware_wiring.png)

![Figure 3 — Complete Hardware Wiring Diagram](../hardware/diagrams/complete_hardware_wiring.png)

## 1. Motor Controller Wiring (Confirmed Signal Map)

1. Remove the `ENA` and `ENB` jumper caps from the L298N board so PWM speed control works.
2. Connect the **ESP32-WROOM** signals to the **L298N**:
   - `GPIO 25` → `ENA` (Channel A PWM — steering)
   - `GPIO 26` → `IN1`
   - `GPIO 27` → `IN2`
   - `GPIO 18` → `IN3`
   - `GPIO 19` → `IN4`
   - `GPIO 23` → `ENB` (Channel B PWM — drive)
3. Connect **ESP32-WROOM `GND`** to **L298N `GND`** (common ground is mandatory for clean PWM/direction logic).
4. Connect the **DC steering motor** to L298N `OUT1` / `OUT2` (Channel A).
5. Connect the **DC drive motor(s)** to L298N `OUT3` / `OUT4` (Channel B).
6. Connect motor power to L298N `VMS` / `GND` matching the verified voltage rating of your motors and battery (**exact ratings TBD**).

![Figure 1 — ESP32-WROOM Motor Controller Circuit](../hardware/diagrams/motor_controller_circuit.png)

## 2. ESP32-CAM Setup (Confirmed USB Programmer Path)

![Figure 2 — AI Thinker ESP32-CAM Circuit](../hardware/diagrams/esp32_camera_circuit.png)


1. Ensure the **OV2640 ribbon cable** is seated firmly in the AI Thinker ESP32-CAM connector.
2. Seat the ESP32-CAM onto the **USB programmer board (`ESP32-CAM-MB`)**.
3. Connect to a reliable USB `5 V` source for flashing and bench testing.

## 3. Buck Converter Power Path — UNVERIFIED / TO BE TESTED

> **Do NOT assume this wiring is verified.** Powering the ESP32-CAM directly from the buck converter has **not yet passed testing**.

Before attempting to power the ESP32-CAM from the buck converter:
1. Confirm the exact buck converter model, input voltage range, and output current capability.
2. Connect the battery/power supply **only** to the buck converter `IN+` / `IN-` (with the ESP32-CAM disconnected).
3. Adjust and verify the buck converter output voltage with a multimeter until it reads a stable **`5.0 V`** under no load.
4. Confirm polarity twice, then connect `OUT+` (`5 V`) → ESP32-CAM `5V` and `OUT-` (`GND`) → ESP32-CAM `GND`.
5. Monitor for brownout resets on Serial Monitor (`115200` baud) when Wi-Fi transmits and the camera streams simultaneously.
