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
