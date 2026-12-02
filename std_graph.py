from typing import TypedDict

import ollama
from langgraph.graph import END, START, StateGraph


class StudyState(TypedDict, total=False):
    question: str
    retriever: object
    context: str
    sources: list
    answer: str


def build_study_graph(model: str = "qwen2.5:1.5b"):
    """Build and return the PDF question-answer workflow."""
    def retrieve_notes(state: StudyState) -> dict:
        docs = state["retriever"].invoke(state["question"])
        context = "\n\n".join(
            f"[Page {doc.metadata.get('page', 0) + 1}]\n{doc.page_content}"
            for doc in docs
        )
        return {"context": context, "sources": docs}

    def answer_question(state: StudyState) -> dict:
        context = state.get("context", "").strip()
        if not context:
            return {"answer": "I couldn't find readable, relevant text in the uploaded notes."}
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": "Answer using only the supplied notes. If the notes do not contain the answer, say so. Cite page numbers."},
                {"role": "user", "content": f"Notes:\n{context}\n\nQuestion: {state['question']}"},
            ],
        )
        return {"answer": response["message"]["content"]}

    workflow = StateGraph(StudyState)
    workflow.add_node("retrieve_notes", retrieve_notes)
    workflow.add_node("answer_question", answer_question)
    workflow.add_edge(START, "retrieve_notes")
    workflow.add_edge("retrieve_notes", "answer_question")
    workflow.add_edge("answer_question", END)
    return workflow.compile()


study_graph = build_study_graph()
