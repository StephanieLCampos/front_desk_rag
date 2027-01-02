from fastapi import FastAPI
from pydantic import BaseModel
from search import search_chunks

app = FastAPI()


class AskRequest(BaseModel):
    question: str

#what this line does: when a POST arrives at /ask, call this function.
# parameter typed as a pydantic model that means "JSON body." so FASTAPI is expecting a body
@app.post("/ask")
def ask(req: AskRequest):

    #get the chunks similar to question
    results = search_chunks(req.question)

    sources = []
    for score, doc_name, chunk_text in results:
        sources.append({
            "doc": doc_name,
            "text": chunk_text,
            "score": score
        })



    return {
        "answer": "placeholder answer",
        "refused": False,
        "sources": sources
    }