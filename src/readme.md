
# Projet IoT – ESP32-S3

- **Étudiants :** Eudes KOKPATA et Abir BEN EL HADJ
- **Formation :** Master 2 Informatique – Computer and Network Systems
- **Université :** Paris-Saclay
- **Année universitaire :** 2026-2027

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

Effectuer les branchements avant de brancher la carte au câble USB.

### LED

- GPIO 42 relié à l'anode de la LED à travers une résistance de 220 Ω.
- Cathode de la LED reliée à GND.

### Capteur de luminosité

- Première patte de la photorésistance reliée à 3,3 V.
- Deuxième patte reliée au GPIO 4.
- Résistance de 10 kΩ entre le GPIO 4 et GND.

Ce montage forme un pont diviseur de tension permettant de mesurer les variations de luminosité.

## Installation et configuration du projet

Toutes les commandes sont à exécuter depuis la racine du dépôt, sauf indication contraire.

### 1. Installation des outils et des dépendances (avec Internet)

Installer Arduino IDE, le support des cartes ESP32 d'Espressif et sélectionner la carte **ESP32S3 Dev Module**.

Installer les bibliothèques Arduino suivantes :

- CoAP simple library (hirotakaster).
- PubSubClient (Nick O'Leary).

Les bibliothèques WiFi, WiFiUDP et WebServer sont fournies avec le support ESP32.

Créer et activer l'environnement virtuel Python, puis installer les dépendances :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
```

Installer Ollama, vérifier qu'il est démarré, puis télécharger le modèle :

```bash
ollama pull qwen3:1.7b
```

Installer Mosquitto sur macOS avec Homebrew :

```bash
brew install mosquitto
```

Effectuer ces installations avant de se connecter au réseau Wi-Fi de l'ESP32, car ce réseau local ne fournit pas d'accès à Internet.

### 2. Configuration du réseau Wi-Fi et téléversement

Pour éviter de publier le mot de passe Wi-Fi sur GitHub, les identifiants sont enregistrés dans le fichier `secrets.h`, ignoré par Git.

Créer ce fichier à partir du fichier exemple, s'il n'existe pas déjà :

```bash
cp secrets.example.h secrets.h
```

Personnaliser ensuite le nom et le mot de passe du réseau Wi-Fi. Le réseau utilisé pendant nos tests est `IoT_ZT`.

Brancher l'ESP32 au Mac avec le câble USB. Compiler et téléverser le programme `device-firmware.ino` avec Arduino IDE.

Connecter ensuite le Mac au réseau Wi-Fi créé par l'ESP32.

Vérifier l'adresse IP du Mac et la communication avec l'ESP32 :

```bash
ipconfig getifaddr en0
ping -c 4 192.168.4.1
```

Dans notre expérimentation, l'adresse du Mac est `192.168.4.2`.

Si elle est différente, adapter le fichier `src/core/mqtt/mosquitto.conf`, l'adresse du broker dans le code MQTT de l'ESP32 et le script de comparaison.

Téléverser à nouveau le programme si le code de l'ESP32 a été modifié.

### 3. Exécution de MCP et de l'agent IA

Vérifier qu'Ollama est démarré et que l'environnement Python est activé dans le terminal utilisé.

Tester le serveur MCP :

```bash
python src/ai/mcp/test_mcp.py
```

Lancer l'agent IA :

```bash
python src/ai/agents/agent.py
```

L'utilisateur peut alors communiquer avec l'ESP32 en langage naturel.

Utiliser `Ctrl+C` pour quitter l'agent.

### 4. Démarrage du broker MQTT

Depuis la racine du dépôt, dans un terminal dédié :

```bash
mosquitto -c src/core/mqtt/mosquitto.conf -v
```

Le broker doit rester actif pendant les tests MQTT.

Si nécessaire, autoriser les connexions entrantes de Mosquitto dans le coupe-feu du Mac.

La configuration sans authentification est uniquement destinée au réseau local de test.

### 5. Exécution des tests de performances

Vérifier que l'ESP32 et le broker MQTT sont opérationnels.

Dans un autre terminal, activer l'environnement Python et lancer le script :

```bash
source .venv/bin/activate
python src/tests/compare_protocols.py
```

Ce programme réalise dix requêtes pour chacun des trois protocoles et calcule les temps moyens de réponse.

Les tests manuels de chaque protocole sont détaillés dans les parties suivantes.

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
| GET | /api/core/sleep | Consulter l'état logique de la carte |
| GET | /api/core/wakeup | Consulter l'état logique de la carte |

L'état inactif est simulé et ne correspond pas à une véritable veille matérielle.

Exemples de tests manuels :

Allumer la LED :

```bash
curl -X POST http://192.168.4.1/api/led/on
```

Consulter l'état de la LED :

```bash
curl http://192.168.4.1/api/led/status
```

Éteindre la LED :

```bash
curl -X POST http://192.168.4.1/api/led/off
```

Passer à l'état inactif :

```bash
curl -X POST http://192.168.4.1/api/core/sleep
```

Consulter l'état de la carte :

```bash
curl http://192.168.4.1/api/core/sleep
```

Réactiver la carte :

```bash
curl -X POST http://192.168.4.1/api/core/wakeup
```

### Intelligence artificielle et MCP

Nous utilisons Ollama avec le modèle Qwen3:1.7b pour interpréter les demandes en langage naturel.

Le serveur MCP propose un outil générique permettant d'envoyer des requêtes HTTP GET et POST à l'ESP32.

L'agent IA sélectionne une action parmi les actions disponibles.

La communication suit le principe suivant :

Utilisateur → Agent IA → MCP → HTTP → ESP32.

Test du serveur MCP indépendamment de l'intelligence artificielle :

```bash
python src/ai/mcp/test_mcp.py
```

Lancement de l'agent :

```bash
python src/ai/agents/agent.py
```

Exemples de commandes testées :

- Allume la LED.
- Donne-moi l'état de la LED.
- Éteins la LED.

L'outil MCP est générique, mais l'agent IA se limite aux actions prévues dans son code (LED et état logique de la carte).

Les commandes différées et la lecture du capteur par l'agent IA ne sont pas implémentées.

## Partie 1 bis – Capteur de luminosité

Nous utilisons une photorésistance (LDR) associée à une résistance de 10 kΩ.

Le capteur est alimenté en 3,3 V et connecté au GPIO 4 de l'ESP32.

La fonction `analogRead()` permet de récupérer une valeur numérique comprise entre 0 et 4095.

Cette valeur représente la luminosité relative et non une mesure en lux.

Test HTTP :

```bash
curl http://192.168.4.1/api/luminosity
```

Exemple de résultat obtenu :

```json
{"luminosity":254}
```

Pour vérifier le fonctionnement du capteur, nous pouvons le cacher avec la main, puis l'éclairer et répéter la requête.

Nous observons alors une variation de la valeur retournée.

Ce même capteur est utilisé pour comparer les performances des protocoles HTTP, CoAP et MQTT.

## Partie 2 – CoAP

### Implémentation

Le protocole CoAP est destiné aux objets connectés disposant de ressources limitées.

Contrairement à HTTP, qui utilise TCP dans notre projet, CoAP utilise UDP.

Le serveur CoAP utilise le port 5683.

La route `/api/luminosity` permet de récupérer la valeur du capteur de luminosité au format JSON.

### Test manuel

Activer l'environnement Python, puis exécuter :

```bash
aiocoap-client coap://192.168.4.1/api/luminosity
```

Le client reçoit une valeur de luminosité au format JSON, comme lors du test HTTP.

### Comparaison des performances

Nous avons réalisé dix requêtes HTTP et dix requêtes CoAP avec un script Python afin de comparer les temps de réponse sans inclure le démarrage des clients.

Nous avons également utilisé tcpdump pour analyser les paquets échangés lors d'une requête pour chaque protocole.

| Critère | HTTP | CoAP |
|---|---:|---:|
| Temps moyen de réponse | 25,26 ms | 12,42 ms |
| Nombre de paquets | 13 | 2 |
| Charge utile TCP/UDP | 196 octets | 49 octets |
| Énergie estimée | 7,34 mJ | 3,61 mJ |

### Estimation énergétique

Formule utilisée :

E = U × I × t

Avec :

- E : énergie estimée en joules.
- U : tension en volts.
- I : courant en ampères.
- t : temps de réponse en secondes.

Nous utilisons une tension de 3,3 V et un courant de référence supposé constant de 88 mA (0,088 A).

Cette valeur est issue de la documentation technique d'Espressif :

[ESP32-S3 Series Datasheet v2.2, section 5.6.1, tableau 5-7, page 66](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf#page=66).

Elle correspond au courant de crête indiqué en réception Wi-Fi HT20, avec le processeur au repos et les périphériques désactivés.

Exemple de calcul pour HTTP :

E = 3,3 × 0,088 × 0,02526

E ≈ 0,00734 J

Soit environ 7,34 mJ.

Cette estimation suppose un courant constant pendant la durée de la requête. Elle ne représente pas une mesure réelle de la consommation de la carte.

### Conclusion de la comparaison HTTP et CoAP

Dans notre expérimentation, CoAP réduit :

- Le temps moyen de réponse de 50,8 %.
- Le nombre de paquets échangés de 84,6 %.
- La quantité de données transportées (charge utile TCP/UDP) de 75 %.

CoAP est donc plus léger que HTTP dans les conditions de nos tests.

Cela présente un intérêt pour les objets connectés disposant de ressources limitées.

## Partie 3 – MQTT

### Implémentation

MQTT est un protocole de communication basé sur un système de publication et d'abonnement.

Les communications passent par un intermédiaire appelé broker.

Nous utilisons Mosquitto comme broker MQTT sur le Mac et la bibliothèque PubSubClient sur l'ESP32.

Le broker utilise l'adresse IP 192.168.4.2 et le port 1883.

Deux topics sont utilisés :

- `iot/luminosity/request` : demande de la valeur du capteur.
- `iot/luminosity` : réception de la valeur au format JSON.

L'ESP32 reste connecté au broker et transmet la luminosité lorsqu'il reçoit une demande.

### Tests manuels

Dans un premier terminal, démarrer le broker Mosquitto :

```bash
mosquitto -c src/core/mqtt/mosquitto.conf -v
```

Laisser ce terminal ouvert.

Dans un deuxième terminal, s'abonner au topic de luminosité :

```bash
mosquitto_sub -h 192.168.4.2 -t "iot/luminosity" -v
```

Dans un troisième terminal, envoyer une demande :

```bash
mosquitto_pub -h 192.168.4.2 -t "iot/luminosity/request" -m "get"
```

Exemple de réponse obtenue dans le terminal d'abonnement :

```json
{"luminosity":173}
```

### Comparaison finale des performances

Nous avons réalisé dix requêtes pour chaque protocole à l'aide du script `src/tests/compare_protocols.py`.

Pour reproduire cette comparaison, laisser le broker MQTT actif et exécuter :

```bash
source .venv/bin/activate
python src/tests/compare_protocols.py
```

Nous avons également utilisé tcpdump pour analyser les transmissions entre le Mac et l'ESP32.

| Critère | HTTP | CoAP | MQTT |
|---|---:|---:|---:|
| Transport | TCP | UDP | TCP |
| Temps moyen | 31,64 ms | 9,63 ms | 9,15 ms |
| Nombre de paquets | 13 | 2 | 3 |
| Charge utile TCP/UDP | 196 octets | 49 octets | 65 octets |
| Énergie estimée | 9,19 mJ | 2,80 mJ | 2,66 mJ |

### Reproduction des captures réseau

Les captures sont effectuées sur l'interface Wi-Fi `en0`, entre le Mac et l'ESP32.

Vérifier le nom de l'interface si nécessaire.

Pour chaque protocole, lancer la capture dans un terminal, exécuter la requête dans un autre terminal, puis arrêter la capture avec `Ctrl+C` avant de lire le fichier.

#### Capture HTTP

Dans un premier terminal :

```bash
sudo tcpdump -i en0 -n -w /tmp/http.pcap 'host 192.168.4.1 and tcp port 80'
```

Dans un deuxième terminal :

```bash
curl http://192.168.4.1/api/luminosity
```

Arrêter la capture avec `Ctrl+C`, puis lire le fichier :

```bash
sudo tcpdump -nn -r /tmp/http.pcap
```

#### Capture CoAP

Dans un premier terminal :

```bash
sudo tcpdump -i en0 -n -w /tmp/coap.pcap 'host 192.168.4.1 and udp port 5683'
```

Dans un deuxième terminal, avec l'environnement Python activé :

```bash
aiocoap-client coap://192.168.4.1/api/luminosity
```

Arrêter la capture avec `Ctrl+C`, puis lire le fichier :

```bash
sudo tcpdump -nn -r /tmp/coap.pcap
```

#### Capture MQTT

Le broker et l'abonnement MQTT doivent être actifs avant la capture.

Dans un terminal :

```bash
sudo tcpdump -i en0 -n -w /tmp/mqtt.pcap 'host 192.168.4.1 and tcp port 1883'
```

Dans un autre terminal :

```bash
mosquitto_pub -h 192.168.4.2 -t "iot/luminosity/request" -m "get"
```

Arrêter la capture avec `Ctrl+C`, puis lire le fichier :

```bash
sudo tcpdump -nn -r /tmp/mqtt.pcap
```

Pour calculer la quantité de données transportées, nous additionnons les longueurs de charge utile TCP ou UDP des paquets de l'échange étudié.

Les en-têtes réseau et les échanges locaux entre le client MQTT et le broker, tous deux sur le Mac, ne sont pas comptés.

### Limites de l'expérimentation

La connexion MQTT est déjà établie pendant les mesures.

Les paquets de connexion et de maintien de connexion MQTT ne sont pas inclus dans le tableau, contrairement aux paquets d'établissement et de fermeture TCP observés pour HTTP.

Les résultats peuvent varier selon les conditions du réseau et la charge des équipements.

L'estimation énergétique repose sur un courant constant de référence de 88 mA et une tension de 3,3 V.

Le temps mesuré est celui de la requête de bout en bout, et non le temps d'activité radio de l'ESP32.

Cette estimation ne constitue pas une mesure électrique réelle de la carte.

Pour une estimation plus précise, il faudrait distinguer les durées et les courants de chaque état matériel (émission, réception, repos et veille), ou mesurer directement le courant de la carte.

## Difficultés rencontrées et solutions apportées

### 1. Communication CoAP

Lors des premiers tests, le client CoAP ne recevait pas de réponse exploitable, alors que le serveur HTTP fonctionnait correctement.

Nous avons donc vérifié la connexion réseau avec une requête HTTP afin d'écarter un problème de Wi-Fi.

Nous avons ensuite identifié un problème concernant le token CoAP.

Nous avons modifié la réponse du serveur pour transmettre le token de la requête initiale.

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

## Organisation du code

```text
device-firmware/
├── README.md
├── device-firmware.ino
├── secrets.example.h
└── src/
    ├── core/
    │   ├── wifi/
    │   ├── http/
    │   ├── coap/
    │   ├── mqtt/
    │   └── sleep/
    ├── sensors/
    │   └── luminosity/
    ├── ai/
    │   ├── mcp/
    │   └── agents/
    ├── tests/
    │   └── compare_protocols.py
    ├── readme.md
    └── requirements.txt
```

- `device-firmware.ino` : programme principal et mise en place du réseau Wi-Fi.
- `core/` : modules Wi-Fi, HTTP, CoAP, MQTT et veille.
- `sensors/luminosity/` : gestion du capteur de luminosité.
- `ai/mcp/` : serveur MCP et programme de test.
- `ai/agents/` : agent utilisant l'intelligence artificielle.
- `tests/compare_protocols.py` : comparaison des temps de réponse.
- `requirements.txt` : dépendances Python.

## Gestion des versions avec Git

Les différentes étapes du projet sont identifiées par des tags Git.

| Tag | Partie correspondante |
|---|---|
| http | Mise en place du LAN, HTTP, IA et MCP |
| sensor | Implémentation du capteur de luminosité |
| coap | Implémentation de CoAP et comparaison des performances |
| mqtt | Implémentation de MQTT et comparaison finale |

Afficher les tags :

```bash
git tag
```

Afficher l'historique des commits :

```bash
git log --oneline --decorate -15
```

La documentation finale est disponible sur la branche `feature/core-services-sleep-wakeup`.

## Conclusion générale

Ce projet nous a permis de mettre en place un objet connecté à l'aide d'un ESP32-S3 et d'étudier plusieurs protocoles de communication utilisés dans le domaine de l'IoT.

Nous avons créé un réseau local, contrôlé une LED à distance, intégré une intelligence artificielle avec MCP et ajouté un capteur de luminosité.

Nous avons ensuite comparé les protocoles HTTP, CoAP et MQTT.

HTTP est simple à utiliser, mais nécessite davantage de données et de paquets dans notre expérimentation.

CoAP est le protocole qui utilise le moins de paquets et transmet le moins de données.

MQTT obtient le meilleur temps moyen de réponse dans nos tests, avec une connexion persistante au broker. Cependant, cette connexion nécessite des échanges supplémentaires pour rester active.

CoAP et MQTT présentent donc un intérêt pour les communications entre objets connectés, selon les besoins de l'application.

Ce projet nous a également permis de comprendre l'importance du choix de la méthode de mesure, de l'analyse des transmissions réseau et de la prise en compte des limites expérimentales lors d'une comparaison de protocoles.
