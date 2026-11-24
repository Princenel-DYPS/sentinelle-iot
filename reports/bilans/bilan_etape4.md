# BILAN — Étape 4 : Rééquilibrage, réglages, modèle en deux étapes, seuil

## 1. Statut
Terminé.

## 2. Fichiers créés ou modifiés
- `src/hierarchique.py` — classifieur en deux étapes (binaire + multi-classe), compatible fit/predict/predict_proba
- `notebooks/04_optimisation.ipynb` — notebook complet de l'étape 4
- `results/04_equilibrage.csv` — comparaison des 4 stratégies de rééquilibrage (S0, S1, S2, S3)
- `results/04_meilleurs_params.json` — hyperparamètres optimisés des 3 algorithmes + config finale
- `results/04_hierarchique.csv` — comparaison flat vs hiérarchique (avec et sans seuil)
- `reports/figures/04_confusion_flat.png` — matrice de confusion RF flat optimisé
- `reports/figures/04_confusion_hier.png` — matrice de confusion RF hiérarchique seuil=0.79
- `reports/figures/04_seuil_binaire.png` — courbe rappel/fausses alertes pour le choix du seuil

## 3. Chiffres clés

### Comparaison des rééquilibrages (RF, CV 5 plis)
| Stratégie  | F1 macro | Rappel Normal | Rappel Theft | Préc. Normal | Préc. Theft |
|------------|----------|---------------|--------------|--------------|-------------|
| S0_poids   | 0.8834   | 0.9791        | 0.8254       | 0.8462       | 0.3741      |
| S1_under   | 0.8834   | 0.9791        | 0.8254       | 0.8481       | 0.3741      |
| S2_smote   | 0.9039   | 0.9764        | 0.8730       | 0.9120       | 0.4365      |
| S3_combine | 0.9068   | 0.9764        | 0.8889       | 0.9142       | 0.4480      |

**Gagnant : S3** (sous-échantillonnage DDoS/DoS à 50k + SMOTE Normal/Theft à 5k).

### Hyperparamètres optimisés (RandomizedSearch, 20 essais, 3 plis)
| Algorithme         | F1 macro CV | Meilleurs paramètres                                                              |
|--------------------|-------------|-----------------------------------------------------------------------------------|
| Random Forest      | 0.9155      | n_estimators=200, max_depth=35, min_samples_leaf=1, min_samples_split=2, max_features=sqrt |
| XGBoost            | 0.8943      | n_estimators=500, max_depth=8, lr=0.1, subsample=1.0, colsample=1.0, min_child_weight=3   |
| LogisticRegression | 0.7560      | C=100.0                                                                           |

**Gagnant : Random Forest.**

### Comparaison flat vs hiérarchique (RF optimisé + S3, CV 5 plis)
| Modèle                   | F1 macro | Rappel Normal | Rappel Theft | Préc. Normal | Préc. Theft |
|--------------------------|----------|---------------|--------------|--------------|-------------|
| 1 étape (flat)           | 0.9087   | 0.9660        | 0.7302       | 0.9584       | 0.4894      |
| 2 étapes (seuil=0.79)   | 0.7596   | 1.0000        | 0.7460       | 0.1273       | 0.4947      |

### Seuil d'alerte (étape 1 binaire)
- Seuil optimal : **0.79**
- Rappel attaque : 0.9904 (≥ 99% ✓)
- Taux de fausses alertes : 0.0000
- Fixé sur la validation croisée, **sans regarder le test**.

## 4. Décisions prises et pourquoi
- **S3 retenu** : meilleur F1 macro (0.907) et meilleur rappel Theft (0.889) parmi les 4 stratégies.
- **Random Forest retenu** : bat XGBoost (0.916 vs 0.894) et LR (0.756) après optimisation.
- **Modèle flat retenu** : le hiérarchique améliore le rappel des rares mais effondre la précision Normal (0.127), ce qui fait chuter le F1 macro à 0.760.
- **Seuil 0.79 noté** : utile pour un filtrage binaire en déploiement, mais le modèle principal reste le flat 5 classes.

## 5. Problèmes rencontrés et solutions
- `y` en format pyarrow (via parquet) → `to_numpy(dtype=str)` pour compatibilité scikit-learn.
- Pipeline imblearn imbriqué interdit (S3 = under + SMOTE) → CV manuelle pli par pli.
- Précision Normal catastrophique avec le hiérarchique (seuil=0.5 puis 0.79) → le flat est meilleur globalement.

## 6. À savoir pour l'étape suivante
- Configuration finale : **RF flat + S3 + params optimisés** (n_estimators=200, max_depth=35, min_samples_leaf=1, min_samples_split=2, max_features=sqrt).
- Entraîner le modèle final sur **tout le train (2.9M lignes)** avec S3 et évaluer sur le test **une seule fois**.
- Le seuil 0.79 pourra servir pour l'analyse SHAP de l'étape 6 (filtrage binaire).
- La CV manuelle est nécessaire pour S3 (ne pas utiliser cross_val_predict avec un pipeline imbriqué).
- H1 confirmée (étape 3), H3 partiellement confirmée : le 2 étapes aide le rappel mais dégrade le F1 global.

**Arborescence mise à jour :**
sentinelle-iot/
├── models/
├── notebooks/
│ ├── 01_exploration_part2.py
│ ├── 01_exploration.py
│ ├── 02_preparation.ipynb
│ ├── 03_modeles_base.ipynb
│ └── 04_optimisation.ipynb
├── reports/
│ ├── bilans/
│ │ ├── bilan_etape1.md
│ │ ├── bilan_etape2.md
│ │ ├── bilan_etape3.md
│ │ └── bilan_etape4.md
│ └── figures/
│ ├── 01_classes.png
│ ├── 01_correlations.png
│ ├── 01_histogrammes_log.png
│ ├── 03_confusion_lr.png
│ ├── 03_confusion_rf.png
│ ├── 03_confusion_xgb.png
│ ├── 04_confusion_flat.png
│ ├── 04_confusion_hier.png
│ └── 04_seuil_binaire.png
├── requirements.txt
├── results/
│ ├── 02_preuve_fuite.csv
│ ├── 03_cv_base.csv
│ ├── 04_equilibrage.csv
│ ├── 04_hierarchique.csv
│ └── 04_meilleurs_params.json
└── src/
├── evaluation.py
├── features.py
├── hierarchique.py
└── pipeline.py
