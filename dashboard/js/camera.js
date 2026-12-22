/**
 * RC DRIVE — ESP32-CAM Live MJPEG Stream Controller
 * Handles real MJPEG stream attachment, honest ONLINE / CONNECTING / OFFLINE states,
 * Chromium naturalWidth frame detection, guarded auto-reconnection with backoff,
 * dynamic IP updates, mixed-content detection, and fullscreen toggling.
 */

import { DEFAULT_CONFIG, buildCameraStreamUrl } from './config.js';

export class CameraStreamController {
  constructor({ imgElement, containerElement, onStatusChange }) {
    this.img = imgElement;
    this.container = containerElement;
    this.onStatusChange = typeof onStatusChange === 'function' ? onStatusChange : () => {};

    this.ip = DEFAULT_CONFIG.camera.ip;
    this.streamPort = DEFAULT_CONFIG.camera.streamPort;
    this.streamPath = DEFAULT_CONFIG.camera.streamPath;
    this.connectTimeoutMs = DEFAULT_CONFIG.camera.connectTimeoutMs;
    this.autoReconnect = DEFAULT_CONFIG.camera.autoReconnect;
    this.autoReconnectDelayMs = DEFAULT_CONFIG.camera.autoReconnectDelayMs;
    this.maxAutoReconnectDelayMs = DEFAULT_CONFIG.camera.maxAutoReconnectDelayMs || 15000;

    // 'idle' | 'connecting' | 'connected' | 'error'
    this.state = 'idle';
    this.errorMessage = null;
    this.connectedAt = null;
    this.lastAttemptAt = null;
    this.nextRetryAt = null;
    this.retryCount = 0;

    this._timeoutTimer = null;
    this._reconnectTimer = null;
    this._framePollTimer = null;
    this._reattachTimer = null;
    this._activeToken = 0;
    this._isReattaching = false;

    this._bindEvents();
  }

  get baseStreamUrl() {
    return buildCameraStreamUrl({
      ip: this.ip,
      streamPort: this.streamPort,
      streamPath: this.streamPath,
    });
  }

  getSnapshot() {
    return {
      state: this.state,
      ip: this.ip,
      port: this.streamPort,
      streamUrl: this.baseStreamUrl,
      model: DEFAULT_CONFIG.camera.model,
      sensor: DEFAULT_CONFIG.camera.sensor,
      autoReconnect: this.autoReconnect,
      errorMessage: this.errorMessage,
      connectedAt: this.connectedAt,
      lastAttemptAt: this.lastAttemptAt,
      nextRetryAt: this.nextRetryAt,
      retryCount: this.retryCount,
      resolution: this.img.naturalWidth > 0 && this.img.naturalHeight > 0
        ? `${this.img.naturalWidth} × ${this.img.naturalHeight}`
        : null,
      isFullscreen: document.fullscreenElement === this.container,
    };
  }

  emit() {
    this.onStatusChange(this.getSnapshot());
  }

  _bindEvents() {
    this.img.addEventListener('load', () => {
      if (this.state !== 'connecting') return;
      this._markConnected();
    });

    this.img.addEventListener('error', () => {
      // Ignore synthetic errors caused when src is cleared intentionally
      if (!this.img.getAttribute('src')) return;
      if (this.state !== 'connecting' && this.state !== 'connected') return;
      this._handleFailure(
        'Stream unavailable. Close any other tab viewing this stream (ESP32-CAM usually allows one active client) and verify both devices share the same hotspot/Wi-Fi.'
      );
    });

    document.addEventListener('fullscreenchange', () => {
      this.emit();
    });
  }

  _markConnected() {
    this._clearTimers();
    this._isReattaching = false;
    this.state = 'connected';
    this.errorMessage = null;
    this.connectedAt = new Date();
    this.nextRetryAt = null;
    this.retryCount = 0;
    this.emit();
  }

  _startFrameMonitor(token) {
    // Chromium does not always fire 'load' promptly for multipart/x-mixed-replace MJPEG streams.
    // Poll naturalWidth strictly while connecting and stop immediately once the first frame decodes.
    this._framePollTimer = window.setInterval(() => {
      if (token !== this._activeToken || this.state !== 'connecting') {
        if (this._framePollTimer) {
          window.clearInterval(this._framePollTimer);
          this._framePollTimer = null;
        }
        return;
      }
      if (this.img.naturalWidth > 0) {
        this._markConnected();
      }
    }, 250);

    this._timeoutTimer = window.setTimeout(() => {
      if (token !== this._activeToken || this.state !== 'connecting') return;
      if (this.img.naturalWidth > 0) {
        this._markConnected();
        return;
      }
      this._handleFailure(
        'Timed out waiting for MJPEG frames from ' +
        this.baseStreamUrl +
        '. Confirm the ESP32-CAM is powered on, close duplicate stream tabs, and allow Local Network Access if Chrome prompts.'
      );
    }, this.connectTimeoutMs);
  }

  configure({ ip, streamPort, autoReconnect }) {
    if (typeof ip === 'string' && ip.trim()) {
      this.ip = ip.trim();
    }
    if (Number.isInteger(Number(streamPort)) && Number(streamPort) > 0) {
      this.streamPort = Number(streamPort);
    }
    if (typeof autoReconnect === 'boolean') {
      this.autoReconnect = autoReconnect;
      if (!autoReconnect && this._reconnectTimer) {
        window.clearTimeout(this._reconnectTimer);
        this._reconnectTimer = null;
        this.nextRetryAt = null;
      }
    }
    this.emit();
  }

  connect({ isRetry = false, force = false } = {}) {
    const targetUrl = this.baseStreamUrl;

    if (!targetUrl) {
      this._clearTimers();
      this._isReattaching = false;
      this.state = 'error';
      this.errorMessage = 'Invalid ESP32-CAM IP address';
      this.connectedAt = null;
      this.nextRetryAt = null;
      this.emit();
      return false;
    }

    // Explicitly surface HTTPS -> HTTP mixed-content blocking instead of silently failing
    if (window.location?.protocol === 'https:' && /^http:\/\//i.test(targetUrl)) {
      this._clearTimers();
      this._isReattaching = false;
      this.state = 'error';
      this.errorMessage =
        'Mixed content blocked: this dashboard is served over HTTPS and cannot load an insecure HTTP camera stream directly. Open the dashboard over HTTP (e.g. http://localhost:8080).';
      this.connectedAt = null;
      this.nextRetryAt = null;
      this.emit();
      return false;
    }

    // Prevent overlapping auto-retries or stacked reattach calls
    if (isRetry && (this.state === 'connecting' || this.state === 'connected' || this._isReattaching)) {
      return false;
    }
    if (force && this._isReattaching) {
      return false;
    }

    const currentSrcAttr = this.img.getAttribute('src');
    const sameSrcAlreadySet = currentSrcAttr === targetUrl;

    // Never recreate or reload the active <img> stream unless explicitly requested or retrying after error
    if (!force && !isRetry && sameSrcAlreadySet && (this.state === 'connected' || this.state === 'connecting')) {
      return false;
    }

    this._clearTimers();
    this._activeToken += 1;
    const token = this._activeToken;

    if (isRetry) {
      this.retryCount += 1;
    } else {
      this.retryCount = 0;
    }

    // Show CONNECTING immediately (never show OFFLINE while a reconnect is in progress)
    this.state = 'connecting';
    this.errorMessage = null;
    this.connectedAt = null;
    this.nextRetryAt = null;
    this.lastAttemptAt = new Date();
    this.emit();

    // If HTML already attached the exact stream URL on initial load, keep that socket open
    if (!force && !isRetry && sameSrcAlreadySet) {
      if (this.img.naturalWidth > 0) {
        this._markConnected();
        return true;
      }
      this._startFrameMonitor(token);
      return true;
    }

    if (this.img.hasAttribute('src')) {
      // Release previous single-client MJPEG socket cleanly before reconnecting
      this._isReattaching = true;
      this.img.removeAttribute('src');
      this._reattachTimer = window.setTimeout(() => {
        if (token !== this._activeToken) return;
        this._isReattaching = false;
        this.img.src = targetUrl;
        this._startFrameMonitor(token);
      }, 150);
    } else {
      this.img.src = targetUrl;
      this._startFrameMonitor(token);
    }

    return true;
  }

  disconnect() {
    this._clearTimers();
    this._isReattaching = false;
    this._activeToken += 1;
    this.img.removeAttribute('src');
    this.state = 'idle';
    this.errorMessage = null;
    this.connectedAt = null;
    this.nextRetryAt = null;
    this.emit();
  }

  async toggleFullscreen() {
    try {
      if (document.fullscreenElement === this.container) {
        await document.exitFullscreen();
      } else if (this.container.requestFullscreen) {
        await this.container.requestFullscreen();
      } else if (this.container.webkitRequestFullscreen) {
        this.container.webkitRequestFullscreen();
      }
    } catch {
      // Fullscreen may be blocked by browser permissions
    }
    this.emit();
  }

  _handleFailure(message) {
    this._clearTimers();
    this._isReattaching = false;
    this._activeToken += 1;
    this.img.removeAttribute('src');
    this.state = 'error';
    this.errorMessage = message;
    this.connectedAt = null;

    if (this.autoReconnect) {
      // Gentle backoff (5s -> 10s -> 15s max) to avoid flooding the ESP32-CAM
      const delayMs = Math.min(
        this.autoReconnectDelayMs * Math.max(1, Math.min(this.retryCount + 1, 3)),
        this.maxAutoReconnectDelayMs
      );
      this.nextRetryAt = new Date(Date.now() + delayMs);
      this.emit();

      this._reconnectTimer = window.setTimeout(() => {
        this._reconnectTimer = null;
        if (this.state === 'error' && this.autoReconnect) {
          this.connect({ isRetry: true });
        }
      }, delayMs);
    } else {
      this.nextRetryAt = null;
      this.emit();
    }
  }

  _clearTimers() {
    if (this._timeoutTimer) {
      window.clearTimeout(this._timeoutTimer);
      this._timeoutTimer = null;
    }
    if (this._reconnectTimer) {
      window.clearTimeout(this._reconnectTimer);
      this._reconnectTimer = null;
    }
    if (this._framePollTimer) {
      window.clearInterval(this._framePollTimer);
      this._framePollTimer = null;
    }
    if (this._reattachTimer) {
      window.clearTimeout(this._reattachTimer);
      this._reattachTimer = null;
    }
  }
}
