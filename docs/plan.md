# Front Desk - plan

RAG Q&A app for a fictional dental office. Answers from office
documents only, cites sources, refuses what the docs don't cover.

## Milestone 1 (next)
- Write ~10 office documents in corpus/
- ingest.py: 
  - chunk text (~500 chars)
  - embed with Voyage (turns these chunks into mathmatical numbers)
  - store in SQLite (storing the chunks with their embeddings)
- search.py: cosine similarity of question embedding to chunk embeddings, return top 4 chunks
- Test by hand with 5 questions before building anything on top
- Note: split on paragraph boundaries and merge paragraphs to roughly 500 characters, so no sentence is ever cut."

## Repo layout

front_desk_rag/
├── corpus/              # ~10 office documents, one .md each
├── ingest.py            # chunk + embed corpus, store in SQLite
├── search.py            # embed query, cosine similarity, top k
├── app.py               # FastAPI server: POST /ask
├── static/
│   └── index.html       # one-page frontend
├── eval/
│   ├── questions.json   # 20-question test set
│   └── run_eval.py      # benchmark across 3 configurations
├── docs/                # specs and plans
├── .env                 # API keys (gitignored)
├── requirements.txt
└── README.md