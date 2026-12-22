/**
 * RC DRIVE — Tactile Press-and-Hold Directional Controls & Safety Guard
 *
 * Uses Pointer Events for unified mouse/touch interaction with strict safety stops:
 * pointerup, pointercancel, lostpointercapture, window blur, and visibilitychange.
 */

import { DEFAULT_CONFIG } from './config.js';

const KEY_TO_COMMAND = Object.freeze({
  KeyW: 'F',
  ArrowUp: 'F',
  KeyS: 'B',
  ArrowDown: 'B',
  KeyA: 'L',
  ArrowLeft: 'L',
  KeyD: 'R',
  ArrowRight: 'R',
  KeyQ: 'G',
  KeyE: 'I',
  KeyZ: 'H',
  KeyC: 'J',
});

const KEY_TO_SPEED = Object.freeze({
  Digit1: 'low',
  Digit2: 'medium',
  Digit3: 'high',
});

export class VehicleControls {
  constructor({
    padElement,
    motorClient,
    onCommandChange,
    onSpeedSelect,
    onEmergencyStop,
  }) {
    this.pad = padElement;
    this.motor = motorClient;
    this.onCommandChange = typeof onCommandChange === 'function' ? onCommandChange : () => {};
    this.onSpeedSelect = typeof onSpeedSelect === 'function' ? onSpeedSelect : () => {};
    this.onEmergencyStop = typeof onEmergencyStop === 'function' ? onEmergencyStop : () => {};

    this.activeCommand = 'S';
    this.activePointerId = null;
    this.activeButton = null;
    this.activeKey = null;
    this.keepAliveTimer = null;

    this._buttons = Array.from(this.pad.querySelectorAll('[data-cmd]'));
    this._bindEvents();
  }

  _bindEvents() {
    this._buttons.forEach((button) => {
      const cmd = button.dataset.cmd;

      if (cmd === 'S') {
        button.addEventListener('pointerdown', (e) => {
          e.preventDefault();
          this.stop({ source: 'center-stop' });
        });
        return;
      }

      button.addEventListener('pointerdown', (e) => {
        // Primary mouse button or touch/pen only
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        e.preventDefault();

        // Capture pointer so lostpointercapture / pointerup always fires cleanly
        try {
          button.setPointerCapture(e.pointerId);
        } catch {
          // Ignore browsers that reject capture
        }

        this.activePointerId = e.pointerId;
        this.activeButton = button;
        this.activeKey = null;
        this.engage(cmd, button);
      });

      const releasePointer = (e) => {
        if (this.activePointerId !== null && e.pointerId !== undefined && e.pointerId !== this.activePointerId) {
          return;
        }
        if (this.activeButton === button || this.activeCommand === cmd) {
          try {
            if (e.pointerId !== undefined && button.hasPointerCapture?.(e.pointerId)) {
              button.releasePointerCapture(e.pointerId);
            }
          } catch {
            // Ignore
          }
          this.stop({ source: e.type });
        }
      };

      button.addEventListener('pointerup', releasePointer);
      button.addEventListener('pointercancel', releasePointer);
      button.addEventListener('lostpointercapture', releasePointer);
      button.addEventListener('contextmenu', (e) => e.preventDefault());
    });

    // Global pointer release safety net
    window.addEventListener('pointerup', (e) => {
      if (this.activePointerId !== null && e.pointerId === this.activePointerId) {
        this.stop({ source: 'window-pointerup' });
      }
    });

    window.addEventListener('pointercancel', () => {
      if (this.activeCommand !== 'S') {
        this.stop({ source: 'window-pointercancel' });
      }
    });

    // Focus & visibility safety stops
    window.addEventListener('blur', () => {
      if (this.activeCommand !== 'S' || this.activeKey !== null) {
        this.stop({ source: 'window-blur' });
      }
    });

    document.addEventListener('visibilitychange', () => {
      if (document.hidden && (this.activeCommand !== 'S' || this.activeKey !== null)) {
        this.stop({ source: 'visibility-hidden' });
      }
    });

    // Keyboard controls (ignored while typing in form fields)
    window.addEventListener('keydown', (e) => {
      if (this._isFormTarget(e.target)) return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      if (e.code === 'Space' || e.code === 'Escape') {
        // Only trigger E-stop on Space when not focused on a modal close button
        if (e.code === 'Escape' && document.body.classList.contains('modal-open')) return;
        e.preventDefault();
        if (!e.repeat) {
          this.triggerEmergencyStop();
        }
        return;
      }

      const speedId = KEY_TO_SPEED[e.code];
      if (speedId && !e.repeat) {
        this.onSpeedSelect(speedId);
        return;
      }

      const cmd = KEY_TO_COMMAND[e.code];
      if (!cmd) return;
      e.preventDefault();
      if (e.repeat && this.activeKey === e.code) return;

      const btn = this._buttons.find((b) => b.dataset.cmd === cmd) || null;
      this.activePointerId = null;
      this.activeButton = btn;
      this.activeKey = e.code;
      this.engage(cmd, btn);
    });

    window.addEventListener('keyup', (e) => {
      if (this.activeKey && e.code === this.activeKey) {
        this.stop({ source: 'keyup' });
      }
    });
  }

  _isFormTarget(target) {
    if (!target || !(target instanceof HTMLElement)) return false;
    const tag = target.tagName;
    return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || target.isContentEditable;
  }

  engage(cmd, button = null) {
    this._clearKeepAlive();
    this._clearActiveStyles();

    this.activeCommand = cmd;
    this.pad.dataset.activeCmd = cmd;

    if (button) {
      button.classList.add('is-active');
      button.setAttribute('aria-pressed', 'true');
    }

    this.onCommandChange(cmd, { engaging: true });
    this.motor.sendCommand(cmd);

    // Maintain keep-alive heartbeat for ESP32-WROOM safety timeout when hardware is live
    if (this.motor.isHardwareMode) {
      this.keepAliveTimer = window.setInterval(() => {
        if (this.activeCommand !== 'S' && this.motor.isHardwareMode) {
          this.motor.sendCommand(this.activeCommand);
        } else {
          this._clearKeepAlive();
        }
      }, DEFAULT_CONFIG.motor.keepAliveIntervalMs);
    }
  }

  stop({ silentIfAlreadyStopped = true } = {}) {
    const wasActive = this.activeCommand !== 'S';
    this._clearKeepAlive();
    this._clearActiveStyles();

    this.activeCommand = 'S';
    this.activePointerId = null;
    this.activeButton = null;
    this.activeKey = null;
    this.pad.dataset.activeCmd = 'S';

    if (!wasActive && silentIfAlreadyStopped) {
      return;
    }

    this.onCommandChange('S', { engaging: false });
    this.motor.sendCommand('S');
  }

  async triggerEmergencyStop() {
    this._clearKeepAlive();
    this._clearActiveStyles();

    this.activeCommand = 'S';
    this.activePointerId = null;
    this.activeButton = null;
    this.activeKey = null;
    this.pad.dataset.activeCmd = 'S';

    const stopBtn = this._buttons.find((b) => b.dataset.cmd === 'S');
    if (stopBtn) {
      stopBtn.classList.add('is-flashed');
      window.setTimeout(() => stopBtn.classList.remove('is-flashed'), 260);
    }

    this.onCommandChange('S', { engaging: false, emergency: true });
    const result = await this.motor.emergencyStop();
    this.onEmergencyStop(result);
    return result;
  }

  _clearActiveStyles() {
    this._buttons.forEach((btn) => {
      btn.classList.remove('is-active');
      if (btn.dataset.cmd !== 'S') {
        btn.setAttribute('aria-pressed', 'false');
      }
    });
  }

  _clearKeepAlive() {
    if (this.keepAliveTimer) {
      window.clearInterval(this.keepAliveTimer);
      this.keepAliveTimer = null;
    }
  }
}
