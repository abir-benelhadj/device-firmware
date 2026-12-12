#include <Arduino.h>
#include "Luminosity.h"

// Broche analogique utilisée pour la photorésistance
#define LDR_PIN 4

// Configuration du capteur au démarrage
void setupLuminosity() {
    pinMode(LDR_PIN, INPUT);
}

// Lecture de la luminosité ambiante
// Valeur analogique numérisée comprise entre 0 et 4095
// Cette valeur représente la luminosité relative, et non des lux
int readLuminosity() {
    return analogRead(LDR_PIN);
}