# ANÁLISE COMPLETA DE DADOS DO ENEM DE 2024 #

# P0: Importação de bibliotecas

import plotly.express as px

from utils import (
    print_section,
    load_csv,
    clean_numeric_columns,
    filter_present_students,
    compute_ranking,
    create_bar_chart,
    save_scatter_chart,
)

print("--- INICIANDO ANÁLISE DE DADOS DO ENEM DE 2024 ---")

# P1: Carregamento dos dados do arquivo CSV

caminho_do_arquivo = r"C:\Users\lucca\OneDrive\Documentos\Dados ENEM 2024\DADOS\RESULTADOS_2024.csv"
df = load_csv(caminho_do_arquivo)

if not df.empty:

    # P2: Definição e Limpeza das Colunas de Notas

    colunas_notas = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']
    clean_numeric_columns(df, colunas_notas)

    # ----------------------------------------------------------------
    # ANÁLISE 1: Contagem de Alunos Ausentes
    # ----------------------------------------------------------------

    print_section("ANÁLISE DE AUSENTES")
    ausentes_por_disciplina = df[colunas_notas].isnull().sum()
    print("Total de ausentes (nota nula) por disciplina:")
    print(ausentes_por_disciplina)

    total_participantes = len(df)
    ausentes_pelo_menos_uma_prova = df[colunas_notas].isnull().any(axis=1).sum()
    print(f"\nTotal de participantes no arquivo: {total_participantes}")
    print(f"Participantes com nota nula em pelo menos uma prova: {ausentes_pelo_menos_uma_prova}")

    # ----------------------------------------------------------------
    # ANÁLISE 2: Média por Disciplina
    # ----------------------------------------------------------------

    print_section("MÉDIA POR DISCIPLINA")
    media_por_disciplina = df[colunas_notas].mean()
    print("Média de nota (somente participantes com nota válida):")
    print(media_por_disciplina.round(2))

    create_bar_chart(
        x=media_por_disciplina.index,
        y=media_por_disciplina.values,
        title='Média Geral por Disciplina',
        x_label='Disciplina',
        y_label='Nota Média',
    )

    # P3: Preparação dos Dados para Análises de Ranking

    df_presentes_todas_provas = filter_present_students(df, colunas_notas)
    print(f"\nAnálises de Ranking serão feitas com {len(df_presentes_todas_provas)} participantes que realizaram TODAS as provas.")

    if not df_presentes_todas_provas.empty:

        # ----------------------------------------------------------------
        # ANÁLISE 3: Ranking de Estados com Maiores Médias
        # ----------------------------------------------------------------
        print_section("RANKING DE ESTADOS")
        top_estados = compute_ranking(df_presentes_todas_provas, 'SG_UF_PROVA', 'NOTA_MEDIA_GERAL', top_n=3)
        print("Top 3 Estados com maiores médias (alunos que fizeram todas as provas):")
        print(top_estados.to_string(index=False))

        # ----------------------------------------------------------------
        # ANÁLISE 4: Ranking por CIDADE
        # ----------------------------------------------------------------
        print_section("RANKING POR CIDADE")

        min_alunos_cidade = 100
        top_10_cidades = compute_ranking(
            df_presentes_todas_provas, 'NO_MUNICIPIO_PROVA', 'NOTA_MEDIA_GERAL',
            top_n=10, min_count=min_alunos_cidade,
        )

        print(f"Top 10 Cidades com maiores médias (com {min_alunos_cidade} ou mais participantes):")
        print(top_10_cidades.rename(columns={
            'mean': 'Média Geral',
            'NO_MUNICIPIO_PROVA': 'Cidade',
            'count': 'Nº de Alunos',
        }).to_string(index=False))

        # -------------------------------------------------------------------
        # ANÁLISE 5: Relação entre Número de Alunos e Nota Média (por Cidade)
        # -------------------------------------------------------------------

        media_cidade_filtrada = compute_ranking(
            df_presentes_todas_provas, 'NO_MUNICIPIO_PROVA', 'NOTA_MEDIA_GERAL',
            top_n=None, min_count=min_alunos_cidade,
        )

        if not media_cidade_filtrada.empty:
            print_section("GERANDO GRÁFICO DE DISPERSÃO (ALUNOS x MÉDIA POR CIDADE)")
            save_scatter_chart(
                df=media_cidade_filtrada,
                x='count',
                y='mean',
                title='Relação entre Nº de alunos e nota média (por cidade)',
                labels={'count': 'Número de alunos na cidade', 'mean': 'Nota média da cidade'},
                filename='grafico_dispersao_cidades.html',
                hover_data=['NO_MUNICIPIO_PROVA'],
                color='mean',
                color_scale=px.colors.sequential.Plasma,
                size='count',
                trendline='ols',
            )
