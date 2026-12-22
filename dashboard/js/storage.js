/**
 * RC DRIVE — Local Preferences Storage
 * Persists camera IP, motor controller base URL, and speed protocol safely.
 */

import { DEFAULT_CONFIG, DEFAULT_SPEED_ID } from './config.js';

const STORAGE_KEY = 'rc_drive_settings_v3';

export function loadSettings() {
  const fallback = {
    cameraIp: DEFAULT_CONFIG.camera.ip,
    cameraPort: DEFAULT_CONFIG.camera.streamPort,
    cameraAutoReconnect: DEFAULT_CONFIG.camera.autoReconnect,
    motorBaseUrl: DEFAULT_CONFIG.motor.baseUrl,
    speedProtocol: DEFAULT_CONFIG.motor.speedProtocol,
    speedId: DEFAULT_SPEED_ID,
  };

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return {
      cameraIp: typeof parsed.cameraIp === 'string' && parsed.cameraIp.trim()
        ? parsed.cameraIp.trim()
        : fallback.cameraIp,
      cameraPort: Number.isInteger(Number(parsed.cameraPort)) && Number(parsed.cameraPort) > 0
        ? Number(parsed.cameraPort)
        : fallback.cameraPort,
      cameraAutoReconnect: Boolean(parsed.cameraAutoReconnect),
      motorBaseUrl: typeof parsed.motorBaseUrl === 'string' ? parsed.motorBaseUrl.trim() : '',
      speedProtocol: parsed.speedProtocol === 'pwm' ? 'pwm' : 'code',
      speedId: ['low', 'medium', 'high'].includes(parsed.speedId) ? parsed.speedId : fallback.speedId,
    };
  } catch {
    return fallback;
  }
}

export function saveSettings(partial) {
  const next = { ...loadSettings(), ...partial };
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  } catch {
    // Ignore storage quota or privacy-mode errors
  }
  return next;
}

export function resetSettings() {
  try {
    window.localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Ignore storage errors
  }
  return loadSettings();
}
