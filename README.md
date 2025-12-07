# RAG Demo (Refactored)

This repository contains a cleaned-up version of a simple Retrieval-Augmented Generation (RAG) service.  
The application uses **FastAPI**, **LangGraph**, and **Qdrant**, with an automatic in-memory fallback if Qdrant is unavailable.

The goal of this refactor is to separate responsibilities, remove global state, and make the code easier to follow and maintain.

---

## What Changed

The original script stored all logic (API, storage, embedding, workflow) in one file.  
This refactored version separates those parts into dedicated components:

1. **API Layer (`app/api`)**  
   Handles HTTP requests and input validation.  
   Contains no business logic.

2. **Service Layer (`app/services`)**
   Core application processes:
   - `workflow.py` — retrieval and answer flow
   - `store.py` — document storage (Qdrant or in-memory)
   - `embedding.py` — simple deterministic embedding generator

3. **Core (`app/core`)**  
   Centralized initialization and dependency container used by the API.

This structure limits overlap between components and keeps each one focused on a single role.

---

## Why the Refactor Was Done

The original implementation had several issues:

- **Global state** made the application harder to maintain and harder to test.  
  This is replaced with explicit dependency management.

- **Logic was mixed inside API handlers**, making modification difficult.  
  Logic is now moved to service classes.

- **Storage was tightly bound to Qdrant**, leaving no room for flexibility.  
  Storage is now abstracted with a fallback mechanism.

- **Testing was impractical** because components were not isolated.  
  Splitting them into separate modules allows unit testing.

---

## Project Structure

```text
rag-service/
├── app/
│   ├── api/          # Endpoints and schemas
│   ├── core/         # Initialization and dependency container
│   ├── services/     # Embedding, storage, workflow
│   └── main.py       # Application entry point
├── requirements.txt
└── README.md
```

---

## How to Run the Project

### 1. Install Dependencies

```bash
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. (Optional) Start Qdrant

If Qdrant is not available, the app automatically switches to in-memory mode.

```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 3. Start the Server

```bash
uvicorn app.main:app --reload
```

The app will be available at:  
`http://localhost:8000`

---

## API Overview

Interactive API docs:  
`http://localhost:8000/docs`

### **POST /add**  
Store a document.

Example:
```json
{"text": "example document"}
```

### **POST /ask**  
Ask a question based on stored documents.

Example:
```json
{"question": "what is this about?"}
```

Response includes:
- Answer
- Retrieved context
- Processing time

### **GET /status**  
Check the status of storage and workflow initialization.


