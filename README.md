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

## Orientações da tarefa

> Trabalho Final de **Sistemas Distribuídos e Mobile**, atividade individual, 100 pontos.

### Orientações gerais

- As duas atividades deverão ser desenvolvidas em Python, utilizando o framework Streamlit.
- As informações exibidas deverão ser obtidas efetivamente por meio das APIs indicadas. Não será suficiente utilizar dados estáticos ou simulados.
- A interface deverá apresentar boa organização visual, navegação intuitiva e adaptação adequada a diferentes tamanhos de tela.
- O código deverá ser organizado em funções, com nomes significativos e comentários nos trechos em que houver lógica relevante.
- O aluno deverá demonstrar a aplicação e explicar o funcionamento da integração com a API durante a avaliação.
- Cada atividade deverá ser publicada na Streamlit Community Cloud e acompanhada de um repositório GitHub.

### Atividade 01 — Análise da popularidade de nomes no Brasil

**Contextualização:** O Instituto Brasileiro de Geografia e Estatística (IBGE) disponibiliza informações estatísticas sobre a frequência de nomes registrados no Brasil. Esses dados permitem observar a popularidade de nomes ao longo das décadas e sua distribuição geográfica.

**Desafio técnico:** Desenvolva um Web App interativo que consuma a API de Nomes do IBGE, permitindo pesquisar nomes próprios e apresentar informações estatísticas relevantes sobre sua ocorrência no território brasileiro.

**Requisitos funcionais obrigatórios**

- **Consulta de nomes:** disponibilizar um campo de pesquisa para que o usuário informe um nome próprio.
- **Frequência nacional:** apresentar a quantidade de pessoas registradas com o nome pesquisado, conforme os dados disponíveis.
- **Distribuição temporal:** apresentar a frequência do nome por décadas, permitindo identificar períodos de maior popularidade.
- **Distribuição geográfica:** apresentar informações sobre a ocorrência do nome por estado ou região, conforme os recursos disponibilizados pela API.
- **Visualização gráfica:** utilizar gráficos para facilitar a interpretação dos dados, incluindo, no mínimo, um gráfico de barras ou de linhas.
- **Comparação de nomes:** permitir pesquisar e comparar pelo menos dois nomes, apresentando suas respectivas frequências.
- **Tratamento de erros:** informar adequadamente quando um nome não for encontrado, quando houver falha na conexão ou quando a API não retornar dados.

**Requisitos técnicos**

- Linguagem de programação: Python.
- Framework de desenvolvimento: Streamlit.
- Fonte de dados: API de Nomes do IBGE.
- Comunicação com a API por meio de requisições HTTP.
- Tratamento das respostas no formato JSON.
- Utilização de bibliotecas de visualização de dados, como Plotly ou Matplotlib.
- Organização do código em funções, evitando concentrar toda a lógica em um único bloco.
- Publicação obrigatória da aplicação na Streamlit Community Cloud.

### Entregáveis obrigatórios

- Link público da aplicação publicada na Streamlit Community Cloud.
- Link do repositório do projeto no GitHub.
- Código-fonte completo e organizado.
- Arquivo de dependências do projeto (`requirements.txt`).
- Breve documentação explicando o funcionamento da aplicação e os endpoints utilizados.
- Demonstração prática da aplicação e explicação técnica de seu funcionamento.
- Link do vídeo único demonstrativo, publicado no YouTube com visibilidade “Não listado” e duração entre 6 e 12 minutos.

### Vídeo demonstrativo obrigatório

Um **único vídeo** contemplando os dois projetos (Nomes/IBGE e Clima/OpenWeather), com **no mínimo 6 e no máximo 12 minutos**, apresentando:

- Apresentação breve da proposta e das funcionalidades de cada aplicação.
- Demonstração do processo construtivo dos dois Web Apps, destacando a estrutura dos projetos, os principais trechos de código e a lógica implementada.
- Explicação do consumo das respectivas APIs, incluindo as requisições HTTP, o recebimento e o tratamento das respostas JSON.
- Demonstração das funcionalidades em execução, com consultas reais e apresentação dos resultados obtidos.
- Apresentação do processo de publicação na Streamlit Community Cloud e demonstração do acesso aos dois projetos publicados.

**Publicação no YouTube:** visibilidade “Não listado”. Antes da entrega, testar o link em uma janela anônima ou em outro navegador, sem estar conectado à própria conta.

**Entrega:** incluir o link do vídeo não listado junto aos links dos dois Web Apps publicados e dos respectivos repositórios GitHub. A gravação pode ser feita por captura de tela com narração explicativa.
