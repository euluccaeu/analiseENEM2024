Análise de Dados do ENEM 2024
Este projeto realiza uma análise exploratória dos dados do Exame Nacional do Ensino Médio (ENEM) de 2024. Utilizando um arquivo CSV com os resultados, o script extrai, limpa e analisa as notas dos participantes para gerar insights sobre o desempenho geral, regional e a distribuição de notas.

📊 Análises Realizadas
O script executa uma série de análises para extrair informações relevantes dos dados:

Contagem de Ausentes: Calcula o número total de participantes que faltaram (nota nula) em cada uma das provas (Ciências da Natureza, Ciências Humanas, Linguagens e Códigos, Matemática e Redação).

Média por Disciplina: Calcula a nota média dos participantes presentes em cada disciplina e exibe um gráfico de barras interativo para comparação visual.

Ranking de Estados: Apresenta um ranking com os 3 estados que obtiveram as maiores médias gerais, considerando apenas os alunos que realizaram todas as provas.

Ranking de Cidades: Gera um Top 10 das cidades com as maiores médias gerais. Para garantir relevância estatística, apenas municípios com um número mínimo de 100 participantes são considerados.

Relação Alunos x Nota: Cria um gráfico de dispersão (scatter plot) interativo para analisar a correlação entre o número de participantes em uma cidade e a nota média obtida por eles.

📚 Bibliotecas Utilizadas
Este projeto depende das seguintes bibliotecas Python:

pandas: Para manipulação e análise de dados, sendo a principal ferramenta para carregar e processar o arquivo CSV.

numpy: Para operações numéricas, utilizada em conjunto com o pandas.

plotly.express: Para a criação de gráficos interativos e visualizações de dados dinâmicas.

requests e json: Importadas no script, mas não utilizadas na versão atual. Podem ser reservadas para futuras implementações, como o consumo de uma API de dados.

🚀 Como Executar o Projeto
Siga os passos abaixo para executar a análise em sua máquina local.

1. Pré-requisitos
Garanta que você tenha o Python 3 instalado. Em seguida, instale as bibliotecas necessárias executando o seguinte comando no seu terminal:

Bash

pip install pandas numpy plotly
2. Fonte de Dados
Este script foi projetado para ler os dados a partir de um arquivo chamado RESULTADOS_2024.csv.

Importante: O caminho para o arquivo está definido de forma fixa no código:

Python

caminho_do_arquivo = r"C:\Users\lucca\OneDrive\Documentos\Dados ENEM 2024\DADOS\RESULTADOS_2024.csv"
Você precisará alterar esta linha no arquivo analisandoNotas.py para indicar o local onde o arquivo RESULTADOS_2024.csv se encontra no seu computador.

3. Execução
Com os pré-requisitos instalados e o caminho do arquivo de dados corrigido, basta executar o script:

Bash

python analisandoNotas.py
📈 Resultados Gerados
Ao ser executado, o script produzirá os seguintes resultados:

Saídas no Terminal: Todas as análises textuais, como a contagem de ausentes e os rankings de estados e cidades, serão impressas diretamente no console.

Gráfico de Médias por Disciplina: Uma janela será aberta para exibir um gráfico de barras interativo com as médias de cada prova.

Arquivo grafico_dispersao_cidades.html: Um arquivo HTML será salvo na pasta do projeto. Ele contém o gráfico de dispersão que mostra a relação entre o número de alunos e a nota média por cidade.
