
import os

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from retrieve import advanced_retrieve


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in project root .env")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def generate_answer(question):
    retrieved_context = advanced_retrieve(question)

    if not retrieved_context:
        return "I don't know based on the available documents."

    context_parts = []

    for item in retrieved_context:
        context_parts.append(
            f"""
Source: {item['source']}
Parent ID: {item['parent_id']}
Content:
{item['content']}
"""
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are a document question-answering assistant.

Rules:
1. Answer only using the supplied context.
2. Do not use outside knowledge.
3. If the answer is not present, say:
   "I don't know based on the available documents."
4. Cite the source filename and parent ID for factual claims.
5. Do not invent citations.

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Answer questions strictly from the provided documents."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    print("Advanced RAG Assistant")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            break

        if question:
            print("\nAssistant:", generate_answer(question))
