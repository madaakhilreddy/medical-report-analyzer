from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

class SimpleRAG:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        self.docs = [
            "High glucose indicates diabetes risk",
            "Low hemoglobin indicates anemia",
            "High cholesterol increases heart disease risk",
            "Low HDL is bad for heart health"
        ]

        embeddings = self.model.encode(self.docs)
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(np.array(embeddings))

    def retrieve(self, query):
        q = self.model.encode([query])
        D, I = self.index.search(np.array(q), k=2)
        return [self.docs[i] for i in I[0]]