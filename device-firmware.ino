#include <WiFi.h>
#include "src/core/wifi/WifiManage.h"
#include "src/core/http/HttpManage.h"
#include "secrets.h"

void setup() {
  Serial.begin(115200);

  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Adresse IP : ");
  Serial.println(WiFi.softAPIP());

  setupHttpServer();
}

void loop() {
  handleHttpClient();
}