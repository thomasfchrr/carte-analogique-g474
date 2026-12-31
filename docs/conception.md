# Choix de conception

Pourquoi la carte est faite comme ça. Les chiffres viennent de [simulations.md](simulations.md), la justification de chaque pièce est dans [composants.md](composants.md).

![Carte de biais](images/vue3d_oblique.png)

## But et contraintes

- Une carte pour jouer avec l'analogique : conversion d'énergie, mesure, audio, génération de signaux.
- Prototype pas cher : pièces sans frais de JLCPCB, plus des pièces déjà en stock.
- Un bloc par fonction, identique dans la documentation, le schéma et la carte.

```mermaid
flowchart LR
  USB1[USB-C utilisateur] --> P5[5 V : deux transistors choisissent la prise]
  USB2[USB-C débogueur] --> P5
  P5 --> R[LD39050 : 3,3 V]
  R --> G4[STM32G474]
  R --> F1[STM32F103 : sonde DAPLink]
  F1 -- SWD, port série --> G4
  IN[Bornier d'entrée 3,3 à 20 V] --> F[Fusible électronique] --> BB[Buck-boost 4 transistors] --> OUT[Bornier de sortie 1,8 à 20 V]
  G4 -- 4 commandes à 200 kHz --> BB
  BB -- tensions, courant --> G4
  MIC[Micro INMP441] -- I2S --> G4
  G4 --> HP[Ampli classe D, haut-parleur 8 Ω]
  G4 <--> SIG[2 sorties GEN, 2 entrées AIN]
  G4 <--> UI[Écran, encodeur, boutons]
  G4 <--> FL[Flash 8 Mo]
```

La puissance et l'USB ne partagent que la masse : le convertisseur n'est jamais alimenté par la carte.

## Choix généraux

| Choix | Raison | Alternative écartée |
|---|---|---|
| STM32G474VET6 | Timer haute résolution, amplis et comparateurs internes, 5 ADC : une seule puce pilote tout | Contrôleur buck-boost dédié : moins intéressant à montrer, et payant en frais |
| 4 couches | Un plan de masse complet sous les mesures et la puissance | 2 couches : possible, mais mesures plus bruitées, voir [couches.md](couches.md) |
| 100 x 74 mm | Place pour écrire les références et garder 1 mm au bord | 100 x 64 mm (version 1.1) : blocs trop serrés |
| Un seul buck-boost | Plus simple et moins cher | Deux voies |
| Pièces sans frais au montage | Environ 3 $ par référence non standard. La bobine, seule exception, vient du stock | Drivers et ampli audio intégrés |

## Alimentation et USB

![Schéma : alimentation 3,3 V](images/schema/02.png)

![Schéma : prises USB-C et sélection du 5 V](images/schema/03.png)

- **LD39050PU33** : 5 V vers 3,3 V. Il dissipe 1,7 V x courant, soit 0,5 W à 300 mA, évacués par six vias sous la puce.
- **5,1 kΩ sur CC1 et CC2** : obligatoires pour recevoir le 5 V d'un chargeur USB-C.
- **MOSFET au lieu d'une diode** sur chaque prise : 0,05 V perdus à 0,5 A, au lieu de 0,3 à 0,5 V. Deux SS8550 comparent la prise au 5 V et coupent si le courant devait revenir.
- **5 V en plan de cuivre** sur la couche de puissance, entre les prises, le régulateur et le connecteur d'extension. Pistes de 0,5 mm entre chaque prise et son transistor.
- **11 µF sur le 5 V** : la norme USB admet 10 µF environ au branchement.
- **Pas de fusible réarmable** sur le 5 V : le port du PC limite déjà, et la pièce ajouterait une chute de tension.

### Bilan du 3,3 V

Tout allumé en même temps, au pire :

| Consommateur | Courant | D'où vient le chiffre |
|---|---|---|
| STM32G474 à 170 MHz | 42 mA | maximum de la fiche à 85 °C, périphériques arrêtés |
| Ses périphériques | 31 mA | somme du tableau 35 pour ceux qu'on utilise, dont 12 mA pour le timer HRTIM |
| Ses parties analogiques et ses broches | 20 mA | amplis internes, ADC, grilles des transistors ; estimé |
| STM32F103 à 72 MHz | 50 mA | maximum de la fiche à 85 °C, tous périphériques actifs |
| Haut-parleur à plein volume | 41 mA | simulé |
| Écran, tous les points allumés | 30 mA | six modules mesurés entre 11 et 29 mA |
| Flash, pendant une lecture ou une écriture | 25 mA | valeur du revendeur, fiche non relue |
| LED, rappels, micro, ampli de signaux | 16 mA | calculé, micro estimé à 2 mA |
| **Total** | **255 mA** | **la moitié des 500 mA du régulateur** |

- **Il reste environ 240 mA pour des ajouts**, 3,3 V et 5 V de la barrette d'extension réunis : un port USB classique donne 500 mA en tout.
- **Le régulateur ne chauffe pas trop** : + 27 °C à 255 mA, + 54 °C à 500 mA (55 °C par watt, avec 5,25 V à l'USB). Il se protège tout seul vers 160 °C.
- **Un USB faible suffit** : le régulateur demande 3,7 V au pire, une prise USB en donne au moins 4,4.
- **24 µF au total sur le 3,3 V**, dont 6 derrière la ferrite. ST conseille 1 à 22 µF. Sous 3,3 V, ces condensateurs perdent une partie de leur valeur et font environ 20 µF ; la courbe de stabilité de la fiche reste plate jusqu'à 22. Ne pas ajouter de gros condensateur sur le 3,3 V de l'extension.

Sources : [LD39050](https://www.st.com/resource/en/datasheet/ld39050.pdf), tableaux 3 et 6, figure 34 ; [STM32G474](https://www.st.com/resource/en/datasheet/stm32g474ve.pdf), tableaux 21 et 35 ; [STM32F103](https://www.st.com/resource/en/datasheet/stm32f103c8.pdf), tableau 13 ; [écrans mesurés](https://www.thethingsnetwork.org/forum/t/big-esp32-sx127x-topic-part-2/11973/646) ; [flash, chez RS](https://ie.rs-online.com/web/p/flash-memory/1882537).

## Microcontrôleur

![Schéma : microcontrôleur](images/schema/04.png)

- **Découplage** : 100 nF par broche d'alimentation, puis 100 nF et 1 µF sur VDDA et sur VREF+, selon le guide ST AN5093. Réserve de 4,7 µF selon le schéma de la fiche (figure 16), là où le guide dit « environ 10 µF ». Le même plan 3,3 V porte aussi C503 et C205 (4,7 µF chacun). En tout 24,4 µF marqués, dont 5,9 derrière la ferrite, soit environ 20 µF utiles sous 3,3 V (estimé) : le régulateur en admet 22 en sortie, ne pas en ajouter.
- **Ferrite de 600 Ω** entre le 3,3 V et le 3,3 V analogique, amortie par 4,7 µF. ST demande une ferrite sans donner de valeur : 600 Ω est notre choix.
- **Référence interne de 2,9 V** : pas de puce de référence à ajouter.
- **Quartz 16 MHz**, 2 x 10 pF : 5 pF en série plus environ 4 pF de pistes, pour 9 pF demandés.
- **Démarrage des quartz vérifié** avec la formule de ST (AN2867). Celui du G474 demande 0,5 mA/V, et 1,2 au pire (80 Ω et 3 pF de pistes en trop) : ST admet 1,5. Celui du F103 demande 0,6 mA/V, soit 42 fois moins que ce que donne la puce ; ST veut au moins 5 fois. Capacité propre des quartz supposée de 7 pF, absente des pages du vendeur.
- **Flash en Quad-SPI** : 4 lignes de données au lieu d'une.
- **Broches du convertisseur : PA8, PA9, PC8, PC9.** Trois raisons :
  - Avant la version 0.7, PB13 et PB14 commandaient les transistors. ST signale que ces broches perturbent la référence interne quand elles commutent (ES0430, 2.8.1), donc toutes les mesures.
  - En mode BOOT, le programme de ST pilote certaines broches. Avec ce choix, les transistors du haut restent bloqués (AN2606).
  - Elles sont du côté de la puce qui regarde le convertisseur.
- **PB10, PB11, PB13, PB14 et PD14 ne servent à rien, exprès** : même erreur de la puce.
- **Présence du câble USB** lue sur PD15 : la carte peut être alimentée par l'autre prise, le G474 ne doit donc pas supposer que son câble est branché.

## Débogueur

![Schéma : débogueur](images/schema/05.png)

- **STM32F103CBT6 et DAPLink** : programmation, débogage et port série par le même câble, comme sur une Nucleo.
- **1,5 kΩ sur D+ commandé par PA15** : le PC peut voir la sonde se débrancher sans toucher au câble.
- **Deux connecteurs de secours** : J202 pour la première programmation du F103, J203 (quatre pastilles nues) pour une sonde externe sur le G474.

## Buck-boost

![Schéma : pont de puissance](images/schema/07.png)

- **4 transistors** : la sortie peut être plus basse ou plus haute que l'entrée, sans inversion de signe.
- **Transistors du haut de type P** : pas besoin d'une tension plus haute que l'entrée, donc ni driver ni alimentation de grille.
- **Transistors du bas** commandés directement en 3,3 V par le G474, avec 10 Ω. **Écart assumé :** la crête de courant atteint 66 mA pendant 0,1 µs, alors que ST limite une broche à 20 mA sans préciser la durée. La moyenne est de 3 mA. Respecter 20 mA en crête demanderait 125 Ω, qui font conduire les deux transistors ensemble, ou un étage de plus. Voir [la comparaison](simulations.md#résistance-de-grille-des-transistors-du-bas).
- **Étage de grille** (MMBT3904, SS8050, SS8550) : décale la commande et la limite à 6 V.
- **Liaison directe vers les grilles du haut (R361 et R362, 0 Ω)**. Jusqu'à la version 1.0, un condensateur de 100 nF et une BAT54WS devaient mieux bloquer ces transistors. À chaud, ils faisaient l'inverse : la grille dérivait, et un transistor au seuil le plus bas s'emballait ([simulation](simulations.md#un-transistor-chaud-semballe-t-il-)).
- **1N4148WS entre grille et source (D301, D302)** : simple sécurité. En simulation, même un court-circuit en sortie ne la fait presque pas travailler (50 mA).
- **10 nF sur les grilles du haut, 2,2 nF sur Q302** : empêchent le découpage de rallumer un transistor bloqué.
- **100 nF collés à chaque bras** : la commutation se referme sur 12 mm au lieu de traverser le shunt. De 5 vers 20 V, le rendement passe de 24 à 83 %.
- **200 kHz et 22 µH** : ondulation d'environ 1 A au pire cas. La bobine vient du stock ([gain](fabrication.md#ce-que-le-stock-fait-gagner)).
- **Shunt de 10 mΩ côté masse**, amplifié par l'ampli interne : 0,2 V par ampère, 1,49 V à courant nul.
- **Mesure à 4 fils du shunt** : deux ponts de cuivre prennent la tension sur ses pastilles, et les résistances de l'ampli sont au pied du G474. La chute dans le cuivre et les parasites captés en route ne comptent plus.
- **10 kΩ en sortie** : la vide en quelques secondes après l'arrêt.

### Protections de l'entrée

![Schéma : entrée et fusible](images/schema/06.png)

- **Inversion de polarité** : Q306, sans la chute d'une diode.
- **Surtension** : écrêteur SMAJ20A, muet jusqu'à 20 V.
- **Fusible électronique** : coupe seul, sans logiciel, et reste coupé jusqu'au débranchement.
- **Précharge** : le fusible ne s'ouvre que si l'entrée monte déjà par une résistance de 4,7 kΩ. Sur un court-circuit, il reste fermé.
- **Court-circuit en sortie** : deux alarmes de l'ADC, courant et tension de sortie, ouvrent Q301, en série avec l'entrée. Le fusible seul arriverait trop tard ([simulation](simulations.md#court-circuit-en-sortie)).
- **Prix de ces protections** : environ 0,3 Ω en série, soit 0,8 W à 1,6 A d'entrée. Compté dans tous les rendements.
- **Surtension de sortie** : un comparateur interne coupe le timer sans passer par le programme.

## Audio

![Schéma : audio](images/schema/08.png)

- **Module INMP441** : le son arrive déjà numérisé, donc le bruit du découpage ne l'abîme pas. Il se monte **trou du micro vers le haut**. Ordre des broches et écart de 7,62 mm entre les rangées vérifiés sur les [photos de Components101](https://components101.com/modules/inmp441-mems-omnidirectional-microphone).
- **Ampli classe D avec deux transistors** : aucun ampli audio dans les pièces sans frais. Suffisant pour un bip ou une voix, pas pour de la musique : les graves sont coupés sous 300 Hz.
- **Filtre ferrite, 10 nF et 10 Ω** : la résistance évite que le filtre résonne.

## Signaux

![Schéma : générateur et mesures](images/schema/09.png)

- **MCP6002 en suiveur** : le DAC du G474 fournit peu de courant.
- **2 x 1 kΩ en sortie, 10 kΩ et diodes en entrée** : 20 V branchés par erreur ne détruisent rien.

## Interface

![Schéma : interface et extension](images/schema/10.png)

| LED | Rôle |
|---|---|
| 3V3 | Alimentation présente |
| LED1, LED2 | Libres, pour le programme |
| DAP | Débogueur connecté |
| ACT | Activité USB de la sonde |

- **Boutons :** RST et BOOT à côté du G474, USER à côté de l'encodeur.
- **Écran au-dessus du débogueur** : ses pièces basses occupent la place perdue.

![Carte sans l'écran ni le micro](images/vue3d_sans_ecran.png)

## Placement

La version 1.2 a été replacée pièce par pièce, en pensant au routage. L'autorouteur de la 1.1 montrait que 34 signaux du G474 partaient dos à leur destination.

- **G474 tourné d'un quart de tour** : extension et débogage en bas, commandes des transistors et USB à gauche, mesures en haut, quartz et micro à droite. Un tiers de croisements en moins.
- **Buck-boost en ligne** : entrée à gauche, bobine au centre, sortie à droite. Les rectangles de cuivre ont été dessinés d'abord, les pièces posées dessus ensuite.
- **Diviseurs de mesure et résistances de l'ampli de courant au pied du G474** : la partie sensible de la piste est courte.
- **Fusible électronique groupé** entre ses shunts et la borne de sortie.
- **Régulateur 3,3 V entre les deux prises USB**, là où arrive le 5 V.
- **Condensateurs du quartz** entre le processeur et le quartz.
- **F103 tourné** pour que ses broches USB fassent face à la prise.
- **Rien à moins de 1 mm du bord.** La carte est passée de 64 à 74 mm de haut, sans surcoût au devis.
- **Référence écrite à côté de chaque pièce** quand la place le permet. Les fonctions des boutons, LED, bornes et points de test sont toutes écrites.

**La bobine a son empreinte propre**, 12 x 12 mm, relevée sur la pièce du stock. Elle est plus grande que la FXL1040 prévue au départ : deux condensateurs du filtre analogique (C110 et C112) se sont décalés.

## Routage

| Dessus : signaux sensibles et courant fort | Intérieure 1 : masse seule |
|---|---|
| ![Dessus](images/couches/1.png) | ![Masse](images/couches/2.png) |
| **Intérieure 2 : puissance** | **Dessous : signaux lents et masse** |
| ![Puissance](images/couches/3.png) | ![Dessous](images/couches/4.png) |

Empilage **signaux, masse, puissance, signaux**, courant dans l'industrie. **Aucune piste sur les deux couches intérieures** : la masse est entière, et la couche de puissance porte cinq plans (3,3 V, 5 V, entrée, sortie, masse).

- **Nœuds de découpage SWA et SWB sur le dessus seulement**, en rectangles pleins. Plus grands, ils rayonneraient davantage.
- **Chaque liaison de courant fort est un rectangle plein**, jamais des pistes parallèles en « doigts ».
- **USB du G474 en paire** : 42,0 et 42,4 mm, côte à côte. USB de la sonde : 17,3 mm chacune, sans via.
- **Gouttes d'eau** (teardrops) à chaque jonction entre piste, pastille et via : la jonction supporte mieux un perçage un peu décalé.

Trois règles sont écrites dans KiCad, qui les contrôle :

- **0,5 mm** entre les mesures et tout ce qui commute (transistors, horloges, ampli audio).
- **Aucune mesure ni signal rapide sur la couche de puissance.** En pratique, aucune piste du tout.
- **0,3 mm de perçage** au moins, pour le prix.

Ordre suivi : plans de puissance, USB, quartz, découplage, mesure de courant, grilles, puis les signaux lents. Les liaisons critiques sont tracées à la main, le reste à l'autorouteur puis repris.

![Carte vue du dessus](images/vue3d.png)

| Mesure sur la carte routée | Version 1.1 | Version 1.2 |
|---|---|---|
| Taille | 100 x 64 mm | 100 x 74 mm |
| Vias, tous percés à 0,3 mm | 491 | 415 |
| Pistes sur les couches intérieures | 507 mm | 0 |
| Plan de masse | 5764 mm² | 6639 mm² |
| Inductance des boucles des bras (calculée) | 4 à 6 nH | 6,2 et 4,8 nH |
| Entrées de l'ampli de courant | 17 et 12 mm | 16 et 13 mm |
| Quartz du G474, sans via | 6 et 4 mm | 6 et 4 mm |
| USB du G474 | 23 et 26 mm | 42,0 et 42,4 mm |
| Transistor le plus chaud, de 5 vers 20 V | 136 °C | 129 °C |

## Risques et points non vérifiés

- **Bobine de récupération** : saturation inconnue, 3 A nécessaires. Premiers essais avec la limite de courant à 3 A.
- Transistors donnés pour 30 V : marge faible à 20 V. Pointes simulées de 21 à 22 V.
- Firmware pas encore écrit : la régulation n'existe qu'en simulation.
- Inductances des pistes estimées par formules, pas par un solveur de champ. À vérifier à l'oscilloscope sur SWA et SWB.
- Le montage à MOSFET des deux prises USB est simulé, mais aucune référence en ligne n'a été trouvée pour cette version avec deux SS8550.
- À vérifier sur les pièces du stock avant de commander : taille des condensateurs de 220 µF, taille de l'écran et **ordre de ses broches** (certains modules inversent GND et VCC).

## Sources

- [ST AN5225, USB-C](https://www.st.com/resource/en/application_note/an5225-usb-typec-power-delivery-using-stm32-mcus-and-mpus-stmicroelectronics.pdf)
- [ST AN5093, mise en œuvre du STM32G4](https://www.st.com/resource/en/application_note/an5093-getting-started-with-stm32g4-series--hardware-development-boards-stmicroelectronics.pdf)
- [ST AN2867, choix des quartz](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm32-microcontrollers-stmicroelectronics.pdf)
- [ST, fiche du LD39050](https://www.st.com/resource/en/datasheet/ld39050.pdf)
- [TI SLUA618, commande de grille](https://ti.com/lit/SLUA618)
- [TI SLOA145, classe D sans filtre](https://ti.com/lit/pdf/sloa145)
- [Microchip MCP6002](https://elcodis.com/parts/5440048/MCP6002-IP_p2.html)
- [DAPLink, brochage du F103](https://raw.githubusercontent.com/ARMmbed/DAPLink/main/source/hic_hal/stm32/stm32f103xb/IO_Config.h)
