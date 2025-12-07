from langgraph.graph import StateGraph, END
from app.services.embedding import EmbeddingService
from app.services.storage import DocumentStorage

class RagWorkflow:
    def __init__(self, storage: DocumentStorage, embedder: EmbeddingService):
        self.storage = storage
        self.embedder = embedder
        self.runner = self._build_graph()

    def _retrieve(self, state: dict):
        query = state["question"]
        emb = self.embedder.embed(query)
        
        results = self.storage.search(emb)
        
        if self.storage.get_type() == "InMemory" and not results:
             pass

        state["context"] = results
        return state

    def _answer(self, state: dict):
        ctx = state.get("context", [])
        if ctx:
            answer = f"I found this: '{ctx[0][:100]}...'"
        else:
            answer = "Sorry, I don't know."
        state["answer"] = answer
        return state

    def _build_graph(self):
        workflow = StateGraph(dict)
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("answer", self._answer)
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)
        return workflow.compile()

    def invoke(self, question: str) -> dict:
        return self.runner.invoke({"question": question})