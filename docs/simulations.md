# Simulations

Rien n'a été mesuré : la carte n'existe pas encore. Ces chiffres servent à choisir les pièces et à savoir quoi vérifier en premier.

**Outils :** ngspice (celui de KiCad) pour les circuits, KiPI pour les températures et les chutes de tension, Python pour la régulation. Les modèles de transistors sont calés sur les fiches des fabricants : `simulation/modeles.py` compare chaque modèle à sa fiche et échoue en cas d'écart.

**Ce qui n'est pas compté :** pertes dans le fer de la bobine, bruit des amplis internes, rayonnement. Les rendements réels seront un peu plus bas.

| Sujet | Résultat | Script |
|---|---|---|
| [Rendement](#rendement) | 85 à 94 % à partir de 0,75 A | `campagne.py` |
| [Domaine d'emploi](#domaine-demploi) | 1 A en abaisseur, moins en élévateur | `campagne.py limites` |
| [Tolérances](#tolérances-des-transistors) | 74 % au pire, aucun emballement | `balayage.py` |
| [Régulation](#régulation) | moins de 4 % d'écart sur un saut d'entrée | `regulation_g4.py` |
| [Fusible](#fusible-électronique) | coupe entre 2,1 et 2,9 A | `fusible.py` |
| [Deux prises USB](#deux-prises-usb) | aucune remise à zéro sur 27 cas | `usb_branchement.py` |
| [Audio](#audio) | 0,11 W, 1 % de distorsion | `ampli_classe_d.py`, `filtre_hp.py` |
| [Rebonds](#rebonds-des-boutons) | un seul front par appui | `anti_rebond.py` |
| [Précision](#précision-des-mesures) | ± 1,7 % sur les tensions, ± 45 mA sur le courant | `precision.py` |
| [Température](#température) | 121 °C au pire pour 150 °C admis | `outils/thermique.py` |

## Rendement

![Rendement](figures/rendement.png)

| Conversion | Mode | 0,1 A | 0,2 A | 0,35 A | 0,5 A | 0,75 A | 1 A |
|---|---|---|---|---|---|---|---|
| 5 vers 3,3 V | abaisseur | 76 % | 83 % | 87 % | 88 % | 89 % | 89 % |
| 12 vers 3,3 V | abaisseur | 58 % | 71 % | 79 % | 83 % | 85 % | 85 % |
| 12 vers 5 V | abaisseur | 64 % | 77 % | 84 % | 86 % | 88 % | 89 % |
| 20 vers 5 V | abaisseur | 52 % | 70 % | 80 % | 83 % | 85 % | 87 % |
| 20 vers 12 V | abaisseur |  | 79 % | 87 % | 89 % | 91 % | 92 % |
| 12 vers 12 V | mixte | 69 % | 79 % | 84 % | 86 % | 88 % | 88 % |
| 5 vers 12 V | élévateur | 80 % | 86 % | 88 % | 89 % | 88 % |  |
| 12 vers 18 V | élévateur | 73 % | 85 % | 89 % | 91 % | 93 % | 93 % |
| 18 vers 20 V | élévateur | 74 % | 83 % | 89 % | 91 % | 93 % | 94 % |
| 5 vers 20 V | élévateur | 79 % | 83 % | 85 % |  |  |  |

Case vide : courant au-delà du permis, ou point que le calcul n'a pas réussi à régler.

- **À faible charge, le rendement chute** : la bobine garde son ondulation de 1 A même quand la sortie ne demande rien. Un mode par salves dans le firmware l'améliorerait.
- **Les pertes restent réparties** : le transistor le plus chargé perd 0,51 W, de 5 vers 20 V à 0,35 A.

![Pertes](figures/pertes.png)

![Formes d'onde](figures/formes_ondes.png)

## Domaine d'emploi

![Domaine](figures/domaine.png)

La limite vient de l'entrée : 1,8 A au plus, pour rester sous le seuil le plus bas du fusible.

| Conversion au bord du domaine | Courant de sortie | Rendement | Transistor le plus chargé | Crête dans la bobine |
|---|---|---|---|---|
| 3,3 vers 5 V | 1 A | 87 % | 0,19 W | 1,9 A |
| 3,3 vers 9 V | 0,56 A | 85 % | 0,23 W | 2,0 A |
| 3,3 vers 12 V | 0,42 A | 83 % | 0,31 W | 2,0 A |
| 5 vers 9 V | 0,85 A | 90 % | 0,21 W | 2,0 A |
| 5 vers 12 V | 0,64 A | 88 % | 0,29 W | 2,0 A |
| 5 vers 20 V | 0,38 A | 85 % | 0,56 W | 2,1 A |
| 9 vers 12 V | 1 A | 93 % | 0,22 W | 1,7 A |
| 9 vers 20 V | 0,69 A | 91 % | 0,54 W | 2,2 A |
| 12 vers 20 V | 0,92 A | 92 % | 0,51 W | 2,1 A |
| 20 vers 20 V | 1 A | 89 % | 0,55 W | 2,1 A |

La bobine sature à 5 A : la marge est large.

## Tolérances des transistors

Rendement, puis pertes du transistor le plus chargé, avec les trois tirages extrêmes de la fiche :

| Conversion | Seuils au plus bas | Typiques | Seuils au plus haut |
|---|---|---|---|
| 12 vers 5 V, 1 A | 89 %, 0,14 W | 89 %, 0,13 W | 89 %, 0,16 W |
| 20 vers 5 V, 1 A | 84 %, 0,33 W | 87 %, 0,19 W | 87 %, 0,19 W |
| 20 vers 12 V, 1 A | 90 %, 0,51 W | 92 %, 0,20 W | 92 %, 0,18 W |
| 12 vers 18 V, 0,7 A | 89 %, 0,52 W | 92 %, 0,31 W | 93 %, 0,27 W |
| 12 vers 12 V, 0,8 A | 86 %, 0,32 W | 88 %, 0,24 W | 88 %, 0,26 W |
| 20 vers 18 V, 0,8 A | 85 %, 0,67 W | 89 %, 0,36 W | 89 %, 0,30 W |
| 18 vers 20 V, 0,7 A | 89 %, 0,52 W | 93 %, 0,27 W | 93 %, 0,20 W |
| 5 vers 20 V, 0,2 A | 74 %, 0,54 W | 83 %, 0,31 W | 84 %, 0,27 W |

- **Cas à surveiller :** 20 vers 18 V à 0,8 A avec des transistors au seuil le plus bas. Q301 perd 0,67 W. Un tel tirage est rare ; le vérifier au premier essai.
- **Broche du G474 au plus faible en plus** (65 Ω, limite de la fiche) : 20 vers 5 V descend à 81 % au lieu de 84 %.
- **Inductance des boucles rapides** de 1,5 à 6 nH : rendement inchangé, 21,7 V au plus sur les transistors.

## Résistance de grille des transistors du bas

Q302 et Q304 sont commandés en direct par une broche du G474. La fiche ST limite une broche à 20 mA, sans donner de valeur pour une impulsion. Une résistance plus forte réduit la crête, mais ralentit le transistor :

| Résistance ajoutée | Crête calculée | 20 vers 5 V, 1 A | 12 vers 12 V, 0,8 A | 18 vers 20 V, 0,7 A | 5 vers 20 V, 0,2 A |
|---|---|---|---|---|---|
| **10 Ω (choisie)** | 66 mA | 87 %, 0,19 W | 88 %, 0,24 W | 93 %, 0,27 W | 83 %, 0,31 W |
| 35 Ω | 44 mA | 87 %, 0,19 W | 87 %, 0,32 W | 92 %, 0,38 W | 81 %, 0,45 W |
| 60 Ω | 33 mA | 86 %, 0,19 W | 86 %, 0,43 W | 92 %, 0,47 W | 79 %, 0,59 W |
| 125 Ω | 20 mA | **61 %, 2,1 W** | 84 %, 0,72 W | 90 %, 0,75 W | 71 %, 1,1 W |

Transistors typiques, broche comptée pour 40 Ω. Pourcentage : rendement. Watts : transistor le plus chaud.

**Conclusion : 10 Ω.** Avec 125 Ω, les deux transistors du bras A conduisent ensemble de 20 vers 5 V. La crête dure environ 0,1 µs et la moyenne reste vers 3 mA.

## Régulation

![Régulation](figures/regulation.png)

Le calcul du G474 est simulé période par période : mesures sur 12 bits, une période de retard, changement de mode, et un courant qui n'est lisible que quand un transistor du bas conduit assez longtemps.

| Saut d'entrée | Sortie | Écart maximal | Retour à 1 % | Ondulation ensuite | Courant lu |
|---|---|---|---|---|---|
| 3,3 vers 5 V | 5 V, 0,3 A | 1,9 % | 1,2 ms | 51 mV | 40 % du temps |
| 5 vers 3,3 V | 5 V, 0,3 A | 1,4 % | 1,5 ms | 6 mV | 58 % |
| 3,3 vers 5 V | 5 V, 0,03 A | 2,7 % | 3,4 ms | 87 mV | 60 % |
| 3,3 vers 12 V | 5 V, 0,3 A | 3,5 % | 1,6 ms | 7 mV | 99 % |
| 5 vers 12 V | 5 V, 1 A | 3,2 % | 0,9 ms | 14 mV | 59 % |
| 12 vers 5 V | 5 V, 0,8 A | 2,9 % | 3,4 ms | 50 mV | 44 % |
| 12 vers 20 V | 5 V, 1 A | 1,3 % | aussitôt | 23 mV | 100 % |
| 12 vers 20 V | 12 V, 0,8 A | 1,4 % | 15 ms | 129 mV | 1 % |
| 20 vers 12 V | 12 V, 0,8 A | 1,3 % | 13 ms | 0 mV | 1 % |

**Essayé puis écarté :** forcer une lecture du courant toutes les 5 ou 20 périodes. Le retour est plus rapide dans les cas à 1 %, mais le convertisseur change de mode sans arrêt et l'ondulation monte jusqu'à 220 mV.

Stabilité : la boucle supporte un condensateur de 30 à 500 mΩ de résistance interne, et trois fois le retard prévu (`regulation.py`).

## Fusible électronique

![Fusible](figures/fusible.png)

| Essai | Résultat |
|---|---|
| Seuil de coupure | 2,1 à 2,9 A selon la tension, la température et les transistors |
| Perte à 1 A | 0,25 V |
| Appel de courant au branchement, 20 V | 0,41 A |
| Appels de 1,5 A pendant 5 ms | pas de coupure |
| Court-circuit en marche, 20 V | pointe de 18 A, transistor échauffé de 60 °C |
| Branchement sur un court-circuit | reste fermé, 4 °C d'échauffement |
| Court-circuit à 3,3 V | ne coupe pas franchement : 0,3 A continue de passer |
| Court-circuit de l'entrée interne pendant l'ouverture | 86 °C au plus, **sauf un cas à 333 °C** : 5 V, seuil le plus bas, 0,6 s après le branchement |

Le dernier cas demande un court-circuit sur la carte elle-même, entre le fusible et le convertisseur. Un court-circuit sur la sortie ne l'atteint pas : le convertisseur est encore arrêté à ce moment.

## Deux prises USB

![USB](figures/usb.png)

27 cas : ports de 4,6 à 5,25 V, câbles, trois rebonds à chaque branchement, 10 mV d'écart entre les deux transistors de comparaison.

| Grandeur | Pire cas |
|---|---|
| 3,3 V minimum | 3,29 V |
| 5 V minimum, maximum | 4,01 V, 6,07 V |
| Courant renvoyé dans une prise | 16 mA, pendant un instant |

La pointe de 6,07 V vient de l'inductance du câble au branchement. Le LD39050 supporte 7 V.

## Audio

![Filtre](figures/filtre_audio.png)

| Modulation | Temps mort | Puissance dans 8 Ω | Distorsion | Courant pris au 3,3 V |
|---|---|---|---|---|
| 10 % | 100 ns | 1 mW | 0,6 % | 24 mA |
| 50 % | 100 ns | 34 mW | 0,3 % | 34 mA |
| 90 % | 100 ns | 113 mW | 1,1 % | 58 mA |
| 90 % | 200 ns | 107 mW | 1,5 % | 41 mA |

La ferrite est modélisée par 0,8 µH, puis 2 µH : le choix de 10 nF avec 10 Ω tient dans les deux cas.

## Rebonds des boutons

![Rebonds](figures/anti_rebond.png)

L'encodeur n'a pas besoin du même filtre : le compteur en quadrature du G474 annule les rebonds d'une voie. La position reste exacte jusqu'à 100 crans par seconde.

## Précision des mesures

Tirage au sort de 20 000 cartes dans les tolérances des fiches, avec 30 °C d'échauffement. 95 % des cartes font mieux que ces chiffres :

| Mesure | Valeur | Sans réglage | Après étalonnage |
|---|---|---|---|
| Tension d'entrée ou de sortie | 3,3 V | ± 64 mV, soit 1,9 % | ± 25 mV, soit 0,8 % |
| Tension d'entrée ou de sortie | 5 V | ± 84 mV, soit 1,7 % | ± 31 mV, soit 0,6 % |
| Tension d'entrée ou de sortie | 12 V | ± 177 mV, soit 1,5 % | ± 57 mV, soit 0,5 % |
| Tension d'entrée ou de sortie | 20 V | ± 290 mV, soit 1,5 % | ± 92 mV, soit 0,5 % |
| Courant de bobine | 0,1 A | ± 43 mA, soit 43,5 % | ± 35 mA, soit 35,1 % |
| Courant de bobine | 0,5 A | ± 45 mA, soit 9,0 % | ± 35 mA, soit 7,1 % |
| Courant de bobine | 1 A | ± 48 mA, soit 4,8 % | ± 35 mA, soit 3,5 % |
| Courant de bobine | 2 A | ± 60 mA, soit 3,0 % | ± 38 mA, soit 1,9 % |
| Entrée AIN | 0,1 V | ± 24 mV, soit 24,4 % | ± 19 mV, soit 19,3 % |
| Entrée AIN | 1 V | ± 25 mV, soit 2,5 % | ± 19 mV, soit 1,9 % |
| Entrée AIN | 2,8 V | ± 25 mV, soit 0,9 % | ± 20 mV, soit 0,7 % |

- **Les tensions** : l'erreur vient des résistances à 1 %. Un étalonnage à deux points (4 et 18 V), gardé en flash, la divise par trois.
- **Le courant** : l'erreur vient du zéro de l'ampli, qui dérive de 20 à 30 mA quand la carte chauffe. Le relever à chaque arrêt du convertisseur. Sous 0,2 A, la mesure n'est qu'une indication.
- **Les entrées AIN** : l'erreur vient de la fuite des diodes de protection à travers 10 kΩ. Cette fuite est estimée à chaud, la fiche ne la donne qu'à 25 V. Moyenner plusieurs mesures ne la réduit pas.

## Température

![Carte de chaleur](figures/thermique.png)

| Cas, air immobile à 25 °C | Cuivre le plus chaud | Transistor le plus chaud | Moyenne de la carte |
|---|---|---|---|
| 12 vers 5 V, 1 A | 63 °C (régulateur 3,3 V) | Q302, 55 °C | 35 °C |
| 20 vers 5 V, 1 A | 64 °C (régulateur 3,3 V) | Q301, 65 °C | 35 °C |
| 12 vers 18 V, 1 A | 88 °C (shunts du fusible) | Q304, 111 °C | 45 °C |
| 5 vers 20 V, 0,35 A | 90 °C (shunts du fusible) | Q304, 121 °C | 45 °C |

- Température d'une puce : celle de sa pastille, plus ses pertes fois 80 °C/W, la valeur maximale de la fiche.
- **Dans un boîtier à 40 °C**, ajouter 15 °C : le cas de 5 vers 20 V approche alors 136 °C. Prévoir une ouverture ou réduire le courant.
- **Limite du calcul :** la chaleur des deux processeurs (0,5 W) est étalée sur toute la carte, et celle du régulateur est concentrée sur sa patte de sortie, donc surestimée.
- **Chute dans la masse :** 0,8 mV au plus entre deux points de la carte. Via la plus chargée : 0,45 A.

## Refaire ces calculs

Les scripts qui simulent un circuit se lancent avec le Python de KiCad, les autres avec un Python ordinaire :

```
"C:/Program Files/KiCad/10.0/bin/python.exe" -X utf8 simulation/campagne.py grille ondes limites
python -X utf8 simulation/regulation_g4.py
python -X utf8 simulation/figures.py
```

Les données tracées sont dans `simulation/donnees`. `simulation/pistes.py` mesure les inductances de la carte routée, à passer dans `LPA`, `LPB`, `LSH` et `LG`.
