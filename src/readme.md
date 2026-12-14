# Compte rendu de TP — Projet IoT sur ESP32-S3

- Eudes KOKPATA et Abir BEN EL HADJ
- Master 2 Informatique – Computer and Network Systems
- Université Paris-Saclay | 2026–2027

## Objectif du TP

Le but de ce TP est de comprendre comment un objet connecté communique sur un réseau et comment le choix d'un protocole peut influencer les transmissions, le temps de réponse et l'énergie consommée.

On utilise un ESP32-S3 avec une LED et un capteur de luminosité. On commence par HTTP pour comprendre la communication client/serveur. On ajoute ensuite une IA et MCP pour commander l'objet en langage naturel. On utilise le capteur comme source de données commune pour comparer HTTP et CoAP, puis on passe à MQTT pour étudier une communication basée sur les événements.

L'objectif n'est donc pas seulement de faire fonctionner trois protocoles, mais de comprendre dans quelles situations chacun est intéressant et quelles sont les limites de nos mesures.

## Matériel et environnement de travail

On utilise le matériel suivant : ESP32-S3 DevKit C1, breadboard, LED externe, résistance de 220 Ω, photorésistance LDR, résistance de 10 kΩ, fils de connexion et MacBook.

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

## Préparation et installation

On effectue les installations avec Internet avant de se connecter au point d’accès de l’ESP32. Dans Arduino IDE, on installe le support ESP32 d’Espressif et les bibliothèques CoAP simple (hirotakaster) et PubSubClient (Nick O’Leary). On sélectionne la carte ESP32S3 Dev Module. WiFi, WiFiUDP et WebServer sont fournis avec le support ESP32.

On récupère le dépôt et on prépare l’environnement Python :

```bash
git clone -b feature/core-services-sleep-wakeup https://github.com/abir-benelhadj/device-firmware.git
cd device-firmware
python3 -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
```

Après installation et démarrage d’Ollama, on télécharge le modèle et on installe Mosquitto sur macOS :

```bash
ollama pull qwen3:1.7b
brew install mosquitto
```

On crée `secrets.h` à partir de `secrets.example.h` uniquement si ce fichier n’existe pas déjà. Il contient les identifiants Wi-Fi et reste exclu de Git.

```bash
cp secrets.example.h secrets.h
```

On effectue les branchements hors tension, puis on branche la carte par USB et on téléverse `device-firmware.ino`. Si l’adresse du Mac diffère de 192.168.4.2, on adapte `mosquitto.conf`, l’adresse du broker dans le firmware et les scripts concernés avant de téléverser à nouveau. Les commandes du rapport sont exécutées depuis la racine du dépôt. Le broker sans authentification est réservé au réseau local de test.

## 1. Mise en place du LAN et du serveur HTTP

Avant de pouvoir commander un objet connecté, on doit établir la communication réseau. On configure l’ESP32 en point d’accès Wi-Fi. Le Mac se connecte au réseau IoT_ZT. L’ESP32 possède l’adresse 192.168.4.1 et le Mac reçoit l’adresse 192.168.4.2. On vérifie la communication avec ping avant de tester le serveur HTTP sur le port 80.

```bash
ipconfig getifaddr en0
ping -c 4 192.168.4.1
```

![Vérification du LAN : quatre réponses, aucune perte de paquets (capture fournie, p. 2).](images/figure_01.png)

*Figure 1 – Vérification du LAN : quatre réponses, aucune perte de paquets (capture fournie, p. 2).*

On commence avec HTTP, car il permet de tester facilement les échanges entre un client et un serveur. On crée une API REST sur l’ESP32 : dans notre projet, une requête GET permet de consulter un état et une requête POST permet de le modifier. On vérifie d’abord le fonctionnement de la communication avant de passer à des protocoles plus adaptés à l’IoT.

```bash
curl -i http://192.168.4.1/api/led/status
curl -i -X POST http://192.168.4.1/api/led/on
curl -i -X POST http://192.168.4.1/api/led/off
```

### Serveur HTTP et commandes manuelles

![Schéma des échanges HTTP entre le Mac et l’ESP32](images/schema_http.png)

*Schéma A – On ouvre une connexion TCP, on envoie une requête HTTP, puis on reçoit la réponse. Les échanges de fermeture sont représentés de manière simplifiée.*

On branche la LED sur le GPIO 42 à travers une résistance de 220 Ω, avec la cathode reliée à GND. La résistance limite le courant qui traverse la LED.

```text
GPIO 42 ── Résistance 220 Ω ── Anode LED | Cathode ── GND
```

Ce schéma précise le branchement électrique de la LED. La photo de notre montage réel est présentée dans la partie 1 bis. On vérifie d’abord son état, puis on l’allume et on l’éteint à distance. Après chaque commande, on consulte son état avec GET.

![État initial de la LED : off et réponse HTTP 200 OK.](images/figure_02.png)

*Figure 2 – État initial de la LED : off et réponse HTTP 200 OK.*

![Requête POST /api/led/on et vérification de l’état on.](images/figure_03.png)

*Figure 3 – Requête POST /api/led/on et vérification de l’état on.*

![Requête POST /api/led/off et vérification de l’état off.](images/figure_04.png)

*Figure 4 – Requête POST /api/led/off et vérification de l’état off.*

Les réponses HTTP 200 OK et les états retournés confirment que les routes fonctionnent. On peut également gérer un état logique actif ou inactif avec les routes sleep et wakeup. Il ne s’agit pas d’une veille matérielle réelle. Les captures fournies ne montrent pas ce dernier test.

### IA générative et MCP
MCP (Model Context Protocol) est un protocole qui standardise la communication entre une application d'intelligence artificielle et des outils ou des sources de données externes. Un serveur MCP expose des outils avec une description et des paramètres définis ; un client MCP peut les découvrir et les appeler. MCP fournit ainsi une interface commune pour relier une application IA à des fonctions concrètes.

Dans notre projet, MCP permet de relier l'agent IA aux commandes de l'ESP32. L'IA interprète la demande en langage naturel, puis le programme Python appelle un outil MCP qui transmet la requête HTTP à la carte. Cette séparation permet de faire évoluer l'interprétation des demandes et la communication avec l'ESP32 indépendamment. Le serveur centralise aussi l'envoi des requêtes, la vérification des méthodes et du préfixe des routes autorisés, ainsi que le retour des résultats. L'agent peut alors construire sa réponse à partir de l'état réellement renvoyé par la carte.

On souhaite ainsi commander la LED sans avoir à connaître les routes de l'API ni à écrire directement les requêtes HTTP. On utilise Ollama avec le modèle Qwen3:1.7b, un agent Python et un serveur MCP. Le serveur expose un outil générique, `requete_esp32`, qui reçoit une méthode GET ou POST et une route, ce qui évite de créer un outil différent pour chaque action. Dans notre implémentation, le programme Python associe l'action choisie par l'IA à la méthode et à la route correspondantes, puis appelle cet outil via le client MCP.

![Schéma de la chaîne IA, MCP et HTTP](images/schema_mcp.png)

*Schéma B – On transforme une demande en langage naturel en une requête HTTP grâce à MCP.*

```bash
source .venv/bin/activate
python src/ai/mcp/test_mcp.py
ollama list
python src/ai/agents/agent.py
```

![Test direct de l'outil MCP](images/capture_test_mcp.png)

*Capture complémentaire – On teste MCP sans l'agent IA : la requête POST retourne HTTP 200 OK et l'état de la LED est on (document de captures, p. 3).*

![Modèle Qwen3:1.7b installé localement.](images/figure_05.png)

*Figure 5 – Modèle Qwen3:1.7b installé localement.*

![Commandes en langage naturel, appels MCP et réponses HTTP 200 OK (p. 3).](images/figure_06.png)

*Figure 6 – Commandes en langage naturel, appels MCP et réponses HTTP 200 OK (p. 3).*

On observe que les demandes « Allume la LED », « Donne-moi l’état de la LED » et « Éteins la LED » déclenchent les bonnes routes HTTP. L’outil MCP reste générique, mais l’agent ne connaît que les actions prévues dans son code. Les demandes différées ne sont pas prises en charge.

On peut également tester directement les routes de veille logique :

```bash
curl -i -X POST http://192.168.4.1/api/core/sleep
curl http://192.168.4.1/api/core/sleep
curl -i -X POST http://192.168.4.1/api/core/wakeup
curl http://192.168.4.1/api/core/wakeup
```

Ces commandes sont documentées dans le README, mais on ne dispose pas ici de capture de leur résultat. La lecture du capteur par l’agent IA n’est pas implémentée non plus.

## 1 bis. Capteur de luminosité

Avec la LED, on a testé la commande d’un actionneur. On ajoute maintenant un capteur pour récupérer des informations sur l’environnement. On choisit une photorésistance (LDR). Sa résistance diminue quand la lumière augmente. On réalise un pont diviseur de tension : la LDR est reliée au 3,3 V et au GPIO 4, puis une résistance de 10 kΩ relie le GPIO 4 à GND. On lit la tension avec analogRead(4), qui fournit une valeur numérique de 0 à 4095, et non une mesure en lux.

<p align="center">
  <img src="images/maquette_reelle.jpeg" alt="Photo réelle du montage ESP32-S3 sur breadboard avec photorésistance, LED rouge et résistances" width="420">
</p>

*Figure 7 – Photo réelle de notre montage pendant le TP.*

Sur cette photo, on retrouve la photorésistance et sa résistance en haut à gauche, la LED rouge et sa résistance en haut à droite, ainsi que l’ESP32-S3 au centre de la breadboard. On utilise le GPIO 4 pour lire le capteur et le GPIO 42 pour commander la LED. La carte est alimentée par USB. On présente ici le montage que l’on a réellement utilisé pour les tests.

On ajoute la route `/api/luminosity` au serveur HTTP pour accéder à la mesure à distance. Le même capteur est utilisé avec les trois protocoles, afin de comparer la transmission de la même information plutôt que trois opérations différentes. On fait varier la lumière reçue par le capteur et on répète la requête pour observer les valeurs retournées.

```bash
curl -i http://192.168.4.1/api/luminosity
```

![Plusieurs lectures de luminosité avec HTTP : les valeurs changent (p. 5).](images/figure_08.png)

*Figure 8 – Plusieurs lectures de luminosité avec HTTP : les valeurs changent (p. 5).*

## 2. Passage au CoAP
CoAP (Constrained Application Protocol) est un protocole de communication conçu pour les objets connectés disposant de ressources limitées en mémoire, en puissance de calcul ou en énergie. Comme HTTP, il repose sur un modèle de requête/réponse : un client accède à une ressource identifiée par une URI et peut utiliser des méthodes comme GET ou POST.

Par rapport à HTTP sur TCP utilisé dans notre projet, CoAP présente plusieurs avantages pour un objet connecté. Son format binaire compact réduit la taille des messages et le volume de données à transmettre. En utilisant UDP, il évite également les échanges nécessaires à l'établissement d'une connexion TCP avant la requête. Cela peut réduire le trafic réseau et le temps d'activité radio, avec un intérêt potentiel pour la consommation d'énergie. CoAP peut néanmoins utiliser des messages confirmables et des retransmissions pour fiabiliser les échanges. Ces avantages ne garantissent pas un temps de réponse toujours plus court : les performances dépendent aussi des conditions du réseau et de l'implémentation.

HTTP permet déjà de récupérer la luminosité, mais on souhaite réduire les échanges nécessaires, car un objet connecté peut avoir des ressources limitées. On ajoute donc un serveur CoAP sur l’ESP32 avec la bibliothèque CoAP simple. CoAP utilise UDP sur le port 5683 dans notre projet, alors que HTTP utilise TCP. On conserve le même capteur et la même route pour comparer les échanges.
![Schéma des échanges CoAP](images/schema_coap.png)

*Schéma C – On envoie une demande CoAP sur UDP et on reçoit la réponse associée grâce au token. Le schéma représente l’échange de deux datagrammes observé pendant le TP ; CoAP peut aussi retransmettre des messages si nécessaire.*

```bash
curl http://192.168.4.1/api/luminosity
aiocoap-client coap://192.168.4.1/api/luminosity
```

![Réponse HTTP.](images/figure_09.png)

*Figure 9 – Réponse HTTP.*

![Réponse CoAP : la valeur est proche de celle obtenue avec HTTP.](images/figure_10.png)

*Figure 10 – Réponse CoAP : la valeur est proche de celle obtenue avec HTTP.*

### Analyse des transmissions

On capture une requête par protocole avec tcpdump sur l’interface Wi-Fi en0. On compte les paquets et on additionne les longueurs de charge utile TCP ou UDP, sans les en-têtes de transport.

```bash
sudo tcpdump -i en0 -n -w /tmp/http.pcap \
'host 192.168.4.1 and tcp port 80'
sudo tcpdump -i en0 -n -w /tmp/coap.pcap \
'host 192.168.4.1 and udp port 5683'
```

On lance une capture à la fois, puis on envoie la requête correspondante dans un autre terminal. On arrête la capture avec Ctrl+C avant de relire le fichier :

```bash
sudo tcpdump -nn -r /tmp/http.pcap
sudo tcpdump -nn -r /tmp/coap.pcap
```

![Capture HTTP : connexion, requête, retransmission, réponse et fermeture.](images/figure_11.png)

*Figure 11 – Capture HTTP : connexion, requête, retransmission, réponse et fermeture.*

![Capture CoAP : deux datagrammes UDP.](images/figure_12.png)

*Figure 12 – Capture CoAP : deux datagrammes UDP.*

| Critère | HTTP | CoAP |
| --- | --- | --- |
| Paquets capturés | 15 | 2 |
| Charge utile totale | 284 octets | 49 octets |
| Sans retransmission | 196 octets | 49 octets |

HTTP : 88 + 88 + 90 + 18 = 284 octets, dont une retransmission de 88 octets. CoAP : 21 + 28 = 49 octets. On observe 86,7 % de paquets en moins et 82,7 % de charge utile en moins avec CoAP sur cet échange, retransmission HTTP comprise. Les paquets de contrôle TCP n’ont pas de charge utile mais occupent quand même le réseau. On compare donc ici les paquets et leur charge utile, pas le volume radio total.

### Temps de réponse et énergie estimée

On utilise compare_http_coap.py pour envoyer dix requêtes par protocole et mesurer le temps entre l’envoi et la réception. On initialise les clients avant les mesures, puis on calcule la moyenne. On utilise `time.perf_counter()` juste avant l’envoi et après la réception de la réponse ; la différence est convertie en millisecondes. Cela évite de confondre le temps de démarrage d’un outil avec le temps de communication. On a effectué deux séries de tests.

```bash
python src/tests/compare_http_coap.py
```

![Première série : plusieurs réponses CoAP durent près de trois secondes (p. 10).](images/figure_13.png)

*Figure 13 – Première série : plusieurs réponses CoAP durent près de trois secondes (p. 10).*

![Dernière série : plusieurs réponses HTTP durent près de trois secondes (p. 21).](images/figure_14.png)

*Figure 14 – Dernière série : plusieurs réponses HTTP durent près de trois secondes (p. 21).*

| Série | HTTP moyen | CoAP moyen | HTTP estimée | CoAP estimée |
| --- | --- | --- | --- | --- |
| 1 | 40,87 ms | 1 446,37 ms | 11,87 mJ | 420,03 mJ |
| 2 | 1 496,96 ms | 12,39 ms | 434,72 mJ | 3,60 mJ |

On remarque que les délais sont très variables. Les pics peuvent être liés aux retransmissions ou aux délais de traitement, mais leur cause exacte n’a pas été vérifiée. On ne peut donc pas conclure qu’un protocole est toujours plus rapide.

### Méthode énergétique et limites

On ne dispose pas d’une mesure directe du courant électrique. On utilise donc une estimation à courant constant :

**E = U × I × t**

On prend U = 3,3 V, I = 0,088 A (courant de référence supposé) et t en secondes. On utilise comme référence la [fiche technique ESP32-S3 d’Espressif](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf), rubrique consommation Wi-Fi en réception. Ce courant ne représente pas la consommation moyenne de la carte entière. Par exemple, pour CoAP lors de la deuxième série :

E = 3,3 × 0,088 × 0,01239 ≈ 0,00360 J, soit 3,60 mJ.

Cette valeur représente un ordre de grandeur calculé à partir du temps de réponse. Elle ne représente pas une mesure électrique réelle de la carte. Pour une estimation plus précise, on devrait distinguer les phases d’émission, de réception, de repos et de veille, avec leurs courants et leurs durées respectifs. Le modèle serait alors `E ≈ U × Σ(I_état × t_état)`. On n’a pas mesuré ces durées ni ces courants ; on ne peut donc pas appliquer ce modèle plus précis à nos captures. De plus, le temps de réponse de bout en bout n’est pas le temps exact d’activité radio de la carte.

### Résultats de la première version (avant les nouveaux tests)

Le README conserve les résultats des premières expérimentations. On les présente séparément pour retracer l’évolution du TP : ils ne remplacent pas les deux nouvelles séries ci-dessus.

| Critère | HTTP | CoAP |
|---|---:|---:|
| Temps moyen | 25,26 ms | 12,42 ms |
| Paquets | 13 | 2 |
| Charge utile | 196 octets | 49 octets |
| Énergie estimée | 7,34 mJ | 3,61 mJ |

Ces premiers résultats favorisaient CoAP, mais les nouvelles séries montrent que les temps de réponse restent sensibles aux conditions expérimentales.

## 3. Passage à MQTT : publication autonome

MQTT (Message Queuing Telemetry Transport) est un protocole de messagerie léger, adapté aux objets connectés. Il repose sur un modèle de publication/abonnement : un appareil publie un message sur un sujet appelé topic, et les clients abonnés à ce topic reçoivent le message par l'intermédiaire d'un serveur appelé broker(mosquitto). Contrairement aux échanges HTTP et CoAP sur demande utilisés dans notre projet, le client n'a donc pas besoin d'envoyer une requête pour chaque nouvelle mesure. Dans notre implémentation, MQTT utilise une connexion TCP persistante sur le port 1883.

Dans notre projet, MQTT sert à transmettre automatiquement les variations de luminosité. L'ESP32 lit le capteur toutes les 200 ms et publie une nouvelle valeur sur le topic `iot/luminosity` lorsque la différence avec la dernière valeur publiée atteint au moins 50 unités. Le broker Mosquitto, installé sur le Mac à l'adresse 192.168.4.2, reçoit ces publications et les transmet aux clients abonnés. On utilise la bibliothèque PubSubClient sur l'ESP32. Une valeur initiale est publiée après la connexion au broker et une demande manuelle reste possible.

L'intérêt de ce fonctionnement est d'éviter les requêtes répétées lorsque la luminosité varie peu. Les lectures du capteur restent locales à l'ESP32 ; seules les variations suffisantes déclenchent une publication automatique. Le broker permet aussi de distribuer une même mesure à plusieurs clients abonnés sans que l'ESP32 ait à gérer chacun d'eux directement. Grâce à l'option retain utilisée dans notre code, un nouveau client abonné reçoit immédiatement la dernière valeur conservée par le broker.

Dans la première version, on utilisait MQTT en requête/réponse : le Mac publiait `get` sur `iot/luminosity/request` et l’ESP32 répondait sur `iot/luminosity`. On a mesuré les résultats historiques suivants avec `compare_protocols.py` (dix requêtes par protocole) :

| Critère | HTTP | CoAP | MQTT sur demande |
|---|---:|---:|---:|
| Temps moyen | 31,64 ms | 9,63 ms | 9,15 ms |
| Paquets | 13 | 2 | 3 |
| Charge utile | 196 o | 49 o | 65 o |
| Énergie estimée | 9,19 mJ | 2,80 mJ | 2,66 mJ |

La connexion MQTT était déjà établie. Ces chiffres ne mesurent pas la nouvelle version autonome ; les publications spontanées et les messages retenus pourraient perturber l’ancien script.

Après la recommandation du professeur, on modifie MqttManage.cpp : l’ESP32 lit le capteur toutes les 200 ms et compare la mesure à la dernière valeur publiée. Une différence d’au moins 50 unités déclenche une publication sur iot/luminosity. Le broker garde le dernier message retenu sur ce topic grâce au mécanisme `retain`, ce qui permet à un nouveau client abonné de recevoir immédiatement la dernière valeur disponible. On garde également la possibilité d’une demande manuelle.

On distingue bien les cinq lectures locales par seconde (aucune requête réseau nécessaire) des publications MQTT : si la variation reste inférieure au seuil, aucune nouvelle mesure n’est publiée. Le seuil de 50 unités est un choix de notre implémentation pour éviter de publier à chaque petite fluctuation ; ce ne sont pas 50 lux. La connexion MQTT reste active et peut générer des messages de maintien de connexion.

### Architecture réseau MQTT

```mermaid
flowchart LR
    subgraph ESP["ESP32 — 192.168.4.1"]
        LDR["Capteur LDR"] --> P["Client MQTT : PubSubClient"]
    end
    subgraph MAC["Mac — 192.168.4.2"]
        B["Broker Mosquitto · TCP 1883"]
        C["Client abonné · mosquitto_sub"]
        C -->|"1. SUBSCRIBE : iot/luminosity"| B
        B -->|"3. Transmission de la valeur"| C
    end
    P -->|"2. PUBLISH : iot/luminosity"| B
    classDef esp fill:#dff5f3,stroke:#167c80,color:#15383b
    classDef broker fill:#f0e9fb,stroke:#7552a3,color:#392958
    classDef client fill:#e5effa,stroke:#3469a4,color:#183a64
    class LDR,P esp
    class B broker
    class C client
```

*Schéma D – Architecture MQTT de notre TP.*

On s’abonne une seule fois au topic de luminosité. L’ESP32 publie une valeur vers le broker, qui la transmet au client abonné. Le broker et le client abonné sont tous les deux sur le Mac. On n’a donc pas besoin de demander chaque nouvelle valeur au capteur.

### Algorithme de publication autonome de l’ESP32

```mermaid
flowchart TD
    A(["Connexion au broker"]) --> B["Lire le capteur et publier la valeur initiale"]
    B --> C["Mémoriser la dernière valeur publiée avec succès"]
    C --> D["Attendre la prochaine lecture : 200 ms"]
    D --> E["Lire la luminosité actuelle"]
    E --> F{"Différence absolue avec la dernière valeur publiée ≥ 50 ?"}
    F -->|Oui| G["Publier la nouvelle valeur sur iot/luminosity"]
    G --> H{"Publication réussie ?"}
    H -->|Oui| C
    H -->|Non| D
    F -->|Non| I["Ne rien publier"]
    I --> D
    classDef step fill:#e3f3f5,stroke:#167c80,color:#15383b
    classDef decision fill:#fff1d9,stroke:#b77924,color:#53350e
    classDef publish fill:#e0f3e7,stroke:#2c8552,color:#16472c
    class A,B,C,D,E,I step
    class F,H decision
    class G publish
```

*Schéma E – Boucle de mesure et de décision dans l’ESP32, en fonctionnement nominal après connexion et publication initiale réussie.*

Par exemple, si la dernière valeur publiée est 250 et que la mesure suivante vaut 270, on ne transmet rien. Si une mesure atteint 310, la différence vaut 60 : on publie 310 et on prend cette valeur comme nouvelle référence après une publication réussie. On continue ensuite à lire le capteur. Les messages de maintien de connexion et la demande manuelle restent possibles, mais ils ne sont pas représentés dans cet algorithme simplifié.

```bash
mosquitto -c src/core/mqtt/mosquitto.conf -v
mosquitto_sub -h 192.168.4.2 -t "iot/luminosity" -v
```

On laisse le broker et le client abonné ouverts. On cache et on éclaire le capteur sans envoyer de commande mosquitto_pub. Les nouvelles valeurs sont reçues automatiquement.

### Validation de MQTT autonome

![Journal Mosquitto : démarrage, connexion de l’ESP32 et échanges MQTT (p. 11).](images/figure_15.png)

*Figure 15 – Journal Mosquitto : démarrage, connexion de l’ESP32 et échanges MQTT (p. 11).*

![Journal des publications MQTT](images/capture_mqtt_publications.png)

*Capture complémentaire – Le broker reçoit les publications de l'ESP32 sur `iot/luminosity` et les transmet au client abonné (document de captures, p. 12).*

![Client abonné : réception automatique de valeurs de luminosité (p. 13).](images/figure_16.png)

*Figure 16 – Client abonné : réception automatique de valeurs de luminosité (p. 13).*

On constate que la luminosité est transmise au client abonné sans interrogation manuelle. Le terminal affiche les valeurs reçues au format JSON. Le broker joue uniquement le rôle d’intermédiaire : aucune interface web ou base de données supplémentaire n’a été testée.

### Analyse des transmissions MQTT

On lance les captures suivantes séparément et on les arrête avec Ctrl+C avant de les relire.

```bash
sudo tcpdump -i en0 -n -w /tmp/mqtt_stable.pcap 'host 192.168.4.1 and tcp port 1883'
sudo tcpdump -nn -r /tmp/mqtt_stable.pcap
sudo tcpdump -i en0 -n -w /tmp/mqtt_variation.pcap 'host 192.168.4.1 and tcp port 1883'
sudo tcpdump -nn -r /tmp/mqtt_variation.pcap
```

On effectue deux captures sur la connexion TCP entre l’ESP32 et Mosquitto : une avec une luminosité relativement stable et une en faisant varier la lumière. On distingue les publications probables (35 ou 36 octets) des messages de maintien de connexion (2 octets) et des ACK TCP (0 octet).

![Capture MQTT stable (fichier mqtt_stable.pcap, p. 14).](images/figure_17.png)

*Figure 17 – Capture MQTT stable (fichier mqtt_stable.pcap, p. 14).*

![Capture MQTT variable (fichier mqtt_variation.pcap, p. 15).](images/figure_18.png)

*Figure 18 – Capture MQTT variable (fichier mqtt_variation.pcap, p. 15).*

| Critère | Stable | Variable |
| --- | --- | --- |
| Paquets capturés | 24 | 25 |
| Publications probables | 2 | 9 |
| Charge utile des publications | 72 octets | 322 octets |
| Charge utile TCP totale | 96 octets | 330 octets |

On observe deux publications même dans le test stable : la lumière ou la mesure a donc probablement varié. Les 72 octets du test stable et les 322 octets du test variable sont les charges utiles TCP des publications probables. Les totaux de 96 et 330 octets incluent aussi les messages de maintien de connexion, et pour la capture stable leurs retransmissions. Les durées exactes des captures ne sont pas établies. Les types de messages sont déduits de leur taille et de leur fréquence.

### Comparaison finale des transmissions

On compare ensuite HTTP et CoAP sur environ 30 secondes, avec un intervalle cible de 200 ms. Les deux scripts réalisent chacun 67 requêtes. On conserve les captures MQTT précédentes, dont la durée n’est pas identique de façon vérifiée.

Pour reproduire les captures, on utilise les filtres suivants (séparément), pendant les boucles de requêtes Python, puis on arrête avec Ctrl+C :

```bash
sudo tcpdump -i en0 -n -w /tmp/http_30s.pcap 'host 192.168.4.1 and tcp port 80'
sudo tcpdump -i en0 -n -w /tmp/coap_30s.pcap 'host 192.168.4.1 and udp port 5683'
sudo tcpdump -nn -r /tmp/http_30s.pcap | wc -l
sudo tcpdump -nn -r /tmp/coap_30s.pcap | wc -l
```

![Capture HTTP : 834 paquets lors du premier comptage.](images/figure_19.png)

*Figure 19 – Capture HTTP : 834 paquets lors du premier comptage.*

![Capture CoAP : 146 paquets.](images/figure_20.png)

*Figure 20 – Capture CoAP : 146 paquets.*

| Critère | HTTP | CoAP | MQTT stable | MQTT variable |
| --- | --- | --- | --- | --- |
| Requêtes manuelles ou répétées | 67 | 67 | 0 | 0 |
| Paquets capturés | 834 | 146 | 24 | 25 |
| Intervalle cible | 200 ms | 200 ms | 200 ms (lecture locale) | 200 ms (lecture locale) |

Lecture locale du capteur pour MQTT, et non envoi d’une requête réseau. On obtient une réduction de 82,5 % des paquets capturés avec CoAP par rapport à HTTP pour le même nombre de requêtes (67). On observe environ 12,45 paquets par requête HTTP contre 2,18 en CoAP. La comparaison avec MQTT reste indicative, car les durées des captures sont différentes ou non vérifiées.

Une seconde lecture du fichier HTTP a signalé un fichier tronqué et 826 paquets lisibles. On conserve le premier comptage de 834, confirmé par la capture initiale, en signalant cette anomalie. On n’a pas atteint les 150 requêtes théoriques en 30 secondes : l’intervalle de 200 ms est un objectif, pas une fréquence garantie.

<details>
<summary>Commandes de reproduction des boucles HTTP et CoAP sur 30 secondes</summary>

On active d'abord l'environnement virtuel et on lance une capture tcpdump dans un autre terminal. Les boucles visent une demande toutes les 200 ms ; si une réponse prend plus de temps, la fréquence réelle diminue.

HTTP :

```bash
python - <<'PY'
import time
import httpx

debut = time.monotonic()
nombre = 0
with httpx.Client(timeout=5) as client:
    while time.monotonic() - debut < 30:
        start = time.monotonic()
        response = client.get("http://192.168.4.1/api/luminosity")
        response.raise_for_status()
        print(response.text)
        nombre += 1
        time.sleep(max(0, 0.2 - (time.monotonic() - start)))
print("Nombre de requêtes HTTP :", nombre)
PY
```

CoAP :

```bash
python - <<'PY'
import asyncio
import time
import aiocoap

async def main():
    context = await aiocoap.Context.create_client_context()
    debut = time.monotonic()
    nombre = 0
    while time.monotonic() - debut < 30:
        start = time.monotonic()
        request = aiocoap.Message(
            code=aiocoap.GET,
            uri="coap://192.168.4.1/api/luminosity"
        )
        response = await context.request(request).response
        print(response.payload.decode())
        nombre += 1
        await asyncio.sleep(max(0, 0.2 - (time.monotonic() - start)))
    print("Nombre de requêtes CoAP :", nombre)
    await context.shutdown()

asyncio.run(main())
PY
```

</details>

## Difficultés rencontrées et solutions

| Difficulté | Démarche et solution |
|---|---|
| Réponse CoAP inexploitable | On vérifie le réseau avec HTTP, puis on corrige le token pour associer la réponse à la requête. |
| Mesures initiales peu comparables | Avec `time`, on obtenait 40 ms en HTTP et 119,8 ms en CoAP, en incluant le démarrage des outils. On passe à un script Python avec les clients initialisés. |
| Connexion au broker | On vérifie l’adresse du broker et on autorise Mosquitto dans le coupe-feu du Mac. |
| Analyse des captures | On sépare les publications, les ACK TCP, les retransmissions et les messages probables de maintien de connexion. |
| Pics de latence | On conserve les deux séries de mesures et on signale que leur cause exacte n’est pas vérifiée. |
| Énergie | Sans mesure électrique directe, on utilise un courant de référence et on explicite les limites. |

## Organisation du code et gestion des versions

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
    │   ├── compare_protocols.py
    │   └── compare_http_coap.py
    ├── images/
    ├── readme.md
    └── requirements.txt
```

- `device-firmware.ino` : programme principal et mise en place du réseau Wi-Fi.
- `core/` : modules Wi-Fi, HTTP, CoAP, MQTT et veille.
- `sensors/luminosity/` : gestion du capteur de luminosité.
- `ai/mcp/` : serveur MCP et programme de test.
- `ai/agents/` : agent utilisant l'intelligence artificielle.
- `tests/compare_protocols.py` : comparaison historique des temps de réponse.
- `requirements.txt` : dépendances Python.

- `tests/compare_http_coap.py` : nouvelles mesures HTTP et CoAP uniquement.
- `core/mqtt/MqttManage.cpp` : connexion, reconnexion et publication automatique sur variation dans la version modifiée pendant le TP.

On a identifié les étapes initiales du projet par les tags suivants :

| Tag | Partie |
|---|---|
| `http` | LAN, HTTP, IA et MCP |
| `sensor` | Capteur de luminosité |
| `coap` | CoAP et comparaison |
| `mqtt` | Première version MQTT et comparaison |

```bash
git tag
git log --oneline --decorate -15
```

La branche de travail est `feature/core-services-sleep-wakeup`. Le tag historique `mqtt` correspond à la première version sur demande. La version autonome et le script `compare_http_coap.py` ont été testés localement ; ils doivent être présents sur la branche de travail pour reproduire les essais récents. On conserve les anciens tags pour retracer les étapes du projet.

## Conclusion

À travers ce TP, on comprend que le choix d'un protocole dépend de l'usage de l'objet connecté. HTTP est pratique pour les commandes directes et pour l'intégration de l'IA et de MCP. CoAP conserve un principe similaire de requête/réponse, mais réduit le nombre de paquets et la quantité de données transportées dans nos captures. Les temps de réponse varient selon les essais : on ne peut pas affirmer que CoAP est toujours plus rapide.

Avec MQTT, on change de logique : au lieu de demander la luminosité régulièrement, on laisse l'ESP32 surveiller le capteur et publier une mesure lorsqu'elle varie suffisamment. On évite ainsi les publications systématiques lorsque la lumière est stable. Les captures illustrent ce fonctionnement, même si leurs durées ne permettent pas une comparaison quantitative stricte entre les trois protocoles.

Enfin, on comprend que limiter les transmissions peut avoir un intérêt énergétique. Notre estimation à courant constant reste théorique ; on ne peut pas quantifier l'économie réelle de MQTT autonome sans mesurer la consommation de la carte ou connaître précisément ses différents états matériels. Ce TP nous a donc permis de comprendre à la fois le fonctionnement des protocoles, les raisons de leur utilisation et l'importance de la méthode de mesure.

## Sources et dépôt

- README technique fourni par le binôme (configuration, historique des mesures et organisation du code).
- [Documentation ESP32-S3 Espressif](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf) : référence utilisée pour l’hypothèse de courant de 88 mA en réception Wi-Fi HT20, et non une mesure de la carte entière.

- Captures du document de TP fourni (21 pages) et relevés de terminal associés.
- [Dépôt GitHub — branche du projet](https://github.com/abir-benelhadj/device-firmware/tree/feature/core-services-sleep-wakeup).
