"""
features.py — Sentinelle IoT
Fonctions de préparation, nouveaux attributs, listes de colonnes A/B/C.
"""
import numpy as np
import pandas as pd

# ── Colonnes de fuite (triche) ──
COLONNES_FUITE = ["pkSeqID", "seq", "stime", "ltime", "saddr", "daddr",
                  "smac", "dmac", "soui", "doui", "sco", "dco"]

COLONNES_DOUBLONS = ["proto_number", "state_number", "flgs_number"]

COLONNES_AGREGEES = [
    "TnBPSrcIP", "TnBPDstIP", "TnP_PSrcIP", "TnP_PDstIP",
    "TnP_PerProto", "TnP_Per_Dport",
    "AR_P_Proto_P_SrcIP", "AR_P_Proto_P_DstIP",
    "N_IN_Conn_P_SrcIP", "N_IN_Conn_P_DstIP",
    "AR_P_Proto_P_Sport", "AR_P_Proto_P_Dport",
    "Pkts_P_State_P_Protocol_P_DestIP", "Pkts_P_State_P_Protocol_P_SrcIP",
]

CIBLES = ["attack", "category", "subcategory"]


def port_to_int(val):
    if isinstance(val, (int, np.integer)):
        return int(val)
    if isinstance(val, float):
        return -1 if np.isnan(val) else int(val)
    if isinstance(val, str):
        val = val.strip()
        try:
            return int(val, 16) if val.startswith("0x") else int(float(val))
        except ValueError:
            return -1
    return -1


def categoriser_port(p):
    if p < 0:            return "inconnu"
    if p in (80,443,8080,8443): return "web"
    if p == 53:           return "dns"
    if p in (1883,8883):  return "mqtt"
    if p in (22,23,2222): return "ssh_telnet"
    if p in (25,465,587,993,995,143,110): return "email"
    if p in (20,21,69):   return "ftp_tftp"
    if p in (67,68):      return "dhcp"
    if p == 0:            return "zero"
    if 1 <= p <= 1023:    return "autre_bien_connu"
    return "ephemere"


def ajouter_attributs(df):
    df = df.copy()
    df["sport"]    = df["sport"].apply(port_to_int)
    df["dport"]    = df["dport"].apply(port_to_int)
    df["sport_cat"] = df["sport"].apply(categoriser_port).astype("category")
    df["dport_cat"] = df["dport"].apply(categoriser_port).astype("category")
    df["octets_par_paquet"]  = np.where(df["pkts"] > 0, df["bytes"]/df["pkts"], 0.0)
    df["asymetrie_octets"]   = df["sbytes"] / (df["dbytes"] + 1)
    df["asymetrie_paquets"]  = df["spkts"]  / (df["dpkts"] + 1)
    df["debit_octets"]       = np.where(df["dur"] > 0, df["bytes"]/df["dur"], 0.0)
    df["sans_reponse"]       = (df["dpkts"] == 0).astype(np.int8)
    df["duree_nulle"]        = (df["dur"] == 0).astype(np.int8)
    return df
