"""
pest_utils.py
-------------
Rule-based pest and disease lookup using pest_disease_guide.csv.
- lookup_pest_disease(crop, keyword): filters by crop and optional symptom keyword.
- get_all_crops(): returns sorted list of unique crops in the guide.
"""

import os
import pandas as pd

DATA_PATH = os.path.join("data", "pest_disease_guide.csv")


def _load_guide() -> pd.DataFrame:
    """Loads the pest/disease guide CSV."""
    return pd.read_csv(DATA_PATH)


def get_all_crops() -> list:
    """Returns a sorted list of unique crop names from the guide."""
    df = _load_guide()
    return sorted(df["crop"].str.title().unique().tolist())


def lookup_pest_disease(crop: str, keyword: str = "") -> pd.DataFrame:
    """
    Filters the pest/disease guide by crop name and optional symptom keyword.

    Args:
        crop    (str): Crop name (case-insensitive).
        keyword (str): Optional symptom keyword to search for (case-insensitive).

    Returns:
        pd.DataFrame with columns: pest_or_disease, symptoms, remedy
    """
    df = _load_guide()

    # Filter by crop
    df_filtered = df[df["crop"].str.lower() == crop.lower()]

    # Further filter by symptom keyword if provided
    if keyword.strip():
        mask = (
            df_filtered["symptoms"].str.contains(keyword, case=False, na=False) |
            df_filtered["pest_or_disease"].str.contains(keyword, case=False, na=False)
        )
        df_filtered = df_filtered[mask]

    return df_filtered[["pest_or_disease", "symptoms", "remedy"]].reset_index(drop=True)
