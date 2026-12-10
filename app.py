"""Web App de análise da popularidade de nomes no Brasil.

Consome a API de Nomes do IBGE (Censo 2010) para exibir a frequência
de um nome no país, sua evolução por décadas, sua distribuição pelos
estados e regiões, e permitir a comparação entre vários nomes.
"""

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_NOMES = "https://servicodados.ibge.gov.br/api/v2/censos/nomes"
API_ESTADOS = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"
TIMEOUT = 15

SEXOS = {"Todos": None, "Feminino": "F", "Masculino": "M"}


class ErroAPI(Exception):
    """Falha de comunicação com a API ou resposta inválida."""


# ---------------------------------------------------------------------------
# Comunicação com a API
# ---------------------------------------------------------------------------


def requisitar_json(url, params=None):
    """Faz uma requisição GET e devolve o corpo já convertido de JSON.

    Converte as exceções do `requests` em ErroAPI com mensagens amigáveis,
    para que a interface trate todos os problemas de rede em um só lugar.
    """
    try:
        resposta = requests.get(url, params=params, timeout=TIMEOUT)
        resposta.raise_for_status()
        return resposta.json()
    except requests.exceptions.ConnectionError as erro:
        raise ErroAPI("Não foi possível conectar à API do IBGE. Verifique sua conexão.") from erro
    except requests.exceptions.Timeout as erro:
        raise ErroAPI("A API do IBGE demorou demais para responder. Tente novamente.") from erro
    except requests.exceptions.HTTPError as erro:
        raise ErroAPI(f"A API do IBGE retornou erro HTTP {resposta.status_code}.") from erro
    except ValueError as erro:
        raise ErroAPI("A API do IBGE retornou uma resposta em formato inválido.") from erro


@st.cache_data(ttl=86400, show_spinner=False)
def buscar_estados():
    """Retorna um dicionário {código IBGE da UF: dados da UF} usado para traduzir os códigos."""
    estados = requisitar_json(API_ESTADOS)
    return {
        str(uf["id"]): {"sigla": uf["sigla"], "nome": uf["nome"], "regiao": uf["regiao"]["nome"]}
        for uf in estados
    }


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_frequencia_por_decada(nome, sexo=None):
    """Consulta a frequência do nome por década no Brasil.

    Endpoint: GET /api/v2/censos/nomes/{nome}?sexo=F|M
    Retorna a lista `res` com pares período/frequência, ou [] se o nome não existir.
    """
    params = {"sexo": sexo} if sexo else None
    dados = requisitar_json(f"{API_NOMES}/{nome}", params)
    if not isinstance(dados, list):
        raise ErroAPI("A API do IBGE retornou dados em formato inesperado.")
    return dados[0]["res"] if dados else []


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_frequencia_por_uf(nome, sexo=None):
    """Consulta a frequência do nome agrupada por estado.

    Endpoint: GET /api/v2/censos/nomes/{nome}?groupBy=UF
    Cada item traz o código da UF, a frequência, a população e a proporção por 100 mil habitantes.
    """
    params = {"groupBy": "UF"}
    if sexo:
        params["sexo"] = sexo
    dados = requisitar_json(f"{API_NOMES}/{nome}", params)
    if not isinstance(dados, list):
        raise ErroAPI("A API do IBGE retornou dados em formato inesperado.")
    return [{"codigo": item["localidade"], **item["res"][0]} for item in dados if item.get("res")]


# ---------------------------------------------------------------------------
# Tratamento dos dados
# ---------------------------------------------------------------------------


def formatar_periodo(periodo):
    """Converte o formato do IBGE ("[1950,1960[" ou "1930[") em um rótulo legível."""
    if periodo.startswith("["):
        inicio = periodo.strip("[").split(",")[0]
        return f"{inicio}s"
    return "Antes de 1930"


def montar_df_decadas(registros):
    """Transforma a lista `res` da API em um DataFrame com década e frequência."""
    df = pd.DataFrame(registros)
    df["decada"] = df["periodo"].apply(formatar_periodo)
    return df[["decada", "frequencia"]]


def montar_df_estados(registros, estados):
    """Junta os dados por UF com nome, sigla e região dos estados."""
    df = pd.DataFrame(registros)
    df["sigla"] = df["codigo"].map(lambda c: estados[c]["sigla"])
    df["estado"] = df["codigo"].map(lambda c: estados[c]["nome"])
    df["regiao"] = df["codigo"].map(lambda c: estados[c]["regiao"])
    return df.sort_values("frequencia", ascending=False)


def formatar_numero(valor):
    """Formata inteiros no padrão brasileiro (1.234.567)."""
    return f"{valor:,}".replace(",", ".")


def normalizar_nome(texto):
    """Remove espaços extras; a API só aceita nomes simples (sem sobrenome)."""
    return texto.strip().split(" ")[0] if texto.strip() else ""


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------


def exibir_analise_individual(nome, sexo):
    """Aba de análise de um nome: total, gráfico por década e distribuição geográfica."""
    with st.spinner(f"Consultando “{nome}” na API do IBGE..."):
        decadas = buscar_frequencia_por_decada(nome, sexo)
        if not decadas:
            st.warning(f"O nome **{nome}** não foi encontrado na base do IBGE com os filtros escolhidos.")
            return
        estados = buscar_estados()
        por_uf = buscar_frequencia_por_uf(nome, sexo)

    df_decadas = montar_df_decadas(decadas)
    total = int(df_decadas["frequencia"].sum())
    pico = df_decadas.loc[df_decadas["frequencia"].idxmax()]

    col1, col2, col3 = st.columns(3)
    col1.metric("Pessoas registradas", formatar_numero(total))
    col2.metric("Década de maior popularidade", pico["decada"])
    if por_uf:
        df_uf = montar_df_estados(por_uf, estados)
        lider = df_uf.iloc[0]
        col3.metric("Estado com mais registros", f"{lider['estado']} ({lider['sigla']})")

    st.subheader("Distribuição temporal")
    fig = px.bar(
        df_decadas,
        x="decada",
        y="frequencia",
        labels={"decada": "Década de nascimento", "frequencia": "Nascimentos"},
        text_auto=True,
    )
    st.plotly_chart(fig, width="stretch")

    if not por_uf:
        st.info("A API não retornou dados por estado para este nome.")
        return

    st.subheader("Distribuição geográfica")
    metrica = st.radio(
        "Medida",
        ["Quantidade absoluta", "Proporção por 100 mil habitantes"],
        horizontal=True,
        key=f"metrica_{nome}",
    )
    coluna = "frequencia" if metrica == "Quantidade absoluta" else "proporcao"
    df_ordenado = df_uf.sort_values(coluna, ascending=True)
    fig_uf = px.bar(
        df_ordenado,
        x=coluna,
        y="sigla",
        orientation="h",
        color="regiao",
        hover_data={"estado": True, "frequencia": True, "proporcao": True},
        labels={"frequencia": "Pessoas", "proporcao": "Por 100 mil hab.", "sigla": "UF", "regiao": "Região"},
        height=650,
    )
    st.plotly_chart(fig_uf, width="stretch")

    col_regiao, col_tabela = st.columns([1, 2])
    with col_regiao:
        df_regiao = df_uf.groupby("regiao", as_index=False)["frequencia"].sum()
        fig_regiao = px.pie(df_regiao, names="regiao", values="frequencia", title="Por região", hole=0.4)
        st.plotly_chart(fig_regiao, width="stretch")
    with col_tabela:
        st.dataframe(
            df_uf[["estado", "sigla", "regiao", "frequencia", "proporcao"]].rename(
                columns={
                    "estado": "Estado",
                    "sigla": "UF",
                    "regiao": "Região",
                    "frequencia": "Pessoas",
                    "proporcao": "Por 100 mil hab.",
                }
            ),
            hide_index=True,
            width="stretch",
        )


def exibir_comparacao(nomes, sexo):
    """Aba de comparação: total de cada nome e evolução por década lado a lado."""
    encontrados = []
    for nome in nomes:
        with st.spinner(f"Consultando “{nome}”..."):
            decadas = buscar_frequencia_por_decada(nome, sexo)
        if not decadas:
            st.warning(f"O nome **{nome}** não foi encontrado e ficou fora da comparação.")
            continue
        df = montar_df_decadas(decadas)
        df["nome"] = nome
        encontrados.append(df)

    if len(encontrados) < 2:
        st.info("Informe pelo menos dois nomes encontrados na base para comparar.")
        return

    df_todos = pd.concat(encontrados)
    totais = df_todos.groupby("nome", as_index=False)["frequencia"].sum().sort_values("frequencia", ascending=False)

    colunas = st.columns(len(totais))
    for coluna, (_, linha) in zip(colunas, totais.iterrows()):
        coluna.metric(linha["nome"], formatar_numero(int(linha["frequencia"])))

    st.subheader("Evolução por década")
    fig = px.line(
        df_todos,
        x="decada",
        y="frequencia",
        color="nome",
        markers=True,
        labels={"decada": "Década de nascimento", "frequencia": "Nascimentos", "nome": "Nome"},
    )
    st.plotly_chart(fig, width="stretch")

    st.subheader("Total de registros")
    fig_total = px.bar(totais, x="nome", y="frequencia", color="nome", text_auto=True,
                       labels={"nome": "Nome", "frequencia": "Pessoas registradas"})
    fig_total.update_layout(showlegend=False)
    st.plotly_chart(fig_total, width="stretch")


def main():
    st.set_page_config(page_title="Nomes do Brasil", page_icon="📊", layout="wide")
    st.title("📊 Popularidade de nomes no Brasil")
    st.caption("Dados do Censo 2010, obtidos em tempo real da API de Nomes do IBGE.")

    sexo_rotulo = st.sidebar.selectbox("Sexo", list(SEXOS))
    sexo = SEXOS[sexo_rotulo]
    st.sidebar.markdown("---")
    st.sidebar.markdown("Fonte: [API de Nomes do IBGE](https://servicodados.ibge.gov.br/api/docs/nomes?versao=2)")

    aba_nome, aba_comparar = st.tabs(["🔎 Pesquisar nome", "⚖️ Comparar nomes"])

    try:
        with aba_nome:
            with st.form("form_nome"):
                texto = st.text_input("Nome próprio", placeholder="Ex.: Maria")
                enviado = st.form_submit_button("Pesquisar")
            nome = normalizar_nome(texto)
            if enviado and not nome:
                st.error("Digite um nome para pesquisar.")
            elif nome:
                exibir_analise_individual(nome, sexo)

        with aba_comparar:
            with st.form("form_comparar"):
                texto = st.text_input("Nomes separados por vírgula", placeholder="Ex.: João, Maria, Ana")
                enviado = st.form_submit_button("Comparar")
            nomes = list(dict.fromkeys(n for n in map(normalizar_nome, texto.split(",")) if n))
            if enviado and len(nomes) < 2:
                st.error("Informe pelo menos dois nomes diferentes, separados por vírgula.")
            elif len(nomes) >= 2:
                exibir_comparacao(nomes, sexo)
    except ErroAPI as erro:
        st.error(f"⚠️ {erro}")


if __name__ == "__main__":
    main()
