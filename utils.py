# Shared utilities for ENEM 2024 data analysis

import pandas as pd
import plotly.express as px


def print_section(title):
    """Print a formatted section header."""
    print(f"\n--- {title} ---")


def load_csv(filepath, encoding='latin1', sep=';'):
    """Load a CSV file into a DataFrame with error handling.

    Returns an empty DataFrame on failure.
    """
    try:
        df = pd.read_csv(filepath, encoding=encoding, sep=sep)
        print("\n[SUCESSO] DataFrame carregado.")
        return df
    except FileNotFoundError:
        print(f"\n[ERRO] Arquivo não encontrado no caminho: {filepath}")
    except Exception as e:
        print(f"\n[ERRO] Ocorreu um erro inesperado ao carregar o arquivo: {e}")
    return pd.DataFrame()


def clean_numeric_columns(df, columns):
    """Coerce columns to numeric, warning on missing columns."""
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        else:
            print(f"[AVISO] Coluna de nota '{col}' não encontrada no arquivo.")


def filter_present_students(df, score_columns):
    """Keep only rows with all scores present and add an overall mean column."""
    df_present = df.dropna(subset=score_columns).copy()
    df_present['NOTA_MEDIA_GERAL'] = df_present[score_columns].mean(axis=1)
    return df_present


def compute_ranking(df, group_col, value_col, top_n, min_count=None):
    """Group, aggregate mean (and count), sort descending, and return top N.

    When *min_count* is set, rows with fewer than *min_count* entries are
    excluded and a 'count' column is included in the result.
    """
    if min_count is not None:
        agg = df.groupby(group_col)[value_col].agg(['mean', 'count']).reset_index()
        agg = agg[agg['count'] >= min_count]
    else:
        agg = df.groupby(group_col)[value_col].mean().sort_values(ascending=False).reset_index()

    agg = agg.sort_values(by='mean' if 'mean' in agg.columns else value_col, ascending=False)
    return agg.head(top_n)


def create_bar_chart(x, y, title, x_label, y_label):
    """Create and display a Plotly bar chart."""
    fig = px.bar(
        x=x, y=y,
        title=title,
        labels={'x': x_label, 'y': y_label},
        text_auto=True,
    )
    fig.update_traces(texttemplate='%{y:.2f}', textposition='outside')
    fig.show()


def save_scatter_chart(df, x, y, title, labels, filename, hover_data=None,
                       color=None, color_scale=None, size=None, trendline=None):
    """Create a Plotly scatter chart and save it as an HTML file."""
    fig = px.scatter(
        df, x=x, y=y,
        title=title,
        labels=labels,
        hover_data=hover_data,
        color=color,
        color_continuous_scale=color_scale,
        size=size,
        trendline=trendline,
    )
    fig.write_html(filename)
    print(f"[SUCESSO] Gráfico de dispersão salvo como {filename}.")
