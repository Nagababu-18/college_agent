"""Build the RAG index from data/notes and data/question_papers.

Usage:  python build_index.py     (set GEMINI_API_KEY first for real embeddings)
"""
import pathlib

from agent import CollegeAgent

if __name__ == "__main__":
    agent = CollegeAgent(base=str(pathlib.Path(__file__).parent.resolve()))
    n = agent.rag.build()
    kind = "Gemini embeddings" if agent.rag.vectors is not None else "keyword search (no API key)"
    print(f"Indexed {n} chunks using {kind}.")
