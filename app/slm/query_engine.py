import json

from app.slm.ollama_client import OllamaClient


class SimpleQueryEngine:

    def build_prompt(self, graph_json, question):

        return f"""
You are a helpful assistant that answers questions about a database schema.

Schema graph (JSON):
{json.dumps(graph_json, indent=2)}

Question:
{question}

Give a short and clear answer.
"""

    def answer(self, graph_json, question):

        prompt = self.build_prompt(graph_json, question)

        client = OllamaClient()
        response = client.generate(prompt)

        return {
            "answer": response.strip()
        }
