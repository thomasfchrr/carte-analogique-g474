# Ce que le programme doit respecter

Le firmware n'est pas écrit. Cette page fixe les réglages dont les simulations dépendent, et ce que contient déjà le projet CubeMX.

## Projet CubeMX

`firmware/g474/g474.ioc`, réglé par `outils/cubemx.py` puis relu et enregistré par STM32CubeMX 6.18 : aucun réglage refusé. Le code n'a pas été généré, car le paquet STM32Cube FW_G4 n'est pas installé sur ce PC.

| Périphérique | Réglage | Pourquoi |
|---|---|---|
| Horloge | Quartz 16 MHz, PLL à 170 MHz, tension de cœur « boost » | Vitesse maximale du G474 |
| USB | 48 MHz par l'oscillateur interne HSI48 | Le quartz et la PLL à 170 MHz ne donnent pas 48 MHz |
| HRTIM1 A et E | PA8, PA9, PC8, PC9 : 200 kHz (période 27200 à 5,44 GHz), temps morts de 800 et 500 ns, sorties coupées par les défauts 1 (courant), 4 (sortie trop basse) et 5 (sortie trop haute) | Bras A et B du convertisseur |
| HRTIM1 F | PC6, PC7 : PC6 inversée, donc à 1 au repos | Ampli classe D : PC6 commande un transistor P |
| HRTIM1 B, C, D | PA10, PB12, PB15 | SYNC1 et les deux PWM libres de l'extension |
| OPAMP1 | PA1, PC5, PA2 | Courant de bobine, gain fixé par les résistances de la carte |
| ADC1 | IN3, IN6 | Courant de bobine, tension d'entrée |
| Alarme de courant | ADC1, IN3 mesurée deux fois par période sur le déclencheur 2 du HRTIM, chien de garde 1 entre 1257 et 2951, soit ± 3 A | Événement 1 puis défaut 1 : les quatre transistors s'ouvrent sans programme |
| Alarme de sortie | ADC2, IN7 sur le même déclencheur, chien de garde 1. **Seuil bas à 0 au départ**, donc sans effet | Événement 4 puis défaut 4. Voit un court-circuit une période plus tôt |
| ADC2 | IN7 | Tension de sortie, seule : rien ne doit partager cet ADC ([pourquoi](simulations.md#deux-voies-sur-un-même-adc)) |
| ADC3, ADC4 | IN12 (PB0), IN13 (PD9) | AIN2 et AIN1, chacune sur son ADC : lisibles au même instant. Gain interne de 2 à 64 possible, par OPAMP3 et OPAMP6 |
| Les quatre ADC | Horloge asynchrone à 42,5 MHz (PLL « P », 340 / 8), non divisée | 52 MHz au plus dans la fiche avec plusieurs ADC. **Par défaut, CubeMX met 85 MHz** |
| COMP3 et DAC3 | PC1 contre DAC3, hystérésis 20 mV | Surtension : coupe le timer sans passer par le programme. Seuil à faire suivre à la consigne : **1,15 fois, au moins 0,5 V au-dessus, 22 V au plus**. DAC3 = seuil en volts × 181, donc 1041 pour une sortie de 5 V et 3983 à 22 V. Quand la consigne baisse, baisser le seuil seulement une fois la sortie descendue |
| SAI1 A | Maître, réception, 32 bits, 48 kHz demandés, 48,3 kHz réels (170 MHz / 64 / 55) | INMP441 |
| QUADSPI1 | 56,7 MHz, 8 Mo | W25Q64JV, 133 MHz au plus |
| TIM4 | Codeur, filtre maximal | Encodeur en quadrature |
| FDCAN1 | 500 kbit/s, échantillon à 80 % | Extension |
| SPI3 | 10,6 MHz | Extension |
| USB-C interne (UCPD) | « Dead battery » désactivé | Sinon PA9, qui commande Q302, active 5,1 kΩ vers la masse sur PB6, une broche de l'extension |

Pourquoi **PC5** et pas PA3 pour l'ampli : PA3 est aussi l'entrée série du programme de démarrage. Tirée à la masse par le shunt, elle pouvait l'empêcher de passer en USB.

`outils/cubemx.py` vérifie aussi chaque valeur dans la base de CubeMX : le logiciel refuse un nom de réglage inconnu, mais garde sans rien dire une valeur fausse.

Au démarrage, les rapports cycliques sont sans danger : Q301 jamais passant (comparateur 1 du timer A à 0), Q303 toujours passant (comparateur 1 du timer E au-delà de la période). Le déclencheur des alarmes est réglé pour les modes abaisseur et mixte.

Reste à faire dans le code : rapports cycliques (comparateur 1 de chaque timer), périodes et temps morts du timer F, avance du déclencheur 2 en mode élévateur ([tableau](#mesurer-le-courant-au-bon-moment)), seuil bas de l'alarme de sortie, autres séquences des ADC, gel du timer au débogage, chien de garde, seuil du DAC3. Recentrer les deux seuils de l'alarme sur le zéro mesuré au démarrage.

**Pas encore vérifié :** le code généré. La bibliothèque G4 de ST n'est pas installée sur le PC qui a servi à préparer ce projet. À la première génération, contrôler que `HAL_HRTIM_FaultConfig` et `HAL_HRTIM_EventConfig` portent bien les défauts 1, 4 et 5.

## Erreurs connues du G474 (document ST ES0430, révision 10)

| Erreur de la puce | Effet possible ici | Parade |
|---|---|---|
| **2.8.1** : PB10, PB11, PB13, PB14 et PD14 qui commutent perturbent la référence interne | Toutes les mesures bougent au rythme du découpage | **Brochage changé en version 0.7** : ces cinq broches ne servent plus à rien et restent à 0 |
| 2.7.11 : un ADC peut fausser la mesure d'un autre | Courant et tensions lus en même temps par ADC1 et ADC2 | Horloge asynchrone non divisée, réglée dans le projet CubeMX : ce cas est annoncé sans effet. L'horloge synchrone divisée par 4 demanderait en plus un déclencheur calé sur 4 cycles, or 200 kHz en font 850 |
| 2.7.9 : première mesure fausse après plus de 1 ms sans conversion | Lecture lente des entrées AIN | Convertir deux fois, jeter la première |
| 2.9.1 : comparateurs décalés de -20 à +3 mV | Le seuil de surtension se déclenche jusqu'à 0,16 V à côté | Au moins 0,5 V entre la consigne et le seuil : en débranchant la charge maximale, la sortie ne monte que de 0,16 V à 1,8 V, et de 0,61 V à 20 V ([données](../simulation/donnees/limites.txt)) |
| 2.10.1 : ampli perturbé par la broche PA3 | Mesure du courant | PA3 est libre, et l'ampli est en gain externe : non concerné |
| 2.6.3 : le Quad-SPI peut se bloquer | Flash muette | Suivre la séquence donnée par ST après chaque reset, et à chaque sortie du mode « mémoire mappée » |
| 2.7.4 : l'alarme de l'ADC s'efface sur les autres voies | Limite de courant par l'ADC (voir plus bas) | Le défaut du timer reste mémorisé : un seul passage suffit |

## Protections à activer

| Protection | Chemin | Vérifié dans |
|---|---|---|
| Surtension en sortie | PC1, COMP3, défaut 5 du HRTIM : les quatre transistors s'ouvrent sans programme | RM0440, table 228 |
| Surintensité | alarme de l'ADC1 sur IN3, événement 1, défaut 1. Agit au plus tard à la mesure suivante. **Protection principale contre un court-circuit** ([simulation](simulations.md#court-circuit-en-sortie)) | RM0440, table 228. Réglée dans CubeMX |
| Sortie effondrée | alarme de l'ADC2 sur IN7, événement 4, défaut 4 | Même chemin. Réglée dans CubeMX, seuil à écrire par le programme : moitié de la consigne, une fois la sortie établie |
| Programme bloqué | chien de garde indépendant (IWDG), 10 ms : il remet la puce à zéro, donc toutes les commandes au repos | à écrire |
| Arrêt au débogueur | bit `DBG_HRTIM_STOP` : un point d'arrêt ouvre les transistors, comme un défaut | RM0440, 28.3.14 |
| Chute du 3,3 V | seuil de remise à zéro (BOR) réglé à 2,8 V dans les options de la puce | à écrire |

## Règles du convertisseur

- **Temps morts :** 500 ns après l'arrêt d'un transistor du haut et de Q304, **800 ns après l'arrêt de Q302**. Avec des transistors au seuil le plus bas et une broche faible, passer de 500 à 800 ns divise les pertes de Q302 par quatre (1,26 à 0,32 W, de 20 vers 5 V) ; un exemplaire typique n'y perd rien.
- **Modes**, avec m = sortie / entrée et 3 % d'hystérésis :

| m | Mode | Bras A | Bras B |
|---|---|---|---|
| sous 0,74 | abaisseur | découpe | Q303 passant |
| 0,74 à 1,05 | mixte | découpe | découpe, Q303 au plus 55 % du temps |
| au-dessus de 1,05 | élévateur | Q301 passant | découpe |

- **Fort rapport élévateur** (Q303 passant moins de 10 % du temps, par exemple 5 V vers 20 V) : ne pas allumer Q303. La diode D313 conduit seule, et le rendement gagne environ 5 points. Q304 peut alors conduire jusqu'à 85 % de la période : nécessaire pour 20 V, 0,3 A depuis 5 V.
- Les temps morts prolongent de 20 % la conduite du bras B : les retirer du rapport cyclique calculé.
- **Pause si la sortie est trop haute : obligatoire.** Au-dessus de 1,03 fois la consigne, ouvrir les quatre transistors et remettre à zéro l'intégrale du courant ; reprendre sous 1,01 fois. Sans cette règle, la sortie à vide monte jusqu'à la tension d'entrée ([simulation](simulations.md#à-vide-ou-charge-débranchée)).
- **Arrêt si l'entrée s'effondre.** Sous **2,4 V pendant 10 mesures de suite** (50 µs, pour ignorer le bruit), ouvrir les quatre transistors, attendre 1 s, puis remonter la consigne à 0,5 V/ms depuis la tension présente en sortie. Sans cette règle, une alimentation limitée trop bas reste bloquée près de 0 V ([simulation](simulations.md#démarrage-et-alimentation-trop-faible)). Seuil fixe, et non une part de l'entrée : on peut ainsi baisser l'entrée de 20 à 5 V en marche.
- **Après une coupure par COMP3 ou par une alarme :** lire quel défaut a coupé, attendre que la sortie repasse sous la consigne, effacer le défaut, puis reprendre l'[ordre de démarrage](#ordre-de-démarrage). Après trois coupures en 10 s, rester arrêté et l'afficher.
- **Courant de bobine négatif :** 0,2 A au plus. Il sert à faire redescendre la sortie, mais renvoie son énergie vers l'entrée.
- **Deux boucles** à chaque période : courant (8 kHz) et tension (2,2 kHz), avec anticipation de la tension d'entrée.
- **Entrée :** 1,8 A au plus, 1,5 A en continu. Elle se calcule : courant de bobine × part du temps où Q301 conduit.
- **Limites :** bobine à 2 A en moyenne (2,5 A en crête avec l'ondulation), alarme de l'ADC à 3 A, sortie à 20 V, consigne qui monte de 0,5 V/ms au plus.

## Mesurer le courant au bon moment

Le shunt ne voit la bobine que quand un transistor du bas conduit. L'ampli interne met environ 1,3 µs à s'établir. Le bon créneau change avec le mode :

| Mode | Transistor qui conduit | Signe lu |
|---|---|---|
| abaisseur | Q302 | négatif |
| élévateur | Q304 | positif |
| mixte | un seul des deux à la fois : leurs courants s'annulent dans le shunt | selon le transistor |

Quand aucun créneau ne dure 1,3 µs, le courant se calcule à partir des tensions et du rapport cyclique, et se recale à la mesure suivante. Ce fonctionnement est simulé (`simulation/regulation_g4.py`) : la sortie reste à moins de 4 % de la consigne, même quand le courant n'est lu que 1 % du temps. Contrepartie : une ondulation lente dans quelques cas, jusqu'à 200 mV.

**Instant du déclencheur 2** (comparateur 2 du timer A, 21216 au départ). L'ADC1 enchaîne deux mesures de 0,59 µs : la première sert à la régulation, la seconde à l'alarme.

| Mode | Déclencheur 2 | La seconde mesure tombe |
|---|---|---|
| abaisseur et mixte | 1,1 µs avant la fin de la période | dans le dernier temps mort : la diode de Q302 conduit encore à travers le shunt |
| élévateur | 1,1 µs avant l'arrêt de Q304, donc 1,6 µs avant la fin de la période (comparateur à 18496) | à la fin du créneau de Q304 |

Ne pas le placer au milieu du créneau : l'ampli n'aurait pas le temps de s'établir et l'alarme verrait le court-circuit trop tard.

**Changer un seuil d'alarme** demande d'arrêter un instant les mesures de l'ADC concerné (RM0440, registre ADC_TR1). Ordre à suivre quand la consigne baisse : seuil bas à 0, nouvelle consigne, attendre, puis seuil à la moitié.

## Étalonner les mesures

À partir de 5 V, une tension est juste à 1,7 % près sans étalonnage. Avec un multimètre et deux points, on descend à 0,6 % :

1. Convertisseur arrêté, appliquer 4 V puis 18 V sur l'entrée (en dessous, le fusible reste fermé). Noter les deux lectures de l'ADC.
2. Faire de même pour la sortie, en l'alimentant de l'extérieur, convertisseur toujours arrêté.
3. Garder pente et zéro dans la dernière page de la flash interne.
4. Relever le zéro du courant à chaque arrêt : il dérive avec la température.
5. Garder les mesures à 200 kHz pendant l'étalonnage : l'ADC1 passe du courant à la tension d'entrée, ce qui la décale de 60 mV au plus, selon la tension. Relevé dans les mêmes conditions, ce décalage disparaît ([données](../simulation/donnees/echantillonnage.txt)).

## Ordre de démarrage

1. Sorties du convertisseur à zéro.
2. Référence interne à 2,9 V, puis attendre qu'elle soit stable.
3. Relever le zéro du courant.
4. Attendre que la tension d'entrée soit stable pendant 100 ms, au-dessus de 3 V.
5. Régler COMP3 au-dessus de la consigne finale : 1,15 fois, au moins 0,5 V de plus, 22 V au plus. Puis armer le défaut du timer.
6. Lire la tension de sortie. Si elle est vide, démarrer à consigne nulle. **Si elle est encore chargée**, partir du rapport cyclique qui correspond à cette tension.
7. Garder Q303 éteint pendant les premières périodes : D313 conduit à sa place et la sortie ne peut pas se vider à l'envers dans l'entrée.
8. Monter la consigne de 0,5 V/ms au plus.
