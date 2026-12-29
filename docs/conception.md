# Choix de conception et simulations (brouillon)

29/12/2026, carte version 0.4. Brouillon à mettre au propre plus tard dans un document.

**État :** schéma terminé, carte placée et routée, contrôles de règles sans erreur. Rien n'a été fabriqué ni mesuré. Tous les chiffres de performance viennent de simulations ou de calculs.

![Carte avec l'écran](images/vue3d.png)

![Vue de biais](images/vue3d_oblique.png)

![Carte sans l'écran](images/vue3d_sans_ecran.png)

## 1. But et contraintes

- Une carte pour jouer avec l'analogique : conversion d'énergie, mesure, audio, génération de signaux.
- Prototype pas cher : pièces du catalogue sans frais de JLCPCB, plus des pièces déjà en stock.
- Un bloc par fonction, identique dans la documentation, le schéma et la carte.

## 2. Choix généraux

| Choix | Raison | Alternative écartée |
|---|---|---|
| STM32G474VET6 | Timer haute résolution, amplis et comparateurs internes, 5 ADC : une seule puce pilote tout | Contrôleur buck-boost dédié : moins intéressant à montrer, et payant en frais de référence |
| 4 couches | Un plan de masse complet sous la puissance et sous les signaux | 2 couches : retours de courant plus longs, plus de bruit |
| 100 x 64 mm | Forme rectangulaire, blocs serrés | 100 x 70 mm : grands vides à droite |
| Un seul buck-boost | Plus simple et moins cher | Deux voies, abandonnées |
| Pièces sans frais | Environ 3 $ de frais par référence non standard. Seule exception : la bobine de 22 µH | Drivers et ampli audio intégrés |

## 3. Choix par bloc

### Alimentation et USB

- **LD39050PU33** (stock) : 5 V vers 3,3 V, 500 mA, stable avec des condensateurs céramique. Il dissipe 1,7 V x courant, soit 0,5 W à 300 mA.
- **5,1 kΩ sur CC1 et CC2** : obligatoires pour recevoir le 5 V d'un chargeur USB-C.
- **MOSFET au lieu d'une diode** sur chaque prise : 0,04 V perdus à 0,5 A, au lieu de 0,3 à 0,5 V. Deux SS8550 comparent la prise au 5 V et coupent si le courant devait revenir. Montage simulé, mais aucune source trouvée en ligne : à tester avec les deux USB branchés.
- **SRV05-4** : protection des lignes USB contre les décharges électrostatiques.

### Microcontrôleur

- **Découplage** selon le guide ST AN5093 : 100 nF par broche d'alimentation, 100 nF et 1 µF sur VDDA et sur VREF+.
- **Ferrite de 600 Ω** entre le 3,3 V et le 3,3 V analogique, pour bloquer le bruit numérique.
- **Référence interne de 2,9 V** (VREFBUF) : pas de puce de référence à ajouter.
- **Quartz 16 MHz**, 2 x 10 pF : 5 pF en série + environ 4 pF de pistes = 9 pF demandés.
- **Flash QSPI W25Q64** (stock) : 4 lignes de données, jusqu'à 4 fois le débit d'une liaison SPI à la même horloge.

### Débogueur

- **STM32F103CBT6** avec le firmware DAPLink : programmation, débogage et port série par le même USB, comme sur une Nucleo.
- **1,5 kΩ sur D+ commandé par PA15** : le PC peut voir la sonde se débrancher sans toucher au câble.
- **Deux connecteurs de secours** : J202 pour la première programmation du F103, J203 pour une sonde externe.

### Buck-boost

- **4 transistors** : la sortie peut être plus basse ou plus haute que l'entrée, sans inversion de signe.
- **Transistors du haut de type P (AO3401A)** : pas besoin d'une tension plus haute que l'entrée, donc ni driver ni alimentation de grille.
- **Transistors du bas (AO3400A)** commandés directement en 3,3 V par le G474.
- **Étage de grille** (1 MMBT3904, 1 SS8050, 1 SS8550) : il décale la commande et la limite à 6 V. Ses résistances sont passées de 1 kΩ et 100 Ω à 470 Ω et 47 Ω : il coupe deux fois plus vite.
- **100 nF et BAT54WS sur chaque grille du haut** : ils bloquent franchement le transistor. Sans eux, les deux transistors d'un bras conduisaient ensemble (44 % de rendement de 20 V vers 5 V).
- **10 nF sur les grilles du haut, 4,7 nF sur Q302** : empêchent le découpage de rallumer un transistor bloqué.
- **200 kHz et 22 µH** : ondulation d'environ 1 A au pire cas, avec une bobine courante.
- **Shunt de 10 mΩ côté masse**, amplifié par l'ampli interne du G474 : 0,2 V par ampère.
- **Fusible électronique** : il coupe seul, sans logiciel, et reste coupé jusqu'au débranchement.
- **Précharge** (R356, Q310) : le fusible ne s'ouvre que si l'entrée monte déjà par une résistance de 4,7 kΩ. Sur un court-circuit, il reste fermé. La diode du verrou est une 1N4148 : une BAT54 fuit assez pour ouvrir le transistor.
- **Entrée et sortie séparées de la carte** : seule la masse est commune.

### Audio

- **Module INMP441** : le son arrive déjà numérisé, donc le bruit du découpage ne l'abîme pas.
- **Ampli classe D avec deux transistors** : aucun ampli audio dans les pièces sans frais. Suffisant pour un bip ou une voix, pas pour de la musique : les graves sont coupés sous 300 Hz environ.
- **Filtre ferrite, 10 nF et 10 Ω** : la résistance évite que le filtre résonne.

### Signaux

- **MCP6002 en suiveur** : le DAC du G474 fournit peu de courant.
- **100 Ω en sortie, 10 kΩ et diodes en entrée** : protection contre les erreurs de branchement.

### Interface

- **LED regroupées** à droite de l'encodeur, hors de l'ombre de l'écran :

| LED | Rôle |
|---|---|
| 3V3 | Alimentation présente |
| LED1, LED2 | Libres, pour ton programme |
| DAP | Débogueur connecté |
| ACT | Activité USB de la sonde |

- **Boutons :** RST et BOOT à côté du G474, USER à côté de l'encodeur.

## 4. Placement et routage

### Placement

- Buck-boost en ligne : entrée à gauche, bobine au centre, sortie à droite.
- Chaque petite pièce est placée sur le trajet de son signal. Une étape d'optimisation échange les pièces d'un même bloc pour raccourcir les pistes (`outils/trajets.py` mesure les détours restants).
- Les diviseurs de mesure du buck-boost sont au pied du G474 : la partie sensible de la piste est courte.
- Quartz : les condensateurs sont entre le processeur et le quartz.
- F103 tourné pour que ses broches USB fassent face à la prise.
- Écran au-dessus du débogueur : ses pièces basses occupent la place perdue. Module modélisé en 27,3 x 27,3 mm, **à mesurer sur le tien**. Il ne tient que par son connecteur : prévoir une cale côté bas.

### Routage

Ordre de priorité donné à l'autorouteur : USB, quartz, mesure de courant et grilles, références, mesures de tension, puis le reste.

| Point contrôlé | Résultat |
|---|---|
| Liaisons ouvertes, violations de règles | 0 et 0 |
| Plan de masse (couche 2) | continu, aucune piste dedans |
| Quartz | 4 à 10 mm, aucun via |
| USB du G474, D+ / D- | 32,5 / 29,6 mm, côte à côte |
| USB du F103, D+ / D- | 11 / 13 mm |
| Mesure de courant, aller / retour | 60 / 60 mm |
| Mesures de tension, entrée / sortie | 39 / 34 mm |
| Mesures à moins de 0,6 mm d'une piste qui découpe | aucune |
| Largeurs | 0,15 mm pour les signaux, 0,3 à 0,4 mm pour les alimentations, plages pleines pour la puissance |
| Via le plus chargé | 0,30 A |

- Gouttes d'eau sur les pastilles et les vias : la jonction avec la piste est plus solide.
- AIN1 a été re-routée à part : elle longeait la commande des transistors sur 11 mm.
- Trois avertissements restent, volontaires : les empreintes de C353, C364 et du micro ont été adaptées et diffèrent de la bibliothèque.

## 5. Simulations

Outil : ngspice, avec des modèles de transistors calés sur les fiches des fabricants (`simulation/modeles.py`). Pertes dans le fer de la bobine et inductances des pistes non comptées : **les rendements réels seront plus bas.**

### 5.1 Rendement du buck-boost (`buckboost.py`)

| Entrée | Sortie | Courant | Mode | Crête bobine | Pertes haut A / bas A / haut B / bas B | Rendement |
|---|---|---|---|---|---|---|
| 5 V | 3,3 V | 1,01 A | abaisseur | 1,1 A | 89 / 69 / 57 / 0 mW | 90 % |
| 12 V | 5 V | 0,96 A | abaisseur | 1,3 A | 128 / 96 / 47 / 0 mW | 90 % |
| 20 V | 5 V | 1,04 A | abaisseur | 1,5 A | 213 / 124 / 55 / 0 mW | 87 % |
| 20 V | 12 V | 1,00 A | abaisseur | 1,6 A | 225 / 108 / 50 / 0 mW | 93 % |
| 20 V | 1,8 V | 0,96 A | abaisseur | 1,2 A | 196 / 108 / 83 / 0 mW | 72 % |
| 3,3 V | 1,8 V | 0,51 A | abaisseur | 0,6 A | 32 / 19 / 24 / 0 mW | 89 % |
| 4 V | 3,3 V | 0,50 A | mixte | 0,8 A | 51 / 37 / 46 / 25 mW | 87 % |
| 12 V | 12 V | 0,85 A | mixte | 1,5 A | 210 / 141 / 123 / 212 mW | 89 % |
| 20 V | 18 V | 0,82 A | mixte | 1,4 A | 283 / 126 / 114 / 346 mW | 90 % |
| 18 V | 20 V | 0,71 A | mixte | 1,7 A | 284 / 160 / 113 / 418 mW | 89 % |
| 3,3 V | 5 V | 0,28 A | élévateur | 0,6 A | 13 / 0 / 28 / 27 mW | 89 % |
| 4 V | 5 V | 0,50 A | élévateur | 0,8 A | 24 / 0 / 48 / 36 mW | 91 % |
| 4,3 V | 9 V | 0,50 A | élévateur | 1,4 A | 69 / 0 / 91 / 135 mW | 89 % |
| 12 V | 18 V | 0,69 A | élévateur | 1,6 A | 58 / 0 / 102 / 315 mW | 92 % |
| 5 V | 20 V | 0,20 A | élévateur | 1,4 A | 46 / 0 / 58 / 300 mW | 84 % |

La perte « haut B » comprend la diode D313.

### 5.2 Ce que l'optimisation a changé

Défaut trouvé : le transistor du haut s'allumait avant que celui du bas ait fini de se couper. Avec des transistors aux seuils les plus bas de la fiche, cela coûtait jusqu'à 3 W.

| Cas | Avant | Après |
|---|---|---|
| 12 V vers 18 V, seuils bas | 74 %, 3,0 W dans un transistor | 88 %, 0,54 W |
| 12 V vers 12 V, seuils bas | 71 %, 1,9 W | 86 %, 0,36 W |
| 3,3 V vers 5 V, typique | 68 % | 89 % |
| 4 V vers 5 V, typique | 73 % | 91 % |
| 20 V vers 5 V, typique | 91 % | 87 % |
| 20 V vers 1,8 V, typique | 78 % | 72 % |

Le prix à payer est une baisse de 1 à 6 points à tension d'entrée élevée, car l'étage de grille consomme plus.

### 5.3 Dispersion des transistors (`balayage.py`)

Pire transistor, seuils bas : 0,54 à 0,70 W dans les cas 20 V vers 5 V, 20 V vers 12 V, 12 V vers 18 V et 18 V vers 20 V. C'est environ 70 à 90 °C d'échauffement en SOT-23 : utilisable, mais **à mesurer avant un usage prolongé à 1 A**. Seuils typiques ou hauts : 0,42 W au plus.

### 5.4 Fusible électronique (`fusible.py`)

| Essai | Résultat |
|---|---|
| Seuil de coupure | 2,1 à 2,9 A selon la tension, la température et les transistors |
| Perte à 1 A | 0,25 V |
| Appel de courant au branchement | 0,42 A au plus |
| Appels de 1,5 A pendant 5 ms | pas de coupure |
| Court-circuit en marche à 20 V | pointe de 18 A, transistor échauffé de 60 °C |
| Court-circuit à 3,3 V | ne coupe pas franchement, environ 0,3 A continue de passer |
| Branchement sur un court-circuit déjà présent | échauffement de 0 à 4 °C, 19 °C au pire seuil (**215 °C avant la précharge**) |
| Court-circuit pendant les 0,1 s d'ouverture | 70 °C au plus dans presque tous les cas ; **333 °C dans un cas** (5 V, seuil le plus bas) |

Le dernier cas demande un court-circuit au mauvais dixième de seconde. Il n'est pas couvert.

Premiers essais : alimentation de laboratoire limitée à 1 A.

### 5.5 Deux prises USB (`deux_usb.py`)

| Cas | 5 V obtenu | Courant prise A / B |
|---|---|---|
| Une prise, 0,5 A | 4,88 V | 501 / 0 mA |
| A à 5,2 V et B à 4,8 V, 0,5 A | 5,08 V | 501 / 0 mA |
| Les deux à 5 V, 0,5 A | 4,92 V | 251 / 251 mA |

Aucun retour de courant, même avec 10 mV d'écart entre les deux transistors de comparaison.

**Branchement et débranchement à chaud (`usb_branchement.py`)** : 27 cas, avec câbles, rebonds et ports de 4,6 à 5,25 V. Le 3,3 V ne descend jamais sous **3,29 V**, même à 0,5 A : brancher ou débrancher une prise ne remet pas le G474 à zéro tant que l'autre reste branchée. Retour vers une prise : 48 mA au plus, brièvement.

Ce que la simulation ne couvre pas : un logiciel du PC peut demander lui-même un reset du G474 par la sonde, par exemple au lancement d'un débogage.

### 5.6 Ampli classe D (`ampli_classe_d.py`), 100 kHz, 8 Ω

| Modulation | Temps mort | Puissance | Distorsion | Courant pris au 3,3 V |
|---|---|---|---|---|
| 10 % | 100 ns | 1 mW | 0,6 % | 24 mA |
| 50 % | 100 ns | 34 mW | 0,3 % | 34 mA |
| 90 % | 100 ns | 113 mW | 1,1 % | 58 mA |
| 90 % | 200 ns | 107 mW | 1,5 % | 41 mA |

### 5.7 Filtre du haut-parleur (`filtre_hp.py`)

| Montage | 1 à 5 MHz | 5 à 20 MHz | 30 à 60 MHz |
|---|---|---|---|
| Sans filtre | 304 mV | 81 mV | 7 mV |
| 10 nF seul | 970 mV | 6 mV | 5 mV |
| **10 nF et 10 Ω (retenu)** | 283 mV | 31 mV | 4 mV |

Valeurs pour une ferrite modélisée à 0,8 µH. Sans la résistance, le filtre triple les parasites de 1 à 5 MHz.

### 5.8 Régulation

Deux modèles : un modèle moyen (`regulation.py`) pour la stabilité, et un modèle cadencé comme le G474 (`regulation_g4.py`) : une mesure et un calcul par période de 5 µs, appliqués à la période suivante, soit environ 7,5 µs de retard.

| Saut d'entrée | Sortie | Écart maximal | Retour à 1 % |
|---|---|---|---|
| 3,3 V vers 5 V | 5 V, 0,3 A | +79 mV (1,6 %) | 0,8 ms |
| 5 V vers 3,3 V | 5 V, 0,3 A | -48 mV (1,0 %) | immédiat |
| 5 V vers 12 V | 5 V, 1 A | +175 mV (3,5 %) | 1,2 ms |
| 12 V vers 5 V | 5 V, 0,8 A | -162 mV (3,2 %) | 3,1 ms |
| 3,3 V vers 12 V | 5 V, 0,3 A | +207 mV (4,1 %) | 6,7 ms |
| 12 V vers 20 V | 12 V, 0,8 A | +195 mV (1,6 %) | 0,9 ms |

- Saut de charge de 10 à 100 % : 0,11 à 0,26 V d'écart. C'est 1 à 7 % de la sortie, et 13 % à 1,8 V.
- Stable avec 220 µF de 30 à 500 mΩ de résistance interne, et avec trois fois le retard prévu.
- À très faible charge (30 mA), le mode change sans arrêt et la sortie ondule de 30 mV.

Ces résultats supposent que le firmware applique exactement ces réglages. Il n'est pas encore écrit.

### 5.9 Avec les pistes de la carte routée (`pistes.py`, puis `buckboost.py`)

Inductances estimées, boîtiers compris : boucle d'entrée 5,4 nH, boucle de sortie 5,7 nH, shunt 1,8 nH, grilles 8,3 nH au plus. La cible était de 5 nH ; à 8 nH, le rendement de 12 vers 18 V tombait à 81 %.

| Entrée vers sortie | Courant | Rendement | Transistor le plus chaud |
|---|---|---|---|
| 5 vers 3,3 V | 1 A | 90 % | 88 mW |
| 12 vers 5 V | 1 A | 89 % | 139 mW |
| 20 vers 5 V | 1 A | 87 % | 230 mW |
| 20 vers 12 V | 1 A | 92 % | 254 mW |
| 20 vers 1,8 V | 1 A | 72 % | 204 mW |
| 4,3 vers 9 V | 0,5 A | 88 % | 154 mW |
| 12 vers 18 V | 0,7 A | 92 % | 352 mW |
| 12 vers 12 V | 0,8 A | 89 % | 215 mW |
| 20 vers 18 V | 0,8 A | 89 % | 352 mW |
| 18 vers 20 V | 0,7 A | 88 % | 472 mW |

Les quatre autres cas, à basse tension, donnent 86 à 91 %. Tension maximale sur un transistor : 22,3 V, pour 30 V admis. Détail dans `simulation/pistes_resultats.txt`.

### 5.10 Chute de tension et échauffement de la carte (`pcb power`)

Pour 12 V en entrée, 1 A en sortie et 25 °C ambiants :

- Point le plus chaud de la carte : 58 °C, au pied de Q304.
- Le calcul complet affiche 97 °C au G474. Il pose toute la chaleur de la puce sur quelques pattes : ce chiffre n'est pas réaliste, donc la chaleur des deux processeurs a été retirée pour obtenir les 58 °C.
- Perte entre les deux borniers : 0,75 V. Elle vient surtout de la bobine, des transistors et des shunts, et la régulation la compense.
- Chute sur le 3,3 V : 7 mV au plus. Sur le 5 V : 51 mV.

## 6. Réglages imposés au firmware

- Temps morts : 500 ns après chaque arrêt, sur les deux bras.
- Modes, avec m = sortie / entrée et 3 % d'hystérésis environ :
  - m sous 0,74 : le bras A découpe, Q303 reste passant ;
  - entre les deux : les deux bras découpent, Q303 conduit au plus 55 % du temps ;
  - m au-dessus de 1,05 : le bras B découpe, Q301 reste passant.
- Les temps morts prolongent de 20 % la conduite du bras B : les retirer du rapport cyclique calculé.
- Deux boucles : courant de bobine (8 kHz) et tension de sortie (1,5 kHz), recalculées à chaque période, avec anticipation de la tension d'entrée.
- Limiter le courant de bobine à 2 A et couper la sortie au-dessus de 20 V.
- Démarrer à 0,5 V/ms au plus : plus vite, 5 V vers 20 V frôle le seuil du fusible.
- Relever le zéro de la mesure de courant au démarrage (erreur possible de 0,3 A).
- Lire le courant seulement quand un transistor du bas conduit.
- Activer la référence de 2,9 V avant toute mesure.

## 7. Risques et points non vérifiés

- Transistors donnés pour 30 V : marge faible à 20 V. Les écrêteurs laissent monter jusqu'à 35 V environ.
- Régulation simulée, mais pas encore programmée ni mesurée.
- Inductances des pistes estimées par formules, pas par un solveur de champ. À vérifier à l'oscilloscope sur SWA et SWB.
- Échauffement simulé avec des courants estimés, pour 12 V en entrée et 1 A en sortie, à 25 °C ambiants. Les autres points de fonctionnement n'ont pas été simulés en température.
- Commutation du buck-boost (temps morts, période) : pas encore réglée dans le projet CubeMX.
- À mesurer : taille des condensateurs de 220 µF, dimensions et ordre des broches de l'écran et du micro.

## 8. Sources

- [ST AN5225, USB-C](https://www.st.com/resource/en/application_note/an5225-usb-typec-power-delivery-using-stm32-mcus-and-mpus-stmicroelectronics.pdf)
- [ST AN5093, mise en œuvre du STM32G4](https://www.st.com/resource/en/application_note/an5093-getting-started-with-stm32g4-series--hardware-development-boards-stmicroelectronics.pdf)
- [ST AN2867, choix des quartz](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm32-microcontrollers-stmicroelectronics.pdf)
- [ST, fiche du LD39050](https://www.st.com/resource/en/datasheet/ld39050.pdf)
- [TI SLUA618, commande de grille](https://ti.com/lit/SLUA618)
- [TI SLOA145, classe D sans filtre](https://ti.com/lit/pdf/sloa145)
- [DAPLink, brochage du F103](https://raw.githubusercontent.com/ARMmbed/DAPLink/main/source/hic_hal/stm32/stm32f103xb/IO_Config.h)
