"""
evaluation.py — Sentinelle IoT
Métriques de classification et matrice de confusion.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    f1_score, precision_score, recall_score,
    matthews_corrcoef, confusion_matrix, classification_report,
)


def calculer_metriques(y_true, y_pred, labels, temps=None):
    """Retourne un dict avec F1 macro, MCC, rappel et précision par classe."""
    result = {
        "f1_macro": f1_score(y_true, y_pred, labels=labels, average="macro"),
        "mcc": matthews_corrcoef(y_true, y_pred),
    }
    rappels = recall_score(y_true, y_pred, labels=labels, average=None)
    precisions = precision_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    for i, lab in enumerate(labels):
        result[f"rappel_{lab}"] = rappels[i]
        result[f"precision_{lab}"] = precisions[i]
    if temps is not None:
        result["temps_s"] = temps
    return result


def sauver_confusion(y_true, y_pred, labels, path, title="Matrice de confusion"):
    """Sauvegarde la matrice de confusion en PNG."""
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=labels, yticklabels=labels, ax=ax)
    ax.set_xlabel("Prédit")
    ax.set_ylabel("Réel")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"✅ Matrice sauvegardée : {path}")
