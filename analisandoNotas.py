# ANÁLISE COMPLETA DE DADOS DO ENEM DE 2024 #

# P0: Importação de bibliotecas

import sys
import pandas as pd
import numpy as np
import plotly.express as px

print("--- INICIANDO ANÁLISE DE DADOS DO ENEM DE 2024 ---")

# P1: Carregamento dos dados do arquivo CSV

caminho_do_arquivo = r"C:\Users\lucca\OneDrive\Documentos\Dados ENEM 2024\DADOS\RESULTADOS_2024.csv"
try:
    df = pd.read_csv(caminho_do_arquivo, encoding='latin1', sep=';')
    print("\n[SUCESSO] DataFrame carregado.")
except FileNotFoundError:
    print(f"\n[ERRO FATAL] Arquivo não encontrado no caminho: {caminho_do_arquivo}")
    sys.exit(1)
except pd.errors.ParserError as e:
    print(f"\n[ERRO FATAL] Falha ao interpretar o CSV: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n[ERRO FATAL] Ocorreu um erro inesperado ao carregar o arquivo: {e}")
    sys.exit(1)

if df.empty:
    print("\n[ERRO FATAL] O arquivo foi carregado, mas está vazio.")
    sys.exit(1)

# P2: Definição e Limpeza das Colunas de Notas

colunas_notas_esperadas = ['NU_NOTA_CN', 'NU_NOTA_CH', 'NU_NOTA_LC', 'NU_NOTA_MT', 'NU_NOTA_REDACAO']
colunas_notas = [col for col in colunas_notas_esperadas if col in df.columns]

colunas_faltantes = set(colunas_notas_esperadas) - set(colunas_notas)
if colunas_faltantes:
    print(f"[AVISO] Colunas de nota não encontradas no arquivo: {', '.join(sorted(colunas_faltantes))}")

if not colunas_notas:
    print("\n[ERRO FATAL] Nenhuma coluna de nota foi encontrada no arquivo. Encerrando análise.")
    sys.exit(1)

for col in colunas_notas:
    df[col] = pd.to_numeric(df[col], errors='coerce')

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

try:
    fig_medias = px.bar(
        x=media_por_disciplina.index, y=media_por_disciplina.values,
        title='Média Geral por Disciplina', labels={'x': 'Disciplina', 'y': 'Nota Média'}, text_auto=True
    )
    fig_medias.update_traces(texttemplate='%{y:.2f}', textposition='outside')
    fig_medias.show()
except Exception as e:
    print(f"[AVISO] Não foi possível exibir o gráfico de médias: {e}")

# P3: Preparação dos Dados para Análises de Ranking

df_presentes_todas_provas = df.dropna(subset=colunas_notas).copy()
df_presentes_todas_provas['NOTA_MEDIA_GERAL'] = df_presentes_todas_provas[colunas_notas].mean(axis=1)
print(f"\nAnálises de Ranking serão feitas com {len(df_presentes_todas_provas)} participantes que realizaram TODAS as provas.")

if df_presentes_todas_provas.empty:
    print("[AVISO] Nenhum participante completou todas as provas. Análises de ranking não serão realizadas.")
else:

    # ----------------------------------------------------------------
    # ANÁLISE 3: Ranking de Estados com Maiores Médias
    # ----------------------------------------------------------------
    coluna_estado = 'SG_UF_PROVA'
    if coluna_estado not in df_presentes_todas_provas.columns:
        print(f"[AVISO] Coluna '{coluna_estado}' não encontrada. Ranking de estados não será gerado.")
    else:
        print("\n--- RANKING DE ESTADOS ---")
        media_por_estado = df_presentes_todas_provas.groupby(coluna_estado)['NOTA_MEDIA_GERAL'].mean().sort_values(ascending=False).reset_index()
        print("Top 3 Estados com maiores médias (alunos que fizeram todas as provas):")
        print(media_por_estado.head(3).to_string(index=False))

    # ----------------------------------------------------------------
    # ANÁLISE 4: Ranking por CIDADE
    # ----------------------------------------------------------------
    coluna_cidade = 'NO_MUNICIPIO_PROVA'
    if coluna_cidade not in df_presentes_todas_provas.columns:
        print(f"[AVISO] Coluna '{coluna_cidade}' não encontrada. Ranking de cidades não será gerado.")
    else:
        print("\n--- RANKING POR CIDADE ---")

        media_por_cidade = df_presentes_todas_provas.groupby(coluna_cidade)['NOTA_MEDIA_GERAL'].agg(['mean', 'count']).reset_index()

        min_alunos_cidade = 100
        media_cidade_filtrada = media_por_cidade[media_por_cidade['count'] >= min_alunos_cidade]

        if media_cidade_filtrada.empty:
            print(f"[AVISO] Nenhuma cidade possui {min_alunos_cidade} ou mais participantes. Ranking de cidades não será gerado.")
        else:
            top_10_cidades = media_cidade_filtrada.sort_values(by='mean', ascending=False).head(10)

            print(f"Top 10 Cidades com maiores médias (com {min_alunos_cidade} ou mais participantes):")
            print(top_10_cidades.rename(columns={'mean': 'Média Geral', coluna_cidade: 'Cidade', 'count': 'Nº de Alunos'}).to_string(index=False))

            # -------------------------------------------------------------------
            # ANÁLISE 5: Relação entre Número de Alunos e Nota Média (por Cidade)
            # -------------------------------------------------------------------

            print("\n--- GERANDO GRÁFICO DE DISPERSÃO (ALUNOS x MÉDIA POR CIDADE) ---")
            try:
                fig_relacao = px.scatter(
                    media_cidade_filtrada,
                    x='count',
                    y='mean',
                    title='Relação entre Nº de alunos e nota média (por cidade)',
                    labels={'count': 'Número de alunos na cidade', 'mean': 'Nota média da cidade'},
                    hover_data=[coluna_cidade],
                    color='mean',
                    color_continuous_scale=px.colors.sequential.Plasma,
                    size='count',
                    trendline='ols'
                )

                nome_arquivo_dispersao = "grafico_dispersao_cidades.html"
                fig_relacao.write_html(nome_arquivo_dispersao)
                print(f"[SUCESSO] Gráfico de dispersão salvo como {nome_arquivo_dispersao}.")
            except ImportError as e:
                print(f"[AVISO] Dependência ausente para gerar o gráfico de dispersão (ex: statsmodels para trendline): {e}")
            except IOError as e:
                print(f"[ERRO] Falha ao salvar o gráfico de dispersão: {e}")
            except Exception as e:
                print(f"[ERRO] Ocorreu um erro inesperado ao gerar o gráfico de dispersão: {e}")

print("\n--- ANÁLISE FINALIZADA ---")
