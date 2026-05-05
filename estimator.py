import pandas as pd


def detect(df):
    cols = {c.lower(): c for c in df.columns}

    qty = next((cols[c] for c in cols if "qty" in c), None)
    rate = next((cols[c] for c in cols if "rate" in c), None)
    dia = next((cols[c] for c in cols if "dia" in c), None)
    length = next((cols[c] for c in cols if "len" in c), None)

    return qty, rate, dia, length


def process(df):
    df = df.copy()

    qty, rate, dia, length = detect(df)

    df["Cost"] = df[qty] * df[rate] if qty and rate else 0

    if qty and dia and length:
        df["Steel_kg"] = (df[dia] ** 2 / 162) * df[length] * df[qty]
    else:
        df["Steel_kg"] = 0

    return df


def classify(df):
    df = df.copy()
    df["Category"] = "Other"

    for i in df.index:
        text = " ".join(map(str, df.loc[i].values)).lower()

        if "brick" in text:
            df.at[i, "Category"] = "Masonry"
        elif "cement" in text or "rcc" in text:
            df.at[i, "Category"] = "Structural"
        elif "paint" in text or "tile" in text:
            df.at[i, "Category"] = "Finishing"
        elif "pipe" in text:
            df.at[i, "Category"] = "Services"

    return df