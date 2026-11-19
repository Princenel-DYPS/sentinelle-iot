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

# Recharger les données
print("Chargement...", flush=True)
csv_files = sorted(RAW.glob("UNSW_2018_IoT_Botnet_Full5pc_*.csv"))
df = pd.concat([pd.read_csv(f, low_memory=False) for f in csv_files], ignore_index=True)

# Reduction memoire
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
print(f"Charge : {len(df):,} lignes")

# === 1. Medianes par classe ===
print(f"\n{'='*60}")
print("MEDIANES PAR CLASSE")
print(f"{'='*60}")
cols_stats = ["pkts", "bytes", "dur", "rate", "spkts", "dpkts"]
medians = df.groupby("category")[cols_stats].median()
print(medians.round(2))

# === 2. Histogrammes en echelle log ===
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
axes = axes.flatten()
categories = df["category"].cat.categories if hasattr(df["category"], "cat") else df["category"].unique()

for i, col in enumerate(cols_stats):
    ax = axes[i]
    for cat in categories:
        vals = df.loc[df["category"] == cat, col]
        vals_pos = vals[vals > 0]
        if len(vals_pos) > 0:
            ax.hist(np.log1p(vals_pos), bins=50, alpha=0.4, label=cat)
    ax.set_title(f"log1p({col})")
    ax.legend(fontsize=7)

plt.suptitle("Distributions en echelle log par classe", fontsize=14)
plt.tight_layout()
plt.savefig(FIGURES / "01_histogrammes_log.png", bbox_inches="tight")
print(f"Figure : {FIGURES / '01_histogrammes_log.png'}")

# === 3. Correlations ===
num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
num_cols = [c for c in num_cols if c not in ["pkSeqID", "attack"]]
corr = df[num_cols].corr()

fig, ax = plt.subplots(figsize=(18, 15))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, cmap="RdBu_r", center=0, vmin=-1, vmax=1,
            square=True, linewidths=0.5, ax=ax, cbar_kws={"shrink": 0.6})
ax.set_title("Correlations entre colonnes numeriques", fontsize=14)
plt.tight_layout()
plt.savefig(FIGURES / "01_correlations.png", bbox_inches="tight")
print(f"Figure : {FIGURES / '01_correlations.png'}")

# === 4. Figure classes (echelle log) ===
fig, ax = plt.subplots(figsize=(10, 6))
cat_counts = df["category"].value_counts().sort_values(ascending=True)
colors = ["#2ecc71" if c == "Normal" else "#e74c3c" for c in cat_counts.index]
bars = ax.barh(cat_counts.index, cat_counts.values, color=colors)
ax.set_xscale("log")
ax.set_xlabel("Nombre de lignes (echelle log)")
ax.set_title("Effectifs par classe - BoT-IoT 5%")
for bar, val in zip(bars, cat_counts.values):
    ax.text(val * 1.2, bar.get_y() + bar.get_height()/2, f"{val:,}", va="center", fontsize=10)
plt.tight_layout()
plt.savefig(FIGURES / "01_classes.png", bbox_inches="tight")
print(f"Figure : {FIGURES / '01_classes.png'}")

# === 5. Sauvegarde parquet ===
parquet_path = PROCESSED / "botiot_5pc.parquet"
df.to_parquet(parquet_path, engine="pyarrow", index=False)
size_mb = parquet_path.stat().st_size / 1e6
print(f"\nParquet sauvegarde : {parquet_path}")
print(f"Taille : {size_mb:.1f} Mo")

# Verification
df_check = pd.read_parquet(parquet_path)
assert df_check.shape == df.shape
print(f"Verification OK : {df_check.shape[0]:,} lignes x {df_check.shape[1]} colonnes")
del df_check

print("\n" + "="*60)
print("ETAPE 1 TERMINEE")
print("="*60)
