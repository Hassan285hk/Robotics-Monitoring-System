# Working Principle

## 1. Motor Control Flow (`motor_controller.ino`)

1. On boot, `setup()` initializes `Serial` at `115200` baud, configures `IN1`–`IN4` as outputs, attaches `1000 Hz`, `8-bit` PWM to `ENA` (`GPIO 25`) and `ENB` (`GPIO 23`) via `ledcAttach()`, calls `stopAll()`, and starts Bluetooth Classic with device name `RC_CAR`.
2. In `loop()`, each incoming character from `SerialBT.available()` is read (ignoring `\n`, `\r`, and spaces).
3. Speed characters update `driveSpeed` and immediately re-run `executeCommand(currentCommand)`:
   - `'9'` → `driveSpeed = 255` (High)
   - `'3'` → `driveSpeed = 180` (Medium)
   - `'1'` → `driveSpeed = 100` (Low)
4. Movement characters call `executeCommand(cmd)`, toggling the L298N direction inputs (`IN1`–`IN4`) and PWM duty cycles (`ENA`, `ENB`) for `F`, `B`, `L`, `R`, `I`, `G`, `H`, `J`, and `S`.

> **Note:** In the primary Bluetooth firmware, `steeringSpeed` remains fixed at `200`, and there is **no automatic timeout stop** — the operator must send `'S'` to stop (unlike the alternate Wi-Fi sketch which stops automatically after `700 ms`).

## 2. Camera Streaming Flow (`esp32_camera.ino`)

1. On boot, `setup()` initializes the OV2640 sensor using the AI Thinker GPIO pin mapping at `XCLK = 20 MHz`, `PIXFORMAT_JPEG`, `FRAMESIZE_QQVGA` (`160 × 120`), and `jpeg_quality = 25`.
2. If `psramFound()` returns true, it switches to `CAMERA_FB_IN_PSRAM`, allocates **2 frame buffers** (`fb_count = 2`), and enables `CAMERA_GRAB_LATEST` to minimize latency during motion.
3. The board connects to Wi-Fi in `WIFI_STA` mode with Wi-Fi power saving disabled (`WiFi.setSleep(false)`) for consistent streaming.
4. Two `esp_http_server` instances are started:
   - **Port `80` (`camera_httpd`):** Serves `INDEX_HTML` from `PROGMEM` at `/` with `Cache-Control: no-store`.
   - **Port `81` (`stream_httpd`, `ctrl_port = 32769`):** Serves `multipart/x-mixed-replace;boundary=frame` at `/stream` by continuously capturing JPEG frame buffers (`esp_camera_fb_get()`), sending boundary + JPEG header + buffer chunks, and returning each buffer (`esp_camera_fb_return(fb)`).
5. The browser renders the MJPEG stream directly in an HTML `<img>` element pointing to `http://<ESP32_IP>:81/stream`.

## 3. RC DRIVE Dashboard Flow (`dashboard/`)

- Loads the real MJPEG stream via `<img>` (default `50.0.0.40:81/stream`, dynamically configurable via inline bar or Settings modal, persisted in `localStorage`).
- Tracks genuine stream state (`CONNECTING` → `ONLINE` / `OFFLINE`) using `load` and `naturalWidth > 0` checks (needed because Chromium does not always fire `load` promptly for MJPEG).
- Schedules guarded auto-reconnect backoff (`5s → 10s → 15s`) after failures while preventing duplicate concurrent retries.
- Keeps motor control buttons strictly in **Preview Mode** unless an ESP32-WROOM HTTP endpoint is configured and reachable.
