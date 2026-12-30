# Carte analogique STM32G474

Une carte pour jouer avec l'analogique et la puissance : un convertisseur buck-boost à 4 transistors piloté directement par un microcontrôleur, un micro, un haut-parleur, un générateur de signaux, des entrées de mesure et une sonde de débogage intégrée.

![Carte](docs/images/vue3d_oblique.png)

**Mon premier projet sur GitHub.** J'y investis quelques euros pour avoir une vraie carte à montrer. C'est l'occasion de toucher à tout : analogique, numérique, puissance, audio, USB, puis de tester et valider le résultat à l'oscilloscope.

**État : version 1.2, prête à relire, jamais fabriquée.** Tous les chiffres viennent de simulations. Le programme n'est pas écrit.

| | |
|---|---|
| Convertisseur | 3,3 à 20 V vers 1,8 à 20 V, 1 A au plus. Rendement simulé de borne à borne : 84 à 92 % à partir de 9 V et 0,75 A, 76 à 87 % avec 5 V en entrée |
| Cerveau | STM32G474VET6 à 170 MHz |
| Débogage | sonde DAPLink et port série par USB-C, comme sur une Nucleo |
| Carte | 100 x 74 mm, 4 couches : signaux, masse, puissance, signaux |
| Prix | **25,98 €** les cinq circuits dont deux montés, chez JLCPCB, hors livraison et taxes |

## Pourquoi ces composants

**Le stock d'abord.** Les deux microcontrôleurs, la flash, le régulateur, les prises USB, les shunts, les gros condensateurs et la bobine étaient déjà dans mes tiroirs, certains récupérés sur de vieilles cartes. Partir de ce qu'on possède est un choix d'ingénierie : la carte coûte moins cher, sans rien perdre du cahier des charges.

- Puces et prises du stock : environ **19,50 $ évités par carte**, au prix du catalogue JLCPCB.
- Bobine de récupération : **4,15 € de moins** pour cinq cartes montées.
- Le reste vient des pièces sans frais de JLCPCB.

[Le détail des prix](docs/fabrication.md#prix-du-montage) et [la raison de chaque pièce](docs/composants.md).

![Rendement](docs/figures/rendement.png)

## Par où commencer

| Tu veux | Lis |
|---|---|
| Savoir ce que la carte doit faire | [Cahier des charges](docs/cahier-des-charges.md) |
| Comprendre pourquoi elle est faite ainsi | [Choix de conception](docs/conception.md) |
| Connaître le rôle et la raison de chaque pièce | [Composants](docs/composants.md) |
| Voir les courbes et les tableaux | [Simulations](docs/simulations.md) |
| Tout lire dans un seul document | [Rapport PDF](docs/rapport/rapport.pdf), sources LaTeX dans le même dossier |
| Savoir pourquoi 4 couches et pas 2 | [2 ou 4 couches ?](docs/couches.md) |
| La fabriquer | [Fabrication](docs/fabrication.md) |
| L'allumer sans rien casser | [Utilisation](docs/utilisation.md) |
| Écrire le programme | [Firmware](docs/firmware.md) |
| Relire le schéma et la carte page par page | [Dossier de revue PDF](docs/revue/revue_complete.pdf) |
| Suivre ce qui a changé à chaque passe | [Journal](docs/journal.md) |

Le schéma existe aussi en [PDF](docs/schema.pdf).

## Validation prévue à l'oscilloscope

Oscilloscope 4 voies, tests automatisés autant que possible. Chaque signal utile a son point de test :

| À vérifier | Où |
|---|---|
| Fronts et pics de découpage | SWA, SWB, avec la masse voisine |
| Courant de bobine | IL |
| Tensions d'entrée et de sortie, ondulation | VIN, VOUT |
| Synchronisation des mesures avec le programme | SYNC1, SYNC2 |
| Alimentations | +5V, +3V3, VREF |

La première mise sous tension est décrite pas à pas dans [Utilisation](docs/utilisation.md).

## Dossiers

| Dossier | Contenu |
|---|---|
| `kicad` | Projet KiCad 10 : schéma, carte, empreintes, modèles 3D |
| `firmware/g474` | Projet CubeMX du G474 |
| `fabrication` | Fichiers à envoyer à JLCPCB |
| `outils` | Scripts qui génèrent le schéma, la carte et la nomenclature |
| `docs/revue` | PDF de relecture : schéma, couches, vues 3D, chaleur |
| `simulation` | Simulations, données et courbes |
| `docs` | Documentation |

**Attention :** le schéma est généré par `outils/schema.py`, une retouche dans KiCad serait perdue. La carte 1.2, elle, a été placée et routée en grande partie à la main : **`kicad/carte_analogique.kicad_pcb` fait foi**. Ne pas relancer `carte.sh` ni `installe.sh`, qui la remplaceraient.

```
bash outils/erc.sh          # schéma, puis contrôle électrique
bash outils/drc.sh          # contrôle de la carte
bash outils/images.sh       # refait les images de la documentation
bash outils/revue.sh        # refait le dossier de revue PDF
bash outils/fabrication.sh  # fichiers pour JLCPCB
```

**Il faut :** Windows, KiCad 10.0 dans son dossier habituel, Git Bash, et Python avec `numpy` et `matplotlib`. Cela suffit pour le schéma, les contrôles et presque toutes les simulations, vérifié depuis une copie neuve du dépôt. Le routage, les températures, les fichiers JLCPCB et CubeMX utilisent en plus des outils installés sur ce PC : [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools), KiPI, la commande `pcb` et STM32CubeMX.
