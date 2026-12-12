#include <WebServer.h>
#include "HttpManage.h"
#include "../sleep/SleepManage.h"
#include "../../sensors/luminosity/Luminosity.h"

WebServer server(80);

const int LED_PIN = 42;
bool ledStatus = false;

enum DeviceStatus { ACTIVE, INACTIVE };
DeviceStatus currentStatus = ACTIVE;

// Gestion du statut de l'ESP32

void sendStatusJson() {
  String status = (currentStatus == ACTIVE) ? "active" : "inactive";
  server.send(200, "application/json", "{\"status\":\"" + status + "\"}");
}

void handleGetSleep() {
  sendStatusJson();
}

void handlePostSleep() {
  currentStatus = INACTIVE;
  sendStatusJson();
}

void handleGetWakeup() {
  sendStatusJson();
}

void handlePostWakeup() {
  currentStatus = ACTIVE;
  sendStatusJson();
}

// Gestion de la LED

void handleLedOn() {
  digitalWrite(LED_PIN, HIGH);
  ledStatus = true;
  server.send(200, "application/json", "{\"led\":\"on\"}");
}

void handleLedOff() {
  digitalWrite(LED_PIN, LOW);
  ledStatus = false;
  server.send(200, "application/json", "{\"led\":\"off\"}");
}

void handleLedStatus() {
  String status = ledStatus ? "on" : "off";
  server.send(200, "application/json", "{\"led\":\"" + status + "\"}");
}

// Configuration du serveur HTTP

void setupHttpServer() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  server.on("/api/core/sleep", HTTP_GET, handleGetSleep);
  server.on("/api/core/sleep", HTTP_POST, handlePostSleep);
  server.on("/api/core/wakeup", HTTP_GET, handleGetWakeup);
  server.on("/api/core/wakeup", HTTP_POST, handlePostWakeup);

  server.on("/api/led/on", HTTP_POST, handleLedOn);
  server.on("/api/led/off", HTTP_POST, handleLedOff);
  server.on("/api/led/status", HTTP_GET, handleLedStatus);
  
  server.on("/api/luminosity", HTTP_GET, []() {
    int value = readLuminosity();

    String response = "{\"luminosity\":" + String(value) + "}";

    server.send(200, "application/json", response);
});

  server.begin();
}

void handleHttpClient() {
  server.handleClient();
}