# Roteiro de prática — Tratamento de valores nulos com Pandas

## Objetivo
Praticar identificação e tratamento de valores ausentes em um dataset de alunos, com foco em `isna()`, `dropna()`, `fillna()` e `drop(columns=...)`.

## Arquivo
Use `dados_alunos_com_nulos.csv`. Ele possui 100 registros e colunas com diferentes níveis de ausência.

## 1. Carregar os dados
```python
import pandas as pd

df = pd.read_csv('../dados/dados_alunos_com_nulos.csv')
print(df.head())
```

## 2. Conhecer a estrutura
```python
print(df.shape)
print(df.columns)
print(df.info())
```

## 3. Localizar valores nulos
```python
print(df.isna().sum())
```
Para remover apenas as colunas em que todos os valores são nulos, use:

df_sem_colunas_vazias = df_original.dropna(
    axis=1,
    how='all'
```
)

Para visualizar também o percentual de nulos por coluna:
```python
percentual_nulos = df.isna().mean() * 100
print(percentual_nulos.sort_values(ascending=False))
```

## 4. Identificar colunas candidatas à exclusão
Considere inicialmente excluir colunas com mais de 60% de valores nulos.

```python
percentual_nulos = df.isna().mean() * 100
colunas_excluir = percentual_nulos[percentual_nulos > 60].index
print(colunas_excluir)
```

## 5. Remover colunas com muitos nulos
Forma automática:
```python
df_limpo = df.drop(columns=colunas_excluir)
```

Forma manual, depois de analisar o resultado:
```python
df_limpo = df.drop(columns=[
    "email_alternativo",
    "endereco_complemento",
    "turma_backup",
    "observacoes"
])
```

## 6. Tratar colunas com poucos nulos
Algumas colunas possuem poucos valores ausentes e não precisam necessariamente ser excluídas.

Remover apenas as linhas sem nota final:
```python
df_limpo = df_limpo.dropna(subset=["nota_final"])
```

Preencher curso ausente:
```python
df_limpo["curso"] = df_limpo["curso"].fillna("Não informado")
```

Preencher faltas com a mediana:
```python
df_limpo["faltas"] = df_limpo["faltas"].fillna(df_limpo["faltas"].median())
```

## 7. Comparar antes e depois
```python
print("Antes:", df.shape)
print("Depois:", df_limpo.shape)
print(df_limpo.isna().sum())
```

## 8. Salvar a base tratada
```python
df_limpo.to_csv("dados_alunos_tratados.csv", index=False)
```

## Exercícios propostos
1. Liste a quantidade e o percentual de nulos por coluna.
2. Descubra quais colunas têm mais de 60% de ausência.
3. Remova essas colunas usando `drop(columns=...)`.
4. Exclua apenas as linhas onde `nota_final` estiver vazia.
5. Preencha `curso` vazio com `Não informado`.
6. Preencha `faltas` vazias com a mediana da coluna.
7. Analise `telefone` e `bolsa_percentual`: justifique se você excluiria, preencheria ou manteria cada uma.
8. Compare o número de linhas e colunas antes e depois do tratamento.
9. Gere um novo CSV chamado `dados_alunos_tratados.csv`.
10. Explique por que excluir automaticamente qualquer coluna que tenha pelo menos um valor nulo pode causar perda de informação útil.

## Resultado esperado para discussão
As colunas com grande quantidade de dados ausentes são boas candidatas a `drop(columns=...)`. Já colunas com poucos valores nulos podem ser tratadas linha a linha ou preenchidas, dependendo do significado da variável. O objetivo é evitar remover informação útil sem análise prévia.
