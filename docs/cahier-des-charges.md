# Carte de développement analogique et puissance

Version 0.9, 30/12/2026. Prototype, jamais fabriqué ni testé.

## But

Une seule carte pour expérimenter tous les aspects de l'analogique : conversion d'énergie, mesure, audio, génération de signaux et traitement numérique. Tout est relié à un STM32G474, et les signaux intéressants sont accessibles à l'oscilloscope.

Ce que la carte doit prouver : un convertisseur buck-boost à 4 transistors régulé par le code du microcontrôleur, mesures à l'appui.

## Organisation par blocs

Le schéma tient sur des feuilles A4, avec les raisons des choix écrites à côté. Il y a une feuille par bloc, sauf deux exceptions : les deux prises USB-C ont leur propre feuille, et le buck-boost en occupe deux (entrée et fusible, puis puissance). Sur la carte, chaque bloc a son cadre. Le premier chiffre des références donne le bloc : R301 est dans le buck-boost.

| Bloc | Références | Rôle |
|---|---|---|
| [Alimentation](#bloc-alimentation) | 1 à 99 | USB vers 5 V, puis 3,3 V (même cadre que le buck-boost sur la carte) |
| [Microcontrôleur](#bloc-microcontrôleur) | 1xx | STM32G474, découplage, horloge, USB, extension |
| [Débogueur](#bloc-débogueur) | 2xx | STM32F103 en sonde pour OpenOCD, port série |
| [Buck-boost](#bloc-buck-boost) | 3xx | Convertisseur 3,3 à 20 V vers 1,8 à 20 V |
| [Audio](#bloc-audio) | 5xx | Module micro INMP441, petit haut-parleur |
| [Signaux](#bloc-signaux) | 6xx | Générateur 2 voies, 2 entrées de mesure |
| [Interface](#bloc-interface) | 7xx | Module OLED, encodeur |

![Schéma : vue d'ensemble des blocs](images/schema/01.png)

Les raisons des choix sont dans [conception.md](conception.md), les résultats dans [simulations.md](simulations.md).

Carte : 100 x 64 mm, coins arrondis de 4 mm, cuivre à au moins 0,8 mm du bord, 4 trous M3 reliés à la masse, 4 couches (signaux et puissance / masse / alimentations / signaux).

## Bloc Alimentation

- Les deux USB-C alimentent le 5 V chacun à travers un AO3401A, commandé par deux SS8550 : on peut brancher les deux. Perte simulée de 0,05 V ; retour vers l'autre prise limité à 16 mA un instant (`simulation/deux_usb.py`).
- 3,3 V : LD39050PU33 de ST, récupéré sur des cartes Nucleo et soudé à la main (référence neuve : LCSC C132827). 500 mA, chute de 0,4 V au maximum. Entrée limitée à 5,5 V : ne jamais alimenter le +5 V au-dessus. Marquage « 3905 33 » à confirmer en mesurant une puce avant de la souder.
- 3,3 V analogique filtré selon le guide ST AN5093 (la valeur de la ferrite est notre choix) : ferrite 600 Ω, puis 100 nF et 1 µF collés à VDDA, et autant à VREF+ (1,5 µF au maximum pour le VREFBUF). 3,3 V analogique et référence de 2,9 V pour les mesures, produite par le G474 lui-même (VREFBUF). Le firmware doit l'activer avant toute mesure et avant de démarrer le convertisseur.

## Bloc Microcontrôleur

- STM32G474VET6, quartz 16 MHz (HSE), 170 MHz par PLL, boutons RST, BOOT et USER, 2 LED.
- USB-C utilisateur relié à l'USB du G474.
- Connecteur d'extension 2x10 : 2 PWM haute résolution, SPI, CAN, UART, GPIO.
- 2 sorties SYNC pour déclencher l'oscilloscope.
- Affectation des broches : `broches.csv`, acceptée par CubeMX. Projet de départ : `firmware/g474/g474.ioc`.

## Bloc Débogueur

- STM32F103CBT6, brochage du firmware DAPLink (SWCLK PB13, SWDIO PB12/PB14, reset PB0, UART PA2/PA3).
- **Firmware :** le DAPLink officiel demande 128 Ko, que le STM32F103CBT6 possède. Même empreinte que le C8T6 ; un C8T6 demanderait un firmware CMSIS-DAP plus petit.
- L'USB de la sonde donne aussi un port série, relié à USART1 du G474 (PE0, PE1).
- Première programmation du F103 par J202. J203 permet de programmer le G474 avec une sonde externe si le F103 n'est pas prêt.

## Bloc Buck-boost

| Paramètre | Valeur visée |
|---|---|
| Entrée | 3,3 à 20 V, uniquement par le bornier J301 (jamais plus de 20 V) |
| Sortie réglable | 1,8 à 20 V, sur le bornier J302 |
| Courant de sortie | 1 A max en abaisseur, moins en élévateur (0,34 A de 5 V vers 20 V) |
| Fréquence | 200 kHz |
| Commande | directement par le G474, sans driver ni alimentation de grille |

### Sous-blocs

1. **Entrée :** bornier, transistor contre l'inversion de polarité, protection contre les surtensions, fusible électronique, condensateurs.
2. **Bras A** (côté entrée) **et bras B** (côté sortie) : en bas, un AO3400A commandé en 3,3 V par le G474 ; en haut, un AO3401A (type P) dont la grille est tirée vers le bas par un étage à 3 petits transistors. Cet étage est alimenté par l'entrée (bras A) ou par la sortie (bras B) et limite la commande à 6 V. Un condensateur de 100 nF et une diode BAT54WS ramènent la grille à la source pour bien bloquer le transistor ; 10 nF évitent son rallumage pendant les fronts. 100 nF collés à chaque bras referment la boucle rapide.
3. **Bobine :** 22 µH. Son courant se mesure côté masse (shunt 10 mΩ) avec l'ampli interne OPAMP1 du G474 : 0,2 V par ampère, 1,49 V à courant nul. **Relever le zéro au démarrage** : le décalage de l'ampli interne (3 mV) fausse la mesure de 0,3 A. **La mesure n'est valable que lorsqu'un transistor du bas conduit** : l'ADC doit être synchronisé sur la découpe.
4. **Sortie :** condensateurs, mesure de tension, protection, bornier. Pas de charge de test sur la carte.

### Fusible électronique

Un MOSFET AO3401A coupe l'entrée quand le courant dépasse un seuil lu sur deux shunts R100. Le SS8550 et le MMBT3904 se verrouillent ensemble : la coupure est mémorisée, sans logiciel. **Pour réarmer, débrancher l'entrée une dizaine de secondes.**

- Seuil simulé : 2,1 à 2,9 A selon la température (25 à 60 °C) et la tension. Coupure en quelques dizaines de microsecondes sur un court-circuit.
- Démarrage progressif : 0,45 A au plus pour charger les condensateurs. Ne charger la sortie qu'une fois l'entrée établie.
- Perte : 0,25 V à 1 A.
- **Limites :** sous 4 V, il peut limiter vers 3 A au lieu de couper. Branché sur un court-circuit déjà présent, il reste fermé : une précharge (R356) doit d'abord faire monter VIN à 2 V. Un court-circuit pendant l'ouverture (0,1 s à 20 V, 1,4 s à 3,3 V) reste risqué. Il ne protège plus si Q307 meurt en court-circuit. **Garder une alimentation de laboratoire limitée à 1 A pour les premiers essais.**
- Simulé avec des modèles calés sur les fiches et un échauffement estimé (`simulation/fusible.py`) ; à valider sur la carte.

### Sécurité

- Résistances de rappel sur toutes les commandes : transistors à l'arrêt au démarrage.
- **Temps morts imposés au timer :** 500 ns après chaque arrêt, 800 ns après celui de Q302. Règles de passage entre abaisseur, mixte et élévateur : voir [firmware.md](firmware.md).
- **Le firmware doit** limiter le courant de bobine à 2 A en moyenne, et l'entrée à 1,8 A (1,5 A en continu). **L'alarme de l'ADC est obligatoire avant toute charge** : sans elle, un court-circuit en sortie dépasse le courant admis par les transistors. Il doit aussi surveiller la bobine (chien de garde de l'ADC) et couper la sortie au-dessus de 20 V. En élévateur, une sortie débranchée monte toute seule si la régulation s'arrête.
- **À vide, le programme doit couper le découpage au-dessus de 1,03 fois la consigne.** Sinon la sortie monte jusqu'à la tension d'entrée. COMP3, réglé à 1,15 fois la consigne et au moins 0,5 V au-dessus, sert de secours sans programme. Voir [la simulation](simulations.md#à-vide-ou-charge-débranchée).
- Transistors donnés pour 30 V : la marge est faible à 20 V. Les écrêteurs SMAJ20A laissent monter jusqu'à 32 V environ sur une forte surtension : ils aident, sans garantir la survie des transistors. Vérifier les pointes de tension à l'oscilloscope sur SWA et SWB en montant l'entrée progressivement.

### Simulation

ngspice, régime établi, 22 µH, 200 kHz. Script : `simulation/buckboost.py`.

Rendement simulé, d'un bornier à l'autre : 84 à 92 % à partir de 9 V d'entrée et 0,75 A, 76 à 88 % avec 5 V, 70 % à 3,3 V ou de 20 vers 1,8 V à pleine charge. Détails, tolérances et limites : [simulations.md](simulations.md).

## Bloc Audio

- Micro : module rond INMP441 (14 mm, 2 rangées de 3 broches) sur barrettes femelles, lu en I2S par le SAI1 du G474 (WS PE4, SCK PE5, SD PE6). L/R est à la masse : canal gauche. Le nom de chaque broche des connecteurs est écrit au dos de la carte.
- **Le module se pose inscriptions vers le haut** (trou du micro visible). Monté à l'envers, ses broches ne correspondent plus.
- Sortie : ampli **classe D fait par le G474** : deux transistors (AO3401A et AO3400A, sous 3,3 V) commandés par HRTIM1 CHF1/CHF2 (PC6, PC7) à 100 kHz, avec 100 à 200 ns de temps mort. Haut-parleur **8 Ω, 0,25 W ou plus** sur J501. Simulé : 0,11 W, distorsion 1 % (`simulation/ampli_classe_d.py`). Filtre haute fréquence : ferrite 600 Ω, puis 10 nF en série avec 10 Ω (sans cette résistance, le filtre résonne) ; parasites de 5 à 20 MHz divisés par 3 à 7 en simulation (`simulation/filtre_hp.py`). Garder quand même des fils courts : le découpage à 100 kHz passe toujours. Les graves sont coupés sous 300 Hz environ (66 µF en série avec 8 Ω). PC6 actif à l'état bas, PC7 à l'état haut.

## Bloc Signaux

- 2 sorties DAC avec étage tampon (GEN1, GEN2), 0 à 2,9 V.
- 2 entrées de mesure 0 à 2,9 V, protégées par 10 kΩ et diodes. Les sorties GEN ont 2 kΩ en série : 20 V branchés par erreur ne détruisent pas l'ampli.

## Bloc Interface

- J701, femelle : écran OLED SSD1306, dans l'ordre GND, VCC, SCL, SDA. L'écran se pose au-dessus du débogueur. **Vérifier l'ordre sur le module** : certains inversent GND et VCC.
- Encodeur avec bouton, bouton USER.
- 5 LED : 3V3 (alimentation), LED1 et LED2 (libres), DAP (sonde connectée), ACT (activité de la sonde).

## Démonstrations prévues

1. Tension de sortie réglée à l'encodeur et affichée sur l'écran.
2. Réponse à un échelon de charge (charge externe).
3. Passage buck, mixte, boost en faisant varier l'entrée.
4. Rendement selon la fréquence de découpage (courants mesurés au multimètre).
5. Coupure en surintensité : temps de réaction mesuré.
6. Micro, filtre numérique, haut-parleur, et bruit du découpage dans l'audio.

## Stock

Pris dans ton stock : connecteurs USB-C 16 broches, microcontrôleurs, régulateur LD39050, flash QSPI W25Q64JV (8 Mo, PE10 à PE15), 1 shunt R010 et 2 shunts R100 (2512, 1 W), modules INMP441 et OLED, 2 condensateurs électrolytiques C353 et C364 (220 µF, **35 V au moins**, à monter en surface, boîtier de 8 x 10 mm ; dimensions des tiens à confirmer). Borniers, connecteurs, encodeur et points de test se soudent à la main. Tout le reste est chiffré chez JLCPCB.

## Résultats

Simulations : [simulations.md](simulations.md). Risques : [conception.md](conception.md). Essais : [utilisation.md](utilisation.md).

## Régénérer

- `outils/schema.py` décrit le circuit et `outils/feuilles.py` la mise en page. `outils/compare_net.py` vérifie qu'une retouche de mise en page ne change aucune connexion. `outils/carte.sh` place, route et contrôle.
- **Attention :** ces scripts réécrivent les fichiers KiCad. Une correction faite à la main dans KiCad serait perdue : il faut la reporter dans les scripts, ou ne plus les relancer.
