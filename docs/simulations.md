# Simulations

Rien n'a été mesuré : la carte n'existe pas encore. Ces chiffres servent à choisir les pièces et à savoir quoi vérifier en premier.

**Outils :** ngspice (celui de KiCad) pour les circuits, KiPI pour les températures et les chutes de tension, Python pour la régulation. Les modèles de transistors sont calés sur les fiches des fabricants : `simulation/modeles.py` compare chaque modèle à sa fiche et échoue en cas d'écart.

**Ce qui n'est pas compté :** pertes dans le fer de la bobine, bruit des amplis internes, rayonnement. Les rendements réels seront un peu plus bas.

**Depuis la version 0.9**, les rendements vont d'un bornier à l'autre : ils comptent aussi le fusible électronique et la protection contre l'inversion, environ 0,3 Ω en tout. Les versions précédentes ne comptaient que le convertisseur et annonçaient 85 à 94 %.

| Sujet | Résultat | Script |
|---|---|---|
| [Rendement](#rendement) | 84 à 92 % à partir de 9 V et 0,75 A ; 75 à 86 % avec 5 V en entrée | `campagne.py` |
| [Domaine d'emploi](#domaine-demploi) | 1 A en abaisseur, moins en élévateur | `campagne.py limites` |
| [Tolérances](#tolérances-des-transistors) | jusqu'à 3 points de moins au seuil le plus bas | `balayage.py` |
| [Transistor chaud](#un-transistor-chaud-semballe-t-il-) | pire tirage : 110 °C au plus dans un air à 25 °C ; à 40 °C, moins de courant près de 18 V | `emballement.py` |
| [Régulation](#régulation) | moins de 4 % d'écart sur un saut d'entrée | `regulation_g4.py` |
| [Marge de stabilité](#marge-de-stabilité) | au moins 55° et 11 dB | `stabilite.py` |
| [Valeur de la bobine](#et-si-la-bobine-ne-fait-pas-22-µh-) | rendement inchangé de 15 à 26 µH | `buckboost.py`, `LB` |
| [Pics de tension](#pics-de-tension-sur-les-transistors) | 21,6 V au pire pour 30 V admis | `pics.py` |
| [À vide](#à-vide-ou-charge-débranchée) | 4 % au-dessus de la consigne au plus, grâce à une règle à programmer | `regulation_g4.py`, `pause.py` |
| [Bruit de mesure](#et-si-les-mesures-sont-bruitées-) | tient jusqu'à 20 mV efficaces sur les tensions | `regulation_g4.py`, `BRUITV` |
| [Démarrage, alimentation faible](#démarrage-et-alimentation-trop-faible) | 3,3 % de dépassement au plus ; arrêt sous 2,4 V à l'entrée, à programmer | `demarrage.py` |
| [Condensateurs du stock](#condensateurs-du-stock--secs-trop-petits-ou-oubliés) | 0,5 Ω au plus en sortie | `condensateurs.py` |
| [Fusible](#fusible-électronique) | coupe entre 2,1 et 2,9 A | `fusible.py` |
| [Court-circuit en sortie](#court-circuit-en-sortie) | 10 A au pire avec l'alarme de courant, 7 A avec les deux, **53 A sans alarme** | `court_circuit.py` |
| [Deux prises USB](#deux-prises-usb) | aucune remise à zéro sur 27 cas | `usb_branchement.py` |
| [Audio](#audio) | 0,11 W, 1 % de distorsion | `ampli_classe_d.py`, `filtre_hp.py` |
| [Rebonds](#rebonds-des-boutons) | un front à l'appui, un au relâchement | `anti_rebond.py` |
| [Précision](#précision-des-mesures) | ± 1,7 % sur les tensions, ± 45 mA sur le courant | `precision.py` |
| [Température](#température) | 129 °C au pire pour 150 °C admis | `outils/thermique.py` |

## Rendement

![Rendement](figures/rendement.png)

| Conversion | Mode | 0,1 A | 0,2 A | 0,35 A | 0,5 A | 0,75 A | 1 A |
|---|---|---|---|---|---|---|---|
| 5 vers 3,3 V | abaisseur | 75 % | 82 % | 86 % | 86 % | 86 % | 84 % |
| 12 vers 3,3 V | abaisseur | 56 % | 72 % | 79 % | 82 % | 84 % | 84 % |
| 12 vers 5 V | abaisseur | 63 % | 76 % | 83 % | 85 % | 87 % | 88 % |
| 20 vers 5 V | abaisseur | 51 % | 68 % | 78 % | 82 % | 85 % | 86 % |
| 20 vers 12 V | abaisseur | 63 % | 77 % | 86 % | 89 % | 91 % | 91 % |
| 12 vers 12 V | mixte | 66 % | 77 % | 82 % | 85 % | 86 % | 86 % |
| 5 vers 12 V | élévateur | 78 % | 83 % | 82 % | 80 % |  |  |
| 12 vers 18 V | élévateur | 73 % | 83 % | 88 % | 89 % | 90 % | 89 % |
| 18 vers 20 V | élévateur | 72 % | 83 % | 88 % | 90 % | 92 % | 92 % |
| 5 vers 20 V | élévateur | 85 % | 83 % | 76 % |  |  |  |

Case vide : l'entrée dépasserait 1,8 A. Rendements ramenés au courant exact de chaque colonne.

- **À faible charge, le rendement chute** : la bobine garde son ondulation de 1 A même quand la sortie ne demande rien. Un mode par salves dans le firmware l'améliorerait.
- **Les pertes restent réparties** : le transistor le plus chargé perd 0,60 W, de 5 vers 20 V à 0,35 A.
- **Le circuit d'entrée compte aussi** : vers 1,6 A à l'entrée, il perd autant que les transistors, 0,8 W. C'est le prix d'un fusible électronique, réarmé en débranchant l'entrée, et d'une protection contre l'inversion. Remplacer les deux shunts par une valeur plus faible demanderait un comparateur, donc une pièce de plus.

![Pertes](figures/pertes.png)

![Formes d'onde](figures/formes_ondes.png)

## Domaine d'emploi

![Domaine](figures/domaine.png)

La limite vient de l'entrée : environ 1,8 A au plus, pour rester sous le seuil le plus bas du fusible. **En continu, viser 1,5 A** : voir [Température](#température).

| Conversion au bord du domaine | Courant de sortie | Rendement | Transistor le plus chargé | Crête dans la bobine |
|---|---|---|---|---|
| 3,3 vers 5 V | 0,82 A | 70 % | 0,19 W | 1,9 A |
| 3,3 vers 9 V | 0,45 A | 67 % | 0,27 W | 2,0 A |
| 3,3 vers 12 V | 0,34 A | 68 % | 0,34 W | 2,0 A |
| 5 vers 9 V | 0,8 A | 79 % | 0,24 W | 2,1 A |
| 5 vers 12 V | 0,6 A | 77 % | 0,34 W | 2,2 A |
| 5 vers 20 V | 0,34 A | 77 % | 0,57 W | 2,1 A |
| 9 vers 12 V | 1 A | 88 % | 0,24 W | 1,8 A |
| 9 vers 20 V | 0,68 A | 85 % | 0,58 W | 2,3 A |
| 12 vers 20 V | 0,95 A | 88 % | 0,57 W | 2,3 A |
| 20 vers 20 V | 0,99 A | 88 % | 0,55 W | 2,1 A |

**La saturation de la bobine de récupération n'est pas connue** : il lui faut au moins 3 A, à mesurer avant la pleine charge.

## Tolérances des transistors

Rendement, puis pertes du transistor le plus chargé, avec les tirages extrêmes de la fiche :

| Conversion | Seuils au plus bas | Au plus bas, puce à 125 °C | Typiques | Seuils au plus haut |
|---|---|---|---|---|
| 12 vers 5 V, 1 A | 88 %, 0,14 W | 87 %, 0,19 W | 88 %, 0,14 W | 87 %, 0,17 W |
| 20 vers 5 V, 1 A | 85 %, 0,23 W | 83 %, 0,35 W | 86 %, 0,22 W | 86 %, 0,21 W |
| 20 vers 12 V, 1 A | 91 %, 0,24 W | 90 %, 0,34 W | 91 %, 0,23 W | 91 %, 0,22 W |
| 12 vers 18 V, 0,7 A | 88 %, 0,49 W | 84 %, 0,80 W | 90 %, 0,34 W | 90 %, 0,28 W |
| 12 vers 12 V, 0,8 A | 85 %, 0,30 W | 82 %, 0,44 W | 86 %, 0,24 W | 86 %, 0,27 W |
| 20 vers 1,8 V, 1 A | 69 %, 0,20 W | 64 %, 0,40 W | 70 %, 0,18 W | 68 %, 0,17 W |
| 20 vers 18 V, 0,8 A | 87 %, 0,51 W | 82 %, 0,81 W | 88 %, 0,35 W | 88 %, 0,33 W |
| 18 vers 20 V, 0,7 A | 90 %, 0,42 W | 88 %, 0,56 W | 92 %, 0,25 W | 92 %, 0,21 W |
| 5 vers 20 V, 0,2 A | 81 %, 0,41 W | 79 %, 0,46 W | 83 %, 0,31 W | 84 %, 0,27 W |

- **Broche du G474 au plus faible en plus** (65 Ω, limite de la fiche) : 20 vers 5 V perd encore 3 points.
- **Inductance des boucles rapides** de 1,5 à 6 nH : rendement inchangé. Pointes de 21 à 22 V sur les transistors, donnés pour 30 V.

## Un transistor chaud s'emballe-t-il ?

Quand un MOSFET chauffe, son seuil baisse. Il se bloque moins bien, perd plus, donc chauffe encore. La carte est saine si la chaleur évacuée rattrape la chaleur produite.

![Pertes selon la température](figures/emballement.png)

Température où la puce la plus chaude se stabilise, avec des transistors au seuil le plus bas de la fiche :

| Conversion | Version 1.0, air à 25 °C | Version 1.1, air à 25 °C | Version 1.1, air à 40 °C |
|---|---|---|---|
| 20 vers 5 V, 1 A | s'emballe | 55 °C | 75 °C |
| 20 vers 12 V, 1 A | s'emballe | 57 °C | 74 °C |
| 18 vers 20 V, 0,7 A | s'emballe | 93 °C | 115 °C |
| 12 vers 18 V, 0,5 A | s'emballe | 86 °C | 107 °C |
| 12 vers 18 V, 0,7 A | s'emballe | 107 °C | **s'emballe** |
| 20 vers 18 V, 0,6 A | s'emballe | 89 °C | **s'emballe** |
| 20 vers 18 V, 0,8 A | s'emballe | 110 °C | **s'emballe** |

- **Cause en 1.0 :** le condensateur de 100 nF entre la commande et la grille laissait celle-ci descendre d'une période à l'autre. Avec 0,2 V de seuil en moins, les pertes montaient jusqu'à 4,7 W.
- **Correction en 1.1 :** 0 Ω à la place du condensateur. Même boîtier, aucune piste déplacée. Avec un exemplaire typique, le rendement baisse de 2 points au plus à partir de 0,35 A, et de 3 points en dessous.
- **Un exemplaire typique se stabilise partout**, même dans un air à 40 °C : 120 °C au plus sur les six conversions les plus dures.
- **Il reste une limite :** un mauvais tirage, dans un air à 40 °C, avec une sortie proche de 18 V. Q304 chauffe le plus, puis Q303 s'emballe. Aérer la carte, ou rester sous 0,5 A.
- **Hypothèses dures :** les quatre transistors au pire seuil en même temps, 2 mV perdus par degré, 125 °C/W, Q303 et D313 comptés comme une seule puce.
- **Non compté :** la résistance des transistors, qui monte aussi avec la température, et la chaleur des pièces voisines (voir [Température](#température)).
- **Pistes écartées :** 220 Ω à la place de R308 et R315 bloquerait encore mieux, mais la résistance dissiperait 186 mW pour 100 admis. Moins de 10 nF sur les grilles augmente les pertes à chaud.

Un court-circuit en sortie ne menace pas la grille de Q303 : 5,9 V au plus pour 12 admis (72 cas, `grille_sortie.py`).

## Pics de tension sur les transistors

À chaque commutation, l'inductance du cuivre ajoute un pic à la tension. Les transistors tiennent 30 V.

| Cuivre | Pire cas | Pic |
|---|---|---|
| Routage 1.1 (boucles de 4 à 6 nH) | Q301, de 20 vers 5 V | 21,6 V |
| Routage 1.2 (4 à 6 nH, grille de Q303 à 9 nH) | Q301, de 20 vers 5 V | 21,7 V |
| Deux fois plus d'inductance, presque sans amortissement | Q301, de 20 vers 5 V | 22,3 V |

Il reste 8 V de marge à 20 V. Les condensateurs C345 et C346, collés à chaque bras, y sont pour beaucoup. Calcul par pas de 0,3 ns. **Cela ne couvre pas une surtension venue de l'alimentation.** L'inductance vient de formules : à vérifier à l'oscilloscope sur SWA et SWB, avec une masse très courte.

## Résistance de grille des transistors du bas

Q302 et Q304 sont commandés en direct par une broche du G474. La fiche ST limite une broche à 20 mA, sans donner de valeur pour une impulsion. Une résistance plus forte réduit la crête, mais ralentit le transistor :

| Résistance ajoutée | Crête calculée | 20 vers 5 V, 1 A | 12 vers 12 V, 0,8 A | 18 vers 20 V, 0,7 A | 5 vers 20 V, 0,2 A |
|---|---|---|---|---|---|
| **10 Ω (choisie)** | 66 mA | 87 %, 0,19 W | 88 %, 0,24 W | 93 %, 0,27 W | 83 %, 0,31 W |
| 35 Ω | 44 mA | 87 %, 0,19 W | 87 %, 0,32 W | 92 %, 0,38 W | 81 %, 0,45 W |
| 60 Ω | 33 mA | 86 %, 0,19 W | 86 %, 0,43 W | 92 %, 0,47 W | 79 %, 0,59 W |
| 125 Ω | 20 mA | **61 %, 2,1 W** | 84 %, 0,72 W | 90 %, 0,75 W | 71 %, 1,1 W |

Transistors typiques, broche comptée pour 40 Ω, calcul fait en version 0.8, sans le circuit d'entrée et avec l'ancienne liaison des grilles du haut. Pourcentage : rendement. Watts : transistor le plus chaud.

**Conclusion : 10 Ω.** Avec 125 Ω, les deux transistors du bras A conduisent ensemble de 20 vers 5 V. La crête dure environ 0,1 µs et la moyenne reste vers 3 mA.

## Régulation

![Régulation](figures/regulation.png)

Le calcul du G474 est simulé période par période : mesures sur 12 bits, une période de retard, changement de mode, et un courant qui n'est lisible que quand un transistor du bas conduit assez longtemps.

| Saut d'entrée | Sortie | Écart maximal | Retour à 1 % | Variation ensuite | Courant lu |
|---|---|---|---|---|---|
| 3,3 vers 5 V | 5 V, 0,3 A | 1,2 % | 0,4 ms | 45 mV | 40 % |
| 5 vers 3,3 V | 5 V, 0,3 A | 0,8 % | aussitôt | 7 mV | 58 % |
| 3,3 vers 5 V | 5 V, 0,03 A | 2,4 % | 2,2 ms | 39 mV | 64 % |
| 3,3 vers 12 V | 5 V, 0,3 A | 3,7 % | 1,0 ms | 3 mV | 99 % |
| 5 vers 12 V | 5 V, 1 A | 3,1 % | 0,1 ms | 13 mV | 59 % |
| 12 vers 5 V | 5 V, 0,8 A | 2,0 % | 3,3 ms | 44 mV | 42 % |
| 12 vers 20 V | 5 V, 1 A | 1,1 % | aussitôt | 22 mV | 100 % |
| 12 vers 20 V | 12 V, 0,8 A | 0,9 % | aussitôt | 193 mV | 1 % |
| 20 vers 12 V | 12 V, 0,8 A | 1,0 % | aussitôt | 108 mV | 1 % |
| 12 vers 5 V | 20 V, 0,2 A | 0,4 % | aussitôt | 8 mV | 100 % |
| 5 vers 12 V | 20 V, 0,2 A | 1,0 % | aussitôt | 3 mV | 100 % |

**Variation ensuite :** tension relevée une fois par période, donc le travail de la régulation. L'ondulation du découpage s'y ajoute : 7 à 54 mV crête à crête sur la borne selon le cas, avec 15 µF de céramique et 0,15 Ω dans le 220 µF.

**Essayé puis écarté :** forcer une lecture du courant toutes les 5 ou 20 périodes. Le retour est plus rapide dans les cas à 1 %, mais le convertisseur change de mode sans arrêt et l'ondulation monte jusqu'à 220 mV.

**Vitesse de la boucle de tension : 2,2 kHz.** La première version, à 1,5 kHz, laissait la sortie creuser deux fois plus quand on branche une charge (0,57 V au lieu de 0,31 V à 5 V). À 3 kHz le creux diminue encore, mais un condensateur de sortie petit et usé fait osciller la carte. 2,2 kHz est le compromis.

Marge vérifiée sur les 22 cas : retard doublé ou triplé, condensateur de sortie de 47 à 470 µF, résistance interne de 30 mΩ. À 500 mΩ, un seul saut dépasse 10 % (3,3 vers 12 V).

### Marge de stabilité

![Marge de stabilité](figures/stabilite.png)

Une boucle de régulation peut réussir ses essais et rester près de l'oscillation. La marge dit ce qu'il reste. On ajoute une petite sinusoïde à une mesure, et on regarde comment elle revient après un tour de boucle, comme le ferait un analyseur.

| Montage | Marge de phase | Marge de gain |
|---|---|---|
| Objectif habituel | 45° | 6 dB |
| Pièces prévues, dix conversions | 55° au moins | 11 dB au moins |
| Bobine de 23 µH | 57° | 12 dB |
| Bobine de 30 % plus faible | 45° | 9 dB |
| Bobine de 20 % plus forte | 57° | 12 dB |
| C364 à 0,5 Ω | **34°** | 11 dB |
| C364 à 30 mΩ | 42° | 12 dB |
| Calcul en retard d'une période de plus | **39°** | 7 dB |

Les variantes sont testées sur quatre conversions. Deux consignes en sortent : ne pas dépasser 0,5 Ω pour C364, et finir le calcul dans la période. Aucune variante n'oscille.

**Limites :** convertisseur simplifié, mode figé pendant la mesure, arrondi de l'ADC retiré. À refaire sur la carte.

### Et si la bobine ne fait pas 22 µH ?

| Bobine | 20 vers 5 V, 1 A | Crête | 12 vers 18 V, 0,75 A | Crête |
|---|---|---|---|---|
| 15,4 µH (-30 %) | 85,8 % | 1,63 A | 89,4 % | 1,91 A |
| 22 µH | 85,9 % | 1,50 A | 89,6 % | 1,71 A |
| 23 µH | 85,9 % | 1,47 A | 89,6 % | 1,69 A |
| 26,4 µH (+20 %) | 85,8 % | 1,39 A | 89,6 % | 1,63 A |

Un petit écart ne change presque rien. Une bobine plus forte lisse mieux le courant, une plus faible le fait onduler davantage. **La résistance et le courant de saturation comptent plus que la valeur exacte :** une bobine de remplacement doit tenir au moins 3 A, le seuil de l'alarme, avec environ 66 mΩ au plus. Les pertes dans son noyau ne sont pas comptées.

### Et si les mesures sont bruitées ?

La fiche du G474 donne moins d'un pas de bruit (un pas : 5,5 mV à l'entrée ou à la sortie). Le découpage en ajoutera, d'une quantité que seule la vraie carte dira. Essai avec de plus en plus de bruit sur les tensions (`BRUITV`, valeur efficace) :

| Bruit | Sauts d'entrée | Charge changée d'un coup | Démarrage |
|---|---|---|---|
| 1 pas, 5,5 mV | 22 sur 22 | bon | bon |
| 4 pas, 22 mV | 22 sur 22 | bon | 1,90 V au lieu de 1,8 V à vide, sinon bon |
| 8 pas, 44 mV | 20 sur 22 | bon | jusqu'à 5 % de trop à 5 V à vide |

- Cinq fois plus de bruit que prévu sur le courant (100 mA) ne change rien.
- **Ce test a trouvé un défaut :** à 3,3 V et pleine charge, une seule mesure bruitée sous 2,4 V coupait la sortie. L'arrêt demande maintenant 10 mesures de suite.
- **À mesurer sur la carte :** relever 1000 fois la sortie, convertisseur en marche. L'écart type doit rester sous 20 mV.

### À vide, ou charge débranchée

![Sortie à vide](figures/a_vide.png)

**Défaut trouvé à la passe 7 :** sans charge, la régulation décrite jusque-là perdait le contrôle. Réglée à 5 V, la sortie montait jusqu'à la tension d'entrée, 20 V. Un appareil branché ensuite aurait été détruit. À très faible courant, le programme se trompe sur le courant de la bobine et continue de pousser.

**Règle ajoutée :** au-dessus de 1,03 fois la consigne, les quatre transistors s'ouvrent, quoi que dise la boucle de courant. Le découpage reprend sous 1,01 fois.

| Sortie, entrée | Charge | Tension la plus haute | La plus basse | À la fin |
|---|---|---|---|---|
| 5 V, 12 vers 20 V | à vide | 5,09 V | 5,06 V | 5,06 V |
| 5 V, 3,3 vers 5 V | à vide | 5,12 V | 5,09 V | 5,09 V |
| 12 V, 12 vers 20 V | à vide | 12,37 V | 12,23 V | 12,30 V |
| 20 V, 5 vers 12 V | à vide | 20,58 V | 20,54 V | 20,54 V |
| 5 V, 12 V | 1 A puis à vide | 5,18 V | 5,05 V | 5,10 V |
| 12 V, 12 V | 0,8 A puis à vide | 12,28 V | 12,07 V | 12,28 V |
| 20 V, 5 V | 0,3 A puis à vide | 20,61 V | 20,03 V | 20,57 V |
| 5 V, 12 V | à vide puis 1 A | 5,01 V | 4,76 V | 5,00 V |
| 12 V, 12 V | à vide puis 0,8 A | 12,15 V | 11,58 V | 12,00 V |
| 20 V, 5 V | à vide puis 0,3 A | 20,55 V | 19,69 V | 20,00 V |

### Charge branchée ou débranchée d'un coup

[Données complètes](../simulation/donnees/limites.txt), 32 cas de 3,3 à 20 V en entrée (`limites.py`). La charge passe d'un coup de zéro au maximum permis, puis l'inverse.

| Sortie | Creux en branchant | Pointe en débranchant | COMP3 coupe au plus tôt à |
|---|---|---|---|
| 1,8 V | 0,28 V, soit 16 % | 0,16 V | 2,14 V |
| 3,3 V | 0,32 V, soit 10 % | 0,18 V | 3,64 V |
| 5 V | 0,31 V, soit 6 % | 0,19 V | 5,59 V |
| 12 V | 0,48 V, soit 4 % | 0,38 V | 13,64 V |
| 20 V | 0,75 V, soit 4 % | 0,61 V | 21,84 V |

- **Ne pas alimenter un circuit numérique en 1,8 ou 3,3 V avec de fortes variations de courant** : le creux peut le redémarrer. Ajouter 470 µF chez lui, ou un petit régulateur.
- COMP3 ne coupe jamais à tort, même décalé de 0,16 V au pire.
- Un zéro de courant faux de 0,3 A aggrave le creux : 12 % à 5 V, au lieu de 6 %. À 3,3 V en entrée et pleine charge, la sortie peut alors rester à 4,4 V au lieu de 5 V. D'où le relevé du zéro à chaque arrêt.
- Au transistor près ([données](../simulation/donnees/pause.txt), `pause.py`), la reprise après 1 ms d'arrêt reste sans danger : 12 cas, dont les transistors aux seuils les plus bas. La plus forte hausse va de 0,9 à 1,4 A.

### Démarrage et alimentation trop faible

[Données complètes](../simulation/donnees/demarrage.txt), 21 démarrages et 21 essais avec une alimentation faible (`demarrage.py`).

- **Démarrage à 0,5 V/ms :** 3,3 % de dépassement au plus, de 3,3 à 20 V en entrée et de 1,8 à 20 V en sortie, à vide ou à 0,2 A. Même résultat si la sortie est déjà chargée. Bobine à 1,8 A au plus.
- **Alimentation de laboratoire limitée trop bas :** quand la charge demande plus que la limite, l'entrée s'écroule.

| Entrée | Limite | Charge | Sans règle | Avec l'arrêt sous 2,4 V |
|---|---|---|---|---|
| 5 V | 0,5 A | 5 V, 0,8 A | bloquée à 0,2 V | revient à 5 V, puis nouvel essai |
| 12 V | 0,3 A | 5 V, 1 A | bloquée à 0,1 V | revient à 12 V, puis nouvel essai |
| 20 V | 0,2 A | 5 V, 1 A | bloquée à 0,1 V | revient à 20 V, puis nouvel essai |

Avec l'arrêt, la carte réessaie toute seule. Si on retire la surcharge, elle repart sans aide : 5 cas simulés sur 5. Le seuil ne gêne pas l'usage normal : 12 baisses volontaires de l'entrée (jusqu'à 20 vers 5 V et 12 vers 3,3 V) passent sans coupure, et une entrée de 3,3 V chargée au maximum descend à 2,44 V : elle tient, mais sans marge. Depuis 3,3 V, rester un peu sous le courant maximal.

### Deux voies sur un même ADC

[Données complètes](../simulation/donnees/echantillonnage.txt) (`echantillonnage.py`). Entre deux mesures, le petit condensateur interne de l'ADC garde la tension de la voie précédente, puis la mélange à la suivante. Jusqu'à la version 0.9, l'entrée AIN2 partageait l'ADC2 avec la tension de sortie :

| Sortie réglée | AIN2 à 2,9 V : erreur sur la sortie lue |
|---|---|
| 1,8 V | 0,42 V, soit 23 % : assez pour déclencher COMP3 à tort |
| 5 V | 0,36 V, soit 7 % |
| 12 V | 0,21 V, soit 2 % |

**Corrigé dans la version 1.0** : AIN1 va sur l'ADC4 et AIN2 sur l'ADC3, que rien d'autre n'utilise. Aucune pièce ajoutée.

### Condensateurs du stock : secs, trop petits ou oubliés

C353 et C364 viennent du stock. Le programme, lui, croit toujours qu'ils font 220 µF.

![Condensateurs](figures/condensateurs.png)

| Condensateur | Écart maximal | Ondulation maximale | Sauts d'entrée hors limites |
|---|---|---|---|
| Prévu : 220 µF, 0,15 Ω | 3,7 % | 1,6 % | 0 sur 12 |
| Sortie 220 µF, 0,03 Ω | 2,6 % | 1,8 % | 0 sur 12 |
| Sortie 220 µF, 0,5 Ω | 7,4 % | 1,6 % | 0 sur 12 |
| Sortie 220 µF, 1 Ω | 12,5 % | 16,5 % | 3 sur 12 |
| Sortie 220 µF, 2 Ω (sec) | 16,4 % | 21,0 % | 8 sur 12 |
| Sortie 220 µF, 5 Ω (très sec) | 19,2 % | 23,7 % | 9 sur 12 |
| Sortie oubliée | 21,1 % | 28,7 % | 11 sur 12 |
| Sortie 47 µF | 5,0 % | 2,0 % | 0 sur 12 |
| Sortie 100 µF | 4,7 % | 1,8 % | 0 sur 12 |
| Sortie 470 µF | 3,3 % | 1,5 % | 0 sur 12 |
| Sortie 1000 µF | 3,1 % | 1,4 % | 0 sur 12 |
| Entrée 220 µF, 5 Ω (très sec) | 7,1 % | 1,7 % | 0 sur 12 |
| Entrée oubliée | 7,3 % | 1,7 % | 0 sur 12 |
| Les deux oubliés | 38,9 % | 27,6 % | 11 sur 12 |

- **En sortie, C364 est indispensable** : de 47 à 1000 µF, et 0,5 Ω de résistance interne au plus. Un vieux condensateur sec dépasse souvent 1 Ω : la sortie oscille.
- **En entrée, C353 est peu critique** : même oublié, la régulation tient.

## Fusible électronique

![Fusible](figures/fusible.png)

| Essai | Résultat |
|---|---|
| Seuil de coupure | 2,1 à 2,9 A selon la tension, la température et les transistors |
| Perte à 1 A | 0,25 V |
| Appel de courant au branchement, 20 V | 0,41 A |
| Appels de 1,5 A pendant 5 ms | pas de coupure |
| Court-circuit en marche, juste derrière le fusible, 20 V | pointe de 18 A, transistor échauffé de 60 °C |
| Entrée débranchée puis rebranchée en moins de 2 s, 20 V | pointe de 16 A, 40 °C d'échauffement (95 °C avec un transistor au seuil le plus bas) : le fusible se déclenche, sous les 150 °C admis |
| La même chose après 5 s | redémarrage normal |
| Branchement sur un court-circuit | reste fermé, 4 °C d'échauffement |
| Court-circuit à 3,3 V | ne coupe pas franchement : 0,3 A continue de passer |
| Court-circuit de l'entrée interne pendant l'ouverture ([données](../simulation/donnees/fusible_tolerances.txt)) | 86 °C au plus, **sauf un cas à 333 °C** : 5 V, seuil le plus bas, 0,6 s après le branchement |

Le dernier cas demande un court-circuit sur la carte elle-même, entre le fusible et le convertisseur. Un court-circuit sur la sortie ne l'atteint pas : le convertisseur est encore arrêté à ce moment.

## Court-circuit en sortie

![Court-circuit](figures/court_circuit.png)

Convertisseur en marche derrière le vrai fusible, bobine supposée saturer à 5,5 A (valeur réelle inconnue), sortie court-circuitée juste après une mesure (le pire instant). Le graphique montre le courant de la bobine de 18 vers 20 V, le cas le plus dur pour l'alarme de courant seule. Le tableau donne la pointe dans Q301 pour les neuf cas :

| Conversion | Mode | Alarmes de courant et de tension | Alarme de courant seule | Aucune alarme |
|---|---|---|---|---|
| 12 vers 5 V, 1 A | abaisseur | 3,0 A | 5,3 A | **28 A** |
| 20 vers 12 V, 1 A | abaisseur | 6,0 A | 8,4 A | **50 A** |
| 20 vers 14,5 V, 1 A | abaisseur | 6,2 A | 9,7 A | **51 A** |
| 5 vers 5 V, 0,7 A | mixte | 2,3 A | 4,6 A | 13 A |
| 20 vers 16 V, 0,9 A | mixte | 6,4 A | 6,4 A | **51 A** |
| 20 vers 20 V, 0,7 A | mixte | 7,4 A | 7,4 A | **53 A** |
| 5 vers 9 V, 0,5 A | élévateur | 1,6 A | 3,2 A | 12 A |
| 12 vers 18 V, 0,7 A | élévateur | 3,1 A | 5,1 A | **32 A** |
| 18 vers 20 V, 0,7 A | élévateur | 3,7 A | 10,2 A | **45 A** |

- **Une alarme suffit, les deux divisent encore la pointe.** Q301 et Q303 sont donnés pour 27 A en impulsion. Coupure en 5 à 15 µs, sans le programme.
- **Q301 est en série avec l'entrée** : l'ouvrir coupe le court-circuit, même en élévateur.
- **L'instant de mesure compte.** Le shunt ne voit la bobine que quand un seul transistor du bas conduit, parfois moins de 0,5 µs. L'alarme mesure donc dans le dernier temps mort, où la diode de Q302 conduit encore : [réglage](firmware.md#mesurer-le-courant-au-bon-moment). La simulation compte le retard de l'ampli, l'échantillonnage et la conversion.
- **Le fusible seul arrive trop tard** : les condensateurs d'entrée se vident d'abord à travers Q301 et Q303. L'échauffement calculé reste sous 70 °C, mais la fiche est dépassée.
- **Un reset en plein travail est sans danger** : les rappels ouvrent les quatre transistors et la bobine rend son énergie aux condensateurs, sans pointe de tension.

## Deux prises USB

![USB](figures/usb.png)

27 cas : ports de 4,6 à 5,25 V, câbles, trois rebonds à chaque branchement, 10 mV d'écart entre les deux transistors de comparaison.

| Grandeur | Pire cas |
|---|---|
| 3,3 V minimum | 3,29 V |
| 5 V minimum, maximum | 4,00 V, 6,10 V |
| Courant renvoyé dans une prise | 16 mA, pendant un instant |

La pointe de 6,10 V vient de l'inductance du câble au branchement. Le LD39050 supporte 7 V.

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
| 12 vers 5 V, 1 A | 55 °C (régulateur 3,3 V) | Q301, 57 °C | 34 °C |
| 20 vers 5 V, 1 A | 55 °C (régulateur 3,3 V) | Q301, 70 °C | 34 °C |
| 12 vers 18 V, 1 A | 78 °C (Q306, à l'entrée) | Q304, 109 °C | 43 °C |
| 5 vers 20 V, 0,35 A | 86 °C (Q306, à l'entrée) | Q304, 129 °C | 45 °C |

- Température d'une puce : celle de sa pastille, plus ses pertes fois 80 °C/W, la valeur maximale de la fiche.
- **Dans un boîtier à 40 °C**, ajouter 15 °C : le cas de 5 vers 20 V atteint alors environ 145 °C, tout près de la limite de 150 °C.
- **Courant d'entrée conseillé : 1,5 A en continu**, 1,8 A pendant quelques secondes. De 5 vers 20 V, 1,5 A à l'entrée donnent 0,29 A en sortie et Q304 vers 120 °C ; à 0,26 A, vers 105 °C (estimé à partir des pertes simulées).
- **Calcul refait en version 1.2** : 7 °C de moins sur Q304 et 9 °C de moins sur le régulateur que la 1.1, grâce aux plans de cuivre plus larges. Refait après le changement d'empreinte de la bobine : 1 °C d'écart au plus. Carte de chaleur calculée avec les pertes de la 1.1 ; celles de la 1.2, vérifiées ensuite, sont les mêmes à 12 mW près, soit 1 °C.
- **Résistance des transistors à chaud** (+30 à 50 %) : Q304 perd environ 8 % de plus de 12 vers 18 V, soit quelques degrés. Ses pertes viennent surtout de la commutation.
- **Les shunts du fusible** perdent 0,34 W chacun à 1,85 A, pour 1 W admis.
- **Limite du calcul :** la chaleur des deux processeurs (0,5 W) est étalée sur toute la carte, et celle du régulateur est concentrée sur sa patte de sortie, donc surestimée.
- **Chute dans la masse :** 0,5 mV au plus entre deux points de la carte. Via la plus chargée : 0,64 A.

## Refaire ces calculs

Les scripts qui simulent un circuit se lancent avec le Python de KiCad, les autres avec un Python ordinaire :

```
"C:/Program Files/KiCad/10.0/bin/python.exe" -X utf8 simulation/campagne.py grille ondes limites
python -X utf8 simulation/regulation_g4.py
python -X utf8 simulation/figures.py
```

Les données tracées sont dans `simulation/donnees`. `simulation/pistes.py` mesure les inductances de la carte routée, qui sont les valeurs par défaut de `buckboost.py`.
