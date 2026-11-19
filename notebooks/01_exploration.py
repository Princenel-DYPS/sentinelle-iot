import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

plt.rcParams.update({"figure.figsize": (12, 6), "figure.dpi": 120, "font.size": 11})

PROJECT = Path("..").resolve()
RAW = PROJECT / "data" / "raw"
PROCESSED = PROJECT / "data" / "processed"
FIGURES = PROJECT / "reports" / "figures"

for d in [PROCESSED, FIGURES]:
    d.mkdir(parents=True, exist_ok=True)

# === 1. Vérifier l'en-tête ===
csv_files = sorted(RAW.glob("UNSW_2018_IoT_Botnet_Full5pc_*.csv"))
with open(csv_files[0], "r") as f:
    first_line = f.readline().strip()
print(f"En-tête : {first_line[:150]}...")

# === 2. Charger fichier par fichier ===
dfs = []
for f in csv_files:
    print(f"Chargement {f.name}...", end=" ", flush=True)
    chunk = pd.read_csv(f, low_memory=False)
    print(f"{len(chunk):,} lignes")
    dfs.append(chunk)

df = pd.concat(dfs, ignore_index=True)
del dfs
print(f"\nTotal : {len(df):,} lignes x {df.shape[1]} colonnes")
print(f"Memoire brute : {df.memory_usage(deep=True).sum() / 1e6:.1f} Mo")

# === 3. Réduction mémoire ===
before = df.memory_usage(deep=True).sum() / 1e6
for col in df.columns:
    dt = df[col].dtype
    if dt == "float64":
        df[col] = df[col].astype("float32")
    elif dt == "int64":
        if df[col].min() >= np.iinfo(np.int32).min and df[col].max() <= np.iinfo(np.int32).max:
            df[col] = df[col].astype("int32")
    elif dt == "object":
        if df[col].nunique() < 1000:
            df[col] = df[col].astype("category")
after = df.memory_usage(deep=True).sum() / 1e6
print(f"Memoire : {before:.1f} Mo -> {after:.1f} Mo (reduction {100*(1-after/before):.0f}%)")

# === 4. Colonnes et types ===
print(f"\n{'='*60}")
print(f"COLONNES ({df.shape[1]})")
print(f"{'='*60}")
for i, (col, dtype) in enumerate(df.dtypes.items()):
    nulls = df[col].isna().sum()
    print(f"  {i:2d}. {col:25s} {str(dtype):15s} nulls={nulls}")

# === 5. Effectifs category ===
print(f"\n{'='*60}")
print("EFFECTIFS CATEGORY")
print(f"{'='*60}")
cat_counts = df["category"].value_counts()
print(cat_counts)

attendu = {"DDoS": 1926624, "DoS": 1650260, "Reconnaissance": 91082, "Normal": 477, "Theft": 79}
print("\nComparaison :")
for cat, exp in attendu.items():
    act = cat_counts.get(cat, 0)
    diff = act - exp
    print(f"  {cat:20s} attendu={exp:>10,}  obtenu={act:>10,}  {'OK' if diff==0 else f'ECART {diff:+,}'}")

# === 6. Subcategory ===
print(f"\n{'='*60}")
print("EFFECTIFS SUBCATEGORY")
print(f"{'='*60}")
print(df["subcategory"].value_counts())

# === 7. Coherence attack/category ===
print(f"\n{'='*60}")
print("COHERENCE attack vs category")
print(f"{'='*60}")
print(pd.crosstab(df["category"], df["attack"]))
print(f"\nattack=0 et category!=Normal : {len(df[(df['attack']==0) & (df['category']!='Normal')])}")
print(f"attack=1 et category=Normal  : {len(df[(df['attack']==1) & (df['category']=='Normal')])}")

# === 8. Valeurs manquantes ===
print(f"\n{'='*60}")
print("VALEURS MANQUANTES")
print(f"{'='*60}")
missing = df.isna().sum()
m = missing[missing > 0]
print("Aucune" if len(m)==0 else m)

# === 9. Doublons par classe ===
print(f"\n{'='*60}")
print("DOUBLONS PAR CLASSE")
print(f"{'='*60}")
cols_dup = [c for c in df.columns if c != "pkSeqID"]
dup_mask = df.duplicated(subset=cols_dup, keep="first")
print(f"Total doublons (hors pkSeqID) : {dup_mask.sum():,}")
if dup_mask.sum() > 0:
    print(df[dup_mask]["category"].value_counts())

# === 10. Valeurs bizarres sport/dport ===
print(f"\n{'='*60}")
print("SPORT ET DPORT")
print(f"{'='*60}")
for col in ["sport", "dport"]:
    s = df[col].astype(str)
    non_num = s[~s.str.match(r"^\d+$")]
    print(f"\n{col} : type={df[col].dtype}, non-numeriques={non_num.nunique()}")
    if non_num.nunique() > 0:
        print(non_num.value_counts().head(10))

print("\n=== CHARGEMENT ET VERIFICATIONS TERMINES ===")
