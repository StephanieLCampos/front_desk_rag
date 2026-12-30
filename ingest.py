from pathlib import Path
from dotenv import load_dotenv
import os
import voyageai
import json
import sqlite3

load_dotenv()
vo = voyageai.Client()



# returns a list of chunked text from the doc (text) that is inputted
def chunk_text(text):
    chunks = []
    current_chunk = []
    chars_in_chunk = 0
    paragraphs = text.split("\n\n")
    # print(paragraphs)
    paragraphs_cleaned = [p.strip() for p in paragraphs if p.strip()]
    for paragraph in paragraphs_cleaned:
        # if you can add on more, do it
        if (chars_in_chunk + len(paragraph)) <= 500:
            chars_in_chunk += len(paragraph)
            current_chunk.append(paragraph)
        # else close the chunk and create a new chunk with the paragraph in it
        else:
            chunks.append("\n\n".join(current_chunk))
            current_chunk = [paragraph]
            chars_in_chunk = len(paragraph)


    if current_chunk: # check if it is empty or not
        #combine the current_chunk items into one chunk string, having \n\n separate them, then append it
        chunks.append("\n\n".join(current_chunk))

    return chunks

def store_chunks(records):
    conn = sqlite3.connect("index.db")

    conn.execute(""" 
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            doc_name TEXT,
            chunk_text TEXT,
            embedding TEXT
        )
    """)

    # delete old rows
    conn.execute("DELETE FROM chunks")

    # insert new rows
    for name, chunk, embedding in records:
        conn.execute(
            "INSERT INTO chunks (doc_name, chunk_text, embedding) VALUES (?,?,?)",
            (name, chunk, json.dumps(embedding))
        )

    #commit and close
    conn.commit()
    conn.close()

def embedd(chunks, input_type):

    result = vo.embed(chunks, model="voyage-4-large", input_type=input_type)
    return result.embeddings


def main():

    # read files
    corpus_chunks = []
    corpus_folder = Path("corpus")
    corpus_files = sorted(corpus_folder.glob("*.md"))
    # corpus_files = list(corpus_folder.iterdir())

    # chunk them
    for corpus_file in corpus_files:
        doc_text = corpus_file.read_text(encoding="utf-8")
        chunks = chunk_text(doc_text)
        for chunk in chunks:
            corpus_chunks.append( (corpus_file.name, chunk) )


    #create embeddings

    texts = [chunk for name, chunk in corpus_chunks]
    embeddings = embedd(texts, "document")

    records = []
    for (name, chunk), embedding in zip(corpus_chunks, embeddings):
        records.append( (name, chunk, embedding) )
        print(f"{name}: chunk of {len(chunk)} chars, embedding dim of {len(embedding)} ")

    # store them in a table in a sql db
    store_chunks(records)



# needed to prevent main from running again when importing this file in other files for functions
if __name__ == "__main__":

    main()