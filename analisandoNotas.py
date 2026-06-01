# ANÁLISE COMPLETA DE DADOS DO ENEM DE 2024 #

# P0: Importação de bibliotecas

import plotly.express as px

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

print("--- INICIANDO ANÁLISE DE DADOS DO ENEM DE 2024 ---")

# P1: Carregamento dos dados do arquivo CSV

try:
    caminho_do_arquivo = r"C:\Users\lucca\OneDrive\Documentos\Dados ENEM 2024\DADOS\RESULTADOS_2024.csv"
    df = load_data(caminho_do_arquivo)
    print("\n[SUCESSO] DataFrame carregado.")

except FileNotFoundError:
    print(f"\n[ERRO] Arquivo não encontrado no caminho: {caminho_do_arquivo}")
    df = None
except Exception as e:
    print(f"\n[ERRO] Ocorreu um erro inesperado ao carregar o arquivo: {e}")
    df = None

if df is not None and not df.empty:

    # P2: Definição e Limpeza das Colunas de Notas

    df = clean_grade_columns(df, COLUNAS_NOTAS)

    # ----------------------------------------------------------------
    # ANÁLISE 1: Contagem de Alunos Ausentes
    # ----------------------------------------------------------------

    print("\n--- ANÁLISE DE AUSENTES ---")
    absences = count_absences(df, COLUNAS_NOTAS)
    print("Total de ausentes (nota nula) por disciplina:")
    print(absences["per_discipline"])
    print(f"\nTotal de participantes no arquivo: {absences['total_participants']}")
    print(f"Participantes com nota nula em pelo menos uma prova: {absences['absent_at_least_one']}")

    # ----------------------------------------------------------------
    # ANÁLISE 2: Média por Disciplina
    # ----------------------------------------------------------------

    print("\n--- MÉDIA POR DISCIPLINA ---")
    media_por_disciplina = calculate_average_per_discipline(df, COLUNAS_NOTAS)
    print("Média de nota (somente participantes com nota válida):")
    print(media_por_disciplina.round(2))

    fig_medias = px.bar(
        x=media_por_disciplina.index, y=media_por_disciplina.values,
        title='Média Geral por Disciplina', labels={'x': 'Disciplina', 'y': 'Nota Média'}, text_auto=True
    )
    fig_medias.update_traces(texttemplate='%{y:.2f}', textposition='outside')
    fig_medias.show()

    # P3: Preparação dos Dados para Análises de Ranking

    df_presentes_todas_provas = prepare_ranking_data(df, COLUNAS_NOTAS)
    print(f"\nAnálises de Ranking serão feitas com {len(df_presentes_todas_provas)} participantes que realizaram TODAS as provas.")

    if not df_presentes_todas_provas.empty:

        # ----------------------------------------------------------------
        # ANÁLISE 3: Ranking de Estados com Maiores Médias
        # ----------------------------------------------------------------
        print("\n--- RANKING DE ESTADOS ---")
        top_states = rank_states(df_presentes_todas_provas, top_n=3)
        print("Top 3 Estados com maiores médias (alunos que fizeram todas as provas):")
        print(top_states.to_string(index=False))

        # ----------------------------------------------------------------
        # ANÁLISE 4: Ranking por CIDADE
        # ----------------------------------------------------------------
        print("\n--- RANKING POR CIDADE ---")

        min_alunos_cidade = 100
        top_cities = rank_cities(df_presentes_todas_provas, min_students=min_alunos_cidade, top_n=10)

        print(f"Top 10 Cidades com maiores médias (com {min_alunos_cidade} ou mais participantes):")
        print(top_cities.rename(columns={'mean': 'Média Geral', 'NO_MUNICIPIO_PROVA': 'Cidade', 'count': 'Nº de Alunos'}).to_string(index=False))

        # -------------------------------------------------------------------
        # ANÁLISE 5: Relação entre Número de Alunos e Nota Média (por Cidade)
        # -------------------------------------------------------------------

        media_cidade_filtrada = rank_cities(df_presentes_todas_provas, min_students=min_alunos_cidade, top_n=len(df_presentes_todas_provas))
        if not media_cidade_filtrada.empty:
            print("\n--- GERANDO GRÁFICO DE DISPERSÃO (ALUNOS x MÉDIA POR CIDADE) ---")
            fig_relacao = px.scatter(
                media_cidade_filtrada,
                x='count',
                y='mean',
                title='Relação entre Nº de alunos e nota média (por cidade)',
                labels={'count': 'Número de alunos na cidade', 'mean': 'Nota média da cidade'},
                hover_data=['NO_MUNICIPIO_PROVA'],
                color='mean',
                color_continuous_scale=px.colors.sequential.Plasma,
                size='count',
                trendline='ols'
            )

            nome_arquivo_dispersao = "grafico_dispersao_cidades.html"
            fig_relacao.write_html(nome_arquivo_dispersao)
            print(f"[SUCESSO] Gráfico de dispersão salvo como {nome_arquivo_dispersao}.")
