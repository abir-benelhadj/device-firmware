#include <WiFi.h>
#include <PubSubClient.h>
#include "MqttManage.h"
#include "../../sensors/luminosity/Luminosity.h"

WiFiClient mqttWifiClient;
PubSubClient mqtt(mqttWifiClient);

const char* MQTT_SERVER = "192.168.4.2";
unsigned long lastAttempt = 0;

// Reception d'une demande de luminosite

void mqttCallback(char* topic, byte* payload, unsigned int length) {
    if (strcmp(topic, "iot/luminosity/request") == 0) {
        int value = readLuminosity();

        String response = "{\"luminosity\":" + String(value) + "}";

        mqtt.publish("iot/luminosity", response.c_str());
    }
}

// Configuration du client MQTT

void setupMqttClient() {
    mqtt.setServer(MQTT_SERVER, 1883);
    mqtt.setCallback(mqttCallback);
    mqtt.setSocketTimeout(1);
}

// Gestion de la connexion MQTT

void handleMqttClient() {
    if (!mqtt.connected()) {
        if (millis() - lastAttempt >= 5000) {
            lastAttempt = millis();

            if (mqtt.connect("ESP32-IoT")) {
                mqtt.subscribe("iot/luminosity/request");
                Serial.println("MQTT connecte");
            }
        }
        return;
    }

    mqtt.loop();
}