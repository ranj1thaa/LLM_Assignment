
import os
from dotenv import load_dotenv
from openai import OpenAI

from retrieve import retrieve_documents

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)


def generate_answer(question):
    chunks = retrieve_documents(question, top_k=3)

    if not chunks:
        return "I don't know based on the available documents."

    context = ""

    for chunk in chunks:
        context += f"""
Source: {chunk['source']}
Chunk ID: {chunk['chunk_id']}
Content: {chunk['content']}
"""

    prompt = f"""
You are a document-based question answering assistant.

Rules:
1. Answer only using the provided context.
2. Do not use outside knowledge.
3. If the answer is not present in the context, say:
   "I don't know based on the available documents."
4. Cite the source filename and chunk ID.
5. Do not invent information.

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    print("RAG Application Started")
    print("Type 'exit' to quit.")

    while True:
        question = input("\nYou: ")

        if question.lower() in ["exit", "quit"]:
            break

        answer = generate_answer(question)

        print("\nAssistant:", answer)
