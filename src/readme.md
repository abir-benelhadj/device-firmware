# Partie HTTP et MCP

Copier secrets.example.h vers secrets.h et personnaliser les identifiants Wi-Fi.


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