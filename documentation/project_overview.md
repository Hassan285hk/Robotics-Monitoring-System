# Project Overview

## Summary

The **Robotics Monitoring System** (Agricultural Safety & Smart Field Scout Robot, `AGRI-BOT`) is a university Robotics & IoT prototype engineered to let an operator inspect agricultural fields remotely before physically entering them.

It combines:
1. A **Bluetooth-controlled wheeled chassis** powered by an **ESP32-WROOM** and **L298N** dual H-bridge driver.
2. A **Wi-Fi live camera subsystem** powered by a separate **AI Thinker ESP32-CAM** with an **OV2640** sensor streaming QQVGA (`160 × 120`) MJPEG video.

## Problem Statement

Manual agricultural field inspection exposes workers to:
- Dangerous animals (such as snakes or wildlife) concealed in vegetation.
- Hidden terrain hazards or debris.
- Hard-to-reach or distant rows.

## Proposed Solution: Look Before You Enter

1. **Drive:** Steer the robot remotely over Bluetooth (`RC_CAR`).
2. **See:** Watch the live ESP32-CAM video feed over Wi-Fi in a web browser.
3. **Assess:** Visually inspect for animals or visible hazards.
4. **Decide:** Determine whether and how to enter the area safely.

## Actual Scope & Limitations

- **Implemented:** Manual Bluetooth motor control, PWM speed control, Wi-Fi MJPEG video streaming (ports `80` and `81`), embedded monitoring page, and the standalone RC DRIVE dashboard (`dashboard/`).
- **Limitations:** Low resolution (`160 × 120`), wireless range bounded by Bluetooth Classic and Wi-Fi, manual operation only, no automatic obstacle avoidance, and no AI hazard/wildlife detection.
- **Safety Disclaimer:** The camera assists human judgment; it does **not** detect threats automatically or guarantee an area is safe.
