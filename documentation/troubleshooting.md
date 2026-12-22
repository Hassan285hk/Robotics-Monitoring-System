# Troubleshooting Guide

## ESP32-CAM Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| **Stream loads in one Chrome tab, fails in dashboard** | The `stream_handler()` runs a blocking loop per request; ESP32-CAM typically handles only **one active client** on port `81`. | Close duplicate tabs viewing `http://<ESP32_IP>:81/stream`, then click **Reconnect**. |
| **Camera offline / connection timed out** | DHCP assigned a new IP after hotspot/router reconnect. | Read the new IP printed in Serial Monitor (`115200` baud) and update it in the RC DRIVE **Camera IP** bar. |
| **Mixed-content error / video blocked** | Dashboard opened over `https://`, which blocks insecure `http://<ESP32_IP>:81/stream`. | Open the dashboard over **HTTP** (e.g., `http://localhost:8080` or `http://<ESP32_IP>/`). |
| **Chrome prompts for Local Network Access** | Browser security policy restricting `localhost` → LAN device requests. | Click **Allow** on the prompt so the browser can reach `<ESP32_IP>:81`. |
| **`Camera initialization failed: 0x...`** | Loose OV2640 ribbon cable, wrong board selected, or insufficient `5 V` current. | Reseat the ribbon cable, verify **AI Thinker ESP32-CAM** is selected in Arduino IDE, and test with the USB programmer board. |
| **Compile error: missing quote on `ssid` line** | The original workspace copy of `final_camera_code2.ino` was missing the opening quotation mark before the SSID string. | Already fixed (and credentials redacted) in `firmware/esp32_camera/esp32_camera.ino`. |
| **Brownout resets during Wi-Fi streaming** | Unstable power supply (especially if testing a buck converter). | Verify a stable `5.0 V` regulated output with sufficient current before connecting to the `5V` pin. Keep buck-converter testing isolated until verified. |

## Motor Controller Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| **`RC_CAR` does not appear in Bluetooth scan** | Firmware upload failed or board not booted. | Open Serial Monitor (`115200`) and confirm `RC CAR READY` / `Bluetooth: RC_CAR`. |
| **Compile error: `'ledcAttach' was not declared`** | Arduino IDE is using older ESP32 board core `v2.x`. | Update **esp32 by Espressif Systems** to **`v3.x`** in Boards Manager. |
| **Motors do not move or behave erratically** | Missing common ground between ESP32-WROOM and L298N. | Connect ESP32-WROOM `GND` directly to L298N `GND`. |
| **Speed commands `1` / `3` / `9` have no effect** | `ENA` / `ENB` jumper caps still installed on L298N. | Remove both jumper caps so `GPIO 25` and `GPIO 23` deliver PWM. |
| **Steering or drive moves opposite direction** | Motor leads reversed at L298N screw terminals. | Swap the two wires for that channel (`OUT1`/`OUT2` or `OUT3`/`OUT4`). |
| **RC DRIVE web buttons don't move the real car** | Primary motor firmware uses Bluetooth, not HTTP. | Expected behavior — RC DRIVE stays in **Preview Mode** until paired with an HTTP motor controller configured in **Settings**. |
