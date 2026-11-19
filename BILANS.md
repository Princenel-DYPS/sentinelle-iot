# BILANS — Sentinelle IoT

## BILAN — Étape 1 : Installation, chargement et exploration

1. **Statut** : terminé.

2. **Fichiers créés ou modifiés** :
   - `notebooks/01_exploration.py` — chargement, vérifications (types, effectifs, cohérence, manquants, doublons, sport/dport)
   - `notebooks/01_exploration_part2.py` — médianes, histogrammes, corrélations, figure classes, sauvegarde parquet
   - `data/processed/botiot_5pc.parquet` — dataset complet en format rapide
   - `reports/figures/01_classes.png` — effectifs par classe (échelle log)
   - `reports/figures/01_histogrammes_log.png` — distributions de 6 attributs par classe
   - `reports/figures/01_correlations.png` — matrice de corrélation des colonnes numériques
   - `requirements.txt`, `.gitignore`, `BILANS.md`

3. **Chiffres clés** :
   - 3 668 522 lignes × 46 colonnes (conforme à la documentation)
   - Effectifs category : DDoS 1 926 624 · DoS 1 650 260 · Reconnaissance 91 082 · Normal 477 · Theft 79 — tous conformes
   - Subcategory : UDP 1 981 230 · TCP 1 593 180 · Service_Scan 73 168 · OS_Fingerprint 17 914 · HTTP 2 474 · Normal 477 · Keylogging 73 · Data_Exfiltration 6
   - Mémoire : 1 532 Mo brut → 989 Mo après réduction (−35 %)
   - Parquet : 96.5 Mo (rechargement en quelques secondes)
   - Valeurs manquantes : 0
   - Doublons (hors pkSeqID) : 0
   - sport : 5 valeurs non-numériques (0x0303 ×8950, −1 ×213, 0x0008 ×70, 0x000d ×16, 0x0011 ×16)
   - dport : 1 081 valeurs non-numériques (hex et −1, total ~400 lignes)
   - Cohérence attack/category : parfaite (attack=0 ↔ Normal uniquement)

4. **Décisions prises et pourquoi** :
   - float64 → float32, int64 → int32, object → category pour réduire la mémoire
   - Sauvegarde en parquet (pyarrow) : 15× plus petit que CSV, chargement rapide

5. **Problèmes rencontrés et solutions** :
   - Aucun problème majeur. Les valeurs hexadécimales dans sport/dport sont connues dans BoT-IoT (paquets non-TCP/UDP avec des champs de protocole bruts).

6. **À savoir pour l'étape suivante** :
   - 46 colonnes confirmées. Colonnes à retirer (triche) : pkSeqID, seq, stime, ltime, saddr, daddr. Doublons à retirer : proto_number, state_number, flgs_number.
   - sport et dport contiennent des hex et des −1 : à convertir en catégories (web, DNS, MQTT, SSH/Telnet, autre…).
   - Médianes : DDoS et DoS ont dpkts=0 (trafic unidirectionnel), Reconnaissance et Theft ont un rate très élevé — cohérent avec la nature des attaques.
   - Colonnes agrégées (TnBPSrcIP, TnBPDstIP, TnP_*, AR_P_*, N_IN_Conn_*, Pkts_P_State_*) : réservées à l'expérience C uniquement.
   - Zéro doublon, donc pas de décision à prendre à l'étape 2 sur ce point.
