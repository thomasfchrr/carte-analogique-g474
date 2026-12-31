# 2 ou 4 couches ?

**Décision : 4 couches.** Le convertisseur fonctionnerait aussi en 2 couches. On garde 4 couches pour la qualité des mesures, et parce que l'écart n'est que de 3,74 € pour cinq cartes.

Les chiffres de cette page datent de l'étude, faite sur la version 0.4. La carte actuelle (1.2) a 415 vias.

![Comparaison](figures/couches.png)

## La question

La carte mélange un convertisseur qui commute 20 V en quelques nanosecondes et des mesures à 0,7 mV près. La question n'est pas « est-ce que ça se route ? » mais « est-ce que ça mesure encore juste ? ».

Pour trancher sur des faits, la même carte (version 0.4, mêmes pièces, même placement) a été routée entièrement deux fois.

## Résultats

| Critère | 4 couches | 2 couches |
|---|---|---|
| Liaisons ouvertes, erreurs de règles | 0 et 0 | 0 et 0 |
| Cavaliers nécessaires | aucun | aucun |
| Vias | 413 | 555 |
| Plan de masse | d'un seul tenant (5598 mm²) | coupé par 2,8 m de pistes |
| Pistes sensibles avec un plan de masse en face | 96 % de 1207 mm | 84 % de 1368 mm |
| Piste de mesure de la sortie | 34 mm | 97 mm |
| Piste de mesure AIN1 | 83 mm | 134 mm |
| Inductance des boucles de puissance A et B | 4,6 et 4,8 nH | 9,5 et 10,1 nH |
| Diaphonie estimée entre deux pistes à 0,6 mm | 11 % | 86 % |
| Point le plus chaud côté puissance, 18 vers 20 V à 0,7 A | 57 °C | 70 °C |
| Prix de 5 cartes nues chez JLCPCB | 7,48 € | 3,74 € |

Rendement simulé avec les inductances de chaque version :

| Conversion | 4 couches | 2 couches | 2 couches sans les 100 nF de bras |
|---|---|---|---|
| 20 vers 5 V | 86 % | 86 % | 83 % |
| 12 vers 18 V | 92 % | 92 % | 87 % |
| 18 vers 20 V | 88 % | 89 % | conduction croisée |

## Lecture

- **Le 2 couches n'est pas impossible.** Il se route sans cavalier et le rendement est le même, à condition de coller 100 nF à chaque bras. Cette étude a apporté ces deux condensateurs, gardés aussi en 4 couches.
- **La différence est dans la mesure.** En 4 couches, le plan de masse est à 0,21 mm sous les pistes ; en 2 couches, il est à 1,5 mm. Une piste rayonne sur une distance comparable à cette hauteur. Pour la même diaphonie, il faudrait écarter les pistes de 4,3 mm en 2 couches : il n'y a pas la place.
- **Il reste de la marge.** Si les 100 nF sont moins efficaces que prévu sur la vraie carte, le 4 couches garde des boucles deux fois plus courtes.

## Ce qui changerait la décision

Le 2 couches devient le bon choix si la carte perd ses entrées de mesure et le micro, ou si le prix devait être divisé par deux sur une grande série.

## Limites de l'étude

- Diaphonie : formule usuelle 1 / (1 + (écart / hauteur)²), pas un solveur de champ.
- Inductances : formules de piste au-dessus d'un plan, plus 1 nH par boîtier.
- Prix relevés dans JLCONE le 29/12/2026, hors livraison (22 € environ) et sans vias de 0,2 mm (voir [fabrication.md](fabrication.md)).
