
#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include "esp_http_server.h"

// Wi-Fi credentials
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// AI Thinker ESP32-CAM pins
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM   -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5

#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

httpd_handle_t camera_httpd = NULL;
httpd_handle_t stream_httpd = NULL;

static const char* STREAM_CONTENT_TYPE =
  "multipart/x-mixed-replace;boundary=frame";

static const char* STREAM_BOUNDARY = "\r\n--frame\r\n";

static const char* STREAM_PART =
  "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

// Dashboard HTML
static const char INDEX_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Robotics Monitoring System</title>

<style>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  background: #080808;
  color: #fff;
  font-family: Arial, Helvetica, sans-serif;
  min-height: 100vh;
}

header {
  min-height: 75px;
  padding: 18px 5%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  flex-wrap: wrap;
  background: #111;
  border-bottom: 1px solid #292929;
}

.brand {
  font-size: 19px;
  font-weight: 800;
  letter-spacing: 1px;
}

.brand span {
  color: #ff6a00;
}

.header-status {
  display: flex;
  align-items: center;
  gap: 18px;
  font-size: 12px;
  color: #bbb;
}

.status-dot {
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #777;
  margin-right: 6px;
}

.status-dot.online {
  background: #22c55e;
}

.live-dot {
  background: #ef4444;
  animation: pulse 1.2s infinite;
}

@keyframes pulse {
  50% { opacity: .35; }
}

.container {
  max-width: 1400px;
  margin: auto;
  padding: 35px 5%;
}

.page-heading {
  margin-bottom: 25px;
}

.page-heading h1 {
  font-size: 27px;
  margin-bottom: 8px;
}

.page-heading p {
  color: #888;
  font-size: 13px;
}

.layout {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(250px, 1fr);
  gap: 22px;
}

.card {
  background: #151515;
  border: 1px solid #292929;
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  padding: 18px 20px;
  border-bottom: 1px solid #292929;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}

.card-header h2 {
  font-size: 15px;
}

.live-label {
  color: #ff5555;
  font-size: 11px;
  font-weight: bold;
}

.video-container {
  position: relative;
  background: #050505;
  min-height: 250px;
  aspect-ratio: 4 / 3;
  display: flex;
  justify-content: center;
  align-items: center;
}

#cameraFeed {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.video-badge {
  position: absolute;
  top: 15px;
  left: 15px;
  background: #dc2626;
  padding: 7px 11px;
  border-radius: 5px;
  font-size: 11px;
  font-weight: bold;
}

#videoError {
  display: none;
  position: absolute;
  inset: 0;
  background: #080808;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 12px;
  text-align: center;
  padding: 20px;
}

#videoError p {
  color: #aaa;
  font-size: 13px;
}

.controls {
  padding: 15px 18px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

button {
  border: none;
  background: #ff6a00;
  color: white;
  padding: 11px 18px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
  font-size: 12px;
}

button:hover {
  background: #ff8c38;
}

button.secondary {
  background: #292929;
  border: 1px solid #444;
}

button.secondary:hover {
  background: #383838;
}

.info-card {
  padding: 20px;
  margin-bottom: 18px;
}

.info-card h2 {
  font-size: 15px;
  margin-bottom: 20px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  padding: 13px 0;
  border-bottom: 1px solid #292929;
  font-size: 12px;
}

.info-row:last-child {
  border: none;
}

.info-row span:first-child {
  color: #999;
}

.info-row span:last-child {
  text-align: right;
  font-weight: bold;
}

.orange {
  color: #ff8c38;
}

.green {
  color: #22c55e;
}

.red {
  color: #ef4444;
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
  margin-top: 22px;
}

.stat-card {
  background: #151515;
  border: 1px solid #292929;
  padding: 19px;
  border-radius: 10px;
}

.stat-card p {
  color: #888;
  font-size: 11px;
  margin-bottom: 12px;
}

.stat-card h3 {
  font-size: 17px;
}

footer {
  text-align: center;
  padding: 25px;
  color: #777;
  font-size: 11px;
  border-top: 1px solid #292929;
  margin-top: 35px;
}

@media(max-width: 850px) {
  .layout {
    grid-template-columns: 1fr;
  }

  .stats {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media(max-width: 500px) {
  .container {
    padding: 25px 4%;
  }

  .page-heading h1 {
    font-size: 22px;
  }

  .stats {
    grid-template-columns: 1fr 1fr;
  }

  .header-status {
    gap: 10px;
  }
}
</style>
</head>

<body>

<header>
  <div class="brand">
    ROBOTICS <span>MONITORING</span> SYSTEM
  </div>

  <div class="header-status">
    <span>
      <i class="status-dot online" id="wifiDot"></i>
      <span id="wifiStatus">CONNECTED</span>
    </span>

    <span>
      <i class="status-dot live-dot"></i>
      LIVE
    </span>
  </div>
</header>

<main class="container">

  <div class="page-heading">
    <h1>Camera Monitoring</h1>
    <p>Real-time ESP32-CAM monitoring interface</p>
  </div>

  <div class="layout">

    <section class="card">

      <div class="card-header">
        <h2>LIVE CAMERA FEED</h2>
        <span class="live-label">â— LIVE STREAM</span>
      </div>

      <div class="video-container">

        <img id="cameraFeed" alt="ESP32-CAM Live Feed">

        <div class="video-badge">LIVE</div>

        <div id="videoError">
          <h3>Camera Feed Unavailable</h3>
          <p>Check your camera connection and try reconnecting.</p>
          <button onclick="reconnectCamera()">RECONNECT</button>
        </div>

      </div>

      <div class="controls">
        <button onclick="reconnectCamera()">â†» RECONNECT</button>
        <button class="secondary" onclick="fullscreenCamera()">
          â›¶ FULLSCREEN
        </button>
      </div>

    </section>

    <aside>

      <section class="card info-card">
        <h2>CAMERA INFORMATION</h2>

        <div class="info-row">
          <span>Camera Model</span>
          <span>AI Thinker</span>
        </div>

        <div class="info-row">
          <span>Image Sensor</span>
          <span>OV2640</span>
        </div>

        <div class="info-row">
          <span>Resolution</span>
          <span>160 Ã— 120</span>
        </div>

        <div class="info-row">
          <span>Stream Port</span>
          <span>81</span>
        </div>

        <div class="info-row">
          <span>Connection</span>
          <span>Wi-Fi</span>
        </div>

        <div class="info-row">
          <span>Device IP</span>
          <span class="orange" id="deviceIP">Loading</span>
        </div>
      </section>

      <section class="card info-card">
        <h2>SYSTEM STATUS</h2>

        <div class="info-row">
          <span>Camera</span>
          <span class="green" id="cameraStatus">CONNECTING</span>
        </div>

        <div class="info-row">
          <span>Wi-Fi</span>
          <span class="green" id="wifiStatus2">CONNECTED</span>
        </div>

        <div class="info-row">
          <span>Stream</span>
          <span id="streamStatus" class="orange">CONNECTING</span>
        </div>

        <div class="info-row">
          <span>Resolution</span>
          <span>160 Ã— 120</span>
        </div>
      </section>

    </aside>

  </div>

  <div class="stats">

    <div class="stat-card">
      <p>CAMERA CONNECTION</p>
      <h3 class="green" id="statCamera">ONLINE</h3>
    </div>

    <div class="stat-card">
      <p>WI-FI CONNECTION</p>
      <h3 class="green" id="statWifi">CONNECTED</h3>
    </div>

    <div class="stat-card">
      <p>STREAM STATUS</p>
      <h3 class="orange" id="statStream">CONNECTING</h3>
    </div>

    <div class="stat-card">
      <p>CAMERA RESOLUTION</p>
      <h3>160 Ã— 120</h3>
    </div>

  </div>

</main>

<footer>
  ESP32-CAM ROBOTICS MONITORING SYSTEM
  <br><br>
  <span id="clock"></span>
</footer>

<script>

const camera = document.getElementById("cameraFeed");
const errorBox = document.getElementById("videoError");

const streamURL =
  window.location.protocol + "//" +
  window.location.hostname + ":81/stream";

document.getElementById("deviceIP").textContent =
  window.location.hostname;

function updateStatus(status) {

  const cameraStatus = document.getElementById("cameraStatus");
  const streamStatus = document.getElementById("streamStatus");
  const statCamera = document.getElementById("statCamera");
  const statStream = document.getElementById("statStream");

  if (status === "online") {

    cameraStatus.textContent = "ONLINE";
    cameraStatus.className = "green";

    streamStatus.textContent = "ACTIVE";
    streamStatus.className = "green";

    statCamera.textContent = "ONLINE";
    statCamera.className = "green";

    statStream.textContent = "ACTIVE";
    statStream.className = "green";

    errorBox.style.display = "none";

  } else {

    cameraStatus.textContent = "OFFLINE";
    cameraStatus.className = "red";

    streamStatus.textContent = "UNAVAILABLE";
    streamStatus.className = "red";

    statCamera.textContent = "OFFLINE";
    statCamera.className = "red";

    statStream.textContent = "UNAVAILABLE";
    statStream.className = "red";

    errorBox.style.display = "flex";
  }
}

camera.onload = function() {
  updateStatus("online");
};

camera.onerror = function() {
  updateStatus("offline");
};

function reconnectCamera() {

  updateStatus("connecting");

  errorBox.style.display = "none";

  camera.src = streamURL + "?t=" + Date.now();
}

function fullscreenCamera() {

  const video = document.querySelector(".video-container");

  if (video.requestFullscreen) {
    video.requestFullscreen();
  }
}

function updateClock() {

  document.getElementById("clock").textContent =
    new Date().toLocaleString();
}

setInterval(updateClock, 1000);
updateClock();

document.getElementById("streamStatus").textContent = "CONNECTING";
document.getElementById("statStream").textContent = "CONNECTING";

reconnectCamera();

</script>

</body>
</html>
)rawliteral";

// Browser home page
static esp_err_t index_handler(httpd_req_t *req) {
  httpd_resp_set_type(req, "text/html");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  return httpd_resp_send(req, INDEX_HTML, HTTPD_RESP_USE_STRLEN);
}

// Live camera stream
static esp_err_t stream_handler(httpd_req_t *req) {
  camera_fb_t *fb = NULL;
  esp_err_t res = ESP_OK;
  char part_buf[64];

  res = httpd_resp_set_type(req, STREAM_CONTENT_TYPE);

  if (res != ESP_OK) return res;

  while (true) {
    fb = esp_camera_fb_get();

    if (!fb) {
      Serial.println("Camera frame capture failed");
      return ESP_FAIL;
    }

    res = httpd_resp_send_chunk(
      req, STREAM_BOUNDARY, strlen(STREAM_BOUNDARY)
    );

    if (res == ESP_OK) {
      size_t hlen = snprintf(
        part_buf,
        sizeof(part_buf),
        STREAM_PART,
        fb->len
      );

      res = httpd_resp_send_chunk(req, part_buf, hlen);
    }

    if (res == ESP_OK) {
      res = httpd_resp_send_chunk(
        req,
        (const char *)fb->buf,
        fb->len
      );
    }

    esp_camera_fb_return(fb);
    fb = NULL;

    if (res != ESP_OK) {
      break;
    }
  }

  return res;
}

// Start web servers
void startCameraServer() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();

  config.server_port = 80;

  httpd_uri_t index_uri = {};
  index_uri.uri = "/";
  index_uri.method = HTTP_GET;
  index_uri.handler = index_handler;

  if (httpd_start(&camera_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(camera_httpd, &index_uri);
    Serial.println("Web server started on port 80");
  }

  config.server_port = 81;
  config.ctrl_port = 32769;

  httpd_uri_t stream_uri = {};
  stream_uri.uri = "/stream";
  stream_uri.method = HTTP_GET;
  stream_uri.handler = stream_handler;

  if (httpd_start(&stream_httpd, &config) == ESP_OK) {
    httpd_register_uri_handler(stream_httpd, &stream_uri);
    Serial.println("Stream server started on port 81");
  }
}

void setup() {
  Serial.begin(115200);
  delay(2000);

  Serial.println();
  Serial.println("Starting ESP32-CAM...");

  camera_config_t config = {};

  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;

  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;

  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;

  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;

  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  config.frame_size = FRAMESIZE_QQVGA;
  config.jpeg_quality = 25;

  config.fb_count = 1;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;

  if (psramFound()) {
    config.fb_location = CAMERA_FB_IN_PSRAM;
    config.fb_count = 2;
    config.grab_mode = CAMERA_GRAB_LATEST;
    Serial.println("PSRAM detected!");
  } else {
    config.fb_location = CAMERA_FB_IN_DRAM;
  }

  Serial.println("Initializing camera...");

  esp_err_t err = esp_camera_init(&config);

  if (err != ESP_OK) {
    Serial.printf("Camera initialization failed: 0x%x\n", err);
    return;
  }

  Serial.println("Camera initialized successfully!");

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.begin(ssid, password);

  Serial.println("Connecting to Wi-Fi...");

  int attempts = 0;

  while (WiFi.status() != WL_CONNECTED && attempts < 40) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  Serial.println();

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Wi-Fi connection failed!");
    return;
  }

  Serial.println("Wi-Fi connected!");
  Serial.print("Signal strength: ");
  Serial.println(WiFi.RSSI());

  startCameraServer();

  Serial.println();
  Serial.println("================================");
  Serial.println("       CAMERA IS READY");
  Serial.println("================================");

  Serial.print("Camera Page: http://");
  Serial.println(WiFi.localIP());

  Serial.print("Live Stream: http://");
  Serial.print(WiFi.localIP());
  Serial.println(":81/stream");

  Serial.println("================================");
}

void loop() {
  delay(1000);
}
