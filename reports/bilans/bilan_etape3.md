# BILAN — Étape 3 : Pipeline et modèles de base

1. **Statut** : terminé.

2. **Fichiers créés ou modifiés** :
   - `src/pipeline.py` — prétraitement (ColumnTransformer + pipeline imblearn), listes COLS_B/COLS_NUM/COLS_CAT
   - `src/evaluation.py` — fonctions calculer_metriques() et sauver_confusion()
   - `notebooks/03_modeles_base.ipynb` — notebook complet de l'étape 3
   - `results/03_cv_base.csv` — tableau comparatif des 3 modèles
   - `reports/figures/03_confusion_lr.png` — matrice de confusion LogReg
   - `reports/figures/03_confusion_rf.png` — matrice de confusion RF
   - `reports/figures/03_confusion_xgb.png` — matrice de confusion XGBoost

3. **Chiffres clés** :
   - Sous-échantillon dev : 273 310 lignes (DDoS/DoS 100k chacun, Recon 72 865, Normal 382, Theft 63)
   - S1 dans le pipeline : DDoS et DoS réduits à 50 000 chacun par pli
   - Rééquilibrage : S1 (sous-échantillonnage) + pondération (class_weight balanced)

   | Modèle             | F1 macro | MCC    | Rappel Normal | Rappel Theft | Préc. Normal | Préc. Theft | Temps |
   |--------------------|----------|--------|---------------|--------------|--------------|-------------|-------|
   | LogisticRegression | 0.7382   | 0.9447 | 0.9581        | 0.9524       | 0.6172       | 0.0149      | 44 s  |
   | RandomForest       | 0.8834   | 0.9961 | 0.9791        | 0.8254       | 0.8481       | 0.3741      | 21 s  |
   | XGBoost            | 0.8944   | 0.9960 | 0.9581        | 0.6508       | 0.9556       | 0.4362      | 27 s  |

   - **Verdict H1 : confirmée.** RF et XGBoost battent largement la régression logistique.

4. **Décisions prises et pourquoi** :
   - Sous-échantillon dev utilisé (273k au lieu de 2.9M) pour accélérer la CV — les classes rares gardent toutes leurs lignes
   - XGBoost entraîné avec CV manuelle car cross_val_predict ne passe pas sample_weight
   - OneHotEncoder(min_frequency=50) pour regrouper les catégories rares
   - log1p avant StandardScaler pour compresser les valeurs extrêmes (débits, octets)

5. **Problèmes rencontrés et solutions** :
   - `multi_class` retiré de scikit-learn récent → paramètre supprimé (multinomial par défaut)
   - `n_jobs` deprecated dans LogisticRegression → warning cosmétique ignoré
   - Pipeline imblearn non découpable avec `[:-1]` → CV manuelle pour XGBoost (préprocess → sampler → fit séparés)
   - xgboost pas installé → pip install xgboost (v3.4.1)

6. **À savoir pour l'étape suivante** :
   - On travaille sur le sous-échantillon dev (273k lignes). Le train complet (2.9M) sera utilisé pour le modèle final.
   - RF a le meilleur rappel Theft (0.83), XGBoost la meilleure précision Normal (0.96) et le meilleur F1 macro (0.89).
   - La précision Theft reste faible partout (<0.44) → l'optimisation (étape 4) doit améliorer ça.
   - Le pipeline imblearn fonctionne pour LR et RF. Pour XGBoost, utiliser la CV manuelle avec build_preprocessor().
   - Les fonctions de src/evaluation.py sont prêtes pour les étapes 4 et 5.
   - LabelEncoder nécessaire pour XGBoost (y encodé en entiers 0-4 : DDoS=0, DoS=1, Normal=2, Reconnaissance=3, Theft=4).

**Arborescence du projet :**

sentinelle-iot/
├── models/
├── notebooks/
│ ├── 01_exploration_part2.py
│ ├── 01_exploration.py
│ ├── 02_preparation.ipynb
│ └── 03_modeles_base.ipynb
├── reports/
│ ├── bilans/
│ │ ├── bilan_etape1.md
│ │ ├── bilan_etape2.md
│ │ └── bilan_etape3.md
│ └── figures/
│ ├── 01_classes.png
│ ├── 01_correlations.png
│ ├── 01_histogrammes_log.png
│ ├── 03_confusion_lr.png
│ ├── 03_confusion_rf.png
│ └── 03_confusion_xgb.png
├── requirements.txt
├── results/
│ ├── 02_preuve_fuite.csv
│ └── 03_cv_base.csv
└── src/
├── evaluation.py
├── features.py
└── pipeline.py
