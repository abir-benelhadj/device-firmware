// Importation des bibliothèques et des modules du projet
#include <WiFi.h>
#include "src/core/wifi/WifiManage.h"
#include "src/core/http/HttpManage.h"
#include "src/core/coap/CoapManage.h"
#include "src/core/mqtt/MqttManage.h"
#include "src/sensors/luminosity/Luminosity.h"
#include "secrets.h"

// Initialisation de l'ESP32 au démarrage
void setup() {
  // Communication avec le moniteur série
  Serial.begin(115200);

  // Création d'un réseau Wi-Fi local
  // L'ESP32 joue le rôle de point d'accès
  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_SSID, WIFI_PASSWORD);

  // Affichage de l'adresse IP de l'ESP32
  Serial.print("Adresse IP : ");
  Serial.println(WiFi.softAPIP());

  // Initialisation du capteur de luminosité
  setupLuminosity();

  // Initialisation des trois protocoles de communication
  setupHttpServer();
  setupCoapServer();
  setupMqttClient();
}

// Boucle exécutée en permanence
void loop() {
  // Traitement des requêtes HTTP
  handleHttpClient();

  // Traitement des requêtes CoAP
  handleCoapClient();

  // Gestion de la connexion et des messages MQTT
  handleMqttClient();
}