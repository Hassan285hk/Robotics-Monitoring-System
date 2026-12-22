/**
 * RC DRIVE — Application Bootstrap
 */

import { getSpeedById } from './config.js';
import { loadSettings, saveSettings, resetSettings } from './storage.js';
import { MotorControllerClient } from './hardware.js';
import { CameraStreamController } from './camera.js';
import { VehicleControls } from './controls.js';
import { DashboardUI } from './ui.js';

function init() {
  const settings = loadSettings();
  const ui = new DashboardUI();
  ui.startClock();

  // 1. Hardware communication layer (ESP32-WROOM)
  const motor = new MotorControllerClient({
    baseUrl: settings.motorBaseUrl,
    speedProtocol: settings.speedProtocol,
    speedId: settings.speedId,
    onChange: (snapshot) => ui.renderMotor(snapshot),
  });

  // 2. Live camera stream controller (ESP32-CAM)
  const camera = new CameraStreamController({
    imgElement: document.getElementById('cameraStreamImg'),
    containerElement: document.getElementById('cameraFrame'),
    onStatusChange: (snapshot) => ui.renderCamera(snapshot),
  });

  camera.configure({
    ip: settings.cameraIp,
    streamPort: settings.cameraPort,
    autoReconnect: settings.cameraAutoReconnect,
  });

  // Helper: update speed preset cleanly
  const selectSpeed = (speedId, { silent = false } = {}) => {
    const mode = getSpeedById(speedId);
    saveSettings({ speedId: mode.id });
    motor.sendSpeed(mode.id).then((res) => {
      if (silent) return;
      if (res.dispatched && res.ok) {
        ui.showToast(`Speed set to ${mode.label}`, `PWM ${mode.pwm} sent to controller`, { variant: 'accent' });
      } else if (res.dispatched && !res.ok) {
        ui.showToast('Speed update failed', res.error || 'Motor controller did not respond', { variant: 'alert' });
      } else {
        ui.showToast(`Speed preset: ${mode.label} (${mode.pwm})`, 'Preview mode — applied locally');
      }
    });
  };

  // 3. Tactile directional control pad
  const controls = new VehicleControls({
    padElement: document.getElementById('dpadContainer'),
    motorClient: motor,
    onSpeedSelect: (speedId) => selectSpeed(speedId),
    onEmergencyStop: (result) => {
      if (result.dispatched && result.ok) {
        ui.showToast('Emergency stop sent', 'Stop command (S) acknowledged by ESP32-WROOM', { variant: 'alert' });
      } else if (result.dispatched && !result.ok) {
        ui.showToast('Emergency stop error', 'Controller unreachable — verify power immediately', { variant: 'alert', duration: 4500 });
      } else {
        ui.showToast('Emergency stop engaged', 'All controls cleared (preview mode)', { variant: 'alert' });
      }
    },
  });

  // Speed segmented buttons
  ui.el.speedButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      selectSpeed(btn.dataset.speed);
    });
  });

  // Emergency stop button (fires immediately on pointerdown + click fallback for keyboard)
  ui.el.btnEmergencyStop.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    e.preventDefault();
    controls.triggerEmergencyStop();
  });
  ui.el.btnEmergencyStop.addEventListener('click', (e) => {
    if (e.detail === 0) {
      // Activated via keyboard Enter/Space
      controls.triggerEmergencyStop();
    }
  });

  // Camera action buttons
  const reconnectCamera = () => {
    const started = camera.connect({ force: true });
    if (started) {
      ui.showToast('Reconnecting camera', camera.baseStreamUrl);
    }
  };
  ui.el.cameraReconnectBtn.addEventListener('click', reconnectCamera);
  ui.el.cameraRetryBtn.addEventListener('click', reconnectCamera);
  ui.el.cameraFullscreenBtn.addEventListener('click', () => camera.toggleFullscreen());

  // Inline dynamic camera IP bar (updates central config & localStorage)
  if (ui.el.quickCameraIpForm) {
    ui.el.quickCameraIpForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const nextIp = ui.el.quickCameraIp.value.trim();
      if (!nextIp) {
        ui.showToast('Invalid camera IP', 'Enter an IP address such as 50.0.0.40', { variant: 'alert' });
        return;
      }
      const updated = saveSettings({ cameraIp: nextIp });
      camera.configure({
        ip: updated.cameraIp,
        streamPort: updated.cameraPort,
        autoReconnect: updated.cameraAutoReconnect,
      });
      camera.connect({ force: true });
      ui.showToast('Camera IP updated', camera.baseStreamUrl, { variant: 'accent' });
    });
  }

  // Settings modal events
  document.getElementById('btnOpenSettings').addEventListener('click', () => {
    controls.stop();
    ui.openSettings(loadSettings());
  });
  document.getElementById('btnCloseSettings').addEventListener('click', () => ui.closeSettings());
  document.getElementById('btnCancelSettings').addEventListener('click', () => ui.closeSettings());

  ui.el.settingsModal.addEventListener('click', (e) => {
    if (e.target === ui.el.settingsModal) {
      ui.closeSettings();
    }
  });

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && document.body.classList.contains('modal-open')) {
      ui.closeSettings();
    }
  });

  // Test motor controller connection button inside Settings
  ui.el.btnTestMotor.addEventListener('click', async () => {
    const candidateUrl = ui.el.inputMotorUrl.value.trim();
    const candidateProtocol = ui.el.inputSpeedProtocol.value;
    if (!candidateUrl) {
      ui.setSettingsProbeResult('Enter an ESP32-WROOM IP or URL first (e.g. http://192.168.0.108).', 'neutral');
      return;
    }

    motor.configure({ baseUrl: candidateUrl, speedProtocol: candidateProtocol });
    ui.setSettingsProbeResult('Probing controller...', 'neutral');
    const result = await motor.checkConnection();
    if (result.ok) {
      ui.setSettingsProbeResult(`Connected — responded in ${result.latencyMs} ms`, 'active');
    } else {
      ui.setSettingsProbeResult(`Unreachable: ${result.reason}`, 'alert');
    }
  });

  // Save settings
  ui.el.settingsForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const updated = saveSettings({
      cameraIp: ui.el.inputCameraIp.value.trim() || settings.cameraIp,
      cameraPort: Number(ui.el.inputCameraPort.value) || 81,
      cameraAutoReconnect: ui.el.inputAutoReconnect.checked,
      motorBaseUrl: ui.el.inputMotorUrl.value.trim(),
      speedProtocol: ui.el.inputSpeedProtocol.value === 'pwm' ? 'pwm' : 'code',
    });

    camera.configure({
      ip: updated.cameraIp,
      streamPort: updated.cameraPort,
      autoReconnect: updated.cameraAutoReconnect,
    });
    motor.configure({
      baseUrl: updated.motorBaseUrl,
      speedProtocol: updated.speedProtocol,
    });

    ui.closeSettings();
    camera.connect();

    if (updated.motorBaseUrl) {
      const probe = await motor.checkConnection();
      if (probe.ok) {
        ui.showToast('Settings saved', `Camera & ESP32-WROOM linked (${probe.latencyMs} ms)`, { variant: 'accent' });
      } else {
        ui.showToast('Settings saved', 'Camera reconnecting · Motor controller unreachable');
      }
    } else {
      ui.showToast('Settings saved', `Camera target set to ${camera.baseStreamUrl}`);
    }
  });

  // Reset defaults
  ui.el.btnResetSettings.addEventListener('click', () => {
    const defaults = resetSettings();
    ui.openSettings(defaults);
    ui.setSettingsProbeResult('Defaults restored. Click Save to apply.', 'neutral');
  });

  // Browser online/offline awareness
  window.addEventListener('online', () => ui.updateNetworkStatus());
  window.addEventListener('offline', () => {
    controls.stop();
    ui.updateNetworkStatus();
    ui.showToast('Network disconnected', 'Control link interrupted', { variant: 'alert' });
  });

  // Initial render & real camera connection attempt (attach monitor before first paint so frame is never hidden)
  ui.renderMotor(motor.getSnapshot());
  camera.connect();
  ui.renderCamera(camera.getSnapshot());

  // If the user previously saved a motor controller URL, verify it honestly on load
  if (settings.motorBaseUrl) {
    motor.checkConnection();
  }
}

document.addEventListener('DOMContentLoaded', init);
