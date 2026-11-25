# BILAN — Étape 5 : Expériences A/B/C, évaluation finale sur le test

## 1. Statut
Terminé.

## 2. Fichiers créés ou modifiés
- `notebooks/05_evaluation_finale.ipynb` — notebook complet (7 cellules : chargement, colonnes, ablation A/B/C, entraînement final, test, précision réaliste + coût, récapitulatif)
- `models/rf_final.joblib` — Random Forest final (20,3 Mo)
- `models/xgb_final.joblib` — XGBoost final (4,0 Mo)
- `models/lr_final.joblib` — Régression logistique finale
- `models/hier_final.joblib` — Hiérarchique RF final (21,2 Mo)
- `models/preproc_final.joblib` — préprocesseur Pipeline
- `models/label_encoder.joblib` — encodeur des étiquettes
- `results/05_ablation.csv` — comparaison expériences A vs B vs C
- `results/05_test_final.csv` — résultats des 4 modèles sur le test
- `results/05_cout.csv` — taille modèle (Mo) et temps de prédiction
- `results/05_precision_realiste.csv` — précision Bayes à p = 1 % et p = 0,1 %
- `reports/figures/05_confusion_rf.png`, `05_confusion_xgb.png`, `05_confusion_lr.png`, `05_confusion_hier.png`

## 3. Chiffres clés

### Ablation A/B/C (RF + S3, CV 5 plis sur dev ≈ 273 k lignes)
| Expérience | Colonnes | F1 macro |
|------------|----------|----------|
| A (fuite)  | 51       | **1.0000** |
| B (flux)   | 26       | 0.9127   |
| C (B+agrég)| 40       | 0.9911   |

→ **H2 confirmée** : les colonnes de fuite gonflent les scores à 100 %.

### Évaluation finale sur le test (une seule fois, 733 705 lignes)
| Modèle          | F1 macro | Rappel Normal | Rappel Theft | TFA   |
|-----------------|----------|---------------|--------------|-------|
| Random Forest   | **0.891**| 0.916         | 0.750        | 0.053 |
| XGBoost         | 0.889    | 0.933         | 0.688        | 0.044 |
| Rég. logistique | 0.740    | 0.916         | 0.375        | 0.040 |
| Hiérarchique    | 0.736    | 1.000         | 0.750        | 0.011 |

→ **H1 confirmée** : RF (0.891) et XGB (0.889) >> LR (0.740).
→ **H3 partiellement confirmée** : hiérarchique = TFA 5× plus bas (0.011 vs 0.053), mais F1 macro plus faible (0.736).

### Précision réaliste (formule de Bayes)
| Modèle       | p = 1 %  | p = 0,1 % |
|--------------|----------|-----------|
| RF flat      | 16 %     | 1,8 %     |
| Hiérarchique | **49 %** | 8,4 %     |

→ Le hiérarchique est **3× meilleur** en contexte réaliste grâce à son TFA très bas.

### Coût
| Modèle | Taille (Mo) | Colonnes |
|--------|-------------|----------|
| RF     | 20,3        | 26       |
| XGB    | 4,0         | 26       |
| Hier.  | 21,2        | 26       |

## 4. Décisions prises et pourquoi
- **RF flat = modèle principal** : meilleur F1 macro (0.891) sur le test.
- **Hiérarchique = meilleur en déploiement réaliste** : précision 49 % à p = 1 % (vs 16 % pour le flat), car son TFA est 5× plus bas. Ce sera discuté dans le rapport.
- **Expérience B retenue** (26 colonnes flux) : prouve que le modèle fonctionne sans triche.
- Sous-échantillonnage du dev à 100 k/classe pour l'ablation (vitesse), mais entraînement final sur **tout le train** (2,9 M lignes avec S3).

## 5. Problèmes rencontrés et solutions
- **`log1p(-1) = -inf`** : la colonne `sport` contenait -1. Résolu avec `nettoyer_numeriques()` qui clipe les négatifs à 0 et remplace inf/NaN avant le pipeline.
- **ImportError `cols_b`** : mauvais noms de fonctions supposés. Corrigé en utilisant les vrais exports : `COLONNES_FUITE`, `COLONNES_DOUBLONS`, etc. depuis `features.py`, et `COLS_B`, `COLS_NUM`, `COLS_CAT` depuis `pipeline.py`.
- **ModuleNotFoundError** : le notebook ne trouvait pas `src/`. Corrigé avec `os.chdir(PROJECT_ROOT)` en tête du notebook.

## 6. À savoir pour l'étape suivante
- Étape 6 = **SHAP** : `shap.TreeExplainer` sur `rf_final.joblib` et `preproc_final.joblib`.
- Vérifier H4 : les attributs importants sont-ils logiques (ex. débit pour DDoS) ?
- Contrôle anti-triche SHAP : aucune colonne de fuite ne doit apparaître (elles sont déjà exclues de B).
- Vue globale par classe + 3 alertes individuelles expliquées.
- Le modèle hiérarchique peut aussi être expliqué (étape 1 binaire + étape 2 multi-classe).
