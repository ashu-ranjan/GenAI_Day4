from dotenv import load_dotenv
import os

# Load .env from backend folder or root
load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    load_dotenv("../.env")

from typing import List
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader

class RAGEngine:
    def __init__(self, index_path: str = "faiss_index"):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.embeddings = None
        self.index_path = index_path
        self.vector_store = None
        
        if not self.api_key or self.api_key == "your_key_here":
            print("WARNING: OPENAI_API_KEY not found or invalid. RAG features will be disabled.")
            return

        self.embeddings = OpenAIEmbeddings()
        if os.path.exists(index_path):
            try:
                self.vector_store = FAISS.load_local(
                    index_path, 
                    self.embeddings, 
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                print(f"Error loading FAISS index: {e}")

    def ingest_documents(self, file_paths: List[str]):
        if not self.embeddings:
            print("ERROR: Cannot ingest documents without OpenAI API Key.")
            return 0
            
        all_docs = []
        for path in file_paths:
            if path.endswith(".pdf"):
                loader = PyMuPDFLoader(path)
            elif path.endswith(".txt") or path.endswith(".md"):
                loader = TextLoader(path, encoding="utf-8")
            else:
                print(f"Skipping unsupported file type: {path}")
                continue
                
            docs = loader.load()
            all_docs.extend(docs)
            
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=100
        )
        chunks = text_splitter.split_documents(all_docs)
        
        if self.vector_store:
            self.vector_store.add_documents(chunks)
        else:
            self.vector_store = FAISS.from_documents(chunks, self.embeddings)
            
        self.vector_store.save_local(self.index_path)
        return len(chunks)

    def retrieve(self, query: str, k: int = 4):
        if not self.vector_store:
            return []
        return self.vector_store.similarity_search(query, k=k)

# Simple singleton instance
rag_engine = RAGEngine()
