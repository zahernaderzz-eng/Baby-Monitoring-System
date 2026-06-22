  /*
  ╔══════════════════════════════════════════════════════╗
  ║   Health Monitor — ESP32-C3                        ║
  ║   MAX30100 + DS18B20 + REST API                    ║
  ║                 ║
  ║   No hardcoded SSID/password                       ║
  ╚══════════════════════════════════════════════════════╝
  */

  #include <Wire.h>
  #include "MAX30100_PulseOximeter.h"
  #include <OneWire.h>
  #include <DallasTemperature.h>
  #include <WiFi.h>
  #include <HTTPClient.h>
  #include <Preferences.h>  
  #include <WebServer.h>

  #ifndef LED_BUILTIN
  #define LED_BUILTIN 2
  #endif

  // ========== Configuration ==========
  const char* AP_SSID = "HealthMonitor";      // AP name when not configured
  const char* AP_PASS = "";                   // empty = open network
  const char* DEVICE_ID = "esp32_1";
  const char* API_URL = "http://63.179.148.169/api/iot/data";
  const char* API_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IjY5YjM4MDljNDc2ZTAxZTczOGFkNWZjYSIsInVzZXJUeXBlIjoidXNlciIsImlhdCI6MTc3NjgzNTgzM30.jMMnsC2oG5tNIQZF97-Bx4P69SwzdfDRj_Get_woA30";

  #define API_SEND_INTERVAL_MS 10000
  uint32_t lastApiSendTime = 0;

  // ========== Sensor Pins ==========
  #define SDA_PIN   8
  #define SCL_PIN   9
  #define INT_PIN   10
  #define TEMP_PIN  4

  // ========== Timing ==========
  #define REPORT_INTERVAL_MS 1000
  #define SENSOR_WARMUP_MS   3000

  // ========== Valid Ranges ==========
  #define BPM_MIN   40
  #define BPM_MAX   220
  #define SPO2_MIN  70
  #define SPO2_MAX  100

  // ========== Objects ==========
  PulseOximeter pox;
  OneWire oneWire(TEMP_PIN);
  DallasTemperature tempSensor(&oneWire);
  Preferences prefs;
  WebServer server(80);

  // ========== State ==========
  uint32_t lastReportTime = 0;
  uint32_t startupTime    = 0;

  float lastBpm  = 0;
  float lastSpO2 = 0;
  float bodyTemp = 0;

  bool sensorReady    = false;
  bool fingerDetected = false;

  // ========== Moving Average ==========
  static const uint8_t AVG_SIZE = 5;
  float bpmBuf[AVG_SIZE]  = {0};
  float spo2Buf[AVG_SIZE] = {0};
  uint8_t bufIdx   = 0;
  uint8_t bufCount = 0;

  // ========== Sensor stuck detection ==========
  float lastSentBpm = 0;
  float lastSentSpO2 = 0;
  uint32_t lastChangeTime = 0;
  uint32_t lastValidSensorRead = 0;

  // ========== AP mode flag ==========
  bool apModeActive = false;

  // ========== Helper Functions ==========
  void onBeatDetected() {
    Serial.println(F("[BEAT] ♥"));
  }

  float movingAverage(float* buf, uint8_t count) {
    if (count == 0) return 0;
    float sum = 0;
    for (uint8_t i = 0; i < count; i++) sum += buf[i];
    return sum / count;
  }

  bool bpmValid(float v) { return (v > BPM_MIN && v < BPM_MAX); }
  bool spo2Valid(float v) { return (v > SPO2_MIN && v <= SPO2_MAX); }

  void printSeparator() { Serial.println(F("─────────────────────────────────────────")); }

  void resetSensorData() {
    lastBpm  = 0;
    lastSpO2 = 0;
    fingerDetected = false;
    bufIdx   = 0;
    bufCount = 0;
    for (uint8_t i = 0; i < AVG_SIZE; i++) {
      bpmBuf[i]  = 0;
      spo2Buf[i] = 0;
    }
    Serial.println(F("[SENSOR] Data reset"));
  }

  // ========== Web Server Pages ==========
  void handleRoot() {
    String html = R"rawliteral(
  <!DOCTYPE html>
  <html>
  <head><meta name="viewport" content="width=device-width, initial-scale=1"><title>HealthMonitor WiFi Setup</title></head>
  <body>
  <h2>ESP32 Health Monitor</h2>
  <p>Enter your Wi‑Fi credentials:</p>
  <form action="/connect" method="POST">
    <label>SSID:</label><br>
    <input type="text" name="ssid" required><br>
    <label>Password:</label><br>
    <input type="password" name="pass"><br><br>
    <input type="submit" value="Connect">
  </form>
  </body>
  </html>
  )rawliteral";
    server.send(200, "text/html", html);
  }

  void handleConnect() {
    String ssid = server.arg("ssid");
    String pass = server.arg("pass");
    if (ssid.length() == 0) {
      server.send(400, "text/plain", "SSID required");
      return;
    }

    // Save credentials to Preferences
    prefs.begin("wifi", false);
    prefs.putString("ssid", ssid);
    prefs.putString("pass", pass);
    prefs.end();

    server.send(200, "text/html", "<h3>Credentials saved. ESP will now restart and connect to your Wi‑Fi.</h3>");
    delay(2000);
    ESP.restart();
  }

  void handleNotFound() {
    server.send(404, "text/plain", "Not found");
  }

  // ========== Start Access Point & Web Server ==========
  void startAPMode() {
    apModeActive = true;
    Serial.println(F("\n[AP] Starting Access Point..."));
    WiFi.mode(WIFI_AP);
    WiFi.softAP(AP_SSID, AP_PASS);
    Serial.print(F("[AP] AP IP address: "));
    Serial.println(WiFi.softAPIP());

    server.on("/", handleRoot);
    server.on("/connect", HTTP_POST, handleConnect);
    server.onNotFound(handleNotFound);
    server.begin();
    Serial.println(F("[AP] Web server started. Connect to 'HealthMonitor' and browse to 192.168.4.1"));
  }

  // ========== Try to Connect to Saved Wi‑Fi ==========
  bool connectToSavedWiFi() {
    prefs.begin("wifi", true);
    String ssid = prefs.getString("ssid", "");
    String pass = prefs.getString("pass", "");
    prefs.end();

    if (ssid.length() == 0) {
      Serial.println(F("[WiFi] No saved credentials"));
      return false;
    }

    Serial.printf("[WiFi] Connecting to %s...\n", ssid.c_str());
    WiFi.mode(WIFI_STA);
    WiFi.begin(ssid.c_str(), pass.c_str());

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) { // 10 seconds timeout
      delay(500);
      Serial.print(".");
      attempts++;
    }
    Serial.println();

    if (WiFi.status() == WL_CONNECTED) {
      Serial.println(F("[WiFi] Connected!"));
      Serial.print(F("[WiFi] IP: "));
      Serial.println(WiFi.localIP());
      return true;
    } else {
      Serial.println(F("[WiFi] Connection failed"));
      return false;
    }
  }

  // ========== Reset Wi‑Fi Credentials (optional – call on button press) ==========
  void resetWiFiCredentials() {
    prefs.begin("wifi", false);
    prefs.remove("ssid");
    prefs.remove("pass");
    prefs.end();
    Serial.println(F("[WiFi] Credentials erased. Restarting..."));
    delay(1000);
    ESP.restart();
  }

  // ========== API Sender (unchanged) ==========
  void sendDataToServer() {
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println(F("[API] WiFi disconnected, skipping"));
      return;
    }
    bool validData = fingerDetected && bpmValid(lastBpm) && spo2Valid(lastSpO2);
    if (!validData) {
      Serial.println(F("[API] Invalid data, skipping"));
      return;
    }

    String jsonBody = "{";
    jsonBody += "\"deviceId\":\"" + String(DEVICE_ID) + "\",";
    jsonBody += "\"heartRate\":" + String(lastBpm, 1) + ",";
    jsonBody += "\"spo2\":" + String(lastSpO2, 1) + ",";
    jsonBody += "\"temperature\":" + String(bodyTemp, 1);
    jsonBody += "}";

    Serial.println(F("[API] Sending JSON:"));
    Serial.println(jsonBody);

    WiFiClient client;
    HTTPClient http;
    http.begin(client, API_URL);
    http.setTimeout(2000);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("Authorization", "Bearer " + String(API_TOKEN));

    int httpResponseCode = http.POST(jsonBody);
    Serial.print(F("[API] HTTP Response Code: "));
    Serial.println(httpResponseCode);
    Serial.println(F("[API] Response Body:"));
    Serial.println(http.getString());

    http.end();
  }

  // ========== Re‑initialise MAX30100 ==========
  void reinitMAX30100() {
    Serial.println(F("[SENSOR] Re‑initialising MAX30100..."));
    pox.shutdown();
    delay(10);
    pox.resume();
    if (!pox.begin()) {
      Serial.println(F("[SENSOR] Re‑init FAILED!"));
    } else {
      pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);
      pox.setOnBeatDetectedCallback(onBeatDetected);
      Serial.println(F("[SENSOR] Re‑init OK"));
    }
    resetSensorData();
    lastValidSensorRead = millis();
  }

  // ========== Setup ==========
  void setup() {
    Serial.begin(115200);
    delay(500);
    Serial.println();
    Serial.println(F("========================================="));
    Serial.println(F(" Health Monitor with WiFi Provisioning "));
    Serial.println(F("========================================="));

    // Check if we have saved Wi‑Fi credentials and can connect
    if (!connectToSavedWiFi()) {
      startAPMode();   // If not, start AP for configuration
    }

    // Initialize sensors (only after Wi‑Fi is sorted)
    Wire.begin(SDA_PIN, SCL_PIN);
    Wire.setClock(400000);
    pinMode(INT_PIN, INPUT_PULLUP);

    tempSensor.begin();
    Serial.println(F("[DS18B20] Temperature sensor ready"));

    Serial.println(F("[MAX30100] Initialising..."));
    if (!pox.begin()) {
      Serial.println(F("[MAX30100] INIT FAILED"));
      pinMode(LED_BUILTIN, OUTPUT);
      while (true) {
        digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
        delay(300);
      }
    }
    pox.setIRLedCurrent(MAX30100_LED_CURR_50MA);
    pox.setOnBeatDetectedCallback(onBeatDetected);

    startupTime = millis();
    Serial.println(F("[MAX30100] OK – warming up..."));
    printSeparator();
  }

  // ========== Main Loop ==========
  void loop() {
    // If we are in AP mode, just handle web requests and do NOT read sensors
    if (apModeActive) {
      server.handleClient();
      delay(10);
      return;
    }

    // NORMAL OPERATION (sensor + API)
    pox.update();

    // Small non‑blocking Wi‑Fi keep‑alive check (optional)
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println(F("[WiFi] Lost connection. Restarting..."));
      delay(100);
      ESP.restart();
    }

    uint32_t now = millis();

    if (!sensorReady) {
      if (now - startupTime >= SENSOR_WARMUP_MS) {
        sensorReady = true;
        Serial.println(F("[INFO] Sensor ready – place finger on MAX30100"));
      }
      return;
    }

    if (now - lastReportTime >= REPORT_INTERVAL_MS) {
      lastReportTime = now;

      float rawBpm  = pox.getHeartRate();
      float rawSpo2 = pox.getSpO2();

      tempSensor.requestTemperatures();
      bodyTemp = tempSensor.getTempCByIndex(0);

      if (!bpmValid(rawBpm) || !spo2Valid(rawSpo2)) {
        resetSensorData();
        Serial.println(F("[waiting] Place finger on sensor..."));
        lastValidSensorRead = now;
        return;
      }

      fingerDetected = true;
      lastValidSensorRead = now;

      // Stuck detection
      if (lastSentBpm == rawBpm && lastSentSpO2 == rawSpo2) {
        if (now - lastChangeTime > 10000) {
          Serial.println(F("[SENSOR] Values stuck – reinitialising..."));
          reinitMAX30100();
          lastChangeTime = now;
          return;
        }
      } else {
        lastSentBpm = rawBpm;
        lastSentSpO2 = rawSpo2;
        lastChangeTime = now;
      }

      bpmBuf[bufIdx]  = rawBpm;
      spo2Buf[bufIdx] = rawSpo2;
      bufIdx = (bufIdx + 1) % AVG_SIZE;
      if (bufCount < AVG_SIZE) bufCount++;

      lastBpm  = movingAverage(bpmBuf, bufCount);
      lastSpO2 = movingAverage(spo2Buf, bufCount);

      printSeparator();
      Serial.print(F("  Heart Rate : ")); Serial.print(lastBpm, 1); Serial.println(F(" BPM"));
      Serial.print(F("  SpO2       : ")); Serial.print(lastSpO2, 1); Serial.println(F(" %"));
      Serial.print(F("  Temperature: ")); Serial.print(bodyTemp, 1); Serial.println(F(" °C"));
      if (lastSpO2 >= 95) Serial.println(F("  SpO2 Status: ✓ Normal"));
      else if (lastSpO2 >= 90) Serial.println(F("  SpO2 Status: ⚠ Mild hypoxia"));
      else Serial.println(F("  SpO2 Status: ✗ Low"));
      printSeparator();
      Serial.print(F("PLOT,")); Serial.print(lastBpm, 1); Serial.print(F(","));
      Serial.print(lastSpO2, 1); Serial.print(F(",")); Serial.println(bodyTemp, 1);
    }

    if (now - lastApiSendTime >= API_SEND_INTERVAL_MS) {
      lastApiSendTime = now;
      sendDataToServer();
    }

    if (fingerDetected && (now - lastValidSensorRead > 15000)) {
      Serial.println(F("[SENSOR] No valid data for 15s – forcing reinit"));
      reinitMAX30100();
    }

    delay(1);
  }