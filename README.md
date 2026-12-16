<h1 align="center">📚 RAG com pgvector</h1>

<p align="center">
  Perguntas e respostas sobre legislação brasileira (<b>LGPD</b> e <b>Marco Civil da Internet</b>)<br>
  com busca vetorial no PostgreSQL e respostas geradas por LLM, sempre citando as fontes.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white">
  <img alt="CI" src="https://github.com/KBertol/rag-pgvector/actions/workflows/ci.yml/badge.svg">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

## Sumário

- [Visão geral](#visão-geral)
- [Como funciona](#como-funciona)
- [Stack](#stack)
- [Começando](#começando)
- [Usando a API](#usando-a-api)
- [Avaliação da recuperação](#avaliação-da-recuperação)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Decisões técnicas](#decisões-técnicas)
- [Roadmap](#roadmap)

## Visão geral

Modelos de linguagem respondem bem, mas inventam quando não têm a informação. Este projeto usa
**Retrieval-Augmented Generation (RAG)** para reduzir esse problema: antes de gerar a resposta, o sistema
busca no corpus os trechos mais relevantes e entrega só eles ao modelo, que responde com base neles e
indica de onde tirou cada informação.

- 🔎 **Busca semântica** com embeddings multilíngues (funciona bem em português)
- 🗄️ **Um único banco**: dados e vetores no PostgreSQL, com índice HNSW
- 🧾 **Respostas com citação** dos trechos usados
- 🧪 **Avaliação própria** da recuperação (hit@k e MRR)
- 🐳 **Sobe com um comando** via Docker Compose

## Como funciona

```mermaid
flowchart LR
    subgraph Ingestão
        A[Corpus JSONL] --> B[Chunking]
        B --> C[Embeddings 384d]
        C --> D[(PostgreSQL + pgvector)]
    end
    subgraph Consulta
        Q[Pergunta] --> E[Embedding da pergunta]
        E --> F[Top-k por similaridade de cosseno]
        D --> F
        F --> G[Prompt com contexto]
        G --> H[LLM]
        H --> R[Resposta + fontes]
    end
```

1. **Ingestão** (`python -m app.ingest`): cada documento é dividido em chunks de ~800 caracteres com
   sobreposição, convertido em vetor de 384 dimensões e gravado na tabela `chunks`.
2. **Consulta** (`POST /ask`): a pergunta vira um vetor, o pgvector devolve os `k` trechos mais próximos
   (distância de cosseno) e o LLM responde usando apenas esses trechos.

## Stack

| Camada       | Tecnologia                                                     |
|--------------|----------------------------------------------------------------|
| API          | FastAPI, Pydantic, Uvicorn                                     |
| Banco        | PostgreSQL 16 + pgvector (índice HNSW)                         |
| Embeddings   | fastembed, `paraphrase-multilingual-MiniLM-L12-v2` (384 dims)  |
| LLM          | Claude, via SDK da Anthropic (modelo configurável)             |
| Infra        | Docker, Docker Compose, GitHub Actions                         |
| Testes       | pytest                                                         |

## Começando

**Pré-requisitos:** Docker e Docker Compose.

```bash
git clone https://github.com/KBertol/rag-pgvector.git
cd rag-pgvector

cp .env.example .env        # opcional: preencha ANTHROPIC_API_KEY para ativar a geração
make up                     # sobe o banco e a API
make ingest                 # indexa o corpus em data/artigos.jsonl
```

A API fica em `http://localhost:8000` e a documentação interativa em `http://localhost:8000/docs`.

> Sem `ANTHROPIC_API_KEY`, o `/ask` devolve apenas os trechos recuperados. O `/search` nunca usa LLM.

### Formato do corpus

Um documento por linha em `data/artigos.jsonl`:

```json
{"id": "lgpd-art-1", "titulo": "LGPD - Art. 1º", "fonte": "Lei 13.709/2018", "texto": "Esta Lei dispõe sobre..."}
```

### Variáveis de ambiente

| Variável            | Padrão                | Descrição                                   |
|---------------------|-----------------------|---------------------------------------------|
| `ANTHROPIC_API_KEY` | vazio                 | Ativa a geração de respostas                |
| `LLM_MODEL`         | `claude-sonnet-5-5`   | Modelo usado na geração                     |
| `DATABASE_URL`      | definida no Compose   | String de conexão do PostgreSQL             |

## Usando a API

### `POST /ask` — resposta com fontes

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Quais são os direitos do titular de dados?", "k": 4}'
```

Formato da resposta:

```json
{
  "pergunta": "Quais são os direitos do titular de dados?",
  "resposta": "Texto gerado a partir dos trechos recuperados, com citações como [1] e [2]...",
  "fontes": [
    {
      "doc_id": "lgpd-art-18",
      "titulo": "LGPD - Art. 18",
      "fonte": "Lei 13.709/2018",
      "conteudo": "Trecho recuperado...",
      "similaridade": 0.71
    }
  ]
}
```

### Endpoints

| Método | Rota       | Descrição                                              |
|--------|------------|--------------------------------------------------------|
| GET    | `/health`  | Verificação de saúde                                   |
| POST   | `/search`  | Recuperação por similaridade, sem LLM                  |
| POST   | `/ask`     | RAG completo: trechos recuperados + resposta com citações |

## Avaliação da recuperação

A qualidade do RAG depende primeiro da busca. Para medi-la, crie `data/eval.jsonl` com perguntas e os
documentos que deveriam aparecer (veja `data/eval.example.jsonl`) e rode:

```bash
make eval
```

Métricas:

- **hit@k**: fração das perguntas em que algum documento esperado aparece entre os `k` primeiros trechos
- **MRR**: média de `1/posição` do primeiro trecho correto

## Estrutura do projeto

```
rag-pgvector/
├── app/
│   ├── main.py          # API FastAPI
│   ├── rag.py           # recuperação e geração
│   ├── ingest.py        # pipeline de ingestão
│   ├── chunking.py      # divisão dos documentos em trechos
│   ├── embeddings.py    # modelo de embeddings
│   ├── evaluate.py      # hit@k e MRR
│   ├── db.py            # conexão com o PostgreSQL
│   └── config.py        # configurações
├── db/init.sql          # extensão vector, tabela e índice HNSW
├── data/                # corpus e conjunto de avaliação
├── tests/               # testes (pytest)
├── .github/workflows/   # CI
├── docker-compose.yml
├── Dockerfile
└── Makefile
```

## Decisões técnicas

- **pgvector em vez de um banco vetorial dedicado.** Dados e vetores ficam juntos, sem um segundo serviço
  para operar, e dá para combinar busca vetorial com filtros SQL.
- **Índice HNSW com cosseno.** Busca aproximada rápida, sem necessidade de treinar o índice antes de usá-lo.
- **Embeddings multilíngues em CPU.** O modelo escolhido tem bom desempenho em português e roda sem GPU,
  o que mantém o projeto fácil de executar em qualquer máquina.
- **Chunks de ~800 caracteres com sobreposição, cortados em fim de frase.** Equilibra precisão da busca e
  contexto suficiente para a resposta.
- **Prompt restrito ao contexto.** O modelo só pode usar os trechos fornecidos e deve admitir quando não
  encontra a resposta, o que reduz alucinações.
- **Ingestão idempotente.** Rodar `make ingest` de novo recria o índice sem duplicar dados.

## Roadmap

- [ ] Reranking dos trechos recuperados
- [ ] Busca híbrida (vetorial + texto completo do PostgreSQL)
- [ ] Respostas em streaming
- [ ] Deploy em cloud (AWS)
- [ ] Segunda versão do corpus com artigos científicos abertos

## Licença

[MIT](LICENSE)
