import requests
from pypdf import PdfReader
import faiss # Created by Facebook AI Research to search embeddings stored in the database
import numpy as np
import os

# Set up the ollama server URL
OLLAMA_SERVER_URL = "http://localhost:11434/api"
LLM_MODEL = "qwen3.5:4b"
EMBEDDING_MODEL = "nomic-embed-text" # To convert PDF text to number vectors

# Load the PDF file and extract text
def load_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content    
    return text

# Split the text into chunks of a specified size
def split_text(text, chunk_size=1000):
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])
    return chunks

# Create embeddings for the text chunks using the Ollama API
def get_embeddings(texts):
    if not texts:
        raise ValueError("Cannot create embeddings for empty input.")

    response = requests.post(
        f"{OLLAMA_SERVER_URL}/embed",
        json={"model": EMBEDDING_MODEL, "input": texts}
    )
    response.raise_for_status()
    data = response.json()

    embeddings = data.get("embeddings")
    if not isinstance(embeddings, list) or len(embeddings) != len(texts):
        raise ValueError(
            "Unexpected response from the Ollama embedding API: {}".format(data)
        )
    if any(not isinstance(embedding, list) or not embedding for embedding in embeddings):
        raise ValueError(
            "Ollama returned an empty or invalid embedding: {}".format(data)
        )
    return embeddings

# Create Database to save embeddings, so those embeddings will be remembered for future queries
# and create a FAISS index for L2 distance for fast search
def create_vector_db(chunks):
    embeddings = get_embeddings(chunks)
    vectors = np.asarray(embeddings, dtype=np.float32)
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    return index, embeddings

# Search the FAISS index for the most relevant chunks based on the query embedding
def search(query, index, chunks, top_k=3):
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")
    if index.ntotal == 0:
        raise ValueError("Cannot search an empty vector index.")

    query_embedding = np.asarray(
        get_embeddings([query])[0], dtype=np.float32
    ).reshape(1, -1)
    _, indices = index.search(query_embedding, min(top_k, index.ntotal))
    relevant_chunks = [chunks[i] for i in indices[0]]  # Get the relevant chunks
    return relevant_chunks
    
# Ask LLM to answer the question based on the relevant chunks
def ask_llm(question, context):
    prompt = f"Answer the following question based on the context provided:\n\nContext: {context}\n\nQuestion: {question}\n\nAnswer:"
    response = requests.post(
        f"{OLLAMA_SERVER_URL}/generate",
        json={
            "model": LLM_MODEL, 
            "prompt": prompt,
            "stream": False
            }
    )
    
    return response.json()["response"]

# Main function to run the RAG pipeline
if __name__ == "__main__":
    # Load the PDF file and extract text
    pdf_path = input("Enter the path to the PDF file: ")
    text = load_pdf(pdf_path)
    
    # Split the text into chunks
    chunks = split_text(text, chunk_size=1000)
    
    # Create a vector database and FAISS index
    index, embeddings = create_vector_db(chunks)
    
    while True:
        # Example query
        query = input("Enter your question (or 'quit' to exit): ")
        
        if query.lower() == "quit":
            break

        # Search for relevant chunks based on the query
        relevant_chunks = search(query, index, chunks, top_k=3)
    
        # Combine relevant chunks into a single context string
        context = "\n\n".join(relevant_chunks)
        
        # Ask LLM to answer the question based on the context
        answer = ask_llm(query, context)
        
        print("Answer:", answer)