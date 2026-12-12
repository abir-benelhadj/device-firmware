## Partie 1 – LAN, HTTP, IA et MCP

### Mise en place du réseau local

L'ESP32-S3 est configuré en mode point d'accès Wi-Fi (Access Point).

- Adresse IP de l'ESP32 : 192.168.4.1
- Adresse IP du Mac pendant les tests : 192.168.4.2
- Serveur HTTP : port 80

Les communications sont réalisées sur un réseau local sans nécessiter Internet.

### Serveur HTTP

Le serveur HTTP permet de contrôler une LED externe connectée au GPIO 42 et de gérer un état logique actif ou inactif de la carte.

| Méthode | Route | Fonction |
|---|---|---|
| POST | /api/led/on | Allumer la LED |
| POST | /api/led/off | Éteindre la LED |
| GET | /api/led/status | Consulter l'état de la LED |
| POST | /api/core/sleep | Passer à l'état inactif |
| POST | /api/core/wakeup | Passer à l'état actif |

L'état inactif est simulé et ne correspond pas à une véritable veille matérielle.

Exemple de test manuel :

`curl -X POST http://192.168.4.1/api/led/on`

### Intelligence artificielle et MCP

Nous utilisons Ollama avec le modèle Qwen3:1.7b pour interpréter les demandes en langage naturel.

Le serveur MCP propose un outil générique permettant d'envoyer des requêtes HTTP GET et POST à l'ESP32. L'agent IA sélectionne une action parmi les actions disponibles.

La communication suit le principe suivant :

Utilisateur → Agent IA → MCP → HTTP → ESP32.

Lancement de l'agent :

`python src/ai/agents/agent.py`

Exemples de commandes testées :

- Allume la LED.
- Donne-moi l'état de la LED.
- Éteins la LED.

## Partie 1 bis – Capteur de luminosité

Nous utilisons une photorésistance (LDR) associée à une résistance de 10 kΩ.

Le capteur est alimenté en 3,3 V et connecté au GPIO 4 de l'ESP32.

La fonction analogRead() permet de récupérer une valeur numérique comprise entre 0 et 4095. Cette valeur représente la luminosité relative et non une mesure en lux.

Test HTTP :

`curl http://192.168.4.1/api/luminosity`

Exemple de résultat obtenu :

`{"luminosity":254}`

Ce même capteur est utilisé pour comparer les performances des protocoles HTTP, CoAP et MQTT.


## Partie 2 – CoAP

### Implémentation

Le serveur CoAP utilise UDP sur le port 5683. La route `/api/luminosity` permet de récupérer la valeur du capteur de luminosité au format JSON.

### Comparaison des performances

Nous avons réalisé dix requêtes HTTP et dix requêtes CoAP avec un script Python afin de comparer les temps de réponse sans inclure le démarrage des clients.

Nous avons également utilisé tcpdump pour analyser les paquets échangés lors d'une requête pour chaque protocole.

| Critère | HTTP | CoAP |
|---|---:|---:|
| Temps moyen de réponse | 25,26 ms | 12,42 ms |
| Nombre de paquets | 13 | 2 |
| Données applicatives | 196 octets | 49 octets |
| Énergie estimée | 7,34 mJ | 3,61 mJ |

### Estimation énergétique

Formule utilisée : E = U × I × t.

Nous utilisons une tension de 3,3 V et un courant de référence de 88 mA correspondant à la réception Wi-Fi de l'ESP32-S3.

Cette estimation suppose un courant constant pendant la durée de la requête. Elle ne représente pas une mesure réelle de la consommation de la carte.

### Conclusion

Dans notre expérimentation, CoAP réduit :

- Le temps moyen de réponse de 50,8 %.
- Le nombre de paquets échangés de 84,6 %.
- La quantité de données applicatives de 75 %.

CoAP est donc plus léger que HTTP dans les conditions de nos tests. Cela présente un intérêt pour les objets connectés disposant de ressources limitées.


## Partie 3 – MQTT

### Implémentation

Nous utilisons Mosquitto comme broker MQTT sur le Mac et la bibliothèque PubSubClient sur l'ESP32.

Le broker utilise l'adresse IP 192.168.4.2 et le port 1883.

Deux topics sont utilisés :

- `iot/luminosity/request` : demande de la valeur du capteur.
- `iot/luminosity` : réception de la valeur au format JSON.

L'ESP32 reste connecté au broker et transmet la luminosité lorsqu'il reçoit une demande.

### Tests manuels

Abonnement au topic :

`mosquitto_sub -h 192.168.4.2 -t "iot/luminosity" -v`

Envoi d'une demande :

`mosquitto_pub -h 192.168.4.2 -t "iot/luminosity/request" -m "get"`

Exemple de réponse obtenue :

`{"luminosity":173}`

### Comparaison finale des performances

Nous avons réalisé dix requêtes pour chaque protocole à l'aide du script `src/tests/compare_protocols.py`.

Nous avons également utilisé tcpdump pour analyser les transmissions entre le Mac et l'ESP32.

| Critère | HTTP | CoAP | MQTT |
|---|---:|---:|---:|
| Transport | TCP | UDP | TCP |
| Temps moyen | 31,64 ms | 9,63 ms | 9,15 ms |
| Nombre de paquets | 13 | 2 | 3 |
| Données applicatives | 196 octets | 49 octets | 65 octets |
| Énergie estimée | 9,19 mJ | 2,80 mJ | 2,66 mJ |

### Limites de l'expérimentation

La connexion MQTT est déjà établie pendant les mesures. Les paquets de connexion et de maintien de connexion MQTT ne sont pas inclus dans le tableau, contrairement aux paquets d'établissement et de fermeture TCP observés pour HTTP.

L'estimation énergétique repose sur un courant constant de référence de 88 mA et une tension de 3,3 V. Elle ne constitue pas une mesure électrique réelle de la carte.

### Conclusion générale

HTTP est simple à utiliser, mais nécessite davantage de données et de paquets dans notre expérimentation.

CoAP est le protocole qui utilise le moins de paquets et transmet le moins de données.

MQTT obtient le meilleur temps moyen de réponse dans nos tests grâce à une connexion persistante avec le broker. Cependant, cette connexion nécessite des échanges supplémentaires pour rester active.

CoAP et MQTT présentent donc un intérêt pour les communications entre objets connectés, selon les besoins de l'application.


