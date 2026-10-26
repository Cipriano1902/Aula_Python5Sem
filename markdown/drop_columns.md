# 🐼 Pandas — Drop Columns

## 1. Importar o Pandas

```python
import pandas as pd
```

---

## 2. Carregar os dados reais

```python
df_dados_alunos_com_nulos = pd.read_csv('../dados/dados_alunos_com_nulos.csv')
```

> Ajustar o caminho e o nome do CSV usado em sala.

---

## 3. Visualizar os dados

Primeiras linhas:

```python
df_original.head()
```

Quantidade de linhas e colunas:

```python
df_original.shape
```

Listar as colunas:

```python
df_original.columns
```

Visualizar os nomes das colunas como DataFrame:

```python
pd.DataFrame(df_original.columns, columns=['Colunas'])
```

---
## 3.1 Contar valores nulos

Para verificar quantos valores nulos existem em cada coluna:

```python
df_original.isna().sum()
```

Para contar o total de valores nulos em todo o DataFrame:

```python
df_original.isna().sum().sum()
```
Para remover apenas as colunas em que todos os valores são nulos, use:

df_sem_colunas_vazias = df_original.dropna(
    axis=1,
    how='all'
```
)
### Lembrar

```text
isna()             → identifica valores nulos
sum()              → conta os nulos por coluna
sum().sum()        → conta todos os nulos do DataFrame
```

Esses comandos ajudam a identificar a quantidade de dados ausentes antes de decidir se alguma coluna deve ser removida.

# DROP COLUMNS

## 4. Remover uma coluna

```python
df_novo = df_original.drop(
    columns=['nome_da_coluna']
)
```

### Exemplo

```python
df_novo = df_original.drop(
    columns=['observacoes']
)
```

---
## 4.1 Remover colunas com valores nulos usando `dropna()`

Também podemos remover colunas com valores nulos utilizando `dropna()` com `axis=1`.

```python
df_sem_nulos_colunas = df_original.dropna(axis=1)
```

### Lembrar

```text
dropna()          → por padrão remove linhas com nulos
dropna(axis=1)    → remove colunas com nulos
```

Esse comando deve ser usado com cuidado, pois uma coluna será removida mesmo que tenha apenas um valor nulo.

Para verificar o resultado:

```python
df_sem_nulos_colunas.columns
```

Ou comparar as dimensões:

```python
print("Original:", df_original.shape)
print("Após dropna:", df_sem_nulos_colunas.shape)
```

## 5. Remover várias colunas

```python
df_novo = df_original.drop(
    columns=['coluna1', 'coluna2', 'coluna3']
)
```

---

## 6. Outra forma: `axis=1`

Uma coluna:

```python
df_novo = df_original.drop(
    'nome_da_coluna',
    axis=1
)
```

Várias colunas:

```python
df_novo = df_original.drop(
    ['coluna1', 'coluna2'],
    axis=1
)
```

### Lembrar

```text
axis=0 → linhas
axis=1 → colunas
```

Para apresentação, preferir:

```python
df.drop(columns=['coluna'])
```

porque fica mais explícito.

---

## 7. Conferir se a coluna foi removida

```python
'nome_da_coluna' in df_novo.columns
```

Resultado:

```text
False
```

significa que a coluna não existe mais no novo DataFrame.

Também posso conferir com:

```python
df_novo.columns
```

ou:

```python
df_novo.head()
```

---

## 8. Comparar antes e depois

```python
print("Original:", df_original.shape)
print("Novo:", df_novo.shape)
```

Se apenas colunas foram removidas:

- número de linhas permanece igual;
- número de colunas diminui.

---

# Estruturas para memorizar

### Uma coluna

```python
novo_df = df_original.drop(columns=['coluna'])
```

### Várias colunas

```python
novo_df = df_original.drop(
    columns=['coluna1', 'coluna2']
)
```

### Usando `axis`

```python
novo_df = df_original.drop('coluna', axis=1)
```

---

# 💡 Importância do Drop Columns

O `drop columns` permite remover variáveis que não são necessárias para determinada análise.

Pode ser útil para:

- reduzir informações irrelevantes;
- deixar o DataFrame mais organizado;
- facilitar análises posteriores;
- eliminar colunas que não serão utilizadas;
- trabalhar apenas com as variáveis importantes para o objetivo da análise.

**Importante:** uma coluna deve ser analisada antes de ser removida para evitar perda de informação útil.

---

# 🎤 Frase para a apresentação

> “O método `drop()` permite remover linhas ou colunas de um DataFrame. Como o foco aqui é Drop Columns, utilizamos `columns=` ou `axis=1` para indicar que queremos excluir uma ou mais colunas. A remoção deve ser feita após avaliar se aquela informação é realmente necessária para a análise.”