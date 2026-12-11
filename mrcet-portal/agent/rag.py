"""RAG over notes, syllabus and past question papers.

Put files in data/notes/ and data/question_papers/ (.pdf, .md or .txt),
then run `python build_index.py`. With a Gemini key, chunks are embedded
with gemini-embedding-001 and searched by cosine similarity. Without a
key, a simple keyword score is used so the demo still works.
"""
import json
import math
import pathlib
import re
from collections import Counter

import numpy as np

from .okf import words

CHUNK_CHARS = 900
OVERLAP = 150


def read_file(path):
    """Yield (page_number, text) for a file."""
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        for i, page in enumerate(PdfReader(str(path)).pages, 1):
            yield i, page.extract_text() or ""
    else:
        yield 1, path.read_text(encoding="utf-8", errors="ignore")


def chunk(text):
    text = re.sub(r"[ \t]+", " ", text).strip()
    start = 0
    while start < len(text):
        end = min(len(text), start + CHUNK_CHARS)
        if end < len(text):  # try to end on a paragraph or sentence
            cut = max(text.rfind("\n\n", start, end), text.rfind(". ", start, end))
            if cut > start + CHUNK_CHARS // 2:
                end = cut + 1
        yield text[start:end].strip()
        if end >= len(text):
            break
        start = max(end - OVERLAP, start + 1)


class RAG:
    def __init__(self, data_dirs=("data/notes", "data/question_papers"), index_dir="index", llm=None):
        self.data_dirs = [pathlib.Path(d) for d in data_dirs]
        self.index_dir = pathlib.Path(index_dir)
        self.llm = llm
        self.chunks, self.vectors = [], None
        self.load()

    # ---------- building ----------
    def build(self):
        chunks = []
        for folder in self.data_dirs:
            for path in sorted(folder.rglob("*")):
                if path.suffix.lower() not in {".pdf", ".md", ".txt"}:
                    continue
                for page_no, text in read_file(path):
                    for piece in chunk(text):
                        if len(piece) > 40:
                            chunks.append({"text": piece, "source": str(path), "page": page_no})
        self.index_dir.mkdir(exist_ok=True)
        (self.index_dir / "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
        vec_file = self.index_dir / "vectors.npy"
        if self.llm and self.llm.available and chunks:
            vectors = np.array(self.llm.embed([c["text"] for c in chunks]), dtype=np.float32)
            vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-9
            np.save(vec_file, vectors)
        elif vec_file.exists():
            vec_file.unlink()  # stale vectors would not match the new chunks
        self.load()
        return len(chunks)

    def load(self):
        chunks_file = self.index_dir / "chunks.json"
        if not chunks_file.exists():
            return
        self.chunks = json.loads(chunks_file.read_text(encoding="utf-8"))
        vec_file = self.index_dir / "vectors.npy"
        self.vectors = np.load(vec_file) if vec_file.exists() else None
        doc_freq = Counter()
        self._bags = []
        for c in self.chunks:
            bag = Counter(words(c["text"] + " " + pathlib.Path(c["source"]).stem.replace("_", " ")))
            self._bags.append(bag)
            doc_freq.update(bag.keys())
        n = max(len(self.chunks), 1)
        self._idf = {w: math.log(1 + n / f) for w, f in doc_freq.items()}

    # ---------- searching ----------
    def search(self, question, k=4):
        if not self.chunks:
            return []
        if self.vectors is not None and self.llm and self.llm.available:
            q = np.array(self.llm.embed([question])[0], dtype=np.float32)
            q /= np.linalg.norm(q) + 1e-9
            scores = self.vectors @ q
        else:
            q_words = words(question)
            scores = np.array([sum(bag[w] and self._idf.get(w, 0) for w in q_words) for bag in self._bags], dtype=float)
        best = np.argsort(-scores)[:k]
        return [dict(self.chunks[i], score=round(float(scores[i]), 3)) for i in best if scores[i] > 0]
