# Motor Control Documentation

## Primary Firmware — Bluetooth Classic (`motor_controller.ino`)

**Path:** [`firmware/esp32_motor_controller/motor_controller.ino`](../firmware/esp32_motor_controller/motor_controller.ino)  
**Bluetooth Device Name:** `RC_CAR`

### Motor Channel Assignment

- **Channel A (Steering Motor — `OUT1` / `OUT2`):** `ENA = GPIO 25`, `IN1 = GPIO 26`, `IN2 = GPIO 27` (`steeringSpeed = 200`)
- **Channel B (Drive Motors — `OUT3` / `OUT4`):** `IN3 = GPIO 18`, `IN4 = GPIO 19`, `ENB = GPIO 23` (`driveSpeed` default `255`)
- **PWM Configuration:** `1000 Hz`, `8-bit` resolution (`0–255`) via `ledcAttach()`.

### Command Mapping

| Character | Action | Drive Motors (Ch B) | Steering Motor (Ch A) |
|---|---|---|---|
| `F` | Forward | Forward (`driveSpeed`) | Stop |
| `B` | Backward | Backward (`driveSpeed`) | Stop |
| `L` | Left | Stop | Left (`steeringSpeed = 200`) |
| `R` | Right | Stop | Right (`steeringSpeed = 200`) |
| `G` | Forward + Left | Forward (`driveSpeed`) | Left (`200`) |
| `I` | Forward + Right | Forward (`driveSpeed`) | Right (`200`) |
| `H` | Backward + Left | Backward (`driveSpeed`) | Left (`200`) |
| `J` | Backward + Right | Backward (`driveSpeed`) | Right (`200`) |
| `S` | Stop | Stop (`0`) | Stop (`0`) |
| `1` | Low Speed | Sets `driveSpeed = 100` & re-applies current command | Unchanged (`200`) |
| `3` | Medium Speed | Sets `driveSpeed = 180` & re-applies current command | Unchanged (`200`) |
| `9` | High Speed | Sets `driveSpeed = 255` & re-applies current command | Unchanged (`200`) |

### Safety & Behavior Notes

- Whitespace (`\n`, `\r`, `' '`) received over Bluetooth is ignored.
- On boot, `stopAll()` runs immediately before starting Bluetooth.
- If `SerialBT.begin("RC_CAR")` fails, the firmware prints `Bluetooth Failed!` and halts.
- **No watchdog/disconnect timeout:** Unlike the alternate Wi-Fi sketch, `motor_controller.ino` holds the last command until `'S'` is sent. Always ensure a clean stop button is configured in your Bluetooth RC app.

---

## Alternate Firmware — Wi-Fi HTTP (`wifi_motor_controller.ino`)

**Path:** [`firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino`](../firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino)  
*(Preserved as an experimental prototype — not the primary Bluetooth firmware.)*

| Endpoint | Accepted Values | Behavior |
|---|---|---|
| `GET /` | — | Serves basic HTML RC Car dashboard from `PROGMEM` |
| `GET /cmd?c=<cmd>` | `F, B, L, R, I, G, H, J, S` | Executes movement command and resets `lastCommandTime` |
| `GET /speed?v=<pwm>` | `100, 180, 255` | Updates `driveSpeed` and re-applies if currently moving |

- **Automatic Safety Stop:** If no command arrives within `700 ms` (`safetyTimeout`), `loop()` automatically calls `executeCommand('S')`.
- **Cross-Origin Note:** To control this sketch from the standalone `dashboard/` served on `localhost:8080`, add `server.sendHeader("Access-Control-Allow-Origin", "*");` before sending HTTP responses.
