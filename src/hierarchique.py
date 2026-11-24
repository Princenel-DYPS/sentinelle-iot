"""
hierarchique.py — Sentinelle IoT
Modèle en deux étapes :
  Étape 1 : Normal vs Attaque (binaire)
  Étape 2 : Type d'attaque (DDoS, DoS, Reconnaissance, Theft)
  Entraînée seulement sur les attaques.
"""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.validation import check_is_fitted


class HierarchiqueClassifier(BaseEstimator, ClassifierMixin):
    def __init__(self, clf_binaire, clf_attaque, label_normal="Normal", seuil=0.5):
        self.clf_binaire = clf_binaire
        self.clf_attaque = clf_attaque
        self.label_normal = label_normal
        self.seuil = seuil

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        # Étape 1 : binaire (0=normal, 1=attaque)
        y_bin = (y != self.label_normal).astype(int)
        self.clf_binaire.fit(X, y_bin)
        # Étape 2 : seulement les attaques
        mask_att = y != self.label_normal
        X_att = X[mask_att] if not hasattr(X, 'iloc') else X.loc[mask_att]
        y_att = y[mask_att]
        self.classes_attaque_ = np.unique(y_att)
        self.clf_attaque.fit(X_att, y_att)
        self.is_fitted_ = True
        return self

    def predict(self, X):
        check_is_fitted(self, "is_fitted_")
        n = X.shape[0]
        proba_bin = self.clf_binaire.predict_proba(X)
        idx_att = list(self.clf_binaire.classes_).index(1)
        p_att = proba_bin[:, idx_att]
        pred_bin = (p_att >= self.seuil).astype(int)
        result = np.full(n, self.label_normal, dtype=object)
        mask = pred_bin == 1
        if mask.sum() > 0:
            X_att = X[mask] if not hasattr(X, 'iloc') else X.loc[mask]
            result[mask] = self.clf_attaque.predict(X_att)
        return result

    def predict_proba(self, X):
        check_is_fitted(self, "is_fitted_")
        n = X.shape[0]
        proba_bin = self.clf_binaire.predict_proba(X)
        idx_n = list(self.clf_binaire.classes_).index(0)
        idx_a = list(self.clf_binaire.classes_).index(1)
        p_normal = proba_bin[:, idx_n]
        p_attaque = proba_bin[:, idx_a]
        proba_att = self.clf_attaque.predict_proba(X)
        all_cls = list(self.classes_)
        proba = np.zeros((n, len(all_cls)))
        proba[:, all_cls.index(self.label_normal)] = p_normal
        for j, cls in enumerate(self.clf_attaque.classes_):
            proba[:, all_cls.index(cls)] = p_attaque * proba_att[:, j]
        return proba
