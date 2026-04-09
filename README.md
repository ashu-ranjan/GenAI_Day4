# GenAI Day 4 - Advanced AI Applications

Welcome to the **GenAI Day 4** repository. This project showcases advanced implementations of Generative AI, ranging from style-consistent fine-tuning to sophisticated multi-agent RAG systems.

**Developer**: Ashutosh Ranjan

---

## 📂 Project Structure

This repository contains two primary tasks, each demonstrating a different aspect of modern AI development.

### 💊 Task 3: HealthBlog AI — Style Fine-Tuning
**Goal**: Fine-tune an OpenAI model to adopt a consistent, professional, and empathetic patient-education writing style for a healthcare blog.

- **Technology Stack**: Python, OpenAI API (`gpt-4o-mini`).
- **Key Features**:
    - **Dataset Preparation**: A curated `finetune_dataset.jsonl` containing high-quality style examples.
    - **Finetuning Workflow**: A robust `finetune_guide.py` to handle dataset validation, uploading, job creation, and status monitoring.
    - **Style Consistency**: The fine-tuned model ensures that all health-related content is presented in a reliable and encouraging tone.

### 🎓 Task 4: NexusAI — Multi-Agent Cognitive Learning Platform
**Goal**: A production-ready AI-powered learning platform featuring a context-aware tutor that uses RAG (Retrieval-Augmented Generation) and LangGraph orchestration.

- **Technology Stack**: 
    - **Frontend**: React, Vite, Framer Motion, Lucide React.
    - **Backend**: FastAPI, LangGraph, LangChain, FAISS (Vector DB).
- **Key Features**:
    - **Multi-Agent Orchestration**: Uses LangGraph to manage complex reasoning and retrieval workflows.
    - **Universal Document Support**: Supports ingestion of `.pdf`, `.md`, and `.txt` files into a vector store.
    - **Streaming NDJSON**: Real-time streaming of AI responses with status updates for a premium user experience.
    - **Dynamic Knowledge Base**: Automatically ingests platform-specific knowledge and FAQs on startup.

---

## 🛠️ Setup and Installation

### Task 3: HealthBlog AI
1. Navigate to the `Task_3` directory.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set your `OPENAI_API_KEY` in the `.env` file.
4. Run the validation: `python finetune_guide.py --action validate`.

### Task 4: NexusAI Platform
1. **Backend**:
    - Navigate to `Task_4/ai_learning_platform`.
    - Install dependencies: `pip install -r backend/requirements.txt`.
    - Set `OPENAI_API_KEY` in `.env`.
    - Run the server: `python -m backend.main`.
2. **Frontend**:
    - Navigate to `Task_4/ai_learning_platform/frontend`.
    - Install dependencies: `npm install`.
    - Run the dev server: `npm run dev`.

---

## 📜 License
This project is part of the GenAI Day 4 workshop series by **Ashutosh Ranjan**.
