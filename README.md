# Popularidade de nomes no Brasil

Web App em **Python + Streamlit** que consulta a **API de Nomes do IBGE** (Censo 2010) e mostra estatísticas sobre a ocorrência de nomes próprios no Brasil.

## Funcionalidades

- **Pesquisa de nome**: total de pessoas registradas, década de maior popularidade e estado com mais registros.
- **Distribuição temporal**: gráfico de barras com a frequência por década de nascimento.
- **Distribuição geográfica**: frequência por estado (valor absoluto ou proporção por 100 mil habitantes), gráfico por região e tabela.
- **Comparação**: vários nomes separados por vírgula, com totais, gráfico de linhas por década e gráfico de barras.
- **Filtro por sexo** (todos, feminino ou masculino).
- **Tratamento de erros**: nome não encontrado, falha de conexão, timeout, erro HTTP e JSON inválido.

## Endpoints utilizados

| Endpoint | Uso |
|---|---|
| `GET https://servicodados.ibge.gov.br/api/v2/censos/nomes/{nome}` | Frequência do nome por década no Brasil |
| `GET https://servicodados.ibge.gov.br/api/v2/censos/nomes/{nome}?groupBy=UF` | Frequência, população e proporção por estado |
| `GET https://servicodados.ibge.gov.br/api/v2/censos/nomes/{nome}?sexo=F\|M` | Filtro por sexo (combinável com os anteriores) |
| `GET https://servicodados.ibge.gov.br/api/v1/localidades/estados` | Traduz o código IBGE da UF em sigla, nome e região |

As respostas chegam em JSON e são convertidas em `pandas.DataFrame` antes de virar gráficos **Plotly**. Os resultados ficam em cache (`st.cache_data`) para evitar requisições repetidas.

## Estrutura do código (`app.py`)

- `requisitar_json`: faz as requisições HTTP e converte falhas em mensagens amigáveis (`ErroAPI`).
- `buscar_*`: uma função por endpoint.
- `montar_df_*` / `formatar_*`: tratam o JSON e preparam os dados.
- `exibir_*`: montam cada parte da interface.
- `main`: configura a página, as abas e os formulários.

## Executar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Publicação

Publicado na Streamlit Community Cloud: <!-- link do app -->
