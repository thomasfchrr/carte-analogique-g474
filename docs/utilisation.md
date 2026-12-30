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
4. **Programmer la sonde** par J202, puis le G474 par la sonde.
5. **Convertisseur, sortie vide :** alimentation de laboratoire à 5 V, limitée à **0,2 A**. Attendre l'ouverture du fusible (jusqu'à 1,4 s à 3,3 V). Regarder les points « SWA » et « SWB » à l'oscilloscope.
6. **Monter par étapes :** 5, 12 puis 20 V, courant limité à 1 A, en vérifiant à chaque fois que les pointes sur SWA et SWB restent sous 25 V.
7. **Charger :** 0,1 A, puis 0,5 A, puis 1 A. Toucher les transistors, ou mieux, regarder à la caméra thermique.

## Problèmes prévus et réponses

| Situation | Risque | Ce qui est prévu | Reste à faire |
|---|---|---|---|
| Rebonds des boutons | Un appui compté 40 fois | 100 nF sur RST, USER et le poussoir de l'encodeur : un seul front simulé | Rien |
| Rebonds de l'encodeur | Position fausse | 10 nF par contact, et le compteur en quadrature annule les rebonds d'une voie | Lire la position par pas de 4 |
| Les deux USB branchés | Un port alimente l'autre | Deux transistors bloquent le retour : 16 mA au plus, pendant un instant | Rien |
| Brancher ou débrancher un USB pendant que l'autre alimente | Remise à zéro du G474 | 27 cas simulés, câbles et rebonds compris : le 3,3 V reste au-dessus de 3,29 V | Rien |
| Démarrage du processeur | Un transistor de puissance s'ouvre seul | Rappel sur chaque commande | Garder les sorties coupées tant que l'entrée n'est pas stable |
| Programme bloqué | Le timer continue seul avec le dernier réglage | Surtension coupée par COMP3 sans programme, fusible derrière | Activer le chien de garde |
| Processeur arrêté par le débogueur en plein découpage | Courant sans limite, ou tension qui monte sans charge | Le fusible coupe au-dessus de 2 à 3 A | Geler le HRTIM à l'arrêt du cœur |
| Court-circuit en sortie | Transistors détruits | Limite de courant du firmware à 2 A, fusible électronique derrière | Alimentation limitée à 1 A pour les essais |
| Court-circuit pile pendant l'ouverture du fusible | Transistor Q307 à 333 °C dans le pire cas simulé | Rien | Ne brancher la charge qu'après l'ouverture |
| Fusible déclenché | La carte semble morte | Il se réarme en débranchant l'entrée 10 secondes | L'afficher à l'écran : entrée présente, courant nul |
| Baisse rapide de la consigne | L'énergie de la sortie revient dans l'entrée et la fait monter | 10 kΩ vident la sortie | Descendre lentement, interdire le courant négatif |
| Sortie débranchée en mode élévateur | La tension grimpe | Écrêteur à 22 V, comparateur interne COMP3 qui coupe le timer à 22 V sans le programme | Activer COMP3 avant le découpage |
| Sortie encore chargée après l'arrêt | Surprise en branchant une charge | 10 kΩ : il faut environ 5 s pour passer sous 2 V | Attendre, ou regarder l'écran |
| 20 V sur une entrée de mesure | Broche du G474 détruite | 10 kΩ et deux diodes : 1,7 mA | Rien |
| 20 V sur une sortie GEN | Ampli détruit | Deux fois 1 kΩ : 8 mA, le MCP6002 en admet 30 | Rien, mais ne pas insister |
| 5 V sur la barrette d'extension | Broche du G474 détruite | La plupart tolèrent 5 V, sauf en mode analogique | **3,3 V au plus sur PW1, PWM2, PB4 et PB6** |
| Écran inversé (GND et VCC) | Écran détruit | Noms écrits au dos | **Lire l'ordre gravé sur ton module : certains sont inversés** |
| Gros bouton sur l'encodeur | Il touche l'écran | 7 mm entre l'axe et le bord de l'écran, écran posé à 8,5 mm de haut | Bouton de 13 mm de diamètre au plus, ou monté plus haut que l'écran |
| Micro monté à l'envers | Micro muet ou détruit | Noms au dos | Trou du micro visible |
| Haut-parleur de 4 Ω | Courant double, 3,3 V perturbé | Étiquette « 8 ohms » | Utiliser 8 Ω |
| Souffle ou sifflement au repos | Le classe D découpe en silence | Filtre ferrite, 10 nF et 10 Ω | Arrêter les PWM quand rien n'est joué |
| Quartz qui ne démarre pas | Pas d'USB ni de 170 MHz | Condensateurs calculés, pistes courtes sans via | Basculer sur l'oscillateur interne si l'attente échoue |
| Mode BOOT avec les borniers branchés | Le programme de démarrage de ST met des broches à 3,3 V | Brochage choisi pour cela : Q301 et Q303 restent bloqués, donc l'entrée et la sortie sont isolées. Seul Q302 se ferme, vers la masse, sans effet | Rien |
| Programme qui bloque la liaison SWD | Sonde muette | Bouton BOOT et reset relié à la sonde | Maintenir BOOT, appuyer sur RST |
| Prise USB d'un chargeur sans données | Carte alimentée mais invisible du PC | Résistances CC : le 5 V arrive | Rien |

## Mesurer proprement

- **Courant de bobine (point « IL »)** : sonde x10 seulement. Une sonde x1 ajoute 100 pF et fausse l'ampli.
- **Nœuds de découpage (SWA, SWB)** : ressort de masse court sur le point GND voisin. Avec le fil de masse habituel de 15 cm, on voit des pointes qui n'existent pas.
- **Synchronisation** : SYNC1 et SYNC2 donnent un front propre pour déclencher l'oscilloscope.
- **Sorties GEN** : 2 kΩ d'impédance. Sur une charge de 10 kΩ, la tension perd 17 %.
- **Zéro de la mesure de courant** : à relever à chaque démarrage, convertisseur arrêté. Le décalage de l'ampli interne vaut jusqu'à 0,3 A.
