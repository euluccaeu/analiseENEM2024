"""Reusable analysis functions for ENEM 2024 data."""

import pandas as pd


COLUNAS_NOTAS = [
    "NU_NOTA_CN",
    "NU_NOTA_CH",
    "NU_NOTA_LC",
    "NU_NOTA_MT",
    "NU_NOTA_REDACAO",
]


def load_data(path: str, encoding: str = "latin1", sep: str = ";") -> pd.DataFrame:
    """Load a CSV file into a DataFrame."""
    return pd.read_csv(path, encoding=encoding, sep=sep)


def clean_grade_columns(
    df: pd.DataFrame, columns: list[str] | None = None
) -> pd.DataFrame:
    """Coerce grade columns to numeric, turning non-numeric values into NaN.

    Returns a new DataFrame; the original is not mutated.
    """
    columns = columns or COLUNAS_NOTAS
    df = df.copy()
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def count_absences(
    df: pd.DataFrame, columns: list[str] | None = None
) -> dict:
    """Count NaN entries per grade column and total participants missing at least one exam.

    Returns a dict with keys:
        - ``per_discipline``: Series mapping column name -> NaN count
        - ``total_participants``: int
        - ``absent_at_least_one``: int
    """
    columns = columns or COLUNAS_NOTAS
    existing = [c for c in columns if c in df.columns]
    per_discipline = df[existing].isnull().sum()
    total_participants = len(df)
    absent_at_least_one = int(df[existing].isnull().any(axis=1).sum())
    return {
        "per_discipline": per_discipline,
        "total_participants": total_participants,
        "absent_at_least_one": absent_at_least_one,
    }


def calculate_average_per_discipline(
    df: pd.DataFrame, columns: list[str] | None = None
) -> pd.Series:
    """Return the mean grade for each discipline (ignoring NaN)."""
    columns = columns or COLUNAS_NOTAS
    existing = [c for c in columns if c in df.columns]
    return df[existing].mean()


def prepare_ranking_data(
    df: pd.DataFrame, columns: list[str] | None = None
) -> pd.DataFrame:
    """Filter to participants who took *all* exams and add an overall average column.

    Returns a new DataFrame with an extra ``NOTA_MEDIA_GERAL`` column.
    """
    columns = columns or COLUNAS_NOTAS
    existing = [c for c in columns if c in df.columns]
    df_present = df.dropna(subset=existing).copy()
    df_present["NOTA_MEDIA_GERAL"] = df_present[existing].mean(axis=1)
    return df_present


def rank_states(df: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Return the top-N states by mean ``NOTA_MEDIA_GERAL``.

    ``df`` must already contain the ``NOTA_MEDIA_GERAL`` column (see
    :func:`prepare_ranking_data`).
    """
    return (
        df.groupby("SG_UF_PROVA")["NOTA_MEDIA_GERAL"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
        .head(top_n)
    )


def rank_cities(
    df: pd.DataFrame, min_students: int = 100, top_n: int = 10
) -> pd.DataFrame:
    """Return the top-N cities by mean ``NOTA_MEDIA_GERAL``.

    Only cities with at least ``min_students`` participants are included.
    ``df`` must already contain the ``NOTA_MEDIA_GERAL`` column.
    """
    agg = (
        df.groupby("NO_MUNICIPIO_PROVA")["NOTA_MEDIA_GERAL"]
        .agg(["mean", "count"])
        .reset_index()
    )
    filtered = agg[agg["count"] >= min_students]
    return filtered.sort_values(by="mean", ascending=False).head(top_n)
