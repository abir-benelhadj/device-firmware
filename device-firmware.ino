#include <WiFi.h>
#include "src/core/wifi/WifiManage.h"
#include "src/core/http/HttpManage.h"
#include "src/core/coap/CoapManage.h"
#include "src/core/mqtt/MqttManage.h"
#include "src/sensors/luminosity/Luminosity.h"
#include "secrets.h"

void setup() {
  Serial.begin(115200);

  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Adresse IP : ");
  Serial.println(WiFi.softAPIP());

  setupLuminosity();
  setupHttpServer();
  setupCoapServer();
  setupMqttClient();
}

void loop() {
  handleHttpClient();
  handleCoapClient();
  handleMqttClient();
}