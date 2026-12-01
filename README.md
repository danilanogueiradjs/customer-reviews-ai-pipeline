# Customer Reviews AI Pipeline (ETL)

Pipeline ETL modular desenvolvido em Python que consome avaliações de produtos via API REST, aplica limpeza e anonimização de dados pessoais (LGPD), persiste os registros em banco de dados relacional (SQL) e gera um dataset estruturado em `.jsonl` para aplicações de Inteligência Artificial.

## Arquitetura do Fluxo (Bronze → Silver → Gold)

1. **Extract — Camada Bronze (`src/extract.py`):**
   - Consome dados da API pública `DummyJSON` utilizando `requests.Session()`, tratamento de exceções (`Timeout`, `ConnectionError`) e validação de status HTTP.
   - Armazena o retorno bruto em `data/bronze/products_raw.json` com metadado de timestamp em UTC para rastreabilidade.

2. **Transform — Limpeza & LGPD (`src/transform.py`):**
   - Desaninha os dados JSON e separa em duas entidades relacionais (`produtos` e `avaliacoes`).
   - Padroniza textos, datas (`YYYY-MM-DD`) e tipagem numérica.
   - Aplica princípios da **LGPD**: descarta o nome completo do avaliador (minimização de dados) e mascara o e-mail (`ex***@dominio.com`).

3. **Load — Camada Silver & Gold (`src/load.py`):**
   - **Silver (SQL):** Cria as tabelas relacionais em SQLite (`data/silver/ecommerce.db`) com chave estrangeira ativa (`PRAGMA foreign_keys = ON`) e recarga idempotente.
   - **Gold (IA):** Realiza o cruzamento entre produtos e avaliações e exporta o arquivo `data/gold/dataset_ia.jsonl` (um objeto JSON por linha), formato adequado para leitura eficiente em pipelines de NLP e modelos de linguagem.

## Estrutura do Projeto

```text
customer-reviews-ai-pipeline/
├── data/
│   ├── bronze/          # Dados brutos da API (gerado localmente)
│   ├── silver/          # Banco relacional SQLite (gerado localmente)
│   └── gold/
│       └── dataset_ia.jsonl  # Dataset final preparado para IA
├── sql/
│   └── analytics.sql    # Consultas analíticas (JOIN, GROUP BY, agregações)
├── src/
│   ├── __init__.py
│   ├── extract.py       # Extração via API REST e persistência Bronze
│   ├── transform.py     # Limpeza, padronização e anonimização (LGPD)
│   └── load.py          # Carga SQL (Silver) e exportação .jsonl (Gold)
├── main.py              # Orquestrador do pipeline completo
├── requirements.txt
└── README.md
```

## Consultas Analíticas (`sql/analytics.sql`)

O repositório inclui queries SQL sobre a Camada Silver para responder a perguntas de negócio:
- Média de notas, preço médio e volume de avaliações agrupados por categoria (`INNER JOIN`, `GROUP BY`, `AVG`, `COUNT`).
- Identificação de produtos com avaliações críticas (`nota <= 2`) para monitoramento de insatisfação.

## Como Executar

1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone [https://github.com/danilanogueiradjs/customer-reviews-ai-pipeline.git](https://github.com/danilanogueiradjs/customer-reviews-ai-pipeline.git)
   cd customer-reviews-ai-pipeline
   ```

2. Instale a dependência do projeto:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute o pipeline:
   ```bash
   python main.py
   ```

Ao final da execução, os arquivos das camadas Bronze, Silver e Gold serão gerados automaticamente na pasta `data/`.