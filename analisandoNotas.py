# ANÁLISE COMPLETA DE DADOS DO ENEM DE 2024 #

# P0: Importação de bibliotecas

import os
import sys

import pandas as pd
import numpy as np
import plotly.express as px

print("--- INICIANDO ANÁLISE DE DADOS DO ENEM DE 2024 ---")

# P1: Carregamento dos dados do arquivo CSV

df = pd.DataFrame()
try:
    caminho_do_arquivo = os.environ.get("ENEM_CSV_PATH")
    if not caminho_do_arquivo:
        if len(sys.argv) > 1:
            caminho_do_arquivo = sys.argv[1]
        else:
            caminho_do_arquivo = "RESULTADOS_2024.csv"
    df = pd.read_csv(caminho_do_arquivo, encoding='latin1', sep=';')
    print("\n[SUCESSO] DataFrame carregado.")

except FileNotFoundError:
    print(f"\n[ERRO] Arquivo não encontrado. Defina ENEM_CSV_PATH ou passe o caminho como argumento.")
    df = pd.DataFrame()
except Exception:
    print("\n[ERRO] Ocorreu um erro inesperado ao carregar o arquivo.")

if not df.empty:
  
    # P2: Definição e Limpeza das Colunas de Notas
    
    colunas_notas = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']

    for col in colunas_notas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        else:
            print(f"[AVISO] Coluna de nota '{col}' não encontrada no arquivo.")

    # ----------------------------------------------------------------
    # ANÁLISE 1: Contagem de Alunos Ausentes
    # ----------------------------------------------------------------

    print("\n--- ANÁLISE DE AUSENTES ---")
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
    
    print("\n--- MÉDIA POR DISCIPLINA ---")
    media_por_disciplina = df[colunas_notas].mean()
    print("Média de nota (somente participantes com nota válida):")
    print(media_por_disciplina.round(2))

    fig_medias = px.bar(
        x=media_por_disciplina.index, y=media_por_disciplina.values,
        title='Média Geral por Disciplina', labels={'x': 'Disciplina', 'y': 'Nota Média'}, text_auto=True
    )
    fig_medias.update_traces(texttemplate='%{y:.2f}', textposition='outside')
    fig_medias.show()
    
   
    # P3: Preparação dos Dados para Análises de Ranking
    
    df_presentes_todas_provas = df.dropna(subset=colunas_notas).copy()
    df_presentes_todas_provas['NOTA_MEDIA_GERAL'] = df_presentes_todas_provas[colunas_notas].mean(axis=1)
    print(f"\nAnálises de Ranking serão feitas com {len(df_presentes_todas_provas)} participantes que realizaram TODAS as provas.")

    if not df_presentes_todas_provas.empty:

        # ----------------------------------------------------------------
        # ANÁLISE 3: Ranking de Estados com Maiores Médias
        # ----------------------------------------------------------------
        print("\n--- RANKING DE ESTADOS ---")
        media_por_estado = df_presentes_todas_provas.groupby('SG_UF_PROVA')['NOTA_MEDIA_GERAL'].mean().sort_values(ascending=False).reset_index()
        print("Top 3 Estados com maiores médias (alunos que fizeram todas as provas):")
        print(media_por_estado.head(3).to_string(index=False))

        # ----------------------------------------------------------------
        # ANÁLISE 4: Ranking por CIDADE
        # ----------------------------------------------------------------
        print("\n--- RANKING POR CIDADE ---")
        
        media_por_cidade = df_presentes_todas_provas.groupby('NO_MUNICIPIO_PROVA')['NOTA_MEDIA_GERAL'].agg(['mean', 'count']).reset_index()
        
        min_alunos_cidade = 100 # Mínimo de 100 participantes para a cidade entrar no ranking
        media_cidade_filtrada = media_por_cidade[media_por_cidade['count'] >= min_alunos_cidade]
        
        top_10_cidades = media_cidade_filtrada.sort_values(by='mean', ascending=False).head(10)

        print(f"Top 10 Cidades com maiores médias (com {min_alunos_cidade} ou mais participantes):")
        print(top_10_cidades.rename(columns={'mean': 'Média Geral', 'NO_MUNICIPIO_PROVA': 'Cidade', 'count': 'Nº de Alunos'}).to_string(index=False))
 
        # -------------------------------------------------------------------
        # ANÁLISE 5: Relação entre Número de Alunos e Nota Média (por Cidade)
        # -------------------------------------------------------------------
        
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
