# Journal des passes

Chaque passe reprend tout : composants, placement, routage, puis contrôles et simulations.

## Passe 1, version 0.5 (30/12/2026, 0 h 15)

**Méthode :** chaque puce relue avec sa fiche, deux relectures indépendantes du schéma, essai complet en 2 couches.

### Ce qui a changé

| Changement | Raison | Effet |
|---|---|---|
| 100 nF collés entre les transistors de chaque bras (C345, C346) | La commutation traversait le shunt et une longue boucle | 5 vers 20 V : de 24 à 83 %. Pointes : de 22,3 à 21,7 V |
| C303 : 4,7 nF vers 1 nF | Avec une broche du G474 au plus faible, Q302 s'ouvrait trop lentement | Pire cas : de 57 à 83 % |
| Mesure de courant de PA3 vers PC5 | PA3, tirée à la masse, pouvait bloquer la programmation par USB | BOOT utilisable |
| Écrêteurs SMAJ22A vers SMAJ20A | Écrêtage plus bas, toujours inactif à 20 V | 32 V au lieu de 35 V sur une forte surtension |
| Sorties GEN : 100 Ω vers 2 x 1 kΩ | 20 V branchés par erreur détruisaient l'ampli | 8 mA, supportés |
| 10 kΩ sur la sortie | Elle restait chargée 20 s après l'arrêt | Environ 5 s |
| Condensateurs du 5 V : 32 µF vers 11 µF | La norme USB en admet 10 au branchement | Appel de courant réduit |
| Condensateurs du 3,3 V revus | Le LD39050 demande 1 à 22 µF au total | Régulateur dans sa plage |
| 100 nF sur USER, 1 µF sur VDDA du F103 | Rebonds ; recommandation ST | Un seul front par appui |
| Pont 10 k / 15 k vers PD15 | Le G474 ne savait pas si son câble USB est branché | Détection possible |
| Trous de vias : 0,3 mm au moins | 10 vias de 0,2 mm sur 413 coûtaient **35 €** | Carte nue : de 42,81 à 7,48 € les cinq |

### Ce qui a été essayé puis rejeté

- **MMBT2222A et MMBT2907A** à la place des SS8050 et SS8550, pour leur tension plus élevée : trop lents, conduction croisée de 18 vers 20 V.
- **2 couches** : faisable, écarté pour les mesures. Voir [couches.md](couches.md).

### Contrôles

| Contrôle | Résultat |
|---|---|
| Règles électriques (ERC), règles de dessin (DRC), liaisons ouvertes | 0, 0 et 0 |
| Plan de masse | 5592 mm² d'un seul tenant |
| Pistes sensibles avec un plan en face | 96 % |
| Vias | 444, tous percés à 0,3 mm |
| Boucles rapides des bras | 12 et 11 mm |

### Défauts trouvés, à corriger en passe 2

- La mesure de courant longe une commande de grille à 0,4 mm.
- Les résistances d'entrée de l'ampli de courant sont côté shunt : 50 mm de piste sensible derrière elles.
- Le poussoir de l'encodeur garde des rebonds avec 10 nF.

## Passe 2, version 0.6 (30/12/2026, 1 h)

**Méthode :** corriger les défauts de la passe 1, puis rejouer les pires transistors et les pires broches du G474.

### Ce qui a changé

| Changement | Raison | Effet |
|---|---|---|
| Mesure du shunt à 4 fils | Le cuivre entre le shunt et l'ampli ajoutait son erreur | La tension est prise sur les pastilles du shunt |
| R351 et R354 au pied du G474 | 50 mm de piste sensible longeaient une commande de grille à 0,4 mm | Partie sensible : 17 mm, à plus de 1 mm de toute grille |
| C303 : 1 nF vers 2,2 nF | Avec un transistor au seuil bas, le découpage rallumait Q302 | Pertes de Q302, 20 vers 5 V : de 0,57 à 0,23 W |
| Temps mort après Q302 : 500 vers 800 ns | Seuil bas et broche faible réunis : Q302 se fermait trop tard | Pertes de Q302 : de 1,26 à 0,32 W |
| Poussoir de l'encodeur : 10 nF vers 100 nF | Rebonds | De 30-44 fronts à 2 par appui |
| 5 points de test retirés | Doublons des connecteurs, longues pistes pour rien | Moins de vias, plan plus continu |
| Point de masse à côté de SWA | Mesurer le découpage demande une masse à moins de 1 cm | Mesure fiable à l'oscilloscope |

### Ce qui a été essayé puis rejeté

- **Lire le courant de force toutes les 5 ou 20 périodes** : le convertisseur change de mode sans arrêt, ondulation jusqu'à 220 mV.
- **Résistance de 22 à 100 Ω pour ralentir Q301** : ses pertes montent plus vite que celles de Q302 ne baissent.
- **4,7 nF sur Q302** : meilleur au seuil bas, mais 57 % de rendement avec une broche faible.

### Contrôles

| Contrôle | Passe 1 | Passe 2 |
|---|---|---|
| ERC, DRC, liaisons ouvertes | 0, 0, 0 | 0, 0, 0 |
| Composants | 234 | 231 |
| Vias, tous à 0,3 mm | 444 | 415 |
| Plan de masse d'un seul tenant | 5592 mm² | 5607 mm² |
| Pistes sensibles avec un plan en face | 96 % | 95 % |
| Inductance des boucles A et B | 5,8 et 4,7 nH | 5,8 et 4,7 nH |
| Transistor le plus chaud, 5 vers 20 V à 0,35 A | non calculé | 121 °C pour 150 °C admis |

### Défauts trouvés, à corriger en passe 3

- 57 mm de pistes lentes (SWD, BOOT0, UART) passent sur la couche de masse.
- Textes de la carte à relire un par un.
- Relecture complète par un contrôleur indépendant.

## Passe 3, version 0.7 (30/12/2026, 1 h 45)

**Méthode :** relecture complète par un contrôleur indépendant, puis lecture de la liste d'erreurs que ST publie sur la puce (ES0430), du programme de démarrage (AN2606) et du manuel de référence (RM0440).

### Ce qui a changé

| Changement | Raison | Effet |
|---|---|---|
| **Commandes des transistors déplacées** de PB12 à PB15 vers PA8, PA9, PC8 et PC9 | PB13 et PB14 perturbent la référence interne quand elles commutent : toutes les mesures auraient bougé au rythme du découpage | Erreur de conception corrigée avant fabrication |
| LED1 et LED2 sur PD10 et PD11, SYNC sur PA10 et PB9 | Places libérées par l'échange | Pistes plus directes |
| **Horloge des ADC : 85 vers 42,5 MHz** | CubeMX choisit 85 MHz par défaut, la fiche en admet 60 | Mesures dans les garanties de la fiche |
| COMP3 comparé au DAC3, relié au défaut 5 | La surtension doit couper sans programme | Réglé dans CubeMX, seuil à 22 V |
| « Dead battery » de l'USB-C interne désactivé | PA9 aurait activé 5,1 kΩ sur PB6 | Broche d'extension libre |
| Goulot de 0,32 mm sur la zone d'entrée supprimé | Tout le courant d'entrée y passait | Zone large et 33 vias |
| Vias de masse au pied des écrêteurs | Une surtension traversait un long chemin de masse | Retour direct |
| Couche de masse interdite aux pistes | 57 mm de pistes la coupaient | Voir les contrôles |
| Textes : 0,8 mm au moins, noms des LED et des prises | Trois noms de LED avaient disparu | Lisibles une fois imprimés |
| Raisons des composants relues une par une | Plusieurs décrivaient un autre rôle | `composants.md` corrigé |

### Ce qui a été recalculé

- **18 vers 20 V** : la simulation restait en mode mixte alors que le firmware prévoit le mode élévateur au-dessus de 1,05. Avec le bon mode, le rendement passe de 89 à 94 %, et le pire transistor de 0,98 à 0,52 W.
- **Précision des mesures**, chiffrée pour la première fois : ± 1,7 % sans étalonnage, ± 0,6 % avec.
- **Températures** avec la carte définitive et le bon mode.

### Trouvé en relisant le premier routage

Une piste de mesure (AIN1) longeait une commande de grille à 0,22 mm et l'horloge du micro à 0,16 mm. Une règle KiCad impose maintenant 0,5 mm entre les mesures et tout ce qui commute : elle a détecté 20 passages trop proches, et le routage a été refait.

### Contrôles

| Contrôle | Passe 2 | Passe 3 |
|---|---|---|
| ERC, DRC, liaisons ouvertes, écarts avec le schéma | 0, 0, 0, 0 | 0, 0, 0, 0 |
| Vias, tous à 0,3 mm | 415 | 440 |
| Pistes sur la couche de masse | 57 mm | 0 mm |
| Plan de masse d'un seul tenant | 5607 mm² | 5616 mm² |
| Pistes sensibles avec un plan en face | 95 % | 97 % |
| Commandes PWM du G474, longueur | non relevée | 11 à 24 mm |
| Inductance des boucles A et B | 5,8 et 4,7 nH | 5,8 et 4,7 nH |
| Transistor le plus chaud, 5 vers 20 V à 0,35 A | 121 °C | 120 °C pour 150 °C admis |

### Défauts trouvés, à corriger ensuite

- Quartz du G474 : une des deux pistes passe par deux vias. En passe 2, elle restait sur le dessus.
- USB du G474 : les deux fils ne se suivent plus et l'un traverse la couche du 3,3 V. Sans effet à 12 Mbit/s, mais améliorable.
- Piste VBUS_USR rétrécie à 0,15 mm sur 2,5 mm.

## Passe 4, version 0.8 (30/12/2026, 3 h)

Deux relectures indépendantes : la carte 0.7, puis la documentation comparée au schéma et aux documents ST. Aucun défaut bloquant.

### Carte

| Changement | Pourquoi |
|---|---|
| 5 V posé à la main en 0,6 mm, vias doublés | L'autorouteur l'avait rétréci à 0,15 mm par endroits |
| Mesures et signaux rapides interdits sur la couche du 3,3 V | L'entrée de l'ampli de courant croisait l'horloge du micro et une PWM, sans plan entre les deux |
| Quartz et USB du G474 posés à la main | Deux vias sur le quartz, et une paire USB qui ne se suivait plus |
| Un via de masse au pied de U102, U201 et U601 | Masse à 3 à 8 mm |
| R311 : 10 kΩ vers 4,7 kΩ | En mode BOOT, le G474 tirait la grille de Q304 jusqu'à 0,9 V, au-dessus du seuil le plus bas |

### Réglages

- **Horloge des ADC : asynchrone à 42,5 MHz.** La version 0.7 utilisait l'horloge synchrone divisée par 4. Le même document ST y ajoute une condition que 200 kHz ne respecte pas : le déclencheur doit tomber sur un multiple de 4 cycles.

### Étudié et gardé

- **10 Ω sur les grilles du bas.** La crête de 66 mA dépasse les 20 mA de la fiche, donnés sans durée. Quatre résistances comparées : descendre à 20 mA fait tomber le 20 vers 5 V de 87 à 61 % ([tableau](simulations.md#résistance-de-grille-des-transistors-du-bas)).
- **Interdire tous les signaux sur la couche du 3,3 V** : essayé, neuf liaisons ouvertes.

### Documentation

- Ajoutés : programmation des deux processeurs, fichiers à envoyer à JLCPCB, trois risques d'utilisation (signal sur une carte éteinte, pince de masse, batterie en sortie).
- Corrigés : 600 Ω attribué à tort à ST, 10 mA et non 8 sur une sortie GEN, alarme de courant notée « à écrire ».

### Outils ajoutés

- `goulots.py` : pistes d'alimentation trop fines. `bouts_morts.py` : bouts de piste sans issue. `fabrication.sh` : fichiers pour JLCPCB, refusés si la carte a une erreur.

### Contrôles

| Contrôle | Passe 3 | Passe 4 |
|---|---|---|
| ERC, DRC, liaisons ouvertes, écarts avec le schéma | 0, 0, 0, 0 | 0, 0, 0, 0 |
| Passages trop fins du 5 V | 25 | 2, à 0,37 mm |
| Croisements entre une mesure et un signal rapide | 3 | 0 |
| Quartz du G474 | 10 mm, 2 vias | 6 mm, 0 via |
| USB du G474 | 36 et 25 mm | 23 et 26 mm |
| Vias, tous à 0,3 mm | 440 | 496 |
| Commande la plus longue vers le convertisseur | 24 mm | 58 mm (BB1_HIB) |
| Régulateur 3,3 V, température calculée | 72 °C | 64 °C |
| Transistor le plus chaud, 5 vers 20 V à 0,35 A | 120 °C | 121 °C pour 150 °C admis |

### Reste à améliorer

- BB1_HIB fait un détour de 58 mm. Sans effet sur le fonctionnement : c'est une commande logique, et elle reste à plus de 0,5 mm des mesures.

## Passe 5, version 0.9 (30/12/2026, 4 h 15)

Deux relectures indépendantes de la version 0.8. La fabrication est jugée bonne. Les simulations, non : elles oubliaient le circuit d'entrée.

### Ce que la relecture a trouvé

| Reproche | Vrai ? | Suite |
|---|---|---|
| Le rendement ne comptait ni le fusible ni la protection contre l'inversion (0,3 Ω) | **Oui** | Circuit d'entrée ajouté à la simulation, tout recalculé |
| Le courant d'entrée réel dépassait donc la limite annoncée | **Oui** | Domaine d'emploi recalculé à 1,8 A réels |
| Trop de condensateurs sur le 3,3 V : 35 µF pour 22 admis | **Oui** | C108 et C503 passent de 10 à 4,7 µF : environ 20 µF utiles |
| Court-circuit en sortie jamais simulé | **Oui** | Nouveau : `simulation/court_circuit.py` |
| En élévateur, rien ne peut couper un court-circuit | Non | Q301 est en série et commandable. L'alarme de l'ADC suffit, mais elle devient obligatoire |
| Rebranchement rapide de l'entrée jamais simulé | **Oui** | Sept cas ajoutés à `fusible.py` |
| Temps mort de 500 ns partout dans la régulation | **Oui** | 800 ns après Q302, et deux cas vers 20 V ajoutés |

### Rendements corrigés

| Conversion | Annoncé en 0.8 | Version 0.9, de borne à borne |
|---|---|---|
| 12 vers 5 V, 1 A | 89 % | 88 % |
| 20 vers 12 V, 1 A | 92 % | 92 % |
| 12 vers 18 V, 0,75 A | 93 % | 90 % |
| 5 vers 12 V, 0,5 A | 89 % | 80 % |
| 5 vers 20 V, 0,35 A | 85 % | 76 % |

La carte n'est pas moins bonne qu'avant : c'est le calcul qui était trop optimiste quand l'entrée tire plus de 1 A.

### Carte

| Changement | Pourquoi |
|---|---|
| Commandes BB1_HIB et BB1_LIB posées à la main | La première faisait un détour de 58 mm : 11 mm maintenant |
| Empreinte de la bobine au format exact de la pièce choisie | L'ancienne venait d'un modèle voisin |
| Via de C104 entre le condensateur et la broche | Le courant passe par le condensateur avant la puce |
| Noms des pièces à 0,8 mm quand la place existe | 0,7 mm est la limite de lisibilité chez JLCPCB |
| 62 bouts de piste sans issue retirés | Restes de l'autorouteur : de petites antennes inutiles |

### Essayé puis écarté

- **Deux routages complets refaits à neuf** : l'un allongeait une commande à 85 mm, l'autre l'ampli audio à 135 mm. Le bon choix était de garder le routage 0.8 et de ne refaire que les liaisons gênantes.
- **Passer l'horloge du micro sur la couche interne** pour gagner 45 mm : interdit par la règle du 3,3 V calme. Elle fait 145 mm, sans conséquence à 3 MHz.

### Contrôles

| Contrôle | Passe 4 | Passe 5 |
|---|---|---|
| ERC, DRC, liaisons ouvertes, écarts avec le schéma | 0, 0, 0, 0 | 0, 0, 0, 0 |
| Commande la plus longue vers le convertisseur | 58 mm | 31 mm |
| Mesures avec un plan de masse en face | 96 % | 99 % |
| Vias, tous à 0,3 mm | 496 | 491 |
| Transistor le plus chaud, 5 vers 20 V à 0,35 A | 121 °C (entrée sous-estimée) | 136 °C pour 150 °C admis |

### Reste à améliorer

- L'alarme de courant de l'ADC n'est pas encore dans le projet CubeMX, alors qu'elle devient la protection principale.

## Passe 6 (30/12/2026, 4 h 30)

La carte ne change pas : cette passe règle ce que la précédente laissait ouvert.

| Changement | Pourquoi |
|---|---|
| Alarme de courant ajoutée au projet CubeMX : ADC1, chien de garde à ± 3 A, événement 1, défaut 1 | Un court-circuit en sortie est coupé à 8 A au lieu de 46, sans attendre le programme |
| Polarité des défauts 1 et 5 écrite dans le projet | Elle n'était que sous-entendue |

CubeMX a relu et gardé les 24 réglages ajoutés. Le code C, lui, n'a pas été généré : la bibliothèque G4 de ST n'est pas sur ce PC.

### Suite de la passe 6 : deux relectures indépendantes

**Carte :** jugée bonne à fabriquer, aucun défaut bloquant. DRC, ERC, parité et 710 broches comparées au schéma : aucun écart.

**Simulations et documents :** un défaut grave, trouvé en même temps par ma propre vérification.

| Reproche | Vérifié ? | Suite |
|---|---|---|
| La simulation du court-circuit supposait un courant parfaitement mesuré. En vrai, le shunt ne voit la bobine qu'un court instant par période | **Oui** | Simulation refaite avec le shunt commun, l'ampli, l'échantillonnage et la conversion, sur 9 points et 3 modes au lieu de 4 points |
| Mesurer au milieu du créneau, comme écrit dans la doc, aurait retardé l'alarme | **Oui** | Mesure placée dans le dernier temps mort, où la diode de Q302 conduit encore : 10 A au pire au lieu de 46 |
| | | Deuxième alarme ajoutée, sur la tension de sortie : 7 A au pire. Aucune pièce en plus |
| Essai à 40 % sans rampe : risque de faire sauter le fusible | Plausible | Rampe de 50 ms demandée dans le mode d'emploi |
| 86 et 333 °C cités sans donnée enregistrée | **Oui** | Balayage refait et enregistré. Il montre aussi que le rebranchement chauffe jusqu'à 95 °C de plus, et non 40 |
| 0,38 A de 5 vers 20 V dans le cahier des charges | **Oui** | 0,34 A |
| 24,4 µF marqués sur le 3,3 V, pour 22 admis | Oui, en valeur marquée | Gardé : environ 20 µF utiles sous 3,3 V, et réduire C205 irait contre la recommandation de ST pour le F103 |

**Déclencheur des alarmes :** il manquait aussi dans le projet CubeMX. Sans lui, les deux ADC n'auraient jamais mesuré, et les alarmes seraient restées muettes sans aucun signe. Il est réglé, avec des rapports cycliques de départ sans danger (Q301 bloqué).

**Liste de pièces :** un défaut trouvé en allant plus loin dans le devis. Les trois boutons sont la même pièce, écrite sur trois lignes (RST, BOOT, USER). JLCPCB décoche une pièce présente deux fois : la carte serait arrivée sans boutons. Il y a maintenant une ligne par référence, 52 lignes pour 193 pièces.

**Schéma :** textes qui se touchaient écartés (feuilles 2, 4 et 6), note sur l'alarme ajoutée (feuille 7), rendement cité mis à jour. Aucune liaison changée : parité avec la carte à 0 écart.

**Devis complet obtenu pour la première fois :** 29,45 € pour 2 cartes montées sur 5, 40,91 € pour 5 montées, hors livraison. Une seule référence avec frais, la bobine. Aperçu de JLCPCB : 193 pièces, 0 écart, orientations contrôlées à l'œil.

## Passe 7 (30/12/2026, 5 h)

Question de départ : qu'est-ce qui n'a jamais été simulé ? Réponse : la sortie sans charge, et les pièces soudées à la main. La carte ne change pas, mais le futur programme, oui.

| Trouvé | Gravité | Correction |
|---|---|---|
| **À vide, la sortie réglée à 5 V montait à 20 V** | Détruit l'appareil branché ensuite | Règle de pause à 1,03 fois la consigne : 5,18 V au plus dans tous les cas simulés à 5 V |
| COMP3 réglé à 22 V fixes ne protégeait pas un appareil en 5 V | Idem | Seuil qui suit la consigne, 1,15 fois. Il vient d'un convertisseur interne : aucune pièce à changer |
| De 5 vers 20 V à 0,3 A, la sortie plafonnait à 19,25 V | Gênant | Q304 autorisé jusqu'à 85 % de la période quand D313 conduit seule |
| Alimentation de laboratoire limitée trop bas : l'entrée reste bloquée près de 0 V | Transistors mal commandés, échauffement | Arrêt sous 2,4 V à l'entrée, puis nouvel essai après 1 s |
| Condensateur de sortie sec ou oublié | La sortie oscille de plus de 1 V | Limite écrite : 47 µF au moins, 0,5 Ω au plus |

**Contrôlé en plus :** charge débranchée ou branchée d'un coup (22 cas sur 22 dans les limites), zéro du courant faux de 0,3 A, retard trois fois plus long que prévu, reprise après une pause au transistor près (aucune pointe, 12 cas), et 21 démarrages dont trois sur une sortie déjà chargée (3,3 % de dépassement au plus).

**Pourquoi c'était passé inaperçu :** toutes les simulations de régulation avaient une charge d'au moins 30 mA. Le modèle traitait aussi mal les diodes à courant nul ; c'est corrigé.

**Mode d'emploi corrigé :** le premier essai sans régulation annonçait 2 V en sortie. À vide, ce sera 2,8 V sous 5 V, 6,8 V sous 12 V et 11,2 V sous 20 V : les temps morts allongent la conduite. De quoi croire à une panne qui n'en est pas une.

## Passe 8, version 1.0 (30/12/2026, 5 h 20)

**Une erreur de brochage trouvée, et la relecture de la passe 7 corrigée.**

| Constat | Gravité | Correction |
|---|---|---|
| L'entrée AIN2 partageait l'ADC2 avec la tension de sortie : jusqu'à 23 % d'erreur sur la sortie, donc une mauvaise régulation ou une coupure à tort | Haute | AIN1 sur PD9 (ADC4), AIN2 sur PB0 (ADC3). Deux fins de piste redessinées, AIN1 raccourcie de 19 mm, aucune pièce ajoutée |
| L'arrêt à 75 % de l'entrée, écrit en passe 7, bloquait la carte quand on baisse l'entrée de 12 à 5 V | Haute | Seuil fixe de 2,4 V, vérifié sur 16 cas |
| COMP3 à 1,15 fois la consigne pouvait couper à tort à 1,8 V | Moyenne | Au moins 0,5 V au-dessus de la consigne |
| « 7 % de creux au plus » et « moins de 5 % avec un zéro faux » : faux à basse tension | Moyenne | Chiffres refaits sur 32 cas : jusqu'à 23 % à 1,8 V |
| Ce creux de 23 % était évitable : boucle de tension trop lente | Moyenne | De 1,5 à 2,2 kHz : 16 % à 1,8 V, 6 % à 5 V au lieu de 11 %. Rien à changer sur la carte |
| Rien ne disait comment repartir après une coupure, ni combien de courant négatif est permis | Moyenne | Deux règles ajoutées |

**Broches écartées :** PB13 et PB14 étaient les plus proches, mais ST signale qu'elles perturbent la référence interne (ES0430, 2.8.1).

**L'autorouteur annonçait des réussites fausses** : vias de 0,15 mm, pistes de 0,09 mm, ou broche non reliée. Les deux bouts de piste ont été dessinés à la main et contrôlés par KiCad : 0 erreur, 491 vias de 0,3 mm, comme avant.

**Relecture indépendante de la version 1.0 : bonne.** Broches, cuivre, gerbers et calculs refaits de son côté. Quatre détails de documentation corrigés. Il manquait une preuve, ajoutée : après une surcharge retirée, la carte repart seule.

**Deux cas d'utilisation ajoutés :** USB débranché alors que 20 V restent à l'entrée (sans danger, vérifié dans la fiche du G474), et fils du haut-parleur en court-circuit (reset, sans casse).

## Passe 9 (30/12/2026, 5 h 40)

La carte ne change pas. Deux questions jamais posées :

| Question | Réponse |
|---|---|
| Le dépôt suffit-il à tout refaire ? | Oui. Depuis une copie neuve de GitHub : schéma régénéré identique, 0 erreur, et cinq jeux de données de simulation retrouvés à la ligne près. Le README dit maintenant ce qu'il faut installer |
| La régulation tient-elle avec des mesures bruitées ? | Oui jusqu'à 20 mV efficaces. **Un défaut trouvé :** une seule mesure fausse sous 2,4 V coupait la sortie quand l'entrée est à 3,3 V. L'arrêt demande 10 mesures de suite |

## Passe 10 (30/12/2026, 5 h 45)

| Question | Réponse |
|---|---|
| Le régulateur 3,3 V suffit-il à tout ? Jamais chiffré jusqu'ici | Oui : 255 mA au pire pour 500 disponibles, et 27 °C d'échauffement. Il reste 240 mA pour l'extension |
| Ses condensateurs sont-ils dans la plage de ST ? | Presque : 24 µF en nominal pour 22 conseillés, environ 20 en réalité. Stable selon la courbe de la fiche. Rien à changer, mais le texte annonçait 22 au plus : corrigé |
| Les deux quartz démarrent-ils à coup sûr ? Jamais calculé | Oui : 0,5 mA/V demandés pour 1,5 admis (G474), et une marge de 42 pour 5 demandés (F103) |

La carte ne change pas : version 1.0 confirmée.

## Passe 11, version 1.1 (30/12/2026, 8 h 45)

**Un vrai défaut trouvé : une carte tirée avec des transistors P à seuil bas pouvait s'emballer à chaud.** Il a été découvert en cherchant à remplacer une diode dont le stock fondait.

| Constat | Gravité | Correction |
|---|---|---|
| Avec le seuil le plus bas de la fiche et une puce chaude, les pertes montaient jusqu'à 4,7 W. Les passes précédentes testaient les seuils extrêmes, mais seulement à 25 °C | Haute | C302 et C304 (100 nF) remplacés par R361 et R362 (0 Ω) |
| La documentation disait que la BAT54WS évitait un rendement de 44 %. C'était vrai d'un ancien montage, plus de celui-ci | Basse | Texte corrigé |
| Stock de BAT54WS divisé par quatre en un jour | Basse | 1N4148WS, déjà sur la carte pour le verrou du fusible |

**Contrôles :** 0 erreur électrique, 0 erreur de règle, 0 écart avec le schéma. Les 2 465 pistes et vias sont identiques à la version 1.0. Rendements, formes d'onde, reprise après pause et tolérances recalculés. Températures non recalculées : à pleine charge, les pertes d'un exemplaire typique ne changent presque pas.

**Relecture indépendante :** carte, schéma, liste de pièces et gerbers bons. Quatre textes corrigés, et un calcul refait : l'équilibre est maintenant cherché transistor par transistor. Résultat : même le pire tirage se stabilise dans un air à 25 °C, à 110 °C au plus.

**Vérifié aussi :** un exemplaire typique se stabilise dans les six conversions les plus dures, même à 40 °C. De 5 vers 20 V avec 1,5 A à l'entrée, Q304 est vers 120 °C : le texte disait 100, corrigé.

**Ce qui reste limité :** le pire tirage dans un air à 40 °C, avec une sortie proche de 18 V. Consigne ajoutée au mode d'emploi.

## Trois analyses de plus (30/12/2026)

La carte ne change pas. Question de départ : quelles analyses manquaient ?

| Analyse | Résultat | Suite |
|---|---|---|
| Marge de stabilité, jamais chiffrée | 55° et 11 dB au moins | C364 à 0,5 Ω au plus ; calcul fini dans la période |
| Pics de tension : calculés avec le routage 0.8, par pas de 2 ns | 21,6 V sur le routage 1.1, par pas de 0,3 ns | Rien |
| Températures de la version 1.1 | 136 °C au pire, comme avant | Rien |
| Bobine de 15 à 26 µH au lieu de 22 | Rendement inchangé | Exiger 3 A de saturation au moins |

## Version 1.2 (30/12/2026, après-midi et soir)

Carte replacée et reroutée, en grande partie à la main. **C'est la première version poussée depuis la 1.1.**

| Changement | Raison | Effet |
|---|---|---|
| Empilage signaux, masse, puissance, signaux | Des signaux passaient sur la couche du 3,3 V | Aucune piste sur les couches intérieures, 507 mm avant |
| G474 tourné, LED, encodeur et AIN1 changés de broche | 34 signaux partaient dos à leur destination | Un tiers de croisements en moins, 415 vias au lieu de 491 |
| Rectangles pleins pour tout le courant fort | Pistes en « doigts » entre les vias | Q304 à 129 °C au lieu de 136 |
| Carte de 100 x 74 mm au lieu de 64 | Pièces trop serrées, texte trop près du bord | Rien à moins de 1 mm du bord, même prix |
| Résistances et découplages en 0402 | Gagner de la place | 82 pièces en 0402, toutes sans frais |
| Références écrites sur la carte | Il en manquait partout | 188 sur 207 |
| Gouttes d'eau sur toute la carte | Jonctions plus solides | |
| USB du G474 en vraie paire | Une ligne faisait un grand détour | 42,0 et 42,4 mm |
| Boutons RST et BOOT écartés, régulateur entre les prises USB, J203 en pastilles | Usage plus simple | |
| Quatrième point de test du convertisseur (TP304) retiré | Doublon de masse | |
| Bobine du stock, empreinte de 12 x 12 mm | Une bobine montée coûterait 4,15 € de plus pour cinq cartes | C110 et C112 décalés |

**Quartz de 8 MHz :** un modèle moins cher existe, écarté. Le gain ne valait pas un changement d'empreinte.

**Prix :** 25,98 € les cinq circuits dont deux montés, hors livraison et taxes. Détail et gain du stock dans [Fabrication](fabrication.md#prix-du-montage).

**Contrôles :** 0 erreur électrique, 0 erreur de règle, 0 liaison ouverte, 0 écart avec le schéma. Températures et pics de tension recalculés sur la carte finale.

**Reste ouvert :** saturation de la bobine inconnue ; 19 petites références sans place sur la carte, lisibles dans KiCad.

## Contrôle des graphiques (31/12/2026)

Les 16 graphiques ont été comparés à leurs données et au texte. La carte n'a pas changé.

| Défaut trouvé | Correction |
|---|---|
| Rendement calculé avec les pistes de la version 0.8 | Refait avec celles de la 1.2 : 2 points d'écart au plus |
| 5 vers 20 V : trois points, et rien pour expliquer l'arrêt à 0,34 A | Douze courants au lieu de six, et la limite du fusible marquée |
| Points placés au courant demandé, jusqu'à 14 % à côté du courant simulé | Placés au courant simulé ; tableaux ramenés au courant de la colonne |
| « 76 à 87 % » avec 5 V en entrée | 75 à 86 % |
| Court-circuit présenté comme le pire des neuf cas | Texte corrigé : le tableau en montre de plus forts |
| Comparaison 2 et 4 couches sans date | Étude de la version 0.4, écrit sur le graphique |
| « La bobine sature vers 5 A » | Saturation inconnue pour la bobine de récupération |

**Non refaits avec les pistes de la 1.2 :** tolérances des transistors, équilibre à chaud et résistance de grille. L'écart sur le rendement est trop faible pour changer leurs conclusions.

**Rapport raccourci :** de 78 à 5 pages. Le détail des calculs et des simulations reste dans `docs`. Cartouches KiCad complétés : projet, rôle de chaque feuille, auteur et état du prototype.
