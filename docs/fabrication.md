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

## Prix du montage

Devis réels du 30/12/2026, carte 0.9, **hors livraison et taxes**. Rien n'a été commandé. La version 1.1 garde la taille, les perçages et le nombre de pièces. Seules quatre petites pièces changent, pour des références sans frais : moins de 5 centimes d'écart par carte. Le devis n'a pas été refait.

**Stock vérifié chez JLCPCB le 30/12/2026** : les 52 références sont disponibles. La plus juste est l'écrêteur SMAJ20A, avec 2 300 pièces pour 10 nécessaires. En cas de rupture : SMAJ22A (C41376403, 157 000 pièces), même boîtier, qui protège un peu plus tard. La BAT54WS, passée de 10 900 à 2 500 pièces en un jour, n'est plus utilisée.

| Ligne du devis | 5 cartes, 2 montées | 5 cartes, 5 montées |
|---|---|---|
| Circuits nus | 7,52 € | 7,52 € |
| Mise en route | 7,74 € | 7,74 € |
| Pochoir | 1,46 € | 1,46 € |
| Pièces | 7,44 € | 16,81 € |
| Frais de pièce non standard (la bobine seule) | 2,90 € | 2,90 € |
| Pose | 1,59 € | 3,62 € |
| Four sous azote | 0,81 € | 0,85 € |
| **Total** | **29,45 €** | **40,91 €** |

- **La carte montée en plus coûte environ 3,80 €**, car les frais fixes ne changent pas. Cinq cartes montées reviennent à 8,20 € l'une, deux à 14,70 €.
- **Conseil : 2 montées pour ce premier prototype.** Une erreur découverte à l'essai toucherait les cinq.
- Tes pièces du stock ne sont pas comptées : G474, F103, LD39050, flash, prises USB, shunts, condensateurs de 220 µF, borniers et barrettes.
- Les pièces les plus chères, pour deux cartes : AO3401A 1,11 € les 14, condensateurs de 10 µF 50 V 0,71 €, SRV05-4 0,68 €, MCP6002 0,58 €, bobine 0,53 €.

![Aperçu du montage par JLCPCB](images/apercu_montage.png)

JLCPCB place les 193 pièces sans aucun écart avec nos positions. Contrôlé pièce par pièce sur cette image : cathode des 13 diodes et LED à deux pattes du côté du trait gravé, broche 1 des transistors, de D601, D602, U601, U103, U202 et du quartz Y101 au bon endroit. Les emplacements vides sont ceux du stock.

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
2. Comparer l'aperçu de JLCPCB avec [l'image ci-dessus](#prix-du-montage), déjà contrôlée : seule une différence mérite l'attention.
3. Lire l'ordre des broches gravé sur ton écran : la carte attend **GND, VCC, SCL, SDA**. Certains modules inversent les deux premières.
4. Mesurer tes pièces : écran 27,3 x 27,3 mm, micro rond à 2 rangées de 3 broches écartées de 7,62 mm, condensateurs de 220 µF de 8 x 10 mm.
5. Vérifier le marquage du régulateur récupéré : 3905 33.
6. Choisir un bouton d'encodeur de 13 mm de diamètre au plus, sinon il touche l'écran.
