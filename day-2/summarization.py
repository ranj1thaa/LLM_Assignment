
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

text = """
Artificial Intelligence is transforming many industries, including
healthcare, education, finance, and transportation. In healthcare,
AI helps doctors analyse medical images and detect diseases.
In education, AI-powered tools provide personalised learning
experiences. Financial institutions use AI to detect fraudulent
transactions. In transportation, AI supports self-driving vehicles
and traffic management. Despite its benefits, AI also raises
concerns about privacy, security, and job displacement.
"""

# Basic prompt
basic_prompt = f"Summarize this text: {text}"

# Structured prompt
structured_prompt = f"""
You are a text summarization assistant. 

Summarize the following text.

Instructions:
- Keep the summary under 50 words.
- Include only the main points.
- Use simple English.
- Do not add information that is not present in the original text.

Text:
{text}
"""

# Fn
def get_response(prompt):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


basic_result = get_response(basic_prompt)
structured_result = get_response(structured_prompt)

# Display both basic and struct result
print("\n========== BASIC PROMPT ==========")
print(basic_result)

print("\n========== STRUCTURED PROMPT ==========")
print(structured_result)
