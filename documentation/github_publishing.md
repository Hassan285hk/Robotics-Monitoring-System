# GitHub Publishing Instructions

This repository is prepared locally in `ROBOTICS-MONITORING-SYSTEM/`. **Nothing has been pushed to GitHub yet.**

## Suggested GitHub Repository Metadata

- **Repository Name:** `robotics-monitoring-system`
- **Description:**
  `ESP32-based agricultural safety & field-monitoring RC robot with Bluetooth motor control (L298N) and live Wi-Fi OV2640 MJPEG camera streaming.`
- **Suggested Topics:**
  `esp32` · `esp32-cam` · `ov2640` · `robotics` · `iot` · `l298n` · `mjpeg-stream` · `bluetooth` · `arduino` · `agriculture-technology` · `remote-control-car` · `embedded-cpp`

## Pre-Push Review Checklist

Before publishing:
1. Open [`README.md`](../README.md) and replace the contributor placeholder under Section 21 with real team names / GitHub handles.
2. Confirm you are happy with the [MIT License](../LICENSE) (or swap it if your team/university requires a different license).
3. Double-check no Wi-Fi passwords or private hotspot names appear anywhere in tracked files.
4. Review the four rendered diagrams in `hardware/diagrams/` (see its `README.md`).

## First Commit & Push Steps

Run inside `d:\7th semester\IOT\Project code\ROBOTICS-MONITORING-SYSTEM`:

```powershell
# 1. Initialize Git repository
git init -b main

# 2. Check files to be staged (confirm .gitignore excludes build/temp/secret files)
git status

# 3. Stage all files
git add .

# 4. Create the initial commit
git commit -m "feat: initial repository structure, firmware, dashboard, and hardware docs"

# 5. Create an empty repository on GitHub (without README/LICENSE/.gitignore),
#    then link and push:
git remote add origin https://github.com/<YOUR_USERNAME>/robotics-monitoring-system.git
git push -u origin main
```

*(Optional)* After testing the buck converter and confirming battery/motor specifications, update `hardware/components.md`, `hardware/diagrams/tools/generate_diagrams.py` (switch the buck path from dashed to solid, then run `render_png.py`), and `documentation/testing.md`.
