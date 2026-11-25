# Sentinelle IoT — Détection d'intrusions réseau explicable pour l'IoT

> Projet réalisé par **Princenel Djomo** dans le cadre du cours
> *Introduction à l'intelligence artificielle* — Collège La Cité, Ottawa (2026).

## Le problème

Les objets connectés (IoT) sont vulnérables aux cyberattaques. Un système
de détection d'intrusions réseau (NIDS) doit pouvoir, à partir des seules
statistiques d'un flux réseau :
1. Dire si le flux est **normal ou une attaque**.
2. Identifier le **type d'attaque** (DDoS, DoS, Reconnaissance, Theft).
3. **Expliquer pourquoi** il a déclenché l'alerte.

## Les données

**BoT-IoT** (UNSW Canberra, 2018) — Koroniotis et al., 2019.
- Dossier utilisé : `5% > All features` (4 fichiers CSV, ~3,67 M lignes, 46 colonnes).
- Téléchargement : [IEEE Dataport](https://ieee-dataport.org/documents/bot-iot-dataset)
  ou [UNSW Research](https://research.unsw.edu.au/projects/bot-iot-dataset).
- **Les données ne sont pas incluses dans ce dépôt.** Placez les 4 CSV dans `data/raw/`.

| Classe         | Lignes    | %       |
|----------------|-----------|---------|
| DDoS           | 1 926 624 | 52,5 %  |
| DoS            | 1 650 260 | 45,0 %  |
| Reconnaissance |    91 082 |  2,5 %  |
| Normal         |       477 |  0,01 % |
| Theft          |        79 |  0,002 %|

## La méthode

### Ce qui rend cette approche originale
1. **Audit anti-triche** : expériences A/B/C prouvant que les scores « parfaits »
   publiés viennent de colonnes qui permettent de tricher (IP, horodatage).
2. **Nouveaux attributs** calculables sur un seul flux (asymétrie, débit, etc.).
3. **Modèle en deux étapes** comparé au modèle classique en une étape.
4. **Seuil d'alerte ajusté** et précision recalculée pour un réseau réaliste.
5. **Explications SHAP** pour chaque alerte.

### Algorithmes (ML classique uniquement)
- **Random Forest** (modèle principal)
- **XGBoost** (concurrent)
- **Régression logistique** (référence)
- **Hiérarchique** : RF binaire (normal/attaque) + RF multi-classe (type d'attaque)

### Pipeline
`log1p + StandardScaler` (numériques) + `OneHotEncoder` (catégorielles),
rééquilibrage S3 (sous-échantillonnage + SMOTE), 26 colonnes en expérience B.

## Résultats

### Hypothèse H2 — Audit anti-triche (ablation A/B/C)
| Expérience          | Colonnes | F1 macro |
|---------------------|----------|----------|
| A (avec fuite)      | 51       | **1.000**|
| B (flux seulement)  | 26       | 0.913    |
| C (B + agrégés)     | 40       | 0.991    |

### Évaluation finale sur le test
| Modèle           | F1 macro | Rappel Normal | Rappel Theft | TFA   |
|------------------|----------|---------------|--------------|-------|
| Random Forest    | **0.891**| 0.916         | 0.750        | 0.053 |
| XGBoost          | 0.889    | 0.933         | 0.688        | 0.044 |
| Rég. logistique  | 0.740    | 0.916         | 0.375        | 0.040 |
| Hiérarchique     | 0.736    | 1.000         | 0.750        | 0.011 |

### Précision en réseau réaliste
| Modèle        | p = 1 %  | p = 0,1 % |
|---------------|----------|-----------|
| RF flat       | 16 %     | 1,8 %     |
| Hiérarchique  | **49 %** | 8,4 %     |

### Explications SHAP — Top 5 attributs globaux
| Rang | Attribut            | |SHAP| moyen |
|------|---------------------|-------------|
| 1    | dur (durée)         | 1.343       |
| 2    | dport_cat_web       | 1.296       |
| 3    | asymétrie_paquets   | 0.820       |
| 4    | sum                 | 0.575       |
| 5    | octets_par_paquet   | 0.522       |

### Verdicts
| Hypothèse | Verdict | Résumé |
|-----------|---------|--------|
| H1 | Confirmée | RF (0.891) et XGB (0.889) >> LR (0.740) |
| H2 | Confirmée | A = 1.000 vs B = 0.913 — les colonnes de fuite gonflent les scores |
| H3 | Partielle | Hiérarchique : TFA 5x plus bas, mais F1 macro plus faible |
| H4 | Confirmée | Attributs logiques (durée, port, asymétrie), aucune fuite |

## Figures

| Figure | Description |
|--------|-------------|
| `reports/figures/06_importance_globale.png` | Top 10 attributs par classe |
| `reports/figures/06_beeswarm_ddos.png` | Beeswarm SHAP — DDoS |
| `reports/figures/06_beeswarm_reconnaissance.png` | Beeswarm SHAP — Reconnaissance |
| `reports/figures/06_beeswarm_theft.png` | Beeswarm SHAP — Theft |
| `reports/figures/06_waterfall_ddos.png` | Explication d'une alerte DDoS |
| `reports/figures/06_waterfall_reconnaissance.png` | Explication d'une alerte Reconnaissance |
| `reports/figures/06_waterfall_theft.png` | Explication d'une alerte Theft |
| `reports/figures/05_confusion_*.png` | Matrices de confusion des 4 modèles |

## Structure du projet

```
sentinelle-iot/
├── data/
│   ├── raw/              # 4 CSV BoT-IoT (non inclus)
│   └── processed/        # Parquet nettoyés
├── models/               # Modèles .joblib (non inclus)
├── notebooks/
│   ├── 01_exploration.py
│   ├── 02_preparation.ipynb
│   ├── 03_modeles_base.ipynb
│   ├── 04_optimisation.ipynb
│   ├── 05_evaluation_finale.ipynb
│   └── 06_shap.ipynb
├── reports/
│   ├── bilans/           # Bilans de chaque étape
│   └── figures/          # Graphiques générés
├── results/              # Tableaux CSV des résultats
├── src/
│   ├── evaluation.py     # Métriques et matrices de confusion
│   ├── features.py       # Colonnes, attributs, catégories de ports
│   ├── hierarchique.py   # Classifieur en deux étapes
│   └── pipeline.py       # Préprocesseur et pipeline ML
├── .gitignore
├── README.md
└── requirements.txt
```

## Comment exécuter

```bash
# 1. Cloner le dépôt
git clone https://github.com/Princenel-DYPS/sentinelle-iot.git
cd sentinelle-iot

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Télécharger les données BoT-IoT (5%, All features)
#    Placer les 4 fichiers CSV dans data/raw/

# 4. Exécuter les notebooks dans l'ordre
#    01 → 02 → 03 → 04 → 05 → 06
```

## Références

- Koroniotis, N., Moustafa, N., Sitnikova, E., & Turnbull, B. (2019).
  *Towards the development of realistic botnet dataset in the Internet
  of Things for network forensic analytics: Bot-IoT dataset.*
  Future Generation Computer Systems, 100, 779-796.
- Lundberg, S. M., & Lee, S.-I. (2017). *A unified approach to
  interpreting model predictions.* NeurIPS 2017.

## Licence

Projet académique — Collège La Cité, Ottawa.
