#include <Arduino.h>
#include "Luminosity.h"

#define LDR_PIN 4

void setupLuminosity() {
    pinMode(LDR_PIN, INPUT);
}

int readLuminosity() {
    return analogRead(LDR_PIN);
}