/**
 * RC DRIVE — Central Configuration & Hardware Mapping
 * All hardware endpoints, command codes, and safety timings live here.
 */

export const DEFAULT_CONFIG = Object.freeze({
  camera: {
    ip: '50.0.0.40',
    streamPort: 81,
    streamPath: '/stream',
    model: 'AI Thinker ESP32-CAM',
    sensor: 'OV2640',
    defaultResolution: '160 × 120',
    connectTimeoutMs: 20000,
    autoReconnect: true,
    autoReconnectDelayMs: 5000,
    maxAutoReconnectDelayMs: 15000,
  },
  motor: {
    // Intentionally empty until ESP32-WROOM is integrated and configured by the user.
    // Example once deployed: "http://192.168.0.108"
    baseUrl: '',
    cmdPath: '/cmd',
    speedPath: '/speed',
    // 'code' sends /cmd?c=1|3|9 (matches project command spec)
    // 'pwm'  sends /speed?v=100|180|255 (matches camera/camera.ino)
    speedProtocol: 'code',
    healthPath: '/',
    requestTimeoutMs: 1800,
    keepAliveIntervalMs: 250,
    safetyStopRetries: 2,
  },
});

/**
 * Future ESP32-WROOM movement command map.
 */
export const MOVEMENT_COMMANDS = Object.freeze({
  F: { code: 'F', label: 'Forward', shortLabel: 'FWD', axis: 'drive', vector: [0, 1] },
  B: { code: 'B', label: 'Backward', shortLabel: 'REV', axis: 'drive', vector: [0, -1] },
  L: { code: 'L', label: 'Left', shortLabel: 'LEFT', axis: 'steer', vector: [-1, 0] },
  R: { code: 'R', label: 'Right', shortLabel: 'RIGHT', axis: 'steer', vector: [1, 0] },
  G: { code: 'G', label: 'Forward + Left', shortLabel: 'FWD-L', axis: 'diag', vector: [-1, 1] },
  I: { code: 'I', label: 'Forward + Right', shortLabel: 'FWD-R', axis: 'diag', vector: [1, 1] },
  H: { code: 'H', label: 'Backward + Left', shortLabel: 'REV-L', axis: 'diag', vector: [-1, -1] },
  J: { code: 'J', label: 'Backward + Right', shortLabel: 'REV-R', axis: 'diag', vector: [1, -1] },
  S: { code: 'S', label: 'Stop', shortLabel: 'STOP', axis: 'stop', vector: [0, 0] },
});

/**
 * Selectable speed presets (PWM 0–255 + single-character command code).
 */
export const SPEED_MODES = Object.freeze([
  { id: 'low', code: '1', label: 'LOW', pwm: 100, percent: 39 },
  { id: 'medium', code: '3', label: 'MEDIUM', pwm: 180, percent: 71 },
  { id: 'high', code: '9', label: 'HIGH', pwm: 255, percent: 100 },
]);

export const DEFAULT_SPEED_ID = 'medium';

export function buildCameraStreamUrl(cameraConfig) {
  const raw = (cameraConfig?.ip || '').trim();
  if (!raw) return '';

  // Allow pasting either a bare IP/host or a full http:// URL
  if (/^https?:\/\//i.test(raw)) {
    try {
      const parsed = new URL(raw);
      if (!parsed.pathname || parsed.pathname === '/') {
        parsed.pathname = cameraConfig.streamPath || '/stream';
      }
      if (!parsed.port && cameraConfig.streamPort) {
        parsed.port = String(cameraConfig.streamPort);
      }
      return parsed.toString();
    } catch {
      return '';
    }
  }

  const host = raw.replace(/\/+$/, '');
  const hasPort = /:\d+$/.test(host);
  const portPart = hasPort ? '' : `:${cameraConfig.streamPort || 81}`;
  const pathPart = cameraConfig.streamPath || '/stream';
  return `http://${host}${portPart}${pathPart}`;
}

export function normalizeBaseUrl(raw) {
  const trimmed = (raw || '').trim();
  if (!trimmed) return '';
  const withScheme = /^https?:\/\//i.test(trimmed) ? trimmed : `http://${trimmed}`;
  try {
    const parsed = new URL(withScheme);
    return parsed.origin;
  } catch {
    return '';
  }
}

export function getSpeedById(id) {
  return SPEED_MODES.find((mode) => mode.id === id) || SPEED_MODES[1];
}
