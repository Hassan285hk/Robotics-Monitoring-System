# Dashboard Directory

This repository includes two browser-based camera monitoring interfaces, both built with zero external framework dependencies (HTML, CSS, and vanilla JavaScript):

| Interface | Path | Served From | Purpose |
|---|---|---|---|
| **RC DRIVE Dashboard** | [`index.html`](index.html), `js/`, `styles/` | Local PC/laptop HTTP server (e.g. `http://localhost:8080`) | Orange-and-black control dashboard displaying the live ESP32-CAM MJPEG feed (`http://<CAMERA_IP>:81/stream`) with configurable camera IP, reconnect/fullscreen controls, and future-ready ESP32-WROOM HTTP drive controls (**currently in Preview Mode**) |
| **Embedded ESP32-CAM Page** | [`embedded_camera_page/index.html`](embedded_camera_page/index.html) | Standalone reference copy (no CDNs) | Zero-dependency single-file monitoring UI designed to be embedded into `INDEX_HTML` inside the ESP32-CAM firmware if desired |

> **Note:** The ESP32-CAM firmware (`firmware/esp32_camera/esp32_camera.ino`) already embeds its own live monitoring dashboard in `INDEX_HTML` and serves it directly at `http://<ESP32_IP>/` (port `80`).

## Running the RC DRIVE Dashboard Locally

ES modules require HTTP rather than opening `index.html` via `file://`:

```bash
cd dashboard
python -m http.server 8080
```

Open `http://localhost:8080` in Chrome or another modern browser.

## Default Camera Configuration

Centralized in [`js/config.js`](js/config.js):

- **Default IP:** `50.0.0.40` (example hotspot IP — change it anytime via the inline **Camera IP** bar or the **Settings** gear icon)
- **Stream Port:** `81`
- **Stream Endpoint:** `/stream` (`http://50.0.0.40:81/stream`)
- **Camera Model / Sensor:** AI Thinker ESP32-CAM / OV2640 (`160 × 120`, 4:3)
- **Auto-Reconnect:** Enabled (`5s → 10s → 15s` backoff, guarded against overlapping retries)

## Important Notes

- **Motor Controls Are in Preview Mode:** The primary working motor controller firmware uses **Bluetooth Classic (`RC_CAR`)**, not HTTP. Therefore, the RC DRIVE web dashboard honestly displays `MOTOR CONTROLLER — AWAITING CONNECTION` and does **not** drive real motors unless you later flash the alternate Wi-Fi HTTP firmware and configure its base URL in **Settings**.
- **Single-Client Stream:** The ESP32-CAM `stream_handler()` runs a blocking loop per request; close duplicate browser tabs viewing `:81/stream` if the dashboard stays offline or times out.
- **HTTP vs HTTPS:** Open the dashboard over **HTTP** (not HTTPS) so browsers do not block the `http://<CAMERA_IP>:81/stream` MJPEG feed as mixed content.
- **CORS:** If you later connect the alternate Wi-Fi HTTP motor firmware (`wifi_motor_controller.ino`) from `http://localhost:8080`, add `server.sendHeader("Access-Control-Allow-Origin", "*");` before HTTP responses in that sketch.

## Screenshots

- Real RC DRIVE dashboard with live stream: [`assets/dashboard_screenshots/rc_drive_live_stream.png`](../assets/dashboard_screenshots/rc_drive_live_stream.png)
- Direct browser stream capture (`50.0.0.40:81/stream`): [`assets/dashboard_screenshots/esp32cam_direct_stream.png`](../assets/dashboard_screenshots/esp32cam_direct_stream.png)
