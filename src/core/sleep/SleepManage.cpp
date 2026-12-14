#include <esp_sleep.h>
#include "SleepManage.h"

// Fonction permettant de placer l'ESP32 en veille légère
// La durée de veille est exprimée en microsecondes
void enterLightSleep(uint64_t durationMicroseconds) {

  // Configuration du réveil automatique par minuterie
  esp_sleep_enable_timer_wakeup(durationMicroseconds);

  // Activation du mode veille légère
  esp_light_sleep_start();
}