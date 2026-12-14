
#include <WiFi.h>
#include <PubSubClient.h>
#include "MqttManage.h"
#include "../../sensors/luminosity/Luminosity.h"

// Client TCP et client MQTT
WiFiClient mqttWifiClient;
PubSubClient mqtt(mqttWifiClient);

// Adresse du broker Mosquitto
const char* MQTT_SERVER = "192.168.4.2";

// Gestion des tentatives de connexion
unsigned long lastAttempt = 0;

// Gestion de la lecture automatique du capteur
unsigned long lastMeasurement = 0;

// Intervalle entre deux mesures : 1 seconde
const unsigned long MEASUREMENT_INTERVAL = 200;

// Seuil de variation de luminosité
const int LUMINOSITY_THRESHOLD = 50;

// Dernière valeur publiée
int lastPublishedValue = -1;

// Publication de la luminosité auprès du broker
void publishLuminosity(int value) {

    String response = "{\"luminosity\":" + String(value) + "}";

    if (mqtt.publish("iot/luminosity", response.c_str(), true)) {

        // Mémorisation de la valeur publiée
        lastPublishedValue = value;

        Serial.print("Luminosite publiee : ");
        Serial.println(value);
    }
}

// Réponse aux demandes manuelles de luminosité
void mqttCallback(char* topic, byte* payload, unsigned int length) {

    if (strcmp(topic, "iot/luminosity/request") == 0) {

        int value = readLuminosity();

        publishLuminosity(value);
    }
}

// Configuration du client MQTT
void setupMqttClient() {

    mqtt.setServer(MQTT_SERVER, 1883);

    mqtt.setCallback(mqttCallback);

    mqtt.setSocketTimeout(1);
}

// Gestion de la connexion et de la publication automatique
void handleMqttClient() {

    // Vérification de la connexion au broker
    if (!mqtt.connected()) {

        // Tentative de reconnexion toutes les 5 secondes
        if (millis() - lastAttempt >= 5000) {

            lastAttempt = millis();

            if (mqtt.connect("ESP32-IoT")) {

                // Conservation des demandes manuelles
                mqtt.subscribe("iot/luminosity/request");

                Serial.println("MQTT connecte");

                // Publication de la valeur initiale
                publishLuminosity(readLuminosity());
            }
        }

        return;
    }

    // Traitement des messages MQTT
    mqtt.loop();

    // Lecture du capteur toutes les secondes
    if (millis() - lastMeasurement >= MEASUREMENT_INTERVAL) {

        lastMeasurement = millis();

        int currentValue = readLuminosity();

        // Vérification de la variation de luminosité
        if (lastPublishedValue == -1 ||
            abs(currentValue - lastPublishedValue) >= LUMINOSITY_THRESHOLD) {

            // Publication automatique de la nouvelle valeur
            publishLuminosity(currentValue);
        }
    }
}
