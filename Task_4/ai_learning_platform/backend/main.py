import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from .rag_engine import rag_engine
from .graph_engine import graph
from langchain_core.messages import HumanMessage, AIMessage
import json
import asyncio
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Learning Platform API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    query: str
    history: List[dict] = []

@app.get("/")
def home():
    return {"message": "AI Learning Platform API is running!"}

@app.on_event("startup")
async def startup_event():
    # Automatically ingest the platform's own knowledge base on startup
    base_dir = os.path.dirname(__file__)
    knowledge_files = [
        os.path.join(base_dir, "platform_knowledge.md"),
        os.path.join(base_dir, "ai_basics.txt")
    ]
    
    files_to_ingest = [f for f in knowledge_files if os.path.exists(f)]
    
    if files_to_ingest:
        try:
            print(f"Ingesting platform knowledge from {files_to_ingest}...")
            rag_engine.ingest_documents(files_to_ingest)
            print("Platform knowledge ingested successfully.")
        except Exception as e:
            print(f"WARNING: Initial ingestion failed (check OPENAI_API_KEY): {e}")
            print("System will continue without RAG features.")

@app.get("/courses")
def get_courses():
    return [
        {
            "id": 1, 
            "title": "Mastering LLMs with LangChain", 
            "description": "Learn to build complex, context-aware AI applications using the LangChain framework.", 
            "instructor": "Dr. Elias Vance", 
            "duration": "8 Weeks",
            "level": "Advanced",
            "rating": 4.9
        },
        {
            "id": 2, 
            "title": "Full-Stack React & FastAPI", 
            "description": "Master the art of building high-performance web applications with a Python backend and React frontend.", 
            "instructor": "Sarah Jenkins", 
            "duration": "6 Weeks",
            "level": "Intermediate",
            "rating": 4.8
        },
        {
            "id": 3, 
            "title": "UI/UX for AI Applications", 
            "description": "Design intuitive and trustworthy interfaces specifically tailored for generative AI products.", 
            "instructor": "Marco Rossi", 
            "duration": "4 Weeks",
            "level": "Beginner",
            "rating": 4.7
        },
        {
            "id": 4, 
            "title": "Vector Database Essentials", 
            "description": "Deep dive into the architecture and optimization of vector databases for scalable AI search.", 
            "instructor": "Dr. Amara Oke", 
            "duration": "3 Weeks",
            "level": "Advanced",
            "rating": 4.9
        },
        {
            "id": 5, 
            "title": "AI Ethics & Governance", 
            "description": "Understand the ethical implications of AI and implement responsible governance frameworks.", 
            "instructor": "Prof. Linda Zhao", 
            "duration": "2 Weeks",
            "level": "Beginner",
            "rating": 4.6
        },
        {
            "id": 6, 
            "title": "Advanced LangGraph Architectures", 
            "description": "Build sophisticated multi-agent cognitive architectures using LangGraph.", 
            "instructor": "Ashutosh Ranjan", 
            "duration": "5 Weeks",
            "level": "Advanced",
            "rating": 5.0
        },
    ]

@app.post("/ingest")
async def ingest_docs(files: List[UploadFile] = File(...)):
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
    
    file_paths = []
    for file in files:
        temp_path = f"uploads/{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        file_paths.append(temp_path)
    
    num_chunks = rag_engine.ingest_documents(file_paths)
    return {"message": f"Successfully ingested {len(files)} files into {num_chunks} chunks."}

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    # Prepare history for LangGraph
    chat_history = []
    for m in req.history:
        if m["role"] == "user":
            chat_history.append(HumanMessage(content=m["content"]))
        else:
            chat_history.append(AIMessage(content=m["content"]))
    
    async def response_generator():
        # Using a simplified streaming logic for demonstration:
        # In actual production, you'd stream each token from the LLM inside the node.
        # Here, we'll stream status updates followed by the final grounded response.
        
        # 1. State: Retrieve status
        yield json.dumps({"status": "retrieving", "message": "Searching knowledge base..."}) + "\n"
        await asyncio.sleep(0.5)
        
        # 2. Run Graph
        result = graph.invoke({
            "query": req.query,
            "chat_history": chat_history,
            "context": [],
            "response": ""
        })
        
        # 3. Stream back the response
        final_answer = result.get("response", "I'm sorry, I couldn't find an answer.")
        
        # Simulation of streaming tokens:
        for chunk in final_answer.split(" "):
            yield json.dumps({"token": chunk + " "}) + "\n"
            await asyncio.sleep(0.05)
            
        yield json.dumps({"status": "done"}) + "\n"

    return StreamingResponse(response_generator(), media_type="application/x-ndjson")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
