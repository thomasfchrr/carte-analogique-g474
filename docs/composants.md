# Composants : quoi et pourquoi

Page écrite par `outils/nomenclature.py` à partir du schéma. Le script refuse une pièce dont le choix n'est pas justifié.

- **235 composants**, dont 193 montés par JLCPCB (61 références différentes). Les autres viennent du stock ou se soudent à la main.
- **Aucune référence avec frais au montage** : tout ce que JLCPCB monte est au catalogue sans frais (« Basic » ou « Preferred »).
- **Pièces déjà en stock utilisées en priorité** : ne pas racheter ce qu'on possède est le premier levier de prix. Détail dans [Fabrication](fabrication.md#ce-que-le-stock-fait-gagner).
- Pièces à faire monter : environ **3,20 $ par carte**, hors frais et montage. Prix du catalogue local, copié le 29/12/2026.
- **Taille :** 0402 pour les signaux et le découplage. 0603 pour la puissance, le fusible et l'ampli (chaleur, retouches), et pour 1 µF et 4,7 µF, qui perdent moins de capacité sous tension. Le 0201 n'existe pas au catalogue sans frais.

## Puces

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| U1 | LD39050PU33 | à fournir |  | 5 V vers 3,3 V, 500 mA, 0,4 V de chute au plus, bruit de 30 µV, stable avec des condensateurs céramique. Préféré à l'AMS1117, qui chute de 1,1 V et demande un gros condensateur. **En stock** (récupéré sur des Nucleo, marquage 3905 33). |
| U101 | STM32G474VET6 | à fournir |  | Timer HRTIM à pas de 184 ps, 5 ADC, 7 comparateurs et 6 amplis internes : il remplace un contrôleur de buck-boost, un ampli de courant, une référence et un générateur de signaux. Boîtier LQFP100 pour garder 20 broches libres. **En stock.** |
| U102 | W25Q64JVSSIQ | à fournir |  | 8 Mo en Quad-SPI pour enregistrer du son ou des mesures. Boîtier SOIC large de 5,3 mm. **En stock.** |
| U103, U202 | SRV05-4 | SRV05-4 (C7420376) | 0,085 $ | Protège D+, D-, et le 5 V de chaque prise USB contre l'électricité statique. Capacité de quelques pF : sans effet sur l'USB 12 Mbit/s. |
| U201 | STM32F103CBT6 | à fournir |  | Sonde de débogage DAPLink avec port série, comme sur une Nucleo. 128 Ko de flash : le firmware officiel tient, ce qui n'est pas le cas dans un C8T6. **En stock.** |
| U601 | MCP6002 | MCP6002T-I/SN (C7377) | 0,288 $ | Double ampli rail à rail en entrée et en sortie, 1 MHz, sous 3,3 V : il isole les sorties du DAC. Sa sortie supporte 30 mA, d'où les 2 kΩ en série. |

## Transistors

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| Q101, Q201, Q301, Q303, Q306, Q307, Q501 | AO3401A | AO3401A (C15127) | 0,079 $ | Type P, 30 V, 4 A, moins de 50 mΩ sous 10 V. Un transistor P en haut de chaque bras se commande sans tension plus haute que l'entrée : ni driver, ni alimentation de grille. Même référence partout (bras, fusible, inversion, USB, audio) : une seule bobine à monter. |
| Q102, Q103, Q202, Q203, Q308, Q313, Q316 | SS8550 | SS8550 Y2(RANGE:200-350) (C8542) | 0,014 $ | Complément du SS8050 pour ouvrir la grille. Sert aussi à comparer les tensions des deux prises USB et à mémoriser la coupure du fusible. |
| Q309 à Q311, Q314 | MMBT3904 | MMBT3904(RANGE:100-300) (C20526) | 0,010 $ | Petit transistor rapide : décale la commande 3,3 V du G474 vers la grille des transistors P. Aussi dans le verrou et la précharge du fusible. |
| Q302, Q304, Q502 | AO3400A | AO3400A (C20917) | 0,078 $ | Type N, 30 V, 5,7 A, moins de 35 mΩ sous 4,5 V et seuil de 1,45 V au plus : une broche du G474 l'ouvre directement en 3,3 V. |
| Q312, Q315 | SS8050 | SS8050(RANGE:200-350) (C2150) | 0,015 $ | 1,5 A de crête : charge vite la grille des transistors P. Essai comparatif : un MMBT2222A tient 40 V mais commute trop lentement (conduction croisée de 18 vers 20 V). |

## Diodes

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| D1, D101, D102, D201, D202 | rouge | KT-0603R (C2286) | 0,008 $ | LED indicatrices. Une seule couleur pour une seule référence ; 1 kΩ donne environ 1,3 mA. |
| D305 | BZT52C12 | BZT52C12 (C19077410) | 0,017 $ | Limite à 12 V la grille du transistor d'inversion Q306, donné pour 12 V. |
| D311, D312 | SMAJ20A | SMAJ20A (C41376408) | 0,040 $ | Écrête les surtensions aux deux borniers. Ne conduit pas à 20 V (claquage à 22,2 V au moins) et limite plus tôt que la SMAJ22A de la version 0.4. |
| D306 | BZT52C5V6 | BZT52C5V6 (C19077402) | 0,017 $ | Limite la grille du transistor du fusible : son courant de court-circuit reste borné. |
| D307 | 1N4148WS | 1N4148WS (C2128) | 0,010 $ | Verrou du fusible. Une BAT54 fuit assez à chaud pour ouvrir le transistor, pas une 1N4148. |
| D301, D302 | 1N4148WS | 1N4148WS (C2128) | 0,010 $ | Sécurité : la grille d'un transistor P ne peut pas dépasser sa source. En simulation, la carte marche aussi sans elles. |
| D313 | SS34 | SS34 (C8678) | 0,034 $ | Schottky 40 V, 3 A : conduit pendant les temps morts du bras B, et seule à fort rapport élévateur (5 V vers 20 V). |
| D601, D602 | BAT54S | BAT54S (C7420333) | 0,013 $ | Deux diodes en série entre masse et 3,3 V analogique : limite la tension sur les broches de mesure. |

## Bobine et ferrites

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| FB101 | 600 Ω | GZ1608D601TF (C1002) | 0,011 $ | Sépare le 3,3 V analogique du 3,3 V numérique, comme le demande le guide ST AN5093. La valeur est notre choix : 600 Ω à 100 MHz, chute négligeable à quelques mA. |
| L301 | 22 µH, 5 A | à fournir |  | **En stock** : récupérée sur une carte de moniteur, marquée « 220 », 12 x 12 mm, à souder à la main. Montée par JLCPCB, une bobine ajouterait 4,15 € pour cinq cartes, dont 2,90 € de frais fixes. 22 µH à 200 kHz donnent 1 A d'ondulation au pire cas. **Saturation inconnue**, 3 A nécessaires : premiers essais avec la limite de courant à 3 A. |
| FB501 | 600 Ω, 500 mA | GZ2012D601TF (C1017) | 0,015 $ | Filtre de sortie du haut-parleur : arrête les fronts du classe D avant les fils. 500 mA pour 210 mA de crête. |

## Quartz

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| Y101 | 16 MHz | X322516MLB4SI (C13738) | 0,091 $ | Horloge du G474 : 16 / 4 x 85 / 2 = 170 MHz. Boîtier 3225 à 4 pastilles, blindage à la masse. |
| Y201 | 8 MHz | X50328MSB2GI (C115962) | 0,246 $ | Horloge du F103, imposée par le firmware DAPLink (8 x 9 = 72 MHz). |

## Condensateurs

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| C1 | 10 µF | CL21A106KAYNNNE (C15850) | 0,022 $ | Réserve : 5 V des prises (11 µF au total, l'USB en admet 10 au branchement). |
| C2, C5, C101 à C106, C109, C111, C113, C201 à C204, C208, C501, C601, C701, C704 | 100 nF | CL05B104KB54PNC (C307331) | 0,009 $ | Découplage : un par broche d'alimentation, au plus près, comme le demandent les fiches. |
| C3, C4, C110, C112, C209, C502 | 1 µF | CL10A105KB8NNNC (C15849) | 0,009 $ | Entrée et sortie du régulateur (1 µF demandé), VDDA et VREF+ (1,5 µF au plus pour la référence interne), VDDA du F103. |
| C107, C205, C341 | 4,7 µF | CL10A475KO8NNNC (C19666) | 0,014 $ | Réserve de chaque processeur (valeur de la fiche ST), et retard d'ouverture du fusible. |
| C108, C503 | 4,7 µF, 25 V | CL21A475KAQNNNE (C1779) | 0,019 $ | Ampli audio, et 3,3 V analogique où il amortit la ferrite. 4,7 µF et pas 10 : ST conseille 22 µF au plus derrière le régulateur ([bilan](conception.md#bilan-du-33-v)). |
| C114, C115 | 10 pF | CL05C100JB5NNNC (C32949) | 0,005 $ | Charge du quartz de 16 MHz : 5 pF en série plus 4 pF de pistes, pour 9 pF demandés. |
| C116, C117 | 100 nF | CL05B104KB54PNC (C307331) | 0,009 $ | Anti-rebond des boutons RST et USER : un appui donne un seul front (44 à 58 sans lui). |
| C206, C207 | 33 pF | 0402CG330J500NT (C1562) | 0,002 $ | Charge du quartz de 8 MHz : 16,5 pF en série plus les pistes, pour 20 pF demandés. |
| C342 | 100 nF | CC0603KRX7R9BB104 (C14663) | 0,004 $ | Fusible électronique : avec R347 et R348, ouvre Q307 à vitesse constante. L'appel de courant au branchement reste à 0,41 A. |
| C343, C344 | 10 nF | 0603B103K500NT (C57112) | 0,004 $ | Fusible électronique : évite une coupure sur une pointe de quelques microsecondes. |
| C350, C360 | 100 nF | CC0603KRX7R9BB104 (C14663) | 0,004 $ | Découplage : un par broche d'alimentation, au plus près, comme le demandent les fiches. |
| C351, C352, C361 à C363 | 10 µF, 50 V | CL31A106KBHNNNE (C13585) | 0,067 $ | Réserve rapide du convertisseur. 50 V pour 20 V utiles, car une céramique perd plus de la moitié de sa valeur près de sa tension maximale. |
| C353, C364 | 220 µF, 35 V | à fournir |  | Réserve lente et amortissement de la régulation (C364 : 30 à 500 mΩ de résistance interne, 47 µF au moins, [simulé](simulations.md#condensateurs-du-stock--secs-trop-petits-ou-oubliés) ; C353 peu critique). Empreinte 8 x 10 mm. **En stock**, à souder à la main. |
| C301, C306, C602, C603 | 220 pF | 0402B221K500NT (C1530) | 0,002 $ | Filtre des mesures devant l'ADC : fournit la charge que l'échantillonneur prend d'un coup. |
| C303 | 2,2 nF | 0603B222K500NT (C1604) | 0,004 $ | Grille de Q302 : empêche le découpage de le rallumer. 1 nF : pertes doublées avec un transistor au seuil bas. 4,7 nF : trop lent avec une broche du G474 faible. |
| C305, C307 | 10 nF | 0603B103K500NT (C57112) | 0,004 $ | Grille des transistors P : empêche les fronts de l'autre transistor de les rallumer. |
| C345, C346 | 100 nF | CC0603KRX7R9BB104 (C14663) | 0,004 $ | Boucle rapide de chaque bras, collés aux transistors : la commutation ne passe plus par le shunt. De 5 V vers 20 V, le rendement passe de 24 à 83 %. |
| C340 | 100 pF | 0402CG101J500NT (C1546) | 0,002 $ | Filtre l'entrée de l'ampli de courant sans le ralentir. |
| C504 à C506 | 22 µF, 25 V | CL31A226KAHNNNE (C12891) | 0,080 $ | 66 µF en série avec le haut-parleur : bloque la tension continue. Coupe sous 300 Hz. |
| C507 | 10 nF | CL05B103KB5NNNC (C15195) | 0,005 $ | Filtre du haut-parleur, avec 10 Ω en série pour éviter la résonance. |
| C702, C703 | 10 nF | CL05B103KB5NNNC (C15195) | 0,005 $ | Contacts de l'encodeur (valeur de la fiche ALPS). |

## Résistances

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| R1, R104, R105, R212, R213 | 1 kΩ | 0402WGF1001TCE (C11702) | 0,001 $ | Courant des LED (1,3 mA), et base du transistor du fusible. |
| R101 à R103, R202 à R204, R503, R505 | 10 kΩ | 0402WGF1002TCE (C25744) | 0,001 $ | Rappels : chaque commande a un niveau connu quand le processeur démarre. |
| R106, R107, R205, R206 | 5,1 kΩ | 0402WGF5101TCE (C25905) | 0,001 $ | Une par ligne CC : la norme USB-C les impose pour recevoir le 5 V. |
| R108, R207 | 10 kΩ | 0402WGF1002TCE (C25744) | 0,001 $ | Courant des transistors qui comparent les deux prises USB. |
| R109, R208 | 47 kΩ | 0402WGF4702TCE (C25792) | 0,002 $ | Rappel de grille des transistors USB. |
| R110, R318 | 10 kΩ | 0402WGF1002TCE (C25744) | 0,001 $ | Bas des ponts diviseurs de mesure, et haut de celui qui surveille la prise USB. |
| R111 | 15 kΩ | 0402WGF1502TCE (C25756) | 0,001 $ | Avec 10 kΩ, ramène le 5 V de la prise à 3 V pour prévenir le G474 que son câble est branché. |
| R201, R214 | 100 Ω | 0402WGF1000TCE (C25076) | 0,001 $ | Série sur SWDIO (valeur du montage DAPLink) et sur SWCLK : limitent le courant si une seconde sonde parle en même temps. |
| R209, R210 | 22 Ω | 0402WGF220JTCE (C25092) | 0,001 $ | Adapte les lignes USB du F103. Le G474 les a déjà en interne. |
| R211 | 1,5 kΩ | 0402WGF1501TCE (C25867) | 0,002 $ | Annonce la sonde au PC sur D+, commandée par une broche comme le veut DAPLink. |
| R340, R501 | 100 kΩ | 0402WGF1003TCE (C25741) | 0,001 $ | Rappels à très faible courant : grille d'inversion, ouverture lente du fusible, ligne de données du micro. |
| R341, R342 | 100 mΩ, 1 W | à fournir |  | Deux en série : 0,2 Ω, soit environ 0,6 V à 3 A, le seuil d'un SS8550. **En stock** (R100). |
| R343 | 1 kΩ | 0603WAF1001T5E (C21190) | 0,002 $ | Courant des LED (1,3 mA), et base du transistor du fusible. |
| R344, R356 | 4,7 kΩ | 0603WAF4701T5E (C23162) | 0,002 $ | Fusible électronique : R356 précharge les condensateurs, R344 entretient le verrou. |
| R305, R312, R345 | 2,2 kΩ | 0603WAF2201T5E (C4190) | 0,002 $ | Étage de grille et verrou du fusible. |
| R346, R348 | 10 kΩ | 0603WAF1002T5E (C25804) | 0,002 $ | Fusible électronique : seuil du verrou, et ouverture lente de Q307. |
| R347 | 100 kΩ | 0603WAF1003T5E (C25803) | 0,002 $ | Rappels à très faible courant : grille d'inversion, ouverture lente du fusible, ligne de données du micro. |
| R301, R349 | 68 kΩ | 0603WAF6802T5E (C23231) | 0,002 $ | Avec 10 kΩ, divise par 7,8 : 22,6 V d'entrée ou de sortie donnent les 2,9 V de pleine échelle. R349 abaisse le seuil du fusible quand sa sortie s'effondre. |
| R357 | 47 kΩ | 0603WAF4702T5E (C25819) | 0,003 $ | Haut du pont qui surveille la précharge du fusible. |
| R358 | 20 kΩ | 0603WAF2002T5E (C4184) | 0,002 $ | Avec 47 kΩ, n'autorise l'ouverture du fusible que si la précharge dépasse 2 V. |
| R359 | 1 MΩ | 0603WAF1004T5E (C22935) | 0,002 $ | Garde le fusible fermé quand rien n'est branché. |
| R302 | 10 kΩ | 0603WAF1002T5E (C25804) | 0,002 $ | Bas des ponts diviseurs de mesure, et haut de celui qui surveille la prise USB. |
| R303, R310 | 10 Ω | 0603WAF100JT5E (C22859) | 0,001 $ | Grille des transistors du bas : amortit les oscillations sans ralentir la broche du G474. |
| R304 | 10 kΩ | 0603WAF1002T5E (C25804) | 0,002 $ | Rappels : chaque commande a un niveau connu quand le processeur démarre. |
| R306, R313 | 1,5 kΩ | 0603WAF1501T5E (C22843) | 0,002 $ | Étage de grille : fixe la limite de 6 V. |
| R307, R314 | 47 Ω | 0603WAF470JT5E (C23182) | 0,002 $ | Étage de grille : courant du décaleur, limite la commande à 6 V. |
| R308, R315 | 470 Ω | 0603WAF4700T5E (C23179) | 0,002 $ | Étage de grille : rapide sans trop consommer (1 kΩ coupait deux fois moins vite). |
| R309, R316 | 10 kΩ | 0603WAF1002T5E (C25804) | 0,002 $ | Tirent la grille des transistors P vers leur source au repos, une fois Q312 et Q315 bloqués. |
| R361, R362 | 0 Ω | 0603WAF0000T5E (C21189) | 0,002 $ | Relient les grilles des transistors P à leur étage de commande. Un condensateur de 100 nF à cette place, jusqu'à la version 1.0, laissait la grille dériver : un transistor à seuil bas chauffait jusqu'à s'emballer. |
| R311 | 4,7 kΩ | 0603WAF4701T5E (C23162) | 0,002 $ | Rappel de grille de Q304, plus fort que celui de Q302 : en mode BOOT, le G474 tire sa broche vers le haut (I2C3). |
| R350 | 10 mΩ, 1 % | à fournir |  | Mesure du courant de bobine : 20 mW à 1,4 A. **En stock** (R010, 1 W). |
| R351, R354 | 1 kΩ | 0402WGF1001TCE (C11702) | 0,001 $ | Entrées de l'ampli de courant. |
| R352, R353 | 39 kΩ | 0402WGF3902TCE (C25783) | 0,001 $ | Ampli de courant : avec 1 kΩ et 20 kΩ, gain de 20 et zéro à 1,49 V. Mesure de -7 A à +7 A. |
| R355 | 20 kΩ | 0402WGF2002TCE (C25765) | 0,001 $ | Contre-réaction de l'ampli de courant : 20 k / 1 k donne un gain de 20. |
| R317 | 68 kΩ | 0402WGF6802TCE (C36871) | 0,001 $ | Avec 10 kΩ, divise par 7,8 : 22,6 V d'entrée ou de sortie donnent les 2,9 V de pleine échelle. R349 abaisse le seuil du fusible quand sa sortie s'effondre. |
| R360 | 10 kΩ | 0603WAF1002T5E (C25804) | 0,002 $ | Vide la sortie en quelques secondes après l'arrêt. Perd 40 mW à 20 V. |
| R502, R504 | 47 Ω | 0603WAF470JT5E (C23182) | 0,002 $ | Grilles de l'ampli classe D : adoucit les fronts. |
| R506 | 10 Ω | 0603WAF100JT5E (C22859) | 0,001 $ | Amortit le filtre du haut-parleur : sans elle, il triple les parasites de 1 à 5 MHz. |
| R601 à R604 | 1 kΩ | 0402WGF1001TCE (C11702) | 0,001 $ | Deux en série par sortie GEN : 20 V branchés par erreur font passer 10 mA au plus, le MCP6002 en admet 30. Deux boîtiers partagent la chaleur. |
| R605, R606 | 10 kΩ | 0402WGF1002TCE (C25744) | 0,001 $ | Protège les entrées de mesure : 20 V branchés par erreur ne donnent que 1,7 mA. |
| R701, R702 | 4,7 kΩ | 0402WGF4701TCE (C25900) | 0,001 $ | Rappels de l'I2C : 0,7 mA, tient 400 kHz avec le câble court de l'écran. |
| R703 à R705 | 10 kΩ | 0402WGF1002TCE (C25744) | 0,001 $ | Rappel des contacts de l'encodeur (valeur de la fiche ALPS). |

## Connecteurs et commandes

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| SW101 | RST | TS-1187A-B-A-B (C318884) | 0,020 $ | Bouton de remise à zéro du G474. |
| SW102 | BOOT | TS-1187A-B-A-B (C318884) | 0,020 $ | Démarre le G474 en mode USB DFU : programmation sans sonde. |
| SW103 | USER | TS-1187A-B-A-B (C318884) | 0,020 $ | Bouton libre. |
| J101 | USB-C utilisateur | à fournir |  | Une prise pour le G474, une pour la sonde ; l'une ou l'autre alimente la carte. **En stock.** |
| J102 | Extension | à fournir |  | Barrette mâle 2 x 10 : 2 PWM, SPI, CAN, UART, 7 broches libres, 3,3 V, 5 V et masse. |
| J201 | USB-C debogueur | à fournir |  | Une prise pour le G474, une pour la sonde ; l'une ou l'autre alimente la carte. **En stock.** |
| J202 | SWD F103 | à fournir |  | Première programmation de la sonde. |
| J203 | SWD G474 | à fournir |  | Quatre pastilles nues : sonde externe de secours, à relier par des fils soudés. Jamais en même temps que celle de la carte. |
| J301 | ENTREE | à fournir |  | Bornier à vis 5,08 mm. |
| J302 | SORTIE | à fournir |  | Bornier à vis 5,08 mm. |
| MK501 | Module INMP441 | à fournir |  | Deux barrettes femelles. Micro numérique : le bruit du découpage ne l'atteint pas. **Module en stock.** |
| J501 | Haut-parleur 8 ohms | à fournir |  | Haut-parleur de 8 Ω, 0,25 W ou plus. |
| J601 | Generateur / mesure | à fournir |  | Barrette des générateurs et des entrées de mesure, avec une masse par voie. |
| J701 | OLED SSD1306 | à fournir |  | Barrette femelle : l'écran se retire. **Module en stock.** |
| SW701 | EC11 | à fournir |  | Encodeur avec poussoir : règle la tension de sortie. |

## Mécanique et test

| Références | Valeur | Pièce (LCSC) | Prix | Pourquoi |
|---|---|---|---|---|
| TP1 à TP4, TP101 à TP103, TP301 à TP303, TP305 à TP308 | Points de test | à fournir |  | Point de test pour pince d'oscilloscope. |
| NT301, NT302 | Kelvin | à fournir |  | Rien à souder : deux ponts de cuivre qui prennent la mesure sur les pastilles du shunt. |
| H1 à H4 | M3 | à fournir |  | Trous reliés à la masse. |
