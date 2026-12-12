#include <WiFi.h>
#include <PubSubClient.h>
#include "MqttManage.h"
#include "../../sensors/luminosity/Luminosity.h"

// MQTT utilise TCP comme protocole de transport
WiFiClient mqttWifiClient;
PubSubClient mqtt(mqttWifiClient);

// Adresse IP du Mac qui héberge le broker Mosquitto
const char* MQTT_SERVER = "192.168.4.2";

// Mémorisation de la dernière tentative de connexion
unsigned long lastAttempt = 0;

// Fonction appelée lors de la réception d'un message MQTT
void mqttCallback(char* topic, byte* payload, unsigned int length) {

    // Vérification du topic de la demande
    if (strcmp(topic, "iot/luminosity/request") == 0) {

        // Lecture du capteur de luminosité
        int value = readLuminosity();

        // Construction de la réponse au format JSON
        String response = "{\"luminosity\":" + String(value) + "}";

        // Publication de la valeur sur le topic de réponse
        mqtt.publish("iot/luminosity", response.c_str());
    }
}

// Configuration du client MQTT
void setupMqttClient() {

    // Adresse et port du broker
    mqtt.setServer(MQTT_SERVER, 1883);

    // Fonction à appeler lors de la réception d'un message
    mqtt.setCallback(mqttCallback);

    // Délai d'attente de lecture du socket : 1 seconde
    mqtt.setSocketTimeout(1);
}

// Gestion de la connexion MQTT
void handleMqttClient() {

    // Vérification de la connexion au broker
    if (!mqtt.connected()) {

        // Nouvelle tentative de connexion toutes les 5 secondes
        if (millis() - lastAttempt >= 5000) {
            lastAttempt = millis();

            // Connexion de l'ESP32 au broker
            if (mqtt.connect("ESP32-IoT")) {

                // Abonnement aux demandes de luminosité
                mqtt.subscribe("iot/luminosity/request");

                Serial.println("MQTT connecte");
            }
        }
        return;
    }

    // Traitement des messages et maintien de la connexion
    mqtt.loop();
}