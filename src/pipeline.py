"""
pipeline.py — Sentinelle IoT
Construit le prétraitement (ColumnTransformer) et le pipeline imblearn.
"""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, FunctionTransformer, OneHotEncoder
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.under_sampling import RandomUnderSampler

# ── Listes de colonnes pour l'expérience B ──
COLS_NUM = [
    "pkts", "bytes", "dur", "mean", "stddev", "sum", "min", "max",
    "spkts", "dpkts", "sbytes", "dbytes", "rate", "srate", "drate",
    "octets_par_paquet", "asymetrie_octets", "asymetrie_paquets",
    "debit_octets", "sans_reponse", "duree_nulle",
]

COLS_CAT = ["proto", "state", "flgs", "sport_cat", "dport_cat"]

COLS_B = COLS_NUM + COLS_CAT  # 26 colonnes


def build_preprocessor():
    """ColumnTransformer : log1p + StandardScaler sur les nombres,
    OneHotEncoder sur les catégories."""
    num_pipe = ImbPipeline([
        ("log1p", FunctionTransformer(np.log1p, validate=True)),
        ("scaler", StandardScaler()),
    ])
    cat_pipe = OneHotEncoder(handle_unknown="ignore", min_frequency=50,
                             sparse_output=True)

    return ColumnTransformer([
        ("num", num_pipe, COLS_NUM),
        ("cat", cat_pipe, COLS_CAT),
    ])


def build_pipeline(model, sampler=None):
    """Pipeline imblearn complet : prétraitement → rééquilibrage → modèle."""
    steps = [("preprocess", build_preprocessor())]
    if sampler is not None:
        steps.append(("sampler", sampler))
    steps.append(("model", model))
    return ImbPipeline(steps)
