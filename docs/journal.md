# Journal des passes

Chaque passe reprend tout : composants, placement, routage, puis contrôles et simulations.

## Passe 1, version 0.5 (30/12/2026, 0 h 15)

**Méthode :** chaque puce relue avec sa fiche, deux relectures indépendantes du schéma, essai complet en 2 couches.

### Ce qui a changé

| Changement | Raison | Effet |
|---|---|---|
| 100 nF collés entre les transistors de chaque bras (C345, C346) | La commutation traversait le shunt et une longue boucle | 5 vers 20 V : de 24 à 83 %. Pointes : de 22,3 à 21,7 V |
| C303 : 4,7 nF vers 1 nF | Avec une broche du G474 au plus faible, Q302 s'ouvrait trop lentement | Pire cas : de 57 à 83 % |
| Mesure de courant de PA3 vers PC5 | PA3, tirée à la masse, pouvait bloquer la programmation par USB | BOOT utilisable |
| Écrêteurs SMAJ22A vers SMAJ20A | Écrêtage plus bas, toujours inactif à 20 V | 32 V au lieu de 35 V sur une forte surtension |
| Sorties GEN : 100 Ω vers 2 x 1 kΩ | 20 V branchés par erreur détruisaient l'ampli | 8 mA, supportés |
| 10 kΩ sur la sortie | Elle restait chargée 20 s après l'arrêt | Environ 5 s |
| Condensateurs du 5 V : 32 µF vers 11 µF | La norme USB en admet 10 au branchement | Appel de courant réduit |
| Condensateurs du 3,3 V revus | Le LD39050 demande 1 à 22 µF au total | Régulateur dans sa plage |
| 100 nF sur USER, 1 µF sur VDDA du F103 | Rebonds ; recommandation ST | Un seul front par appui |
| Pont 10 k / 15 k vers PD15 | Le G474 ne savait pas si son câble USB est branché | Détection possible |
| Trous de vias : 0,3 mm au moins | 10 vias de 0,2 mm sur 413 coûtaient **35 €** | Carte nue : de 42,81 à 7,48 € les cinq |

### Ce qui a été essayé puis rejeté

- **MMBT2222A et MMBT2907A** à la place des SS8050 et SS8550, pour leur tension plus élevée : trop lents, conduction croisée de 18 vers 20 V.
- **2 couches** : faisable, écarté pour les mesures. Voir [couches.md](couches.md).

### Contrôles

| Contrôle | Résultat |
|---|---|
| Règles électriques (ERC), règles de dessin (DRC), liaisons ouvertes | 0, 0 et 0 |
| Plan de masse | 5592 mm² d'un seul tenant |
| Pistes sensibles avec un plan en face | 96 % |
| Vias | 444, tous percés à 0,3 mm |
| Boucles rapides des bras | 12 et 11 mm |

### Défauts trouvés, à corriger en passe 2

- La mesure de courant longe une commande de grille à 0,4 mm.
- Les résistances d'entrée de l'ampli de courant sont côté shunt : 50 mm de piste sensible derrière elles.
- Le poussoir de l'encodeur garde des rebonds avec 10 nF.

## Passe 2, version 0.6 (30/12/2026, 1 h)

**Méthode :** corriger les défauts de la passe 1, puis rejouer les pires transistors et les pires broches du G474.

### Ce qui a changé

| Changement | Raison | Effet |
|---|---|---|
| Mesure du shunt à 4 fils | Le cuivre entre le shunt et l'ampli ajoutait son erreur | La tension est prise sur les pastilles du shunt |
| R351 et R354 au pied du G474 | 50 mm de piste sensible longeaient une commande de grille à 0,4 mm | Partie sensible : 17 mm, à plus de 1 mm de toute grille |
| C303 : 1 nF vers 2,2 nF | Avec un transistor au seuil bas, le découpage rallumait Q302 | Pertes de Q302, 20 vers 5 V : de 0,57 à 0,23 W |
| Temps mort après Q302 : 500 vers 800 ns | Seuil bas et broche faible réunis : Q302 se fermait trop tard | Pertes de Q302 : de 1,26 à 0,32 W |
| Poussoir de l'encodeur : 10 nF vers 100 nF | Rebonds | De 30-44 fronts à 2 par appui |
| 5 points de test retirés | Doublons des connecteurs, longues pistes pour rien | Moins de vias, plan plus continu |
| Point de masse à côté de SWA | Mesurer le découpage demande une masse à moins de 1 cm | Mesure fiable à l'oscilloscope |

### Ce qui a été essayé puis rejeté

- **Lire le courant de force toutes les 5 ou 20 périodes** : le convertisseur change de mode sans arrêt, ondulation jusqu'à 220 mV.
- **Résistance de 22 à 100 Ω pour ralentir Q301** : ses pertes montent plus vite que celles de Q302 ne baissent.
- **4,7 nF sur Q302** : meilleur au seuil bas, mais 57 % de rendement avec une broche faible.

### Contrôles

| Contrôle | Passe 1 | Passe 2 |
|---|---|---|
| ERC, DRC, liaisons ouvertes | 0, 0, 0 | 0, 0, 0 |
| Composants | 234 | 231 |
| Vias, tous à 0,3 mm | 444 | 415 |
| Plan de masse d'un seul tenant | 5592 mm² | 5607 mm² |
| Pistes sensibles avec un plan en face | 96 % | 95 % |
| Inductance des boucles A et B | 5,8 et 4,7 nH | 5,8 et 4,7 nH |
| Transistor le plus chaud, 5 vers 20 V à 0,35 A | non calculé | 121 °C pour 150 °C admis |

### Défauts trouvés, à corriger en passe 3

- 57 mm de pistes lentes (SWD, BOOT0, UART) passent sur la couche de masse.
- Textes de la carte à relire un par un.
- Relecture complète par un contrôleur indépendant.
