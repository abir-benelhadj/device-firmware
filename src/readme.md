# Projet IoT – ESP32-S3

**Étudiants :** Eudes KOKPATA et Abir BEN EL HADJ
**Formation :** Master 2 Informatique – Computer and Network Systems
**Université :** Paris-Saclay
**Année universitaire :** 2026-2027

## Introduction

L'objectif de ce projet est de mettre en place un objet connecté à l'aide d'un ESP32-S3, puis d'étudier différents protocoles de communication utilisés dans le domaine de l'IoT.

Dans un premier temps, nous avons créé un réseau local et un serveur HTTP permettant de contrôler une LED. Nous avons ensuite intégré une intelligence artificielle générative et un serveur MCP afin de commander l'ESP32 en langage naturel.

Dans un second temps, nous avons ajouté un capteur de luminosité et implémenté les protocoles CoAP et MQTT.

Enfin, nous avons comparé les trois protocoles en étudiant les temps de réponse, les transmissions réseau et la consommation énergétique estimée.

## Matériel utilisé

- ESP32-S3 DevKit C1.
- Breadboard.
- LED externe.
- Résistance de 220 Ω.
- Photorésistance (LDR).
- Résistance de 10 kΩ.
- Fils de connexion.
- MacBook.

## Outils et technologies utilisés

| Outil | Utilisation |
|---|---|
| Arduino IDE | Compilation et téléversement du programme |
| Visual Studio Code | Développement du code |
| C++ | Programmation de l'ESP32 |
| Python | Agent IA, serveur MCP et tests de performances |
| Ollama | Exécution locale du modèle IA |
| Qwen3:1.7b | Interprétation du langage naturel |
| curl | Tests HTTP |
| aiocoap | Tests CoAP |
| Mosquitto | Broker MQTT |
| PubSubClient | Communication MQTT sur l'ESP32 |
| tcpdump | Analyse des transmissions réseau |
| Git et GitHub | Gestion des versions du projet |

## Branchement des composants

## Installation et configuration du projet

### 1. Configuration d'Arduino IDE

Sélectionner la carte ESP32S3 Dev Module dans Arduino IDE et installer les bibliothèques suivantes :

- CoAP simple library (hirotakaster).
- PubSubClient (Nick O'Leary).

Les bibliothèques WiFi, WiFiUDP et WebServer sont fournies avec le support ESP32.

### 2. Configuration du réseau Wi-Fi

Pour éviter de publier le mot de passe Wi-Fi sur GitHub, les identifiants sont enregistrés dans le fichier `secrets.h`.

Créer ce fichier à partir du fichier exemple :

`cp secrets.example.h secrets.h`

Personnaliser ensuite le nom et le mot de passe du réseau Wi-Fi.

Compiler et téléverser le programme `device-firmware.ino` sur l'ESP32.

Connecter le Mac au réseau Wi-Fi créé par l'ESP32.

### 3. Configuration de l'environnement Python

Depuis la racine du projet, créer un environnement virtuel :

`python3 -m venv .venv`

Activer l'environnement :

`source .venv/bin/activate`

Installer les dépendances :

`pip install -r src/requirements.txt`

### 4. Configuration de l'intelligence artificielle

Installer Ollama, puis télécharger le modèle utilisé :

`ollama pull qwen3:1.7b`

Vérifier qu'Ollama est démarré.

Tester le serveur MCP :

`python src/ai/mcp/test_mcp.py`

Lancer l'agent IA :

`python src/ai/agents/agent.py`

L'utilisateur peut alors communiquer avec l'ESP32 en langage naturel.

### 5. Configuration de MQTT

Installer Mosquitto sur macOS :

`brew install mosquitto`

Vérifier l'adresse IP du Mac sur le réseau de l'ESP32 :

`ipconfig getifaddr en0`

Dans notre expérimentation, cette adresse est 192.168.4.2. Si elle est différente, adapter le fichier `mosquitto.conf`, le code MQTT de l'ESP32 et le script de comparaison.

Démarrer le broker :

`mosquitto -c src/core/mqtt/mosquitto.conf -v`

Le broker doit rester actif pendant les tests MQTT. La configuration sans authentification est uniquement destinée au réseau local de test.

### 6. Exécution des tests de performances

Vérifier que l'ESP32 et le broker MQTT sont opérationnels.

Lancer le script de comparaison :

`python src/tests/compare_protocols.py`

Ce programme réalise dix requêtes pour chacun des trois protocoles et calcule les temps moyens de réponse.

### LED

- GPIO 42 relié à l'anode de la LED à travers une résistance de 220 Ω.
- Cathode de la LED reliée à GND.

### Capteur de luminosité

- Première patte de la photorésistance reliée à 3,3 V.
- Deuxième patte reliée au GPIO 4.
- Résistance de 10 kΩ entre le GPIO 4 et GND.

Ce montage forme un pont diviseur de tension permettant de mesurer les variations de luminosité.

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


## Difficultés rencontrées et solutions apportées

### 1. Communication CoAP

Lors des premiers tests, le client CoAP ne recevait pas de réponse exploitable, alors que le serveur HTTP fonctionnait correctement.

Nous avons donc vérifié la connexion réseau avec une requête HTTP afin d'écarter un problème de Wi-Fi.

Nous avons ensuite identifié un problème concernant le token CoAP. Nous avons modifié la réponse du serveur pour transmettre le token de la requête initiale.

Après cette correction, le client CoAP a pu récupérer la valeur du capteur.

### 2. Comparaison des temps de réponse

Au départ, nous avons utilisé la commande `time` pour mesurer les temps d'exécution de curl et aiocoap-client.

Les premiers résultats étaient les suivants :

| Protocole | Temps moyen |
|---|---:|
| HTTP | 40 ms |
| CoAP | 119,8 ms |

Cependant, cette méthode incluait le temps de démarrage des programmes, notamment celui de Python pour CoAP.

Pour améliorer la comparaison, nous avons créé un script Python qui initialise les clients avant de commencer les mesures.

Les nouveaux résultats étaient les suivants :

| Protocole | Temps moyen |
|---|---:|
| HTTP | 25,26 ms |
| CoAP | 12,42 ms |

Cette étape nous a permis de comprendre l'importance de la méthode de mesure dans une comparaison de performances.

### 3. Connexion au broker MQTT

Lors des premiers tests MQTT, les clients ne parvenaient pas à communiquer correctement avec le broker Mosquitto.

Nous avons vérifié la configuration du broker et les autorisations réseau du Mac.

Après avoir autorisé les connexions entrantes de Mosquitto dans le coupe-feu, la communication MQTT a fonctionné.

### 4. Analyse des transmissions réseau

Nous avons utilisé tcpdump sur l'interface Wi-Fi en0 pour capturer les échanges entre le Mac et l'ESP32.

Nous avons distingué les paquets contenant les données utiles des paquets nécessaires à la gestion des connexions.

Dans le cas de MQTT, les messages PINGREQ et PINGRESP ont été identifiés comme des messages de maintien de connexion et séparés des échanges liés à la demande de luminosité.

### 5. Estimation de la consommation énergétique

Nous ne disposons pas de mesures électriques directes de la consommation de l'ESP32.

Nous avons donc utilisé une estimation simplifiée à partir de la tension, d'un courant de référence et du temps de réponse.

Cette méthode permet d'obtenir un ordre de grandeur théorique, mais ne tient pas compte précisément des différents états matériels de la carte, des durées réelles de transmission et de réception, ni de la consommation entre les requêtes.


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


