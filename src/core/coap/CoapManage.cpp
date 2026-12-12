#include <WiFi.h>
#include <WiFiUdp.h>
#include <coap-simple.h>
#include "CoapManage.h"
#include "../../sensors/luminosity/Luminosity.h"

// CoAP utilise UDP comme protocole de transport
WiFiUDP udp;
Coap coap(udp);

// Fonction appelée lors d'une demande de luminosité
void coapLuminosity(CoapPacket &packet, IPAddress ip, int port) {

    // Lecture du même capteur que celui utilisé par HTTP
    int value = readLuminosity();

    // Construction de la réponse au format JSON
    String response = "{\"luminosity\":" + String(value) + "}";

    // Envoi de la réponse au client CoAP
    // Le token permet au client d'associer la réponse à sa requête
    coap.sendResponse(ip, port, packet.messageid,
                  response.c_str(), response.length(),
                  COAP_CONTENT, COAP_APPLICATION_JSON,
                  packet.token, packet.tokenlen);
}

// Initialisation du serveur CoAP
void setupCoapServer() {

    // Association de la route à la fonction de lecture du capteur
    coap.server(coapLuminosity, "api/luminosity");

    // Démarrage du serveur sur le port 5683
    coap.start();

    Serial.println("Serveur CoAP demarre");
}

// Traitement des requêtes CoAP entrantes
void handleCoapClient() {
    coap.loop();
}