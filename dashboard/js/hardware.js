/**
 * RC DRIVE — ESP32-WROOM Hardware Communication Layer
 *
 * Strictly separates motor controller networking from UI components.
 * When no motor controller base URL is configured (or the controller is unreachable),
 * the module stays in PREVIEW mode and never fabricates successful hardware execution.
 *
 * Expected ESP32-WROOM HTTP Endpoints (configurable in config.js / Settings):
 *   Movement:  GET <baseUrl>/cmd?c=F|B|L|R|I|G|H|J|S
 *   Speed:     GET <baseUrl>/cmd?c=1|3|9           (speedProtocol: 'code')
 *          OR  GET <baseUrl>/speed?v=100|180|255   (speedProtocol: 'pwm', matches camera.ino)
 *   Health:    GET <baseUrl>/
 */

import {
  DEFAULT_CONFIG,
  MOVEMENT_COMMANDS,
  SPEED_MODES,
  normalizeBaseUrl,
} from './config.js';

export class MotorControllerClient {
  constructor(options = {}) {
    this.baseUrl = normalizeBaseUrl(options.baseUrl || '');
    this.speedProtocol = options.speedProtocol === 'pwm' ? 'pwm' : 'code';
    this.cmdPath = options.cmdPath || DEFAULT_CONFIG.motor.cmdPath;
    this.speedPath = options.speedPath || DEFAULT_CONFIG.motor.speedPath;
    this.healthPath = options.healthPath || DEFAULT_CONFIG.motor.healthPath;
    this.requestTimeoutMs = options.requestTimeoutMs || DEFAULT_CONFIG.motor.requestTimeoutMs;
    this.onChange = typeof options.onChange === 'function' ? options.onChange : () => {};

    // Honest state model: 'unconfigured' | 'checking' | 'connected' | 'unreachable'
    this.connectionState = this.baseUrl ? 'unreachable' : 'unconfigured';
    this.lastError = null;
    this.lastLatencyMs = null;
    this.lastPacket = null;
    this.lastCheckedAt = null;
    this.lastSentAt = null;
    this.currentCommand = 'S';
    this.currentSpeedId = options.speedId || 'medium';
    this.activeAbort = null;
  }

  get isHardwareMode() {
    return Boolean(this.baseUrl) && this.connectionState === 'connected';
  }

  get modeLabel() {
    return this.isHardwareMode ? 'HARDWARE LIVE' : 'PREVIEW MODE';
  }

  getSnapshot() {
    return {
      baseUrl: this.baseUrl,
      speedProtocol: this.speedProtocol,
      connectionState: this.connectionState,
      isHardwareMode: this.isHardwareMode,
      modeLabel: this.modeLabel,
      currentCommand: this.currentCommand,
      currentSpeedId: this.currentSpeedId,
      lastError: this.lastError,
      lastLatencyMs: this.lastLatencyMs,
      lastPacket: this.lastPacket,
      lastCheckedAt: this.lastCheckedAt,
      lastSentAt: this.lastSentAt,
    };
  }

  emit() {
    this.onChange(this.getSnapshot());
  }

  configure({ baseUrl, speedProtocol }) {
    const normalized = normalizeBaseUrl(baseUrl);
    const changedUrl = normalized !== this.baseUrl;
    this.baseUrl = normalized;
    if (speedProtocol === 'pwm' || speedProtocol === 'code') {
      this.speedProtocol = speedProtocol;
    }

    if (!this.baseUrl) {
      this.connectionState = 'unconfigured';
      this.lastError = null;
      this.lastLatencyMs = null;
      this.emit();
      return;
    }

    if (changedUrl) {
      this.connectionState = 'unreachable';
      this.lastError = 'Not yet verified';
      this.emit();
    } else {
      this.emit();
    }
  }

  /**
   * Probes the configured ESP32-WROOM base URL to confirm real reachability.
   * Uses CORS-safe fetch with timeout; never marks connected if unconfigured or failing.
   */
  async checkConnection() {
    if (!this.baseUrl) {
      this.connectionState = 'unconfigured';
      this.lastError = null;
      this.lastLatencyMs = null;
      this.lastCheckedAt = new Date();
      this.emit();
      return { ok: false, reason: 'unconfigured' };
    }

    this.connectionState = 'checking';
    this.lastError = null;
    this.emit();

    const started = performance.now();
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), this.requestTimeoutMs);

    try {
      const url = `${this.baseUrl}${this.healthPath}`;
      const response = await fetch(url, {
        method: 'GET',
        cache: 'no-store',
        signal: controller.signal,
      });

      const elapsed = Math.round(performance.now() - started);
      this.lastCheckedAt = new Date();

      if (!response.ok) {
        this.connectionState = 'unreachable';
        this.lastError = `HTTP ${response.status}`;
        this.lastLatencyMs = null;
        this.emit();
        return { ok: false, reason: this.lastError };
      }

      this.connectionState = 'connected';
      this.lastLatencyMs = elapsed;
      this.lastError = null;
      this.emit();
      return { ok: true, latencyMs: elapsed };
    } catch (error) {
      this.lastCheckedAt = new Date();
      this.connectionState = 'unreachable';
      this.lastLatencyMs = null;
      this.lastError = error?.name === 'AbortError'
        ? 'Request timed out'
        : 'Controller unreachable (check IP, Wi-Fi, or CORS)';
      this.emit();
      return { ok: false, reason: this.lastError };
    } finally {
      window.clearTimeout(timer);
    }
  }

  /**
   * Sends a movement command ('F','B','L','R','I','G','H','J','S').
   * Returns { dispatched: boolean, mode: 'hardware' | 'preview', ok: boolean, url: string | null }
   */
  async sendCommand(rawCode, { isEmergency = false } = {}) {
    const code = String(rawCode || 'S').toUpperCase();
    if (!MOVEMENT_COMMANDS[code]) {
      return { dispatched: false, mode: 'preview', ok: false, error: `Unknown command: ${code}` };
    }

    this.currentCommand = code;
    this.lastSentAt = new Date();

    const previewPath = `${this.cmdPath}?c=${encodeURIComponent(code)}`;

    if (!this.isHardwareMode) {
      this.lastPacket = {
        type: 'command',
        code,
        path: previewPath,
        dispatched: false,
        emergency: isEmergency,
        timestamp: this.lastSentAt,
      };
      this.emit();
      return {
        dispatched: false,
        mode: 'preview',
        ok: true,
        url: this.baseUrl ? `${this.baseUrl}${previewPath}` : null,
      };
    }

    const url = `${this.baseUrl}${previewPath}`;
    const result = await this._request(url, { priority: isEmergency });

    this.lastPacket = {
      type: 'command',
      code,
      path: previewPath,
      dispatched: true,
      ok: result.ok,
      emergency: isEmergency,
      error: result.error || null,
      timestamp: this.lastSentAt,
    };
    this.emit();

    return {
      dispatched: true,
      mode: 'hardware',
      ok: result.ok,
      url,
      error: result.error || null,
    };
  }

  /**
   * Updates the selected speed mode and forwards it to hardware if connected.
   */
  async sendSpeed(speedId) {
    const mode = SPEED_MODES.find((item) => item.id === speedId);
    if (!mode) {
      return { dispatched: false, mode: 'preview', ok: false, error: `Unknown speed: ${speedId}` };
    }

    this.currentSpeedId = mode.id;
    this.lastSentAt = new Date();

    const path = this.speedProtocol === 'pwm'
      ? `${this.speedPath}?v=${encodeURIComponent(mode.pwm)}`
      : `${this.cmdPath}?c=${encodeURIComponent(mode.code)}`;

    if (!this.isHardwareMode) {
      this.lastPacket = {
        type: 'speed',
        code: this.speedProtocol === 'pwm' ? String(mode.pwm) : mode.code,
        pwm: mode.pwm,
        path,
        dispatched: false,
        timestamp: this.lastSentAt,
      };
      this.emit();
      return {
        dispatched: false,
        mode: 'preview',
        ok: true,
        url: this.baseUrl ? `${this.baseUrl}${path}` : null,
      };
    }

    const url = `${this.baseUrl}${path}`;
    const result = await this._request(url);

    this.lastPacket = {
      type: 'speed',
      code: this.speedProtocol === 'pwm' ? String(mode.pwm) : mode.code,
      pwm: mode.pwm,
      path,
      dispatched: true,
      ok: result.ok,
      error: result.error || null,
      timestamp: this.lastSentAt,
    };
    this.emit();

    return {
      dispatched: true,
      mode: 'hardware',
      ok: result.ok,
      url,
      error: result.error || null,
    };
  }

  /**
   * Immediate emergency stop. Sends stop command cleanly with retry when connected.
   */
  async emergencyStop() {
    if (this.activeAbort) {
      this.activeAbort.abort();
      this.activeAbort = null;
    }

    const first = await this.sendCommand('S', { isEmergency: true });
    if (first.dispatched && !first.ok) {
      // One fast retry for safety if the first packet failed
      await this.sendCommand('S', { isEmergency: true });
    }
    return first;
  }

  async _request(url, { priority = false } = {}) {
    if (!priority && this.activeAbort) {
      this.activeAbort.abort();
    }

    const controller = new AbortController();
    if (!priority) {
      this.activeAbort = controller;
    }

    const started = performance.now();
    const timer = window.setTimeout(() => controller.abort(), this.requestTimeoutMs);

    try {
      const response = await fetch(url, {
        method: 'GET',
        cache: 'no-store',
        signal: controller.signal,
      });

      this.lastLatencyMs = Math.round(performance.now() - started);

      if (!response.ok) {
        return { ok: false, error: `HTTP ${response.status}` };
      }

      this.lastError = null;
      return { ok: true };
    } catch (error) {
      if (error?.name === 'AbortError' && !priority) {
        // Superseded by a newer command or timed out
        return { ok: false, error: 'Timeout' };
      }
      this.connectionState = 'unreachable';
      this.lastLatencyMs = null;
      this.lastError = 'Connection lost during command';
      return { ok: false, error: this.lastError };
    } finally {
      window.clearTimeout(timer);
      if (this.activeAbort === controller) {
        this.activeAbort = null;
      }
    }
  }
}
