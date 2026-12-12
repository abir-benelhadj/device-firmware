#include <WebServer.h>
#include "HttpManage.h"
#include "../sleep/SleepManage.h"
#include "../../sensors/luminosity/Luminosity.h"

// Création du serveur HTTP sur le port 80
WebServer server(80);

// Broche de la LED et mémorisation de son état
const int LED_PIN = 42;
bool ledStatus = false;

// État logique de la carte (pas de véritable veille matérielle)
enum DeviceStatus { ACTIVE, INACTIVE };
DeviceStatus currentStatus = ACTIVE;

// ---------- Gestion de l'état de la carte ----------

// Envoi de l'état actuel au format JSON
void sendStatusJson() {
  String status = (currentStatus == ACTIVE) ? "active" : "inactive";
  server.send(200, "application/json", "{\"status\":\"" + status + "\"}");
}

// GET : consulter l'état sans le modifier
void handleGetSleep() {
  sendStatusJson();
}

// POST : rendre la carte inactive
void handlePostSleep() {
  currentStatus = INACTIVE;
  sendStatusJson();
}

// GET : consulter l'état de la carte
void handleGetWakeup() {
  sendStatusJson();
}

// POST : rendre la carte active
void handlePostWakeup() {
  currentStatus = ACTIVE;
  sendStatusJson();
}

// ---------- Gestion de la LED ----------

// Allumer la LED et confirmer son nouvel état
void handleLedOn() {
  digitalWrite(LED_PIN, HIGH);
  ledStatus = true;
  server.send(200, "application/json", "{\"led\":\"on\"}");
}

// Éteindre la LED et confirmer son nouvel état
void handleLedOff() {
  digitalWrite(LED_PIN, LOW);
  ledStatus = false;
  server.send(200, "application/json", "{\"led\":\"off\"}");
}

// Consulter l'état de la LED sans le modifier
void handleLedStatus() {
  String status = ledStatus ? "on" : "off";
  server.send(200, "application/json", "{\"led\":\"" + status + "\"}");
}

// ---------- Configuration du serveur HTTP ----------

void setupHttpServer() {

  // Configuration de la LED en sortie
  // La LED est éteinte au démarrage
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  // Routes permettant de gérer l'état de la carte
  server.on("/api/core/sleep", HTTP_GET, handleGetSleep);
  server.on("/api/core/sleep", HTTP_POST, handlePostSleep);
  server.on("/api/core/wakeup", HTTP_GET, handleGetWakeup);
  server.on("/api/core/wakeup", HTTP_POST, handlePostWakeup);

  // Routes permettant de contrôler la LED
  server.on("/api/led/on", HTTP_POST, handleLedOn);
  server.on("/api/led/off", HTTP_POST, handleLedOff);
  server.on("/api/led/status", HTTP_GET, handleLedStatus);

  // Route permettant de récupérer la luminosité
  server.on("/api/luminosity", HTTP_GET, []() {

    // Lecture de la valeur du capteur
    int value = readLuminosity();

    // Construction de la réponse JSON
    String response = "{\"luminosity\":" + String(value) + "}";

    // Envoi de la réponse avec le code HTTP 200 (succès)
    server.send(200, "application/json", response);
  });

  // Démarrage du serveur HTTP
  server.begin();
}

// Traitement des requêtes HTTP reçues
void handleHttpClient() {
  server.handleClient();
}