# Testing & Verification Log

This document records **only actually observed and verified results**. Untested items are explicitly marked **`NOT VERIFIED`**.

## 1. Confirmed / Observed Tests

| Area | Test / Observation | Result | Evidence |
|---|---|---|---|
| **ESP32-CAM Boot & PSRAM** | Serial Monitor output during camera startup | `PSRAM detected!`, `Camera initialized successfully!`, `CAMERA IS READY` | User-reported Serial Monitor log |
| **ESP32-CAM Wi-Fi & Servers** | Wi-Fi STA connection & HTTP servers | Connected (approx. `-36` to `-50 dBm`), port `80` web UI & port `81` `/stream` active | Verified live via `curl` & TCP checks |
| **Direct MJPEG Stream (`50.0.0.40:81/stream`)** | Open stream directly in Chrome | Live `160 × 120` MJPEG video displayed | [`assets/dashboard_screenshots/esp32cam_direct_stream.png`](../assets/dashboard_screenshots/esp32cam_direct_stream.png) |
| **Direct MJPEG Throughput Check** | `curl` 6-second sample from `50.0.0.40:81/stream` | `HTTP/1.1 200 OK`, `multipart/x-mixed-replace;boundary=frame`, `102,711 bytes` in `6s` | Observed in shell test |
| **RC DRIVE Dashboard Live Stream** | Open `http://localhost:8080` connected to `50.0.0.40:81/stream` | Live `160 × 120` video shown; `CAM ONLINE`, `WI-FI OK`, `MOTOR Awaiting` | [`assets/dashboard_screenshots/rc_drive_live_stream.png`](../assets/dashboard_screenshots/rc_drive_live_stream.png) |
| **RC DRIVE Camera Unit Tests** | Node unit tests for `CameraStreamController` (`dashboard/js/camera.js`) | `8 / 8` assertions passed (initial attach, duplicate retry guard, `naturalWidth > 0` detection, error → `OFFLINE` + `5s` backoff retry, retry enters `CONNECTING`, dynamic IP update + `150ms` reattach, double-click guard, HTTPS mixed-content error) | Executed via `node` |
| **Dashboard JS Syntax & DOM IDs** | `node --check` on all 7 JS modules & DOM ID audit | All passed; 66 unique `getElementById` bindings verified against `index.html` | Executed via `node` & PowerShell |
| **Bluetooth Motor Firmware** | `RC_CAR` control design & pin map | Code reviewed; GPIO `25, 26, 27, 18, 19, 23` verified in both sketches | Static source inspection |

## 2. Earlier Bench Test Note (DHCP IP Change)

During an earlier router session, the ESP32-CAM was observed on `192.168.0.107` and later `192.168.0.104` (~21.3 FPS, 64 JPEG frames / 102,127 bytes in ~3s at `160×120`). On the mobile hotspot session, it received `50.0.0.40`. This confirms why IP configuration must remain dynamic and user-editable.

## 3. Items NOT Yet Verified / Pending Hardware Testing

| Item | Status | Notes |
|---|---|---|
| **Buck converter powering ESP32-CAM** | **UNVERIFIED / TO BE TESTED** | Camera tests used the USB programmer board (`ESP32-CAM-MB`). Measure `5.0 V` regulated output before connecting. |
| **Battery / Power supply specs & runtime** | **NOT VERIFIED** | Chemistry, voltage, capacity (`mAh`), and full-load brownout margin not yet documented. |
| **DC motor specs & stall current** | **NOT VERIFIED** | Count, rated voltage, and load current not specified in source code. |
| **Field driving test (outdoor / uneven ground)** | **NOT VERIFIED** | Combined range test of Bluetooth + Wi-Fi on battery power not yet logged. |
| **Embedded `esp32_camera.ino` webpage reconnect/fullscreen in browser** | **NOT VERIFIED** | Only the direct `:81/stream` URL and RC DRIVE dashboard have screenshot evidence here. |
| **Alternate Wi-Fi HTTP motor firmware (`wifi_motor_controller.ino`)** | **NOT VERIFIED** | Prototype preserved for future integration; not tested against physical motors in this repo. |
| **Arduino IDE recompile of redacted `esp32_camera.ino`** | **NOT VERIFIED** | Missing quote on `ssid` line was fixed while redacting credentials; re-verify compilation in Arduino IDE after inserting local credentials. |
