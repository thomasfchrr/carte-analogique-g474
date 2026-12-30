# Utilisation : premiers essais et problèmes prévisibles

Rien n'a encore été fabriqué. Cette page rassemble ce qui peut mal tourner, ce que la carte fait déjà pour l'éviter, et ce qui reste à ta charge.

## À ne jamais faire

- **Plus de 20 V** sur le bornier d'entrée. Les MOSFET sont donnés pour 30 V et les SS8050 et SS8550 pour 25 V, alors que les écrêteurs laissent monter jusqu'à environ 32 V sur une forte surtension.
- **Plus de 5,5 V** sur la broche 5V de la barrette d'extension : le régulateur 3,3 V n'en supporte pas plus.
- **Une batterie à l'envers sur la sortie** : l'écrêteur D312 la court-circuite. L'entrée, elle, est protégée contre l'inversion.
- **Inverser l'entrée à chaud.** La protection marche si la carte était déchargée. Si les condensateurs sont encore à 20 V, le transistor Q306 voit 40 V.
- **Deux sondes à la fois** : rien sur J203 pendant que la sonde de la carte débogue.

## Où est quoi

Le nom de chaque broche des connecteurs est écrit au dos :

![Dos de la carte](images/vue3d_dos.png)

## Première mise sous tension

1. **À l'œil :** sens des puces, des diodes, des électrochimiques. Rien sous les processeurs.
2. **Sans rien brancher, à l'ohmmètre :** 3V3 contre GND, 5V contre GND, entrée contre GND, sortie contre GND. Aucun ne doit être en court-circuit.
3. **USB de la sonde seul**, limité à 0,5 A si possible. Mesurer 4,8 à 5,1 V sur le point « +5V » puis 3,3 V sur « +3V3 ». La LED 3V3 s'allume.
4. **Programmer la sonde, puis le G474** : voir [ci-dessous](#programmer-les-deux-processeurs).
5. **Charger un programme d'essai.** Avec un G474 vierge, les quatre transistors restent ouverts et rien ne commute. Le plus simple : pas de régulation, bras A **monté de 0 à 40 % en 50 ms ou plus** et Q303 toujours passant, soit **2,8 V en sortie à vide** pour 5 V en entrée, et 1,7 V à 0,5 A. L'écart avec 40 % est normal : pendant les temps morts, le courant passe par les diodes, dans un sens ou dans l'autre selon la charge. Respecter les [temps morts](firmware.md#règles-du-convertisseur).
6. **Convertisseur, sortie vide :** alimentation de laboratoire à 5 V, limitée à **0,2 A**. Attendre l'ouverture du fusible (jusqu'à 1,4 s à 3,3 V). Regarder les points « SWA » et « SWB » à l'oscilloscope.
7. **Monter par étapes :** 5, 12 puis 20 V, courant limité à 1 A. Toujours à 40 % et à vide, la sortie doit lire environ 2,8, 6,8 puis 11,2 V. **Aucun appareil branché** : sans régulation, la tension dépend de la charge. À chaque étape, vérifier que les pointes sur SWA et SWB restent sous 25 V.
8. **Charger :** 0,1 A, puis 0,5 A, puis 1 A. Toucher les transistors, ou mieux, regarder à la caméra thermique.

## Programmer les deux processeurs

**La sonde (F103), une seule fois.** Il faut un autre programmateur : la partie ST-LINK d'une carte Nucleo-64 convient, ses deux cavaliers « CN2 » retirés.

1. Retirer l'écran, qui passe au ras de J202. Alimenter la carte par la prise de la sonde.
2. Relier J202 broche à broche : 3V3, SWCLK, GND, SWDIO. C'est l'ordre du connecteur SWD d'une Nucleo.
3. Prendre la [version 0257 de DAPLink](https://github.com/ARMmbed/DAPLink/releases/tag/v0257) et y chercher `stm32f103xb_bl` (démarrage, adresse 0x08000000) et `stm32f103xb_if` (sonde, adresse 0x0800C000).
4. Les écrire avec STM32CubeProgrammer, en SWD. Si la puce récupérée est verrouillée, le logiciel propose d'enlever la protection : cela l'efface.
5. Rebrancher : un disque « DAPLINK » apparaît. S'il s'appelle « MAINTENANCE », il manque le second fichier : le copier sur ce disque.

**Le G474, par la sonde :** `openocd -f interface/cmsis-dap.cfg -f target/stm32g4x.cfg`. Copier un fichier sur le disque ne marche pas : DAPLink ne connaît pas le G474.

**Le G474, sans la sonde :** brancher la prise « USB G474 », tenir BOOT, appuyer sur RST, relâcher BOOT. STM32CubeProgrammer le voit alors en USB.

## Problèmes prévus et réponses

| Situation | Risque | Ce qui est prévu | Reste à faire |
|---|---|---|---|
| Rebonds des boutons | Un appui compté 40 fois | 100 nF sur RST, USER et le poussoir de l'encodeur : un seul front simulé | Rien |
| Rebonds de l'encodeur | Position fausse | 10 nF par contact, et le compteur en quadrature annule les rebonds d'une voie | Lire la position par pas de 4 |
| Les deux USB branchés | Un port alimente l'autre | Deux transistors bloquent le retour : 16 mA au plus, pendant un instant | Rien |
| Brancher ou débrancher un USB pendant que l'autre alimente | Remise à zéro du G474 | 27 cas simulés, câbles et rebonds compris : le 3,3 V reste au-dessus de 3,29 V | Rien |
| Démarrage du processeur | Un transistor de puissance s'ouvre seul | Rappel sur chaque commande | Garder les sorties coupées tant que l'entrée n'est pas stable |
| Programme bloqué | Le timer continue seul avec le dernier réglage | Surtension (COMP3) et surintensité (alarme de l'ADC) coupées sans programme | Activer le chien de garde |
| Processeur arrêté par le débogueur en plein découpage | Courant sans limite, ou tension qui monte sans charge | Le fusible coupe au-dessus de 2 à 3 A | Geler le HRTIM à l'arrêt du cœur |
| Court-circuit en sortie | Jusqu'à 53 A dans Q301 et Q303, donnés pour 27 A | Alarmes de l'ADC, réglées dans le projet CubeMX : 10 A au pire, coupé en 5 à 15 µs dans les trois modes. Le fusible seul arrive trop tard | **Vérifier que l'alarme coupe avant de brancher une charge** : baisser son seuil à 0,3 A et regarder les sorties s'arrêter. Alimentation limitée à 1 A pour les essais |
| Court-circuit pile pendant l'ouverture du fusible | Transistor Q307 à 333 °C dans le pire cas simulé | Rien | Ne brancher la charge qu'après l'ouverture |
| Entrée rebranchée en moins de 5 s | Le fusible se déclenche : pointe de 16 A, sans dégât | Il coupe et reste ouvert | Débrancher, attendre 10 secondes |
| Fort courant longtemps en élévateur | Q304 à 136 °C, shunts à 103 °C | Limite d'entrée à 1,8 A | Rester sous 1,5 A à l'entrée en continu |
| Pleine charge près de 18 V en sortie, carte dans un boîtier chaud | Si les transistors ont un seuil très bas, Q303 peut chauffer sans se stabiliser | Grilles reliées en direct depuis la version 1.1 : pas d'emballement dans un air à 25 °C | Au premier essai long, surveiller la température de Q303 et Q304. Dans un air à 40 °C, rester sous 0,5 A ou ventiler ([détail](simulations.md#un-transistor-chaud-semballe-t-il-)) |
| Reset pendant que le convertisseur travaille | Transistors dans un état inconnu | Les rappels les ouvrent tous, la bobine se vide sans pointe (simulé) | Rien |
| USB débranché, entrée de puissance encore branchée | Le G474 s'éteint alors que 20 V arrivent sur la carte | Les rappels ouvrent les quatre transistors. Les broches de mesure voient 2,6 V : la puce éteinte en accepte 4, sans courant ([fiche G474](https://www.st.com/resource/en/datasheet/stm32g474ve.pdf), table 14) | Régler le [BOR à 2,8 V](firmware.md#protections-à-activer), pour un arrêt franc |
| Fusible déclenché | La carte semble morte | Il se réarme en débranchant l'entrée 10 secondes | L'afficher à l'écran : entrée présente, courant nul |
| Baisse rapide de la consigne | L'énergie de la sortie revient dans l'entrée et la fait monter | 10 kΩ vident la sortie | Descendre lentement, limiter le courant négatif à 0,2 A |
| Sortie à vide, ou charge débranchée en marche | Réglée à 5 V, la sortie peut monter à la tension d'entrée et détruire l'appareil suivant | COMP3 coupe sans programme, à un seuil réglable. Écrêteur à partir de 22 V | **Programmer la [règle de pause](firmware.md#règles-du-convertisseur)**, régler COMP3 à 1,15 fois la consigne (0,5 V au-dessus au moins), et mesurer la sortie avant de brancher un appareil |
| Alimentation de laboratoire limitée trop bas | L'entrée s'écroule et y reste, les transistors mal commandés chauffent | Rien sur la carte : c'est au programme de s'arrêter | Programmer l'[arrêt sous 2,4 V à l'entrée, 10 mesures de suite](firmware.md#règles-du-convertisseur), et l'afficher : « alimentation trop faible » |
| Grosse charge branchée d'un coup | La sortie creuse pendant 1 ms environ : 0,3 V à 1,8, 3,3 ou 5 V. Un circuit en 1,8 V peut redémarrer | 220 µF en sortie, boucle à 2,2 kHz | Pour un circuit sensible, ajouter 470 µF chez lui |
| Condensateur de sortie sec, trop petit ou oublié | La sortie oscille de plus de 1 V | Place prévue pour 8 x 10 mm | C364 récent, 100 à 470 µF, 35 V, « low ESR » de préférence. Ne pas en prendre un sur une vieille alimentation |
| Sortie encore chargée après l'arrêt | Surprise en branchant une charge, ou courant inverse au redémarrage | 10 kΩ : il faut environ 5 s pour passer sous 2 V | Suivre l'[ordre de démarrage](firmware.md#ordre-de-démarrage) |
| 20 V sur une entrée de mesure | Broche du G474 détruite | 10 kΩ et deux diodes : 1,7 mA | Rien |
| 20 V sur une sortie GEN | Ampli détruit | Deux fois 1 kΩ : 10 mA au plus, le MCP6002 en admet 30 | Débrancher vite : chaque résistance est à sa limite de 0,1 W |
| Signal sur AIN, carte éteinte | Le signal alimente la carte par les diodes de protection | 10 kΩ en série : 0,5 mA pour 5 V | Allumer la carte avant le signal |
| Pince de masse de l'oscilloscope sur SWA, SWB ou SH | Court-circuit : la masse de l'oscilloscope et celle du PC sont reliées par la terre | Points GND à côté de chaque nœud | **La pince uniquement sur GND** |
| Batterie, moteur ou autre alimentation sur la sortie | Le convertisseur peut renvoyer l'énergie vers l'entrée et faire monter sa tension | Écrêteur à l'entrée, mais il ne tient pas en continu | Charge passive seulement (résistance, LED, carte) |
| 5 V sur la barrette d'extension | Broche du G474 détruite | La plupart tolèrent 5 V, sauf en mode analogique | **3,3 V au plus sur PW1, PWM2, PB4 et PB6** |
| Module gourmand sur l'extension (moteur, radio, ruban de LED) | Le 3,3 V s'effondre, le G474 redémarre | Le régulateur limite son courant et sa température | **240 mA au plus**, 3,3 V et 5 V réunis ([bilan](conception.md#bilan-du-33-v)). Au-delà, alimenter le module à part et relier les masses |
| Écran inversé (GND et VCC) | Écran détruit | Noms écrits au dos | **Lire l'ordre gravé sur ton module : certains sont inversés** |
| Gros bouton sur l'encodeur | Il touche l'écran | 7 mm entre l'axe et le bord de l'écran, écran posé à 8,5 mm de haut | Bouton de 13 mm de diamètre au plus, ou monté plus haut que l'écran |
| Micro monté à l'envers | Micro muet ou détruit | Noms au dos | Trou du micro visible |
| Haut-parleur de 4 Ω | Courant double, 3,3 V perturbé | Étiquette « 8 ohms » | Utiliser 8 Ω |
| Fils du haut-parleur qui se touchent | Environ 3 A en crête (calculé : 1,65 V sur 0,5 Ω), le 3,3 V s'effondre | Le régulateur limite son courant. Le G474 se remet à zéro, ce qui coupe l'ampli | Après un reset dû au BOR, ne pas relancer le son tout seul |
| Souffle ou sifflement au repos | Le classe D découpe en silence | Filtre ferrite, 10 nF et 10 Ω | Arrêter les PWM quand rien n'est joué |
| Quartz qui ne démarre pas | Pas d'USB ni de 170 MHz | Condensateurs calculés, pistes courtes sans via | Basculer sur l'oscillateur interne si l'attente échoue |
| Mode BOOT avec les borniers branchés | Le programme de démarrage de ST met des broches à 3,3 V | Brochage choisi pour cela : Q301 et Q303 restent bloqués, donc l'entrée et la sortie sont isolées. Q302 se ferme vers la masse, sans effet. R311 (4,7 kΩ) garde Q304 ouvert malgré le rappel interne de la puce | Rien |
| Programme qui bloque la liaison SWD | Sonde muette | Bouton BOOT et reset relié à la sonde | Maintenir BOOT, appuyer sur RST |
| Prise USB d'un chargeur sans données | Carte alimentée mais invisible du PC | Résistances CC : le 5 V arrive | Rien |

## Mesurer proprement

- **Courant de bobine (point « IL »)** : sonde x10 seulement. Une sonde x1 ajoute 100 pF et fausse l'ampli.
- **Nœuds de découpage (SWA, SWB)** : ressort de masse court sur le point GND voisin. Avec le fil de masse habituel de 15 cm, on voit des pointes qui n'existent pas.
- **Synchronisation** : SYNC1 et SYNC2 donnent un front propre pour déclencher l'oscilloscope.
- **Sorties GEN** : 2 kΩ d'impédance. Sur une charge de 10 kΩ, la tension perd 17 %.
- **Zéro de la mesure de courant** : à relever à chaque démarrage, convertisseur arrêté. Le décalage de l'ampli interne vaut jusqu'à 0,3 A.
