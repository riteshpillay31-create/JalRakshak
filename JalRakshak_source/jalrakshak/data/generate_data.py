"""Generate a synthetic water-quality dataset labelled using BIS IS 10500:2012 / WHO limits.
Classes: 0 = Safe, 1 = Caution, 2 = Unsafe."""
import numpy as np, pandas as pd

def label(r):
    unsafe = 0; caution = 0
    if r.coliform == 1: unsafe += 2
    if r.ph < 6.0 or r.ph > 9.0: unsafe += 1
    elif r.ph < 6.5 or r.ph > 8.5: caution += 1
    if r.turbidity > 5: unsafe += 1
    elif r.turbidity > 1: caution += 1
    if r.tds > 2000: unsafe += 1
    elif r.tds > 500: caution += 1
    if r.hardness > 600: unsafe += 1
    elif r.hardness > 200: caution += 1
    if r.nitrate > 45: unsafe += 1
    elif r.nitrate > 30: caution += 1
    if r.chlorine < 0.05 and r.coliform == 0: caution += 1
    if r.chlorine > 4: unsafe += 1
    elif r.chlorine > 1: caution += 1
    if unsafe >= 1: return 2
    if caution >= 1: return 1
    return 0

def generate(n=6000, seed=42):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "ph": rng.normal(7.3, 1.0, n).clip(4, 11),
        "turbidity": rng.gamma(1.5, 1.6, n).clip(0, 25),
        "tds": rng.gamma(4, 120, n).clip(30, 3500),
        "hardness": rng.gamma(4, 55, n).clip(20, 900),
        "nitrate": rng.gamma(2.2, 12, n).clip(0, 120),
        "chlorine": rng.gamma(1.6, 0.35, n).clip(0, 6),
        "coliform": (rng.random(n) < 0.18).astype(int),
    })
    # ~35% of samples come from well-managed supplies (realistic mix of clean and poor sources)
    clean = rng.random(n) < 0.35
    m = clean.sum()
    df.loc[clean, "ph"] = rng.normal(7.4, 0.35, m).clip(6.6, 8.4)
    df.loc[clean, "turbidity"] = rng.uniform(0, 0.95, m)
    df.loc[clean, "tds"] = rng.uniform(80, 480, m)
    df.loc[clean, "hardness"] = rng.uniform(40, 190, m)
    df.loc[clean, "nitrate"] = rng.uniform(0, 28, m)
    df.loc[clean, "chlorine"] = rng.uniform(0.2, 0.9, m)
    df.loc[clean, "coliform"] = 0
    df["risk"] = df.apply(label, axis=1)
    return df

if __name__ == "__main__":
    d = generate(); d.to_csv("data/water_quality.csv", index=False)
    print(d.risk.value_counts().sort_index())
