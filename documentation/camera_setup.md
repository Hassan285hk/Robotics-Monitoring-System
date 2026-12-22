# Camera Setup Guide (AI Thinker ESP32-CAM)

## Confirmed Working Configuration

Extracted directly from [`firmware/esp32_camera/esp32_camera.ino`](../firmware/esp32_camera/esp32_camera.ino):

| Parameter | Value |
|---|---|
| Board | AI Thinker ESP32-CAM |
| Camera Sensor | OV2640 |
| Resolution | `FRAMESIZE_QQVGA` (`160 × 120`, 4:3) |
| Pixel Format | `PIXFORMAT_JPEG` |
| JPEG Quality | `25` |
| XCLK Frequency | `20,000,000 Hz` (`20 MHz`) |
| Frame Buffers | `2` in PSRAM (`CAMERA_FB_IN_PSRAM`) when PSRAM is detected; `1` in DRAM fallback |
| Grab Mode | `CAMERA_GRAB_LATEST` (PSRAM) / `CAMERA_GRAB_WHEN_EMPTY` (fallback) |
| Wi-Fi Mode | `WIFI_STA` with `WiFi.setSleep(false)` |
| Web Server Port | `80` (`/` serves embedded `INDEX_HTML` monitoring UI) |
| Stream Server Port | `81` (`ctrl_port = 32769`, `/stream` serves `multipart/x-mixed-replace;boundary=frame`) |
| Reported Signal Strength | Approximately `-36` to `-50 dBm` |
| Example IP (Hotspot) | `50.0.0.40` *(DHCP — may change on reconnect)* |

## Endpoints

- **Built-in Camera Dashboard:** `http://50.0.0.40` (general: `http://<ESP32_IP>/`)
- **Direct MJPEG Live Stream:** `http://50.0.0.40:81/stream` (general: `http://<ESP32_IP>:81/stream`)

> **Dynamic IP Notice:** The IP address `50.0.0.40` is assigned by the hotspot/router DHCP server and can change after reboots or reconnects (for example, earlier bench tests assigned `192.168.0.104` and `192.168.0.107`). Always read the current IP from Serial Monitor.

## Flashing & Credential Setup

1. Open `firmware/esp32_camera/esp32_camera.ino`.
2. Replace the redacted placeholders with your local Wi-Fi network credentials:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
   *(Never commit real Wi-Fi credentials to GitHub.)*
3. Upload to the **AI Thinker ESP32-CAM** via the USB programmer board at `115200` baud.
4. Confirm expected Serial Monitor output (`115200` baud):
   ```text
   Starting ESP32-CAM...
   PSRAM detected!
   Initializing camera...
   Camera initialized successfully!
   Wi-Fi connected!
   Signal strength: -42
   Web server started on port 80
   Stream server started on port 81
   CAMERA IS READY
   Camera Page: http://50.0.0.40
   Live Stream: http://50.0.0.40:81/stream
   ```

## Viewing the Stream

- **Option 1 (On-device):** Open `http://<ESP32_IP>/` directly in a browser on the same Wi-Fi network.
- **Option 2 (RC DRIVE dashboard):** Serve `dashboard/` over HTTP (`python -m http.server 8080`), open `http://localhost:8080`, enter the current IP in the **Camera IP** bar, and click **Apply IP**.

## Known Code Detail in Embedded `INDEX_HTML`

In the original `esp32_camera.ino` embedded webpage, the script checks `camera.onload` / `camera.onerror` and marks the initial UI elements `ONLINE` / `CONNECTED` before confirming frames arrive, and appends `?t=<timestamp>` on reconnect. It also serves `/stream` via a blocking `while (true)` loop per client, so only **one active browser tab** should view `:81/stream` at a time.
