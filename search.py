import json
from ingest import embed
import sqlite3
import numpy as np



# 1.  search.py: a function search(question, k=4) that embeds the question, loads all chunks,
# computes cosine similarity against each, and returns the top k as (doc_name, chunk_text, score).
# Looping over a few hundred chunks in NumPy is instant; that’s the honest naive version, and
# knowing why real systems graduate to vector databases is an interview answer you’ll now own.

def load_chunks():
    conn = sqlite3.connect("index.db")

    rows = conn.execute("SELECT doc_name, chunk_text, embedding FROM chunks").fetchall()

    records = []
    # for (doc_name, chunk_text, embedding) in rows:
    #     records.append((doc_name, chunk_text, json.loads(embedding)))

    records = [(doc_name, chunk_text, json.loads(embedding))
               for (doc_name, chunk_text, embedding) in rows]

    conn.close()
    return records

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def score_records(records, question_embedding):
    # question norm is recomputed per call to cosine_similarity; fine at this corpus size
    result = []
    for (doc_name, chunk_text, embedding) in records:
        result.append((cosine_similarity(question_embedding, embedding), doc_name, chunk_text))

    # result = []
    # for c, (doc_name, chunk_text, embedding) in zip(cosine, records):
    return result


def search_chunks(question, k=4):
    question_embedding = embed([question], "query")[0]

    # load in the chunks
    records = load_chunks()

    # check the cosine similarity
    cosine_records = score_records(records, question_embedding)

    # sort to find the most similar ones as the top k
    top_k = sorted(cosine_records, reverse=True)[:k]

    return top_k

def main():
    question = "Do you guys accept Delta Dental??"
    print(f"\nQ: {question}")

    result = search_chunks(question)

    for (score, doc_name, chunk_text) in result:
        print(f"{score:.2f}  {doc_name}  {chunk_text.splitlines()[0]}")


if __name__ == "__main__":
    main()
