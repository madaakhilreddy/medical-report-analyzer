import os
import json
import google.genai as genai
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np


# ---------------- RAG ---------------- #

class SimpleRAG:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        self.docs = [
            "High glucose indicates risk of diabetes",
            "Low hemoglobin indicates anemia",
            "High cholesterol increases heart disease risk",
            "Low HDL is harmful for heart health",
            "High triglycerides indicate metabolic disorder",
            "High HbA1c indicates long-term elevated blood sugar"
        ]

        embeddings = self.model.encode(self.docs)
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(np.array(embeddings))

    def retrieve(self, query):
        q = self.model.encode([query])
        D, I = self.index.search(np.array(q), k=2)
        return [self.docs[i] for i in I[0]]


# ---------------- LLM ANALYZER ---------------- #

class MedicalReportLLMAnalyzer:
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")

        if not api_key:
            self.client = None
        else:
            self.client = genai.Client(api_key=api_key)

        self.rag = SimpleRAG()

    def analyze(self, input_text: str):
        if not self.client:
            return {"error": "API key not found"}

        # 🔍 Get RAG context
        context = self.rag.retrieve(input_text[:300])

        prompt = f"""
You are a medical report analyzer.

STRICT RULES:
- Do NOT hallucinate
- Do NOT give diagnosis
- Use only given data
- Return ONLY valid JSON

----------------------------------------

CONTEXT:
{context}

----------------------------------------

INPUT:
{input_text}

----------------------------------------

OUTPUT FORMAT:

{{
  "structured_data": [
    {{
      "test_name": "",
      "value": "",
      "unit": "",
      "reference_range": "",
      "status": "Low/Normal/High/Unknown"
    }}
  ],
  "abnormalities": [
    {{
      "test_name": "",
      "status": "",
      "meaning": "",
      "possible_causes": [],
      "suggestions": []
    }}
  ],
  "summary": ""
}}
"""

        try:
            # ✅ CORRECT SDK CALL
            response = self.client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt
            )

            text = response.text.strip()

            print("\n=== RAW LLM OUTPUT ===\n", text)

            # Clean markdown if present
            if text.startswith("```"):
                text = text.replace("```json", "").replace("```", "").strip()

            # Parse JSON safely
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return {
                    "error": "Invalid JSON from LLM",
                    "raw_output": text
                }

        except Exception as e:
            return {"error": str(e)}