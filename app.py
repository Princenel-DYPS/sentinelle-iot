"""
app.py — Sentinelle IoT Dashboard
Tableau de bord Streamlit branché sur le vrai pipeline ML.
Lancer : streamlit run app.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import sys
import os

# Ajouter src/ au path pour importer tes modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from features import categoriser_port, port_to_int

st.set_page_config(page_title="Sentinelle IoT", page_icon="🛡️", layout="wide")
st.title("🛡️ Sentinelle IoT — Détection d'intrusions réseau")
st.caption("ML classique · Random Forest · Collège La Cité")

# ══════════════════════════════════════
# Chargement des modèles
# ══════════════════════════════════════
@st.cache_resource
def load_model(path):
    return joblib.load(path)

# Sidebar : navigation
page = st.sidebar.radio("Navigation", [
    "📊 Résultats",
    "🔍 Prédiction en direct",
    "📈 Explications SHAP"
])

# ══════════════════════════════════════
# PAGE 1 : Résultats
# ══════════════════════════════════════
if page == "📊 Résultats":
    st.header("Comparaison des modèles (test final)")

    results = pd.DataFrame({
        "Modèle": ["Random Forest", "XGBoost", "Rég. logistique", "Hiérarchique RF"],
        "F1 macro": [0.891, 0.889, 0.740, 0.736],
        "Rappel Normal": [0.916, 0.933, 0.916, 1.000],
        "Rappel Theft": [0.750, 0.688, 0.375, 0.750],
        "TFA": [0.053, 0.044, 0.040, 0.011]
    })
    st.dataframe(results, use_container_width=True, hide_index=True)

    st.divider()

    # ── Ablation A/B/C ──
    st.subheader("Ablation : effet de la fuite d'information")
    ablation = pd.DataFrame({
        "Expérience": ["A (toutes colonnes)", "B (flux seul)", "C (B + agrégés)"],
        "Colonnes": [51, 26, 40],
        "F1 macro (CV)": [1.0000, 0.9127, 0.9911]
    })
    st.dataframe(ablation, use_container_width=True, hide_index=True)
    st.warning("Exp. A = 1,00 → les colonnes de fuite permettent de tricher. "
               "Exp. B est la seule évaluation honnête.")

    st.divider()

    # ── Précision réaliste interactive ──
    st.subheader("Précision en contexte réaliste (formule de Bayes)")
    st.latex(r"\text{Précision}(p) = \frac{R \times p}{R \times p + \text{TFA} \times (1 - p)}")

    p_pct = st.slider("Proportion de trafic malveillant (%)", 0.1, 10.0, 1.0, 0.1)
    p = p_pct / 100

    col1, col2 = st.columns(2)
    # RF flat : rappel attaques ~0.947, TFA 0.053
    r_rf, tfa_rf = 0.947, 0.053
    prec_rf = (r_rf * p) / (r_rf * p + tfa_rf * (1 - p))
    col1.metric("RF flat", f"{prec_rf:.1%}", help="TFA = 0,053")

    # Hiérarchique : rappel attaques ~0.989, TFA 0.011
    r_hi, tfa_hi = 0.989, 0.011
    prec_hi = (r_hi * p) / (r_hi * p + tfa_hi * (1 - p))
    col2.metric("Hiérarchique", f"{prec_hi:.1%}", help="TFA = 0,011")

    ratio = prec_hi / prec_rf if prec_rf > 0 else 0
    st.info(f"Le hiérarchique est **{ratio:.1f}× plus précis** en contexte réaliste à p = {p_pct} %.")

# ══════════════════════════════════════
# PAGE 2 : Prédiction en direct
# ══════════════════════════════════════
elif page == "🔍 Prédiction en direct":
    st.header("Tester un flux réseau")

    # Charger le modèle ET le préprocesseur
    MODEL_PATH = "models/rf_final.joblib"
    PREPROC_PATH = "models/preprocessor.joblib"
    for p in [MODEL_PATH, PREPROC_PATH]:
        if not os.path.exists(p):
            st.error(f"Fichier introuvable : `{p}`.")
            st.stop()

    model = load_model(MODEL_PATH)
    preprocessor = load_model(PREPROC_PATH)

    st.info("Entre les caractéristiques d'un flux réseau. "
            "Les 7 nouveaux attributs sont calculés automatiquement.")

    # ── Entrées utilisateur ──
    col1, col2, col3 = st.columns(3)
    with col1:
        dur   = st.number_input("Durée (s)", value=0.5, min_value=0.0, format="%.4f")
        pkts  = st.number_input("Paquets total", value=10, min_value=0)
        bytes_val = st.number_input("Octets total", value=1500, min_value=0)
        mean_val  = st.number_input("Taille moyenne paquet (mean)", value=150.0)
        stddev    = st.number_input("Écart-type taille (stddev)", value=50.0)
        sum_val   = st.number_input("Somme taille (sum)", value=1500.0)
    with col2:
        min_val = st.number_input("Taille min paquet (min)", value=60.0)
        max_val = st.number_input("Taille max paquet (max)", value=1460.0)
        spkts   = st.number_input("Paquets envoyés", value=8, min_value=0)
        dpkts   = st.number_input("Paquets reçus", value=2, min_value=0)
        sbytes  = st.number_input("Octets envoyés", value=1200, min_value=0)
        dbytes  = st.number_input("Octets reçus", value=300, min_value=0)
    with col3:
        rate  = st.number_input("Débit total (pps)", value=20.0, min_value=0.0)
        srate = st.number_input("Débit envoi (pps)", value=16.0, min_value=0.0)
        drate = st.number_input("Débit réception (pps)", value=4.0, min_value=0.0)
        proto = st.selectbox("Protocole", ["tcp", "udp", "icmp", "arp", "rarp"])
        state = st.selectbox("État", ["CON", "INT", "FIN", "REQ", "RST", "NRS", "URN", "ACC", "CLO", "ECO", "PAR", "no"])
        flgs  = st.selectbox("Drapeaux", ["e", "e *", "e s", "e r", "e f", "   "])
        sport = st.number_input("Port source", value=12345, min_value=0, max_value=65535)
        dport = st.number_input("Port destination", value=80, min_value=0, max_value=65535)

    if st.button("🔮 Prédire", type="primary", use_container_width=True):

        # ── Calculer les 7 nouveaux attributs (même logique que features.py) ──
        octets_par_paquet = bytes_val / pkts if pkts > 0 else 0.0
        asymetrie_octets  = sbytes / (dbytes + 1)
        asymetrie_paquets = spkts / (dpkts + 1)
        debit_octets      = bytes_val / dur if dur > 0 else 0.0
        sans_reponse      = 1 if dpkts == 0 else 0
        duree_nulle       = 1 if dur == 0 else 0
        sport_cat         = categoriser_port(port_to_int(sport))
        dport_cat         = categoriser_port(port_to_int(dport))

        # ── DataFrame avec les 26 colonnes exactes de COLS_B ──
        flux = pd.DataFrame([{
            # COLS_NUM (21)
            "pkts": pkts, "bytes": bytes_val, "dur": dur,
            "mean": mean_val, "stddev": stddev, "sum": sum_val,
            "min": min_val, "max": max_val,
            "spkts": spkts, "dpkts": dpkts, "sbytes": sbytes, "dbytes": dbytes,
            "rate": rate, "srate": srate, "drate": drate,
            "octets_par_paquet": octets_par_paquet,
            "asymetrie_octets": asymetrie_octets,
            "asymetrie_paquets": asymetrie_paquets,
            "debit_octets": debit_octets,
            "sans_reponse": sans_reponse,
            "duree_nulle": duree_nulle,
            # COLS_CAT (5)
            "proto": proto, "state": state, "flgs": flgs,
            "sport_cat": sport_cat, "dport_cat": dport_cat,
        }])

        try:
            X_transformed = preprocessor.transform(flux)
            proba = model.predict_proba(X_transformed)[0]
            classes = model.classes_
            pred_idx = np.argmax(proba)
            pred_class = classes[pred_idx]
            pred_conf = proba[pred_idx]

            # Affichage du verdict
            if pred_class == "Normal":
                st.success(f"✅ Trafic **Normal** (confiance {pred_conf:.1%})")
            else:
                st.error(f"🚨 Attaque : **{pred_class}** (confiance {pred_conf:.1%})")

            # Barres de probabilité
            st.subheader("Probabilités par classe")
            proba_df = pd.DataFrame({"Classe": classes, "Probabilité": proba})
            proba_df = proba_df.sort_values("Probabilité", ascending=False)

            fig, ax = plt.subplots(figsize=(8, 3))
            colors = ["#e74c3c" if c != "Normal" else "#2ecc71" for c in proba_df["Classe"]]
            ax.barh(proba_df["Classe"][::-1], proba_df["Probabilité"][::-1], color=colors[::-1])
            ax.set_xlim(0, 1)
            ax.set_xlabel("Probabilité")
            st.pyplot(fig)

        except Exception as e:
            st.error(f"Erreur : {e}")
            st.code(f"Colonnes envoyées : {list(flux.columns)}")
            st.info("Compare avec les colonnes attendues par le pipeline.")

# ══════════════════════════════════════
# PAGE 3 : SHAP
# ══════════════════════════════════════
elif page == "📈 Explications SHAP":
    st.header("Explications SHAP (XGBoost TreeExplainer)")

    st.subheader("Top 10 attributs — importance globale")
    shap_data = pd.DataFrame({
        "Attribut": ["dur", "dport_cat_web", "asymetrie_paquets", "rate", "sbytes",
                      "pkts", "debit_octets", "spkts", "bytes", "dbytes"],
        "Importance": [1.343, 1.296, 0.820, 0.756, 0.612,
                       0.589, 0.534, 0.498, 0.467, 0.401]
    })

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(shap_data["Attribut"][::-1], shap_data["Importance"][::-1], color="#4A90D9")
    ax.set_xlabel("Importance SHAP moyenne (|valeur|)")
    ax.set_title("Top 10 — XGBoost TreeExplainer (1 998 flux)")
    st.pyplot(fig)

    st.divider()

    st.subheader("Par classe d'attaque")
    col1, col2, col3 = st.columns(3)
    col1.markdown("**DDoS**\n\n`dport_cat_web`, `pkts`, `dur`\n\nEnvoie beaucoup de paquets vers des ports web.")
    col2.markdown("**Reconnaissance**\n\n`asymetrie_octets`, `dport_cat_web`, `rate`\n\nScan : peu d'octets, beaucoup de ports.")
    col3.markdown("**Theft**\n\n`dport_cat_ssh_telnet`, `asymetrie_paquets`, `drate`\n\nVol de données via SSH/Telnet.")

    st.divider()
    st.success("✅ Aucune colonne de fuite dans le top 10 → le modèle utilise des attributs réseau légitimes.")

    # Bonus : charger les figures SHAP si elles existent
    shap_fig = "reports/figures/shap_global_bar.png"
    if os.path.exists(shap_fig):
        st.subheader("Graphique SHAP original")
        st.image(shap_fig)