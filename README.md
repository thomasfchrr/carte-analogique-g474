# Carte analogique STM32G474

Une carte pour jouer avec l'analogique et la puissance : un convertisseur buck-boost à 4 transistors piloté directement par un microcontrôleur, un micro, un haut-parleur, un générateur de signaux, des entrées de mesure et une sonde de débogage intégrée.

![Carte](docs/images/vue3d_oblique.png)

**État : prêt à relire, jamais fabriqué.** Tous les chiffres viennent de simulations. Le firmware n'est pas écrit.

| | |
|---|---|
| Convertisseur | 3,3 à 20 V vers 1,8 à 20 V, 1 A au plus. Rendement simulé de borne à borne : 84 à 92 % à partir de 9 V et 0,75 A, 76 à 87 % avec 5 V en entrée |
| Cerveau | STM32G474VET6 à 170 MHz |
| Débogage | sonde DAPLink et port série par USB-C, comme sur une Nucleo |
| Carte | 100 x 64 mm, 4 couches. Hors livraison : 7,52 € les cinq nues, 29,45 € avec deux montées, 40,91 € avec cinq montées |
| Pièces | une seule référence avec frais chez JLCPCB, la bobine |

![Rendement](docs/figures/rendement.png)

## Par où commencer

| Tu veux | Lis |
|---|---|
| Savoir ce que la carte doit faire | [Cahier des charges](docs/cahier-des-charges.md) |
| Comprendre pourquoi elle est faite ainsi | [Choix de conception](docs/conception.md) |
| Connaître le rôle et la raison de chaque pièce | [Composants](docs/composants.md) |
| Voir les courbes et les tableaux | [Simulations](docs/simulations.md) |
| Tout lire dans un seul document (version 1.1) | [Rapport PDF](docs/rapport/rapport.pdf), sources LaTeX dans le même dossier |
| Savoir pourquoi 4 couches et pas 2 | [2 ou 4 couches ?](docs/couches.md) |
| La fabriquer | [Fabrication](docs/fabrication.md) |
| L'allumer sans rien casser | [Utilisation](docs/utilisation.md) |
| Écrire le programme | [Firmware](docs/firmware.md) |
| Suivre ce qui a changé à chaque passe | [Journal](docs/journal.md) |

Le schéma existe aussi en [PDF](docs/schema.pdf).

## Dossiers

| Dossier | Contenu |
|---|---|
| `kicad` | Projet KiCad 10 : schéma, carte, empreintes, modèles 3D |
| `firmware/g474` | Projet CubeMX du G474 |
| `fabrication` | Fichiers à envoyer à JLCPCB |
| `outils` | Scripts qui génèrent le schéma, la carte et la nomenclature |
| `simulation` | Simulations, données et courbes |
| `docs` | Documentation |

**Attention :** le schéma et la carte sont générés par `outils`. Une retouche faite dans KiCad est perdue si on relance les scripts : il faut la reporter dedans.

```
bash outils/erc.sh          # schéma, puis contrôle électrique
bash outils/carte.sh sans   # placement et cuivre, sans routage
bash outils/route_krt.sh    # routage, environ 10 minutes
bash outils/installe.sh     # installe la carte routée et contrôle
bash outils/images.sh       # refait les images de la documentation
bash outils/fabrication.sh  # fichiers pour JLCPCB
```

**Il faut :** Windows, KiCad 10.0 dans son dossier habituel, Git Bash, et Python avec `numpy` et `matplotlib`. Cela suffit pour le schéma, les contrôles et presque toutes les simulations, vérifié depuis une copie neuve du dépôt. Le routage, les températures, les fichiers JLCPCB et CubeMX utilisent en plus des outils installés sur ce PC : [KiCadRoutingTools](https://github.com/drandyhaas/KiCadRoutingTools), KiPI, la commande `pcb` et STM32CubeMX.
