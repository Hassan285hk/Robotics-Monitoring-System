/**
 * RC DRIVE — UI Rendering, Status Sync, Toasts, Clock & Settings Modal
 */

import { MOVEMENT_COMMANDS, SPEED_MODES, getSpeedById } from './config.js';

function pad2(n) {
  return String(n).padStart(2, '0');
}

function formatClock(date = new Date()) {
  return `${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}`;
}

export class DashboardUI {
  constructor() {
    this.el = {
      // Top navbar status pills
      navCamPill: document.getElementById('navCamStatus'),
      navCamText: document.getElementById('navCamStatusText'),
      navWifiPill: document.getElementById('navWifiStatus'),
      navWifiText: document.getElementById('navWifiStatusText'),
      navMotorPill: document.getElementById('navMotorStatus'),
      navMotorText: document.getElementById('navMotorStatusText'),

      // Header summary
      headerModeBadge: document.getElementById('headerModeBadge'),
      headerConnText: document.getElementById('headerConnText'),
      headerSysDot: document.getElementById('headerSysDot'),

      // Camera panel
      cameraFrame: document.getElementById('cameraFrame'),
      cameraLiveBadge: document.getElementById('cameraLiveBadge'),
      cameraLiveLabel: document.getElementById('cameraLiveLabel'),
      cameraClock: document.getElementById('cameraClock'),
      cameraUrlOverlay: document.getElementById('cameraUrlOverlay'),
      cameraResOverlay: document.getElementById('cameraResOverlay'),
      cameraStatusBarText: document.getElementById('cameraStatusBarText'),
      cameraEmptyState: document.getElementById('cameraEmptyState'),
      cameraEmptyTitle: document.getElementById('cameraEmptyTitle'),
      cameraEmptyDetail: document.getElementById('cameraEmptyDetail'),
      cameraEmptyUrl: document.getElementById('cameraEmptyUrl'),
      cameraRetryBtn: document.getElementById('cameraRetryBtn'),
      cameraReconnectBtn: document.getElementById('btnCameraReconnect'),
      cameraFullscreenBtn: document.getElementById('btnCameraFullscreen'),
      cameraMetaIp: document.getElementById('cameraMetaIp'),
      cameraMetaPort: document.getElementById('cameraMetaPort'),
      cameraMetaState: document.getElementById('cameraMetaState'),
      cameraMetaRes: document.getElementById('cameraMetaRes'),
      quickCameraIpForm: document.getElementById('quickCameraIpForm'),
      quickCameraIp: document.getElementById('quickCameraIp'),

      // Control panel
      dpadContainer: document.getElementById('dpadContainer'),
      controlModeBanner: document.getElementById('controlModeBanner'),
      controlModeBannerText: document.getElementById('controlModeBannerText'),
      activeCmdCode: document.getElementById('activeCmdCode'),
      activeCmdLabel: document.getElementById('activeCmdLabel'),
      activeVectorPill: document.getElementById('activeVectorPill'),
      packetPreview: document.getElementById('packetPreview'),

      // Speed
      speedButtons: Array.from(document.querySelectorAll('[data-speed]')),
      speedPwmReadout: document.getElementById('speedPwmReadout'),
      speedMeterFill: document.getElementById('speedMeterFill'),

      // Emergency stop
      btnEmergencyStop: document.getElementById('btnEmergencyStop'),

      // System status matrix
      sysCamState: document.getElementById('sysCamState'),
      sysCamSub: document.getElementById('sysCamSub'),
      sysMotorState: document.getElementById('sysMotorState'),
      sysMotorSub: document.getElementById('sysMotorSub'),
      sysWifiState: document.getElementById('sysWifiState'),
      sysWifiSub: document.getElementById('sysWifiSub'),
      sysStreamState: document.getElementById('sysStreamState'),
      sysStreamSub: document.getElementById('sysStreamSub'),
      sysSpeedState: document.getElementById('sysSpeedState'),
      sysSpeedSub: document.getElementById('sysSpeedSub'),
      sysCmdState: document.getElementById('sysCmdState'),
      sysCmdSub: document.getElementById('sysCmdSub'),

      // Settings modal
      settingsModal: document.getElementById('settingsModal'),
      settingsForm: document.getElementById('settingsForm'),
      inputCameraIp: document.getElementById('inputCameraIp'),
      inputCameraPort: document.getElementById('inputCameraPort'),
      inputAutoReconnect: document.getElementById('inputAutoReconnect'),
      inputMotorUrl: document.getElementById('inputMotorUrl'),
      inputSpeedProtocol: document.getElementById('inputSpeedProtocol'),
      settingsMotorResult: document.getElementById('settingsMotorResult'),
      btnTestMotor: document.getElementById('btnTestMotor'),
      btnResetSettings: document.getElementById('btnResetSettings'),

      // Toasts
      toastStack: document.getElementById('toastStack'),
    };

    this._lastCameraState = 'idle';
    this._lastMotorState = 'unconfigured';
    this._clockTimer = null;
  }

  startClock() {
    const tick = () => {
      const now = formatClock(new Date());
      if (this.el.cameraClock) {
        this.el.cameraClock.textContent = now;
      }
    };
    tick();
    this._clockTimer = window.setInterval(tick, 1000);
  }

  updateNetworkStatus() {
    const online = navigator.onLine;
    const camLive = this._lastCameraState === 'connected';

    if (!online) {
      this._setPill(this.el.navWifiPill, 'offline');
      this.el.navWifiText.textContent = 'Offline';
      this.el.sysWifiState.textContent = 'Disconnected';
      this.el.sysWifiState.className = 'status-cell-value is-muted';
      this.el.sysWifiSub.textContent = 'Browser reports no network link';
      return;
    }

    if (camLive) {
      this._setPill(this.el.navWifiPill, 'active');
      this.el.navWifiText.textContent = 'Wi-Fi OK';
      this.el.sysWifiState.textContent = 'Reachable';
      this.el.sysWifiState.className = 'status-cell-value is-active';
      this.el.sysWifiSub.textContent = 'Verified via ESP32-CAM stream';
    } else {
      this._setPill(this.el.navWifiPill, 'standby');
      this.el.navWifiText.textContent = 'Unverified';
      this.el.sysWifiState.textContent = 'Unverified';
      this.el.sysWifiState.className = 'status-cell-value is-muted';
      this.el.sysWifiSub.textContent = 'Wi-Fi link not confirmed independently';
    }
  }

  renderCamera(snapshot) {
    this._lastCameraState = snapshot.state;

    const urlDisplay = snapshot.streamUrl || 'Unconfigured';
    this.el.cameraUrlOverlay.textContent = urlDisplay;
    this.el.cameraEmptyUrl.textContent = urlDisplay;
    this.el.cameraMetaIp.textContent = snapshot.ip || '—';
    this.el.cameraMetaPort.textContent = snapshot.port ? `:${snapshot.port}` : '—';
    this.el.cameraMetaRes.textContent = snapshot.resolution || '160 × 120';
    this.el.cameraFrame.dataset.state = snapshot.state;

    // Keep inline IP input synced without interrupting typing
    if (this.el.quickCameraIp && document.activeElement !== this.el.quickCameraIp) {
      this.el.quickCameraIp.value = snapshot.ip || '';
    }

    // Update fullscreen button icon state
    this.el.cameraFullscreenBtn.setAttribute(
      'aria-label',
      snapshot.isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'
    );
    this.el.cameraFullscreenBtn.title = snapshot.isFullscreen ? 'Exit fullscreen' : 'Fullscreen';
    this.el.cameraFullscreenBtn.classList.toggle('is-active', snapshot.isFullscreen);

    if (snapshot.state === 'connected') {
      this._setPill(this.el.navCamPill, 'active');
      this.el.navCamText.textContent = 'ONLINE';

      this.el.cameraLiveBadge.className = 'cam-live-badge is-live';
      this.el.cameraLiveLabel.textContent = 'LIVE';
      this.el.cameraResOverlay.textContent = snapshot.resolution || '160 × 120';
      this.el.cameraStatusBarText.textContent = `ONLINE · ${formatClock(snapshot.connectedAt || new Date())}`;
      this.el.cameraMetaState.textContent = 'ONLINE';
      this.el.cameraMetaState.className = 'meta-value mono is-accent';
      this.el.cameraEmptyState.hidden = true;

      this.el.sysCamState.textContent = 'ONLINE';
      this.el.sysCamState.className = 'status-cell-value is-active';
      this.el.sysCamSub.textContent = `${snapshot.ip}:${snapshot.port}`;

      this.el.sysStreamState.textContent = 'LIVE';
      this.el.sysStreamState.className = 'status-cell-value is-active';
      this.el.sysStreamSub.textContent = snapshot.resolution ? `MJPEG · ${snapshot.resolution}` : 'MJPEG stream active';
    } else if (snapshot.state === 'connecting') {
      this._setPill(this.el.navCamPill, 'pending');
      this.el.navCamText.textContent = 'CONNECTING';

      this.el.cameraLiveBadge.className = 'cam-live-badge is-connecting';
      this.el.cameraLiveLabel.textContent = 'CONNECTING';
      this.el.cameraResOverlay.textContent = '160 × 120';
      this.el.cameraStatusBarText.textContent = snapshot.retryCount > 0
        ? `Reconnecting (#${snapshot.retryCount})…`
        : `Connecting to ${snapshot.ip}:${snapshot.port}…`;
      this.el.cameraMetaState.textContent = 'CONNECTING';
      this.el.cameraMetaState.className = 'meta-value mono';

      // Keep the <img> unobstructed while connecting so incoming MJPEG frames render immediately
      this.el.cameraEmptyState.hidden = true;
      this.el.cameraRetryBtn.disabled = false;

      this.el.sysCamState.textContent = 'CONNECTING';
      this.el.sysCamState.className = 'status-cell-value is-muted';
      this.el.sysCamSub.textContent = `${snapshot.ip}:${snapshot.port}`;

      this.el.sysStreamState.textContent = 'CONNECTING';
      this.el.sysStreamState.className = 'status-cell-value is-muted';
      this.el.sysStreamSub.textContent = snapshot.retryCount > 0 ? `Retry #${snapshot.retryCount}` : 'Awaiting first frame';
    } else {
      this._setPill(this.el.navCamPill, 'offline');
      this.el.navCamText.textContent = 'OFFLINE';

      this.el.cameraLiveBadge.className = 'cam-live-badge is-offline';
      this.el.cameraLiveLabel.textContent = 'OFFLINE';
      this.el.cameraResOverlay.textContent = '—';
      const retrySec = snapshot.nextRetryAt
        ? Math.max(1, Math.round((snapshot.nextRetryAt.getTime() - Date.now()) / 1000))
        : null;
      this.el.cameraStatusBarText.textContent = retrySec
        ? `OFFLINE · Auto-retry in ${retrySec}s`
        : (snapshot.lastAttemptAt ? `OFFLINE · ${formatClock(snapshot.lastAttemptAt)}` : 'OFFLINE');
      this.el.cameraMetaState.textContent = 'OFFLINE';
      this.el.cameraMetaState.className = 'meta-value mono';

      this.el.cameraEmptyState.hidden = false;
      this.el.cameraEmptyTitle.textContent = 'Camera stream offline';
      this.el.cameraEmptyDetail.textContent =
        (snapshot.errorMessage ||
          'Confirm the ESP32-CAM is powered on and your device is on the same Wi-Fi hotspot.') +
        (retrySec ? ` Retrying automatically in ${retrySec}s.` : '');
      this.el.cameraRetryBtn.disabled = false;

      this.el.sysCamState.textContent = 'OFFLINE';
      this.el.sysCamState.className = 'status-cell-value is-muted';
      this.el.sysCamSub.textContent = `${snapshot.ip}:${snapshot.port}`;

      this.el.sysStreamState.textContent = 'OFFLINE';
      this.el.sysStreamState.className = 'status-cell-value is-muted';
      this.el.sysStreamSub.textContent = retrySec ? `Retrying in ${retrySec}s` : 'No frames received';
    }

    this.updateNetworkStatus();
    this._syncHeaderSummary();
  }

  renderMotor(snapshot) {
    this._lastMotorState = snapshot.connectionState;
    const cmdInfo = MOVEMENT_COMMANDS[snapshot.currentCommand] || MOVEMENT_COMMANDS.S;
    const speedInfo = getSpeedById(snapshot.currentSpeedId);

    // Top bar motor pill
    if (snapshot.isHardwareMode) {
      this._setPill(this.el.navMotorPill, 'active');
      this.el.navMotorText.textContent = 'Online';
    } else if (snapshot.connectionState === 'checking') {
      this._setPill(this.el.navMotorPill, 'pending');
      this.el.navMotorText.textContent = 'Checking';
    } else {
      this._setPill(this.el.navMotorPill, 'standby');
      this.el.navMotorText.textContent = 'Awaiting';
    }

    // Header mode badge
    this.el.headerModeBadge.textContent = snapshot.modeLabel;
    this.el.headerModeBadge.classList.toggle('is-live', snapshot.isHardwareMode);

    // Control mode banner
    if (snapshot.isHardwareMode) {
      this.el.controlModeBanner.classList.add('is-live');
      const latency = snapshot.lastLatencyMs != null ? ` · ${snapshot.lastLatencyMs} ms` : '';
      this.el.controlModeBannerText.textContent = `ESP32-WROOM connected (${snapshot.baseUrl}${latency})`;
    } else if (snapshot.connectionState === 'unreachable' && snapshot.baseUrl) {
      this.el.controlModeBanner.classList.remove('is-live');
      this.el.controlModeBannerText.textContent = `Preview mode — ${snapshot.baseUrl} unreachable`;
    } else {
      this.el.controlModeBanner.classList.remove('is-live');
      this.el.controlModeBannerText.textContent = 'MOTOR CONTROLLER — AWAITING CONNECTION';
    }

    // Active command readout
    const isMoving = cmdInfo.code !== 'S';
    this.el.activeCmdCode.textContent = cmdInfo.code;
    this.el.activeCmdLabel.textContent = isMoving ? cmdInfo.label : 'Standby';
    this.el.activeVectorPill.textContent = snapshot.isHardwareMode
      ? (isMoving ? 'TX LIVE' : 'IDLE')
      : (isMoving ? 'SIM' : 'IDLE');
    this.el.activeVectorPill.classList.toggle('is-active', isMoving);

    // Packet preview line
    if (snapshot.lastPacket) {
      const prefix = snapshot.lastPacket.dispatched
        ? (snapshot.lastPacket.ok ? 'SENT' : 'FAIL')
        : 'PREVIEW';
      this.el.packetPreview.textContent = `${prefix} · GET ${snapshot.lastPacket.path}`;
    } else {
      this.el.packetPreview.textContent = `READY · GET /cmd?c=${cmdInfo.code}`;
    }

    // System status grid — Motor controller
    if (snapshot.isHardwareMode) {
      this.el.sysMotorState.textContent = 'Connected';
      this.el.sysMotorState.className = 'status-cell-value is-active';
      this.el.sysMotorSub.textContent = snapshot.lastLatencyMs != null
        ? `ESP32-WROOM · ${snapshot.lastLatencyMs} ms`
        : snapshot.baseUrl;
    } else if (snapshot.connectionState === 'checking') {
      this.el.sysMotorState.textContent = 'Checking';
      this.el.sysMotorState.className = 'status-cell-value is-muted';
      this.el.sysMotorSub.textContent = snapshot.baseUrl;
    } else if (snapshot.connectionState === 'unreachable' && snapshot.baseUrl) {
      this.el.sysMotorState.textContent = 'Not Connected';
      this.el.sysMotorState.className = 'status-cell-value is-muted';
      this.el.sysMotorSub.textContent = snapshot.lastError || 'Unreachable';
    } else {
      this.el.sysMotorState.textContent = 'Awaiting Connection';
      this.el.sysMotorState.className = 'status-cell-value is-muted';
      this.el.sysMotorSub.textContent = 'ESP32-WROOM not yet paired';
    }

    // System status grid — Speed & Movement
    this.el.sysSpeedState.textContent = `${speedInfo.label} · ${speedInfo.pwm}`;
    this.el.sysSpeedState.className = 'status-cell-value';
    this.el.sysSpeedSub.textContent = snapshot.speedProtocol === 'pwm'
      ? `PWM endpoint (/speed?v=${speedInfo.pwm})`
      : `Command code ${speedInfo.code} (/cmd?c=${speedInfo.code})`;

    this.el.sysCmdState.textContent = `${cmdInfo.code} — ${cmdInfo.label}`;
    this.el.sysCmdState.className = isMoving
      ? 'status-cell-value is-active'
      : 'status-cell-value';
    this.el.sysCmdSub.textContent = snapshot.isHardwareMode
      ? 'Live motor telemetry'
      : 'Preview mode only — no motor drive';

    this.renderSpeed(snapshot.currentSpeedId);
    this._syncHeaderSummary();
  }

  renderSpeed(speedId) {
    const mode = getSpeedById(speedId) || SPEED_MODES[1];
    this.el.speedButtons.forEach((btn) => {
      const selected = btn.dataset.speed === mode.id;
      btn.classList.toggle('is-selected', selected);
      btn.setAttribute('aria-checked', String(selected));
    });
    this.el.speedPwmReadout.textContent = `${mode.pwm} / 255`;
    this.el.speedMeterFill.style.transform = `scaleX(${mode.pwm / 255})`;
  }

  _syncHeaderSummary() {
    const camLive = this._lastCameraState === 'connected';
    const motorLive = this._lastMotorState === 'connected';

    if (camLive && motorLive) {
      this.el.headerConnText.textContent = 'Camera & Motor Online';
      this.el.headerSysDot.className = 'sys-dot is-active';
    } else if (camLive) {
      this.el.headerConnText.textContent = 'Camera Online · Motor Awaiting';
      this.el.headerSysDot.className = 'sys-dot is-partial';
    } else if (motorLive) {
      this.el.headerConnText.textContent = 'Motor Online · Camera Offline';
      this.el.headerSysDot.className = 'sys-dot is-partial';
    } else {
      this.el.headerConnText.textContent = 'Hardware Standby';
      this.el.headerSysDot.className = 'sys-dot is-idle';
    }
  }

  _setPill(pillEl, variant) {
    if (!pillEl) return;
    pillEl.classList.remove('is-active', 'is-pending', 'is-standby', 'is-offline');
    pillEl.classList.add(`is-${variant}`);
  }

  // Settings Modal helpers
  openSettings(settings) {
    this.el.inputCameraIp.value = settings.cameraIp;
    this.el.inputCameraPort.value = String(settings.cameraPort);
    this.el.inputAutoReconnect.checked = Boolean(settings.cameraAutoReconnect);
    this.el.inputMotorUrl.value = settings.motorBaseUrl;
    this.el.inputSpeedProtocol.value = settings.speedProtocol;
    this.el.settingsMotorResult.textContent = '';
    this.el.settingsMotorResult.className = 'settings-probe-result';

    this.el.settingsModal.hidden = false;
    document.body.classList.add('modal-open');
    window.requestAnimationFrame(() => {
      this.el.settingsModal.classList.add('is-open');
      this.el.inputCameraIp.focus();
    });
  }

  closeSettings() {
    this.el.settingsModal.classList.remove('is-open');
    document.body.classList.remove('modal-open');
    window.setTimeout(() => {
      if (!this.el.settingsModal.classList.contains('is-open')) {
        this.el.settingsModal.hidden = true;
      }
    }, 180);
  }

  setSettingsProbeResult(text, variant = 'neutral') {
    this.el.settingsMotorResult.textContent = text;
    this.el.settingsMotorResult.className = `settings-probe-result is-${variant}`;
  }

  // Minimal toast notification system
  showToast(title, detail = '', { variant = 'default', duration = 3000 } = {}) {
    const toast = document.createElement('div');
    toast.className = `toast is-${variant}`;
    toast.setAttribute('role', 'status');

    const dot = document.createElement('span');
    dot.className = 'toast-dot';

    const copy = document.createElement('div');
    copy.className = 'toast-copy';

    const titleEl = document.createElement('div');
    titleEl.className = 'toast-title';
    titleEl.textContent = title;
    copy.appendChild(titleEl);

    if (detail) {
      const detailEl = document.createElement('div');
      detailEl.className = 'toast-detail';
      detailEl.textContent = detail;
      copy.appendChild(detailEl);
    }

    toast.appendChild(dot);
    toast.appendChild(copy);
    this.el.toastStack.appendChild(toast);

    // Keep toast stack neat (max 3 visible)
    while (this.el.toastStack.children.length > 3) {
      this.el.toastStack.removeChild(this.el.toastStack.firstElementChild);
    }

    window.requestAnimationFrame(() => toast.classList.add('is-visible'));

    window.setTimeout(() => {
      toast.classList.remove('is-visible');
      window.setTimeout(() => toast.remove(), 220);
    }, duration);
  }
}
