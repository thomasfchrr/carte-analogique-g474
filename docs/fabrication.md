# Fabrication

## Réglages chez JLCPCB

| Réglage | Valeur |
|---|---|
| Taille | 100 x 64 mm, coins arrondis de 4 mm |
| Couches | 4, épaisseur 1,6 mm, empilage standard JLC04161H-7628 |
| Cuivre | 35 µm dehors, 15 µm dedans |
| Finition | Étain sans plomb ou avec plomb, au choix |
| Vias | bouchés par le vernis, **aucun remplissage demandé** |
| Impédance contrôlée | non : l'USB du G474 est à 12 Mbit/s et les pistes font moins de 50 mm |

## Le piège à 35 €

Un seul via percé à moins de 0,3 mm fait passer la carte dans une autre catégorie :

| Ligne du devis, pour 5 cartes | Prix |
|---|---|
| Carte de base, 4 couches | 7,48 € |
| Perçage fin | + 16,22 € |
| Test électrique renforcé | + 15,86 € |
| Matériau | + 3,25 € |
| **Total avec un via de 0,2 mm** | **42,81 €** |

La règle de 0,3 mm est donc écrite dans le projet KiCad : le contrôle de règles échoue si un via plus fin apparaît.

![Devis](images/devis_4_couches.png)

## Ce que JLCPCB monte, ce que tu soudes

- **JLCPCB :** toutes les résistances, condensateurs céramique, transistors, diodes, quartz, boutons, l'ampli MCP6002 et la bobine. Une seule référence avec frais, la bobine.
- **Toi :** les pièces du stock et les pièces traversantes.

| Pièce | Référence | Difficulté |
|---|---|---|
| STM32G474 et STM32F103 | U101, U201 | pas de 0,5 mm : flux et tresse, ou air chaud |
| Régulateur | U1 | pastille sous le boîtier : air chaud ou plaque chauffante |
| Prises USB-C | J101, J201 | broches fines à l'arrière |
| Flash | U102 | facile |
| Shunts | R341, R342, R350 | facile, gros boîtiers |
| Condensateurs de 220 µF | C353, C364 | sens à respecter, dessiné sur la carte |
| Borniers, barrettes, encodeur, points de test | J, SW701, TP | facile |

**Ordre conseillé :** U1 d'abord (il faut chauffer la carte), puis U101 et U201, les prises USB, et enfin les pièces hautes.

Faire monter ces pièces par JLCPCB demanderait de les acheter chez eux ou de les leur envoyer.

## Fichiers à envoyer

Ils sont prêts dans le dossier [`fabrication`](../fabrication) :

| Fichier | Contenu |
|---|---|
| `carte_analogique-gerbers.zip` | cuivre, vernis, texte et perçage : à déposer en premier |
| `carte_analogique-bom.csv` | liste des pièces à monter, avec leur numéro LCSC |
| `carte_analogique-cpl.csv` | position et orientation de chaque pièce |

1. Déposer l'archive, régler la carte comme au début de cette page, quantité 5.
2. Activer le montage : face du dessus, **2 cartes montées sur 5** possible.
3. Déposer la liste et les positions. **Vérifier que les 52 lignes sont cochées** : JLCPCB décoche sans bruit une pièce en rupture ou écrite deux fois. Les pièces du stock n'y sont pas : elles apparaissent seulement comme emplacements vides sur l'aperçu.
4. Contrôler l'aperçu avec la liste ci-dessous.

Après une modification de la carte : `bash outils/fabrication.sh`. Le script refuse une carte avec une erreur. Il utilise la commande `pcb`, installée sur ce PC mais absente du dépôt.

## Avant de commander

1. Ouvrir la carte dans KiCad, lancer le contrôle de règles : 0 erreur attendue.
2. Comparer l'orientation des pièces polarisées dans l'aperçu de JLCPCB : diodes, transistors, U601, U103, U202, quartz.
3. Lire l'ordre des broches gravé sur ton écran : la carte attend **GND, VCC, SCL, SDA**. Certains modules inversent les deux premières.
4. Mesurer tes pièces : écran 27,3 x 27,3 mm, micro rond à 2 rangées de 3 broches écartées de 7,62 mm, condensateurs de 220 µF de 8 x 10 mm.
5. Vérifier le marquage du régulateur récupéré : 3905 33.
6. Choisir un bouton d'encodeur de 13 mm de diamètre au plus, sinon il touche l'écran.
