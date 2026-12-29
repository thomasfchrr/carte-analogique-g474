# Ce que le programme doit respecter

Le firmware n'est pas écrit. Cette page fixe les réglages dont les simulations dépendent, et ce que contient déjà le projet CubeMX.

## Projet CubeMX

`firmware/g474/g474.ioc`, réglé par `outils/cubemx.py` puis relu et enregistré par STM32CubeMX 6.18 : aucun réglage refusé. Le code n'a pas été généré, car le paquet STM32Cube FW_G4 n'est pas installé sur ce PC.

| Périphérique | Réglage | Pourquoi |
|---|---|---|
| Horloge | Quartz 16 MHz, PLL à 170 MHz, tension de cœur « boost » | Vitesse maximale du G474 |
| USB | 48 MHz par l'oscillateur interne HSI48 | Le quartz et la PLL à 170 MHz ne donnent pas 48 MHz |
| HRTIM1 C et D | 200 kHz (période 27200 à 5,44 GHz) | Bras A et B du convertisseur |
| HRTIM1 F | PC6, PC7 | Ampli classe D |
| OPAMP1 | PA1, PC5, PA2 | Courant de bobine, gain fixé par les résistances de la carte |
| ADC1 | IN1, IN3, IN6 | AIN1, courant, tension d'entrée |
| ADC2 | IN4, IN7 | AIN2, tension de sortie |
| COMP3 | PC1 contre DAC3 | Surtension : coupe le timer sans passer par le programme |
| SAI1 A | Maître, réception, 32 bits, 48 kHz | INMP441 |
| QUADSPI1 | 56,7 MHz, 8 Mo | W25Q64JV, 133 MHz au plus |
| TIM4 | Codeur, filtre maximal | Encodeur en quadrature |
| FDCAN1 | 500 kbit/s, échantillon à 80 % | Extension |
| SPI3 | 10,6 MHz | Extension |

Pourquoi **PC5** et pas PA3 pour l'ampli : PA3 est aussi l'entrée série du programme de démarrage. Tirée à la masse par le shunt, elle pouvait l'empêcher de passer en USB.

Reste à faire à la main dans CubeMX ou dans le code : temps morts, sources de mise à 1 et à 0 du HRTIM, états de repos (PC6 à 1, PC7 à 0), liaison COMP3 vers le défaut du timer, séquences des ADC, gel du timer au débogage.

## Règles du convertisseur

- **Temps morts :** 500 ns après l'arrêt d'un transistor du haut et de Q304, **800 ns après l'arrêt de Q302**. Avec des transistors au seuil le plus bas et une broche faible, passer de 500 à 800 ns divise les pertes de Q302 par quatre (1,26 à 0,32 W, de 20 vers 5 V) ; un exemplaire typique n'y perd rien.
- **Modes**, avec m = sortie / entrée et 3 % d'hystérésis :

| m | Mode | Bras A | Bras B |
|---|---|---|---|
| sous 0,74 | abaisseur | découpe | Q303 passant |
| 0,74 à 1,05 | mixte | découpe | découpe, Q303 au plus 55 % du temps |
| au-dessus de 1,05 | élévateur | Q301 passant | découpe |

- **Fort rapport élévateur** (Q303 passant moins de 10 % du temps, par exemple 5 V vers 20 V) : ne pas allumer Q303. La diode D313 conduit seule, et le rendement passe de 83 à 89 %.
- Les temps morts prolongent de 20 % la conduite du bras B : les retirer du rapport cyclique calculé.
- **Deux boucles** à chaque période : courant (8 kHz) et tension (1,5 kHz), avec anticipation de la tension d'entrée.
- **Limites :** bobine à 2 A, sortie à 20 V, consigne qui monte de 0,5 V/ms au plus.

## Mesurer le courant au bon moment

Le shunt ne voit la bobine que quand un transistor du bas conduit. L'ampli interne met environ 1,3 µs à s'établir. Le bon créneau change avec le mode :

| Mode | Transistor qui conduit | Signe lu |
|---|---|---|
| abaisseur | Q302 | négatif |
| élévateur | Q304 | positif |
| mixte | le plus long des deux | selon le transistor |

Quand aucun créneau ne dure 1,3 µs, le courant se calcule à partir des tensions et du rapport cyclique, et se recale à la mesure suivante. Ce fonctionnement est simulé (`simulation/regulation_g4.py`) : la sortie reste à moins de 4 % de la consigne, même quand le courant n'est lu que 1 % du temps. Contrepartie : une ondulation lente de 50 à 130 mV dans quelques cas.

## Ordre de démarrage

1. Sorties du convertisseur à zéro.
2. Référence interne à 2,9 V, puis attendre qu'elle soit stable.
3. Relever le zéro du courant.
4. Attendre que la tension d'entrée soit stable pendant 100 ms.
5. Armer COMP3 et le défaut du timer.
6. Démarrer à consigne nulle, puis monter.
