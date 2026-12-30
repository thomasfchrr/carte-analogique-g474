# Fabrication

## Réglages chez JLCPCB

| Réglage | Valeur |
|---|---|
| Taille | 100 x 74 mm, coins arrondis de 4 mm |
| Couches | 4, épaisseur 1,6 mm, empilage standard JLC04161H-7628 |
| Cuivre | 35 µm dehors, 15 µm dedans |
| Finition | Étain sans plomb ou avec plomb, au choix |
| Vias | bouchés par le vernis, **aucun remplissage demandé** |
| Impédance contrôlée | non : l'USB du G474 est à 12 Mbit/s et les paires font 42 mm au plus |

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

Devis réel du 30/12/2026 pour la version 1.2 : 5 circuits, bobine soudée à la main, **hors livraison et taxes**. Rien n'a été commandé.

| Ligne du devis | 2 montées (choix retenu) | 5 montées |
|---|---|---|
| Circuits nus | 7,52 € | 7,52 € |
| Mise en route | 7,74 € | 7,74 € |
| Pochoir | 1,46 € | 1,46 € |
| Pièces | 6,81 € | 15,54 € |
| Pose | 1,65 € | 3,67 € |
| Four sous azote | 0,81 € | 0,85 € |
| **Total** | **25,98 €** | **36,78 €** |

- **2 cartes montées pour ce premier prototype.** Une erreur découverte à l'essai toucherait les cinq.
- **La carte montée en plus coûte environ 3,60 €**, car les frais fixes ne changent pas.
- **Ce qui coûte cher**, pour cinq cartes montées : AO3401A 2,60 €, condensateurs de 10 µF 50 V 1,68 €, MCP6002 1,36 €, quartz de 8 MHz 1,16 €, SRV05-4 1,12 €, AO3400A 1,10 €.
- **Depuis ce devis**, seule l'empreinte de la bobine a changé, avec deux condensateurs décalés. Le nombre de pièces montées est le même.

### Ce que le stock fait gagner

Choix assumé : partir des pièces déjà possédées, et dessiner la carte autour. C'est un critère d'ingénierie comme un autre, tant que la pièce tient le cahier des charges.

**La bobine**, chiffrée par deux devis réels pour cinq cartes montées :

| | Total |
|---|---|
| Bobine FXL1040 montée par JLCPCB | 40,93 € |
| Bobine de récupération, soudée à la main | 36,78 € |
| **Gain** | **4,15 €**, dont 2,90 € de frais fixes |

**Les puces et les prises**, au prix du catalogue JLCPCB. Toutes y sont des pièces avec frais :

| Pièce du stock | Prix évité par carte |
|---|---|
| STM32G474VET6 | 13,74 $ |
| W25Q64JVSSIQ | 2,04 $ |
| STM32F103CBT6 | 1,99 $ |
| LD39050PU33 | 1,36 $ |
| 2 prises USB-C | 0,37 $ |
| **Total** | **19,50 $** |

Pour deux cartes, cela fait **environ 39 $**, plus une quinzaine de dollars de frais fixes pour cinq références. C'est plus que toute la commande. Les shunts, les condensateurs de 220 µF, l'écran et le micro viennent aussi du stock, non chiffrés ici.

**La contrepartie :** plusieurs heures de soudure, et des pièces de récupération à contrôler avant de les poser. La saturation de la bobine n'est pas connue ([à vérifier](#avant-de-commander)).

**Les autres économies :** transistors à la place d'un contrôleur de buck-boost et d'un ampli audio intégrés, aucune pièce avec frais au montage, perçages de 0,3 mm au moins.

![Aperçu du montage par JLCPCB](images/apercu_montage.png)

Aperçu pris juste avant le changement d'empreinte de la bobine. JLCPCB place les 193 pièces sans aucun écart avec nos positions. Contrôlé pièce par pièce sur cette image : cathode des 13 diodes et LED à deux pattes du côté du trait gravé, broche 1 des transistors, de D601, D602, U601, U103, U202 et du quartz Y101 au bon endroit. Les emplacements vides sont ceux du stock.

## Ce que JLCPCB monte, ce que tu soudes

- **JLCPCB :** toutes les résistances, condensateurs céramique, transistors, diodes, quartz, boutons, l'ampli MCP6002. Aucune référence avec frais.
- **Toi :** les pièces du stock, la bobine et les pièces traversantes.

| Pièce | Référence | Difficulté |
|---|---|---|
| STM32G474 et STM32F103 | U101, U201 | pas de 0,5 mm : flux et tresse, ou air chaud |
| Régulateur | U1 | pastille sous le boîtier : air chaud ou plaque chauffante |
| Prises USB-C | J101, J201 | broches fines à l'arrière |
| Flash | U102 | facile |
| Bobine | L301 | facile, deux grosses pastilles ; chauffer longtemps, le cuivre autour est large |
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
3. Déposer la liste et les positions. **Vérifier que les 61 lignes sont cochées** : JLCPCB décoche sans bruit une pièce en rupture ou écrite deux fois. Les pièces du stock n'y sont pas : elles apparaissent seulement comme emplacements vides sur l'aperçu.
4. Contrôler l'aperçu avec la liste ci-dessous.

Après une modification de la carte : `bash outils/fabrication.sh`. Le script refuse une carte avec une erreur. Il utilise la commande `pcb`, installée sur ce PC mais absente du dépôt.

## Avant de commander

1. Ouvrir la carte dans KiCad, lancer le contrôle de règles : 0 erreur attendue.
2. Comparer l'aperçu de JLCPCB avec [l'image ci-dessus](#prix-du-montage), déjà contrôlée : seule une différence mérite l'attention.
3. Lire l'ordre des broches gravé sur ton écran : la carte attend **GND, VCC, SCL, SDA**. Certains modules inversent les deux premières.
4. Mesurer la hauteur de la bobine, et vérifier sa saturation : 3 A au moins. Test possible sur la carte : une impulsion courte sous tension connue, courant regardé à l'oscilloscope, qui doit monter en ligne droite.
5. Mesurer tes pièces : écran 27,3 x 27,3 mm, micro rond à 2 rangées de 3 broches écartées de 7,62 mm, condensateurs de 220 µF de 8 x 10 mm.
6. Vérifier le marquage du régulateur récupéré : 3905 33.
7. Choisir un bouton d'encodeur de 13 mm de diamètre au plus, sinon il touche l'écran.
