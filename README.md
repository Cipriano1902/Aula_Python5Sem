# Aula Python - 5º semestre

Repositório de materiais da disciplina **Linguagem de Programação 5 (LP5)** do curso de **Análise e Desenvolvimento de Sistemas (ADS)**. Aqui estão os exemplos estudados em aula, notebooks, dados e exercícios de Python.

![Capa de Análise de Dados](imagens/capa.jpeg)

## Conteúdo

### Exemplos vistos em aula

Os arquivos da pasta [`python/`](python/) apresentam os conceitos em sequência:

| Arquivo | Conteúdo |
| --- | --- |
| `1_variaveis.py` e `2_aula.py` | Variáveis, tipos de dados, saída e métodos de texto |
| `3_operacoes.py` | Operações aritméticas |
| `4_condicionais_if.py` | Condicionais `if`, `elif` e `else` |
| `5_condicionais_case.py` | Seleção de opções com `match` e `case` |
| `6_while.py` e `7_for.py` | Laços de repetição |
| `8_lista.py` e `9_lista2.py` | Listas, índices e operações com coleções |
| `10_dicionario.py` | Dicionários e listas de registros |
| `Calculadora.py` | Calculadora interativa com operações aritméticas |

### Exercícios

A pasta [`ListaExercicioLP5_Python/`](ListaExercicioLP5_Python/) reúne as soluções da lista:

- Atividades individuais de 01 a 31 e de 33 a 67.
- Atividade 32 sinalizada como pulada.
- Atividade 68: cadastro de alunos organizado em módulos.
- Atividade 69: jogo da velha.

Consulte o [README dos exercícios](ListaExercicioLP5_Python/README.md) para detalhes e comandos de execução.

### Notebooks e análise de dados

Na pasta [`notebooks/`](notebooks/) estão:

- [`into.ipynb`](notebooks/into.ipynb): introdução a arquivos de notebook.
- [`graficos_aluno.ipynb`](notebooks/graficos_aluno.ipynb): exploração de dados de alunos com Pandas e gráficos.
- [`atividade_tratamento_dados.ipynb`](notebooks/atividade_tratamento_dados.ipynb): atividade de limpeza, preparação, codificação e visualização de dados.
- [`dados_alunos_com_nulos.ipynb`](notebooks/dados_alunos_com_nulos.ipynb): exploração e tratamento de dados de alunos com valores ausentes.
- [`estatistica_cartoes.ipynb`](notebooks/estatistica_cartoes.ipynb): tratamento e classificação dos cartões do Campeonato Brasileiro, com comparação de modelos e gráficos.

Os arquivos de dados estão em [`dados/`](dados/):

- [`dataset_tratamento_dados.csv`](dados/dataset_tratamento_dados.csv): base da atividade de tratamento de dados. Contém valores ausentes, linhas repetidas e cabeçalhos repetidos para análise.
- [`dados_alunos.csv`](dados/dados_alunos.csv): dados utilizados pelo notebook de gráficos.
- [`dados_alunos_com_nulos.csv`](dados/dados_alunos_com_nulos.csv): dados de alunos com valores ausentes.
- [`base_dados_graficos.csv`](dados/base_dados_graficos.csv): conjunto de dados para atividades com gráficos.
- [`campeonato-brasileiro-cartoes.csv`](dados/Campeonato/campeonato-brasileiro-cartoes.csv): registros de cartões usados no notebook de estatística de cartões.

#### Estatística de cartões e comparação de modelos

O notebook `estatistica_cartoes.ipynb` carrega o CSV de cartões, trata valores ausentes e minutos com acréscimos, codifica as variáveis categóricas e divide os dados em conjuntos de treino e teste. Em seguida, treina e avalia um `RandomForestClassifier` e um `HistGradientBoostingClassifier`, usando as features rodada, clube, posição, número da camisa e minuto para classificar cartões amarelos e vermelhos.

O notebook gera gráficos para comparar os modelos:

- Curvas ROC com a métrica ROC-AUC.
- Matrizes de confusão para cartões amarelos e vermelhos.
- Importância das variáveis por permutação, medida pela redução média do ROC-AUC.

Embora uma seção do notebook use o nome “LightGBM”, o modelo implementado é o `HistGradientBoostingClassifier` do scikit-learn — não a biblioteca LightGBM. Para executar, abra `notebooks/estatistica_cartoes.ipynb` no VS Code, selecione um kernel Python com `pandas`, `matplotlib` e `scikit-learn` instalados e execute as células em ordem. O caminho do CSV é relativo à pasta `notebooks/`.

#### Atividade de tratamento e preparação de dados

O notebook `atividade_tratamento_dados.ipynb` percorre estas etapas:

1. Carregamento do CSV e inspeção com `shape`, `head()`, `info()` e `describe()`.
2. Identificação de cabeçalhos repetidos. A atividade mantém a primeira coluna de cada nome e descarta as repetições.
3. Contagem e remoção de linhas duplicadas.
4. Análise de valores ausentes e preenchimento de notas e frequência pela mediana, e de curso e modalidade pela moda.
5. Conversão da data de matrícula para datetime e extração de mês e ano.
6. One-hot encoding da modalidade e label encoding do curso, com discussão das limitações do label encoding.
7. Gráficos de distribuição das notas, matrículas por curso, frequência versus nota e evolução mensal das matrículas.

Para executar essa atividade:

1. Abra `notebooks/atividade_tratamento_dados.ipynb` no VS Code e selecione um kernel Python.
2. Instale as dependências do notebook, se necessário:

   ```powershell
   python -m pip install pandas matplotlib scikit-learn ipykernel
   ```

3. Execute as células em ordem, usando **Run All**. O notebook espera encontrar o CSV em `../dados/dataset_tratamento_dados.csv`, relativo à pasta `notebooks/`.

O notebook de gráficos usa `pandas` e `matplotlib`. As dependências Python do projeto estão listadas em [`requirement.txt`](requirement.txt).

### Anotações de Markdown

- [Aula de Markdown](markdown/aula1.md)
- [Navegação](markdown/navegacao.md)

## Como começar

1. Instale o [Python 3.11 ou superior](https://www.python.org/downloads/) e o [Visual Studio Code](https://code.visualstudio.com/).
2. Abra a pasta do projeto no Visual Studio Code.
3. (Opcional) Crie e ative um ambiente virtual no PowerShell:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Instale as dependências declaradas:

   ```powershell
   python -m pip install -r requirement.txt
   ```

5. Para usar o notebook de gráficos, instale também o Matplotlib:

   ```powershell
   python -m pip install matplotlib
   ```

6. Abra um arquivo `.ipynb` no VS Code e selecione o interpretador Python ou kernel do ambiente virtual.

Para executar um exemplo ou exercício pelo terminal, entre na pasta do projeto e rode, por exemplo:

```powershell
python python\1_variaveis.py
python ListaExercicioLP5_Python\atividade_01.py
```

Para as instruções específicas das atividades 68 e 69, consulte o [README dos exercícios](ListaExercicioLP5_Python/README.md).
