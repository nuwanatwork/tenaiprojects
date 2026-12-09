import requests
from pypdf import PdfReader
import faiss # Created by Facebook AI Research to search embeddings stored in the database
import numpy as np
import os

# Set up the ollama server URL
OLLAMA_SERVER_URL = "http://localhost:11434/api"
LLM_MODEL = "qwen3.5:4b"
EMBEDDING_MODEL = "nomic-embed-text:latest" # To convert PDF text to number vectors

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
def get_embeddings(chunks):
    # embeddings = []
    # for chunk in chunks:
    #     response = requests.post(
    #         f"{OLLAMA_SERVER_URL}/embeddings",
    #         json={"model": EMBEDDING_MODEL, "input": chunk}
    #     )
    #     if response.status_code == 200:
    #         embedding = response.json().get("embedding")
    #         embeddings.append(embedding)
    #     else:
    #         print(f"Error getting embedding for chunk: {response.text}")
    # return np.array(embeddings).astype('float32')
    
    response = requests.post(
        f"{OLLAMA_SERVER_URL}/embeddings",
        json={"model": EMBEDDING_MODEL, "input": chunks}
    )
    
    data = response.json()
    
    if "embeddings" in data:
        return data["embeddings"]
    elif "data" in data:
        return data["data"][0]["embeddings"]
    else:
        raise ValueError("Unexpected response format from the Ollama API: {}".format(data))

# Create Database to save embeddings, so those embeddings will be remembered for future queries
# and create a FAISS index for L2 distance for fast search
def create_vector_db(chunks):
    embeddings = [get_embeddings(chunk) for chunk in chunks]
    dim = len(embeddings[0])  # Dimension of the embeddings
    index = faiss.IndexFlatL2(dim)  # Create a FAISS index for L2 distance for fast search
    return index, embeddings

# Search the FAISS index for the most relevant chunks based on the query embedding
def search(query, index, chunks, top_k=3):
    query_embedding = get_embeddings([query])[0]  # Get embedding for the query
    query_embedding = np.array(query_embedding).astype('float32').reshape(1, -1)  # Reshape for FAISS
    distances, indices = index.search(query_embedding, top_k)  # Search the index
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