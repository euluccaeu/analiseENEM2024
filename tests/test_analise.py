"""Unit tests for the analise module."""

import os
import tempfile

import numpy as np
import pandas as pd
import pytest

from analise import (
    COLUNAS_NOTAS,
    calculate_average_per_discipline,
    clean_grade_columns,
    count_absences,
    load_data,
    prepare_ranking_data,
    rank_cities,
    rank_states,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def sample_df() -> pd.DataFrame:
    """Small DataFrame that mimics the real ENEM CSV structure."""
    return pd.DataFrame(
        {
            "NU_NOTA_CN": [500.0, 600.0, np.nan, 450.0, 550.0],
            "NU_NOTA_CH": [520.0, 610.0, 530.0, np.nan, 570.0],
            "NU_NOTA_LC": [480.0, 590.0, 510.0, 440.0, 560.0],
            "NU_NOTA_MT": [510.0, 620.0, 540.0, 460.0, 580.0],
            "NU_NOTA_REDACAO": [600.0, 700.0, 650.0, 500.0, np.nan],
            "SG_UF_PROVA": ["SP", "SP", "RJ", "MG", "MG"],
            "NO_MUNICIPIO_PROVA": [
                "São Paulo",
                "São Paulo",
                "Rio de Janeiro",
                "Belo Horizonte",
                "Belo Horizonte",
            ],
        }
    )


@pytest.fixture()
def sample_df_strings() -> pd.DataFrame:
    """DataFrame with grade columns stored as strings (pre-cleaning)."""
    return pd.DataFrame(
        {
            "NU_NOTA_CN": ["500,5", "600", "abc", "450"],
            "NU_NOTA_CH": ["520", "610", "530", "bad"],
            "NU_NOTA_LC": ["480", "590", "510", "440"],
            "NU_NOTA_MT": ["510", "620", "540", "460"],
            "NU_NOTA_REDACAO": ["600", "700", "650", "500"],
        }
    )


@pytest.fixture()
def ranking_df() -> pd.DataFrame:
    """Larger DataFrame used for ranking tests.

    Contains enough rows per city so ``min_students`` filtering is testable.
    """
    rng = np.random.default_rng(42)
    n = 300
    states = rng.choice(["SP", "RJ", "MG"], size=n)
    cities = np.where(
        states == "SP",
        "São Paulo",
        np.where(states == "RJ", "Rio de Janeiro", "Belo Horizonte"),
    )
    data = {
        col: rng.uniform(300, 900, size=n) for col in COLUNAS_NOTAS
    }
    data["SG_UF_PROVA"] = states
    data["NO_MUNICIPIO_PROVA"] = cities
    df = pd.DataFrame(data)
    df["NOTA_MEDIA_GERAL"] = df[COLUNAS_NOTAS].mean(axis=1)
    return df


# ---------------------------------------------------------------------------
# Tests: load_data
# ---------------------------------------------------------------------------

class TestLoadData:
    def test_loads_csv(self, sample_df: pd.DataFrame) -> None:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".csv", delete=False
        ) as tmp:
            sample_df.to_csv(tmp.name, index=False, sep=";")
            tmp_path = tmp.name
        try:
            result = load_data(tmp_path, encoding="utf-8", sep=";")
            assert len(result) == len(sample_df)
            assert list(result.columns) == list(sample_df.columns)
        finally:
            os.unlink(tmp_path)

    def test_file_not_found(self) -> None:
        with pytest.raises(FileNotFoundError):
            load_data("/nonexistent/path.csv")


# ---------------------------------------------------------------------------
# Tests: clean_grade_columns
# ---------------------------------------------------------------------------

class TestCleanGradeColumns:
    def test_converts_numeric_strings(self, sample_df_strings: pd.DataFrame) -> None:
        cleaned = clean_grade_columns(sample_df_strings)
        assert np.issubdtype(cleaned["NU_NOTA_CH"].dtype, np.number)
        assert np.issubdtype(cleaned["NU_NOTA_LC"].dtype, np.number)

    def test_non_numeric_becomes_nan(self, sample_df_strings: pd.DataFrame) -> None:
        cleaned = clean_grade_columns(sample_df_strings)
        assert pd.isna(cleaned["NU_NOTA_CN"].iloc[2])  # "abc"
        assert pd.isna(cleaned["NU_NOTA_CH"].iloc[3])  # "bad"

    def test_does_not_mutate_original(self, sample_df_strings: pd.DataFrame) -> None:
        original_val = sample_df_strings["NU_NOTA_CN"].iloc[0]
        clean_grade_columns(sample_df_strings)
        assert sample_df_strings["NU_NOTA_CN"].iloc[0] == original_val

    def test_missing_column_is_skipped(self) -> None:
        df = pd.DataFrame({"NU_NOTA_CN": ["100"]})
        cleaned = clean_grade_columns(df, columns=["NU_NOTA_CN", "DOES_NOT_EXIST"])
        assert cleaned["NU_NOTA_CN"].iloc[0] == 100.0

    def test_custom_columns(self) -> None:
        df = pd.DataFrame({"A": ["1"], "B": ["2"]})
        cleaned = clean_grade_columns(df, columns=["A"])
        assert pd.api.types.is_numeric_dtype(cleaned["A"])
        assert not pd.api.types.is_numeric_dtype(cleaned["B"])


# ---------------------------------------------------------------------------
# Tests: count_absences
# ---------------------------------------------------------------------------

class TestCountAbsences:
    def test_per_discipline_counts(self, sample_df: pd.DataFrame) -> None:
        result = count_absences(sample_df)
        assert result["per_discipline"]["NU_NOTA_CN"] == 1
        assert result["per_discipline"]["NU_NOTA_CH"] == 1
        assert result["per_discipline"]["NU_NOTA_REDACAO"] == 1
        assert result["per_discipline"]["NU_NOTA_LC"] == 0

    def test_total_participants(self, sample_df: pd.DataFrame) -> None:
        result = count_absences(sample_df)
        assert result["total_participants"] == 5

    def test_absent_at_least_one(self, sample_df: pd.DataFrame) -> None:
        result = count_absences(sample_df)
        assert result["absent_at_least_one"] == 3

    def test_no_absences(self) -> None:
        df = pd.DataFrame(
            {"NU_NOTA_CN": [1.0, 2.0], "NU_NOTA_CH": [3.0, 4.0]}
        )
        result = count_absences(df, columns=["NU_NOTA_CN", "NU_NOTA_CH"])
        assert result["absent_at_least_one"] == 0
        assert (result["per_discipline"] == 0).all()

    def test_all_absent(self) -> None:
        df = pd.DataFrame(
            {"NU_NOTA_CN": [np.nan, np.nan], "NU_NOTA_CH": [np.nan, np.nan]}
        )
        result = count_absences(df, columns=["NU_NOTA_CN", "NU_NOTA_CH"])
        assert result["absent_at_least_one"] == 2


# ---------------------------------------------------------------------------
# Tests: calculate_average_per_discipline
# ---------------------------------------------------------------------------

class TestCalculateAveragePerDiscipline:
    def test_returns_series(self, sample_df: pd.DataFrame) -> None:
        avg = calculate_average_per_discipline(sample_df)
        assert isinstance(avg, pd.Series)

    def test_ignores_nan(self, sample_df: pd.DataFrame) -> None:
        avg = calculate_average_per_discipline(sample_df)
        expected_cn = np.nanmean([500, 600, 450, 550])
        assert pytest.approx(avg["NU_NOTA_CN"], rel=1e-6) == expected_cn

    def test_custom_columns(self, sample_df: pd.DataFrame) -> None:
        avg = calculate_average_per_discipline(
            sample_df, columns=["NU_NOTA_CN"]
        )
        assert len(avg) == 1
        assert "NU_NOTA_CN" in avg.index

    def test_empty_dataframe(self) -> None:
        df = pd.DataFrame({"NU_NOTA_CN": pd.Series(dtype=float)})
        avg = calculate_average_per_discipline(df, columns=["NU_NOTA_CN"])
        assert pd.isna(avg["NU_NOTA_CN"])


# ---------------------------------------------------------------------------
# Tests: prepare_ranking_data
# ---------------------------------------------------------------------------

class TestPrepareRankingData:
    def test_drops_rows_with_any_nan(self, sample_df: pd.DataFrame) -> None:
        result = prepare_ranking_data(sample_df)
        assert len(result) == 2  # rows 0 and 1 (indices) have all grades

    def test_adds_nota_media_geral(self, sample_df: pd.DataFrame) -> None:
        result = prepare_ranking_data(sample_df)
        assert "NOTA_MEDIA_GERAL" in result.columns

    def test_media_geral_calculation(self, sample_df: pd.DataFrame) -> None:
        result = prepare_ranking_data(sample_df)
        row0 = result.iloc[0]
        expected = np.mean([500.0, 520.0, 480.0, 510.0, 600.0])
        assert pytest.approx(row0["NOTA_MEDIA_GERAL"], rel=1e-6) == expected

    def test_does_not_mutate_original(self, sample_df: pd.DataFrame) -> None:
        assert "NOTA_MEDIA_GERAL" not in sample_df.columns
        prepare_ranking_data(sample_df)
        assert "NOTA_MEDIA_GERAL" not in sample_df.columns

    def test_all_nan_returns_empty(self) -> None:
        df = pd.DataFrame(
            {"NU_NOTA_CN": [np.nan], "NU_NOTA_CH": [np.nan]}
        )
        result = prepare_ranking_data(df, columns=["NU_NOTA_CN", "NU_NOTA_CH"])
        assert result.empty


# ---------------------------------------------------------------------------
# Tests: rank_states
# ---------------------------------------------------------------------------

class TestRankStates:
    def test_returns_correct_top_n(self, ranking_df: pd.DataFrame) -> None:
        result = rank_states(ranking_df, top_n=2)
        assert len(result) == 2

    def test_sorted_descending(self, ranking_df: pd.DataFrame) -> None:
        result = rank_states(ranking_df, top_n=3)
        means = result["NOTA_MEDIA_GERAL"].tolist()
        assert means == sorted(means, reverse=True)

    def test_contains_expected_columns(self, ranking_df: pd.DataFrame) -> None:
        result = rank_states(ranking_df)
        assert "SG_UF_PROVA" in result.columns
        assert "NOTA_MEDIA_GERAL" in result.columns

    def test_single_state(self) -> None:
        df = pd.DataFrame(
            {
                "SG_UF_PROVA": ["SP", "SP"],
                "NOTA_MEDIA_GERAL": [600.0, 700.0],
            }
        )
        result = rank_states(df, top_n=5)
        assert len(result) == 1
        assert result.iloc[0]["SG_UF_PROVA"] == "SP"


# ---------------------------------------------------------------------------
# Tests: rank_cities
# ---------------------------------------------------------------------------

class TestRankCities:
    def test_filters_by_min_students(self, ranking_df: pd.DataFrame) -> None:
        result = rank_cities(ranking_df, min_students=50, top_n=10)
        assert (result["count"] >= 50).all()

    def test_respects_top_n(self, ranking_df: pd.DataFrame) -> None:
        result = rank_cities(ranking_df, min_students=1, top_n=2)
        assert len(result) <= 2

    def test_sorted_descending(self, ranking_df: pd.DataFrame) -> None:
        result = rank_cities(ranking_df, min_students=1, top_n=10)
        means = result["mean"].tolist()
        assert means == sorted(means, reverse=True)

    def test_no_city_meets_threshold(self) -> None:
        df = pd.DataFrame(
            {
                "NO_MUNICIPIO_PROVA": ["A", "B"],
                "NOTA_MEDIA_GERAL": [500.0, 600.0],
            }
        )
        result = rank_cities(df, min_students=100, top_n=10)
        assert result.empty

    def test_contains_expected_columns(self, ranking_df: pd.DataFrame) -> None:
        result = rank_cities(ranking_df, min_students=1, top_n=10)
        assert "NO_MUNICIPIO_PROVA" in result.columns
        assert "mean" in result.columns
        assert "count" in result.columns
