import numpy as np
import faiss
import re
from pymorphy3 import MorphAnalyzer
from sentence_transformers import SentenceTransformer


class SemanticNoteSearch:
    def __init__(self):
        self.model = SentenceTransformer('BAAI/bge-m3')
        self.morph = MorphAnalyzer()
        self.index = None
        self.notes = []
    
    def preprocess(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        words = [self.morph.parse(word)[0].normal_form for word in text.split()]
        return ' '.join(words)

    def build_index(self, notes: list[str]):
        self.notes = notes
        processed_notes = [self.preprocess(note) for note in notes]
        embeddings = self.model.encode(processed_notes, convert_to_tensor=False)
        embeddings = np.ascontiguousarray(embeddings.astype("float32"))
        faiss.normalize_L2(embeddings)

        self.index = faiss.IndexHNSWFlat(embeddings.shape[1], 32)
        self.index.add(embeddings)

    def search(self, query: str, top_k: int = 3) -> list[tuple[str, float]]:
        """Поиск по индексу — возвращает [(текст, сходство)]"""
        if self.index is None:
            return []

        processed_query = self.preprocess(query)
        query_embedding = self.model.encode([processed_query], convert_to_tensor=False)
        query_embedding = np.ascontiguousarray(query_embedding.astype("float32"))
        faiss.normalize_L2(query_embedding)

        distances, indices = self.index.search(query_embedding, top_k)
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            similarity = 1 - dist  # Чем ближе к 1 — тем более похоже
            results.append((self.notes[idx], similarity))

        return results