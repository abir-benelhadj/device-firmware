#include <WiFi.h>
#include <WiFiUdp.h>
#include <coap-simple.h>
#include "CoapManage.h"
#include "../../sensors/luminosity/Luminosity.h"

WiFiUDP udp;
Coap coap(udp);

// Lecture du capteur de luminosité

void coapLuminosity(CoapPacket &packet, IPAddress ip, int port) {
    int value = readLuminosity();

    String response = "{\"luminosity\":" + String(value) + "}";

    coap.sendResponse(ip, port, packet.messageid,
                  response.c_str(), response.length(),
                  COAP_CONTENT, COAP_APPLICATION_JSON,
                  packet.token, packet.tokenlen);
}

// Initialisation du serveur CoAP

void setupCoapServer() {
    coap.server(coapLuminosity, "api/luminosity");
    coap.start();

    Serial.println("Serveur CoAP demarre");
}

// Traitement des requêtes CoAP

void handleCoapClient() {
    coap.loop();
}