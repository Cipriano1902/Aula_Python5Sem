"""Frontend acadêmico para classificação de cartões no Campeonato Brasileiro.

Instalar: python -m pip install streamlit pandas scikit-learn joblib
Executar: python -m streamlit run app.py
"""
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Previsão de Cartões | Random Forest", page_icon="⚽", layout="wide")

BASE = Path(__file__).resolve().parent
CAMINHO_ANTIGO = BASE / "modelo_cartoes.joblib"
CAMINHO_NOVO = BASE / "modelo_cartoes_historico_2026.joblib"

@st.cache_resource
def carregar_pacote(caminho: str, modificado_em: float):
    # Arquivos joblib devem ser confiáveis: carregá-los executa desserialização Python.
    return joblib.load(caminho)


def obter_pacote(caminho: Path):
    return carregar_pacote(str(caminho), caminho.stat().st_mtime)


def nomes_categorias(pacote, tipo):
    if tipo == "novo":
        pipe = pacote["pipeline"]
        prep = pipe.named_steps["preprocessamento"]
        enc = prep.named_transformers_["categorico"].named_steps["encoder"]
        # A ordem declarada no notebook é ['clube', 'posicao'].
        return sorted(str(item) for item in enc.categories_[0]), sorted(str(item) for item in enc.categories_[1])
    mapas = pacote["mapas"]
    return sorted(mapas["clube"].keys()), sorted(mapas["posicao"].keys())


@st.cache_data(show_spinner=False)
def carregar_atletas(caminho: str, alterado_em: float):
    """Carrega somente dados para interface; não participa da inferência."""
    arquivo = Path(caminho)
    if arquivo.suffix == ".parquet":
        dados = pd.read_parquet(arquivo, columns=[
            "temporada", "clube", "atleta", "posicao", "num_camisa"
        ])
    else:
        dados = pd.read_csv(arquivo, usecols=[
            "clube", "atleta", "posicao", "num_camisa"
        ])
        dados["temporada"] = "Histórico (sem ano identificado)"
    for coluna in ["clube", "atleta", "posicao"]:
        dados[coluna] = dados[coluna].astype("string").str.strip()
    dados = dados.dropna(subset=["clube", "atleta"])
    dados = dados[(dados["clube"] != "") & (dados["atleta"] != "")]
    dados["num_camisa"] = pd.to_numeric(dados["num_camisa"], errors="coerce")
    return dados


def encontrar_base_atletas():
    """Usa a base histórica do projeto, sem exigir mudanças nos notebooks."""
    candidatos = [
        BASE.parent / "brasileirao-dataset" / "datalake" / "silver" / "cartoes.parquet",
        BASE.parent / "brasileirao-dataset" / "datalake" / "bronze" / "csv" / "campeonato-brasileiro-cartoes.csv",
        BASE.parent / "dados" / "campeonato-brasileiro-cartoes.csv",
        BASE / "campeonato-brasileiro-cartoes.csv",
    ]
    return next((arq for arq in candidatos if arq.is_file()), None)


# Traduções somente para apresentação. Os códigos originais continuam indo para a IA.
# As siglas são interpretações usuais das posições no futebol.
ROTULOS_POSICAO = {
    "F": "Atacante",
    "FW": "Atacante",
    "M": "Meio-campo",
    "MF": "Meio-campo",
    "D": "Defensor",
    "DF": "Defensor",
    "G": "Goleiro",
    "GK": "Goleiro",
    "Zagueiro": "Zagueiro",
    "Zagueira": "Zagueira",
    "Atacante": "Atacante",
    "Meio-campo": "Meio-campo",
    "Goleiro": "Goleiro",
}

def rotulo_posicao(codigo):
    """Apresenta uma descrição amigável sem alterar a categoria usada pela IA."""
    if pd.isna(codigo):
        return "Posição não informada"
    valor = str(codigo).strip()
    if valor.lower() in {"desconhecido", "nan", "none", ""}:
        return "Posição não informada"
    descricao = ROTULOS_POSICAO.get(valor)
    if descricao is None:
        return valor  # Sigla preservada, sem inventar uma tradução.
    if valor == descricao:
        return descricao
    return f"{descricao} ({valor})"


def prever(pacote, tipo, rodada, clube, posicao, camisa, minuto):
    if tipo == "novo":
        entrada = pd.DataFrame([{
            "rodada": int(rodada), "clube": clube, "posicao": posicao,
            "num_camisa": float(camisa) if camisa is not None else float("nan"),
            "minuto": float(minuto),
        }])[pacote["features"]]
        modelo = pacote["pipeline"]
        classes = list(modelo.named_steps["modelo"].classes_)
    else:
        mapas = pacote["mapas"]
        entrada = pd.DataFrame([{
            "rodata": int(rodada),
            "clube": mapas["clube"][clube],
            "posicao": mapas["posicao"][posicao],
            "num_camisa": float(camisa) if camisa is not None else -1,
            "minuto": float(minuto),
        }])[pacote["features"]]
        modelo = pacote["modelo"]
        classes = list(modelo.classes_)
    prob = modelo.predict_proba(entrada)[0]
    p_vermelho = float(prob[classes.index(1)])
    p_amarelo = float(prob[classes.index(0)])
    classe = int(modelo.predict(entrada)[0])
    return classe, p_amarelo, p_vermelho


st.title("⚽ Previsão de cartões — Campeonato Brasileiro")
st.caption("Projeto acadêmico de Machine Learning | Random Forest | 70% treino · 30% validação")

modelos = {}
if CAMINHO_NOVO.exists():
    modelos["Histórico 2003–2025 (avaliado em 2026)"] = (CAMINHO_NOVO, "novo")
if CAMINHO_ANTIGO.exists():
    modelos["Modelo original"] = (CAMINHO_ANTIGO, "antigo")
if not modelos:
    st.error("Nenhum modelo .joblib encontrado na pasta do app.py. Exporte primeiro os modelos no notebook.")
    st.stop()

selecao = st.selectbox("Modelo utilizado na previsão", list(modelos.keys()))
caminho, tipo = modelos[selecao]
try:
    pacote = obter_pacote(caminho)
    clubes, posicoes = nomes_categorias(pacote, tipo)
except Exception as exc:
    st.error(f"Falha ao carregar o modelo: {exc}")
    st.stop()

aba_previsao, aba_analise = st.tabs(["🎯 Previsão", "📊 Avaliação dos modelos"])

with aba_previsao:
    st.subheader("Informe os dados do registro")
    base_atletas = encontrar_base_atletas()
    atletas = None
    if base_atletas:
        try:
            atletas = carregar_atletas(str(base_atletas), base_atletas.stat().st_mtime)
        except Exception as erro:
            st.warning(f"A lista de atletas não pôde ser carregada ({erro}). A previsão manual permanece disponível.")

    temporada_escolhida = None
    lista_clubes = clubes
    if atletas is not None and not atletas.empty:
        temporadas = sorted(
            atletas["temporada"].dropna().unique().tolist(),
            key=lambda t: str(t), reverse=True
        )
        # Temporadas numéricas são provenientes do parquet histórico.
        temporada_escolhida = st.selectbox("Temporada dos registros de atletas", temporadas)
        atletas_temporada = atletas[atletas["temporada"] == temporada_escolhida]
        clubes_na_temporada = set(atletas_temporada["clube"].dropna().tolist())
        clubes_comuns = sorted(set(clubes).intersection(clubes_na_temporada))
        if clubes_comuns:
            lista_clubes = clubes_comuns
        else:
            st.info("Não existem clubes em comum entre esta temporada e o modelo selecionado. Mostrando todos os clubes do modelo.")

    # Fora do formulário: a escolha do clube atualiza imediatamente a lista de atletas.
    clube = st.selectbox("Clube", lista_clubes)
    atleta_selecionado = None
    perfil = None
    if atletas is not None and not atletas.empty and temporada_escolhida is not None:
        candidatos = atletas[
            (atletas["temporada"] == temporada_escolhida) &
            (atletas["clube"] == clube)
        ]
        nomes = sorted(candidatos["atleta"].dropna().unique().tolist())
        if nomes:
            atleta_selecionado = st.selectbox(
                "Atleta (jogadores com cartão registrado)",
                ["Não selecionar atleta"] + nomes,
                help="Lista extraída dos cartões registrados; não representa o elenco completo."
            )
            if atleta_selecionado == "Não selecionar atleta":
                atleta_selecionado = None
            else:
                registros = candidatos[candidatos["atleta"] == atleta_selecionado]
                perfil = registros.iloc[-1]
                st.caption(
                    "Atleta selecionado: " + atleta_selecionado +
                    " · Clube: " + clube +
                    " · Temporada: " + str(temporada_escolhida) +
                    " · Posição cadastrada: " + rotulo_posicao(perfil["posicao"]) +
                    " · Apenas contexto informativo (não utilizado como variável da IA)."
                )
        else:
            st.info("Nenhum atleta com cartão registrado para esse clube e temporada; é possível continuar sem nome.")
    elif atletas is None:
        st.info("Para listar atletas, mantenha o arquivo cartoes.parquet na pasta brasileirao-dataset/datalake/silver.")

    posicao_inicial = 0
    camisa_inicial = 10
    if perfil is not None:
        if pd.notna(perfil["posicao"]) and str(perfil["posicao"]) in posicoes:
            posicao_inicial = posicoes.index(str(perfil["posicao"]))
        if pd.notna(perfil["num_camisa"]):
            camisa_inicial = max(0, min(999, int(perfil["num_camisa"])))

    with st.form("form_previsao"):
        a, b = st.columns(2)
        with a:
            rodada = st.number_input("Rodada", min_value=1, max_value=38, value=10, step=1)
            posicao = st.selectbox(
                "Posição", posicoes, index=posicao_inicial,
                format_func=rotulo_posicao,
                help="A descrição é apenas visual. O código original é preservado para o modelo."
            )
        with b:
            numero_desconhecido = st.checkbox("Número da camisa desconhecido", value=False)
            camisa = st.number_input("Número da camisa", min_value=0, max_value=999,
                                     value=camisa_inicial, step=1, disabled=numero_desconhecido)
            minuto = st.number_input("Minuto da ocorrência", min_value=0.0, max_value=200.0,
                                     value=45.0, step=1.0,
                                     help="Exemplo: 45+2 deve ser informado como 47")
        enviar = st.form_submit_button("Prever cartão", use_container_width=True)

    if enviar:
        try:
            classe, p_amarelo, p_vermelho = prever(
                pacote, tipo, rodada, clube, posicao,
                None if numero_desconhecido else camisa, minuto
            )
            st.subheader("Resultado da IA")
            st.caption(f"Posição informada: {rotulo_posicao(posicao)}")
            if atleta_selecionado:
                st.write(f"**Atleta:** {atleta_selecionado}  |  **Clube:** {clube}  |  **Temporada consultada:** {temporada_escolhida}")
            else:
                st.write(f"**Clube:** {clube}  |  **Atleta:** não selecionado")
            st.info(f"Classificação estimada: cartão **{'VERMELHO' if classe == 1 else 'AMARELO'}**")
            c1, c2 = st.columns(2)
            c1.metric("Probabilidade estimada de amarelo", f"{p_amarelo:.1%}")
            c2.metric("Probabilidade estimada de vermelho", f"{p_vermelho:.1%}")
            st.progress(p_vermelho, text="Probabilidade estimada de cartão vermelho")
            st.caption("Limite de decisão padrão: 0,50. As probabilidades do Random Forest não são necessariamente calibradas.")
            st.caption("O nome do atleta é exibido para identificação, mas não é utilizado nas previsões. A seleção não confirma a participação em uma partida específica.")
        except Exception as exc:
            st.error(f"Não foi possível realizar a previsão: {exc}")

    st.warning("O modelo classifica o tipo de um cartão em um registro hipotético. Não prevê se o jogador receberá cartão em uma partida. Não use para decisões reais ou apostas.")

with aba_analise:
    st.subheader("Validação histórica e avaliação temporal")
    st.write("O modelo novo foi treinado com 70% dos registros históricos de 2003–2025, validado nos 30% restantes e avaliado separadamente com 975 registros parciais de 2026 (rodadas 1 a 19).")
    matriz = {
        "Original · 70/30": [[5011, 948], [221, 105]],
        "Histórico · 70/30": [[10795, 2331], [387, 499]],
        "Temporal · 2026": [[671, 241], [47, 16]],
    }

    metricas = pd.DataFrame([
        {"Conjunto": "Original · 70/30", "Registros": 6285, "Acurácia": 0.8140015910898966,
         "ROC-AUC": 0.6328909614471897, "Recall vermelho": 0.3220858895705521, "F1 vermelho": 0.15228426395939088},
        {"Conjunto": "Histórico · 70/30", "Registros": 14012, "Acurácia": 0.806023408506994,
         "ROC-AUC": 0.774964968808998, "Recall vermelho": 0.5632054176072234, "F1 vermelho": 0.26856835306781485},
        {"Conjunto": "Temporal · 2026", "Registros": 975, "Acurácia": 0.7046153846153846,
         "ROC-AUC": 0.5056739069896965, "Recall vermelho": 0.25396825396825395, "F1 vermelho": 0.1},
    ])
    # Precisão da classe vermelha: VP / (VP + FP), a partir das matrizes.
    metricas.insert(4, "Precisão vermelho", [
        matriz[c][1][1] / (matriz[c][1][1] + matriz[c][0][1])
        if matriz[c][1][1] + matriz[c][0][1] else 0.0
        for c in metricas["Conjunto"]
    ])
    st.dataframe(metricas.style.format({
        "Acurácia": "{:.2%}", "ROC-AUC": "{:.4f}", "Precisão vermelho": "{:.2%}", "Recall vermelho": "{:.2%}", "F1 vermelho": "{:.3f}"
    }), use_container_width=True, hide_index=True)
    st.caption("Métricas reproduzidas das execuções dos notebooks; precisão calculada a partir das matrizes de confusão exibidas. Os conjuntos de validação dos dois modelos são diferentes.")
    st.markdown("#### Comparação das métricas")
    graf = metricas.melt(
        id_vars="Conjunto",
        value_vars=["Acurácia", "ROC-AUC", "Precisão vermelho", "Recall vermelho"],
        var_name="Métrica",
        value_name="Valor",
    )
    graf["Percentual"] = graf["Valor"] * 100
    grafico = (
        alt.Chart(graf)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("Conjunto:N", title=None, sort=list(metricas["Conjunto"]),
                    axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Métrica:N", sort=["Acurácia", "ROC-AUC", "Precisão vermelho", "Recall vermelho"]),
            y=alt.Y("Percentual:Q", title="Valor (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("Métrica:N", title="Indicador",
                            sort=["Acurácia", "ROC-AUC", "Precisão vermelho", "Recall vermelho"]),
            tooltip=[
                alt.Tooltip("Conjunto:N", title="Experimento"),
                alt.Tooltip("Métrica:N"),
                alt.Tooltip("Percentual:Q", title="Valor (%)", format=".2f"),
            ],
        )
        .properties(height=340)
    )
    st.altair_chart(grafico, use_container_width=True)
    st.caption("Barras agrupadas: cada métrica é independente e varia de 0% a 100%. ROC-AUC foi multiplicado por 100 apenas para visualização.")
    st.markdown("#### Interpretação dos resultados")
    st.write(
        "Na validação histórica, o Random Forest alcançou ROC-AUC de 0,7750; "
        "na avaliação temporal de 2026, o resultado caiu para 0,5057. "
        "Isso indica dificuldade de generalização para os registros da temporada posterior. "
        "A precisão para cartões vermelhos continua baixa, portanto o modelo é experimental."
    )

    titulo_matriz = st.selectbox("Matriz de confusão", list(matriz.keys()))
    st.dataframe(pd.DataFrame(
        matriz[titulo_matriz],
        index=["Real amarelo", "Real vermelho"],
        columns=["Previsto amarelo", "Previsto vermelho"]
    ), use_container_width=True)
    st.caption("A previsão de 2026 mostrou ROC-AUC próximo de 0,50. O desempenho na temporada posterior foi inferior ao histórico. Os 975 registros cobrem somente parte do campeonato.")
    st.info("As curvas ROC completas exigem os rótulos reais e probabilidades de cada registro, que não foram exportados no .joblib. O painel mostra ROC-AUC e matrizes de confusão sem inventar curvas.")
