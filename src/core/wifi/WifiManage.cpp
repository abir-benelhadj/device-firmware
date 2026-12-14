#include <WiFi.h>
#include "WifiManage.h"

// Connexion de l'ESP32 à un réseau Wi-Fi existant
// Cette fonction correspond au mode station (STA)
void connectWifi(const char* ssid, const char* password) {

  // Démarrage de la connexion Wi-Fi
  WiFi.begin(ssid, password);

  Serial.print("[WiFi] Connecting");

  // Attente jusqu'à l'établissement de la connexion
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  // Affichage de l'adresse IP attribuée à l'ESP32
  Serial.println("\n[WiFi] Connected — IP: " + WiFi.localIP().toString());
}