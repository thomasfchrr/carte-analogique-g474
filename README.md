# Carte analogique STM32G474

> **Mon premier PCB, un projet d'étude.** La carte n'a pas été fabriquée : tous les chiffres viennent de calculs et de simulations. Je la ferai peut-être fabriquer un jour, et ce dépôt sera alors mis à jour avec les mesures réelles.

Une carte pour apprendre en touchant à tout : un convertisseur buck-boost à 4 transistors piloté directement par un microcontrôleur, des mesures analogiques, de l'audio, de l'USB et une sonde de débogage intégrée. Une bonne première expérience, du cahier des charges au dossier de fabrication, en passant par la théorie, la simulation et le routage.

![Carte](docs/images/vue3d_oblique.png)

**À lire en premier : [le rapport, 5 pages](docs/rapport/rapport.pdf).**

| | |
|---|---|
| Convertisseur | 3,3 à 20 V vers 1,8 à 20 V, 1 A au plus. Rendement simulé : 84 à 92 % à partir de 9 V et 0,75 A, 75 à 86 % avec 5 V en entrée |
| Microcontrôleur | STM32G474 à 170 MHz, sans contrôleur de puissance dédié |
| Carte | 100 x 74 mm, 4 couches : signaux, masse, puissance, signaux. 235 composants |
| Prix | **25,98 €** les cinq circuits dont deux montés, chez JLCPCB, hors livraison et taxes |
| État | version 1.2 : 0 erreur électrique, 0 erreur de règle. Programme pas encore écrit |

## La démarche

1. **Calculer** : rapports cycliques, ondulation, courant de crête, pertes.
2. **Simuler** : rendement, régulation, protections, température, avec des modèles calés sur les fiches des fabricants.
3. **Corriger** : la simulation a trouvé trois vrais défauts avant toute fabrication.
4. **Placer et router** : boucles de puissance courtes, masse entière, mesures loin du découpage.
5. **Chiffrer** : un vrai devis, et des choix faits pour le réduire.

| Défaut trouvé en simulation | Correction | Effet |
|---|---|---|
| Boucle de commutation trop longue | 100 nF collés à chaque bras | 5 vers 20 V : rendement de 24 à 83 % |
| Transistors du haut qui s'emballent à chaud | 0 Ω à la place d'un condensateur de liaison | Température stable, même avec les pires transistors, dans un air à 25 °C |
| Fusible trop lent sur un court-circuit | Deux alarmes matérielles du microcontrôleur | Pointe de 53 à 7 A |

![Rendement](docs/figures/rendement.png)

## Réduire le coût

- **La récupération d'abord.** Les deux microcontrôleurs, la mémoire flash, le régulateur, les prises USB, les shunts, les gros condensateurs, la bobine, l'écran et le micro étaient déjà dans mes tiroirs. Rien que pour les puces, les prises et la bobine, cela évite **environ 50 € pour deux cartes**. Je peux les souder moi-même, avec une plaque de refusion et un fer.
- **Aucune pièce montée en usine n'ajoute de frais fixes** : des transistors courants remplacent les drivers et l'ampli audio intégrés.
- **Perçages de 0,3 mm au moins** : dix vias plus fins faisaient passer les cinq circuits nus de 7,48 à 42,81 €.

## Pour aller plus loin

| Sujet | Document |
|---|---|
| Schéma | [PDF, 10 pages](docs/schema.pdf) |
| Raisons de chaque choix | [Conception](docs/conception.md), [composants](docs/composants.md), [2 ou 4 couches ?](docs/couches.md) |
| Courbes, tableaux, hypothèses | [Simulations](docs/simulations.md) |
| Devis et fichiers à envoyer | [Fabrication](docs/fabrication.md) |
| Premiers essais, à l'oscilloscope | [Utilisation](docs/utilisation.md) |
| Règles du futur programme | [Firmware](docs/firmware.md) |
| Historique | [Cahier des charges](docs/cahier-des-charges.md), [journal](docs/journal.md), [dossier de revue](docs/revue/revue_complete.pdf) |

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

## Licence

[MIT](LICENSE) : réutilisation libre, en gardant la mention de l'auteur. Les empreintes et modèles 3D des composants LCSC (fichiers `C` suivis d'un numéro) viennent de leur catalogue et restent soumis à leurs propres conditions.
