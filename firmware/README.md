# Firmware Directory

This repository contains **two separate ESP32 boards** with independent firmware sketches, plus one alternate Wi-Fi motor controller sketch preserved from earlier experimentation.

| Sketch Path | Target Board | Communication | Status | Purpose |
|---|---|---|---|---|
| [`esp32_motor_controller/motor_controller.ino`](esp32_motor_controller/motor_controller.ino) | ESP32-WROOM | Bluetooth Classic (`RC_CAR`) | Primary / Confirmed | Drives L298N steering (Channel A) and drive motors (Channel B) |
| [`esp32_camera/esp32_camera.ino`](esp32_camera/esp32_camera.ino) | AI Thinker ESP32-CAM | Wi-Fi STA (Ports `80` & `81`) | Primary / Confirmed | Streams OV2640 MJPEG video (`160×120`) and hosts the built-in monitoring webpage |
| [`esp32_motor_controller_wifi_alt/wifi_motor_controller.ino`](esp32_motor_controller_wifi_alt/wifi_motor_controller.ino) | ESP32-WROOM | Wi-Fi HTTP (Port `80`) | Alternate / Not Primary | Prototype Wi-Fi HTTP motor controller (`GET /cmd?c=...`, `GET /speed?v=...`) with 700 ms safety timeout |

## Security & Credentials Note

- Wi-Fi credentials in `esp32_camera.ino` and `wifi_motor_controller.ino` have been replaced with placeholders (`YOUR_WIFI_SSID` and `YOUR_WIFI_PASSWORD`).
- Never commit real Wi-Fi SSIDs, passwords, or tokens to Git.
- A missing opening quotation mark on the `ssid` line of the original camera sketch was also fixed in `esp32_camera/esp32_camera.ino` so it compiles cleanly in Arduino IDE.
- No modifications were made to camera GPIO pins, OV2640 setup, frame-buffer logic, HTTP ports, Bluetooth command mappings, or motor pin assignments.

## Upload Quick Reference

See the step-by-step guides:
- [Software Setup](../documentation/software_setup.md)
- [Camera Setup](../documentation/camera_setup.md)
- [Motor Control](../documentation/motor_control.md)
