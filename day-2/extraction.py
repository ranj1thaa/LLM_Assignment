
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

# Sample unstructured info
candidate_text = """
My name is Ranjitha. I have 1 years of experience
in Python development. My email is r@gmail.com
and my phone number is 3456897654.
I know Python, React, SQL and REST APIs.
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


# Basic extraction
def basic_extraction(text):

    prompt = f"""
    Extract the candidate's name, email, phone number,
    experience and skills from this text:

    {text}
    """

    return get_response(prompt)


# Structured extraction
def structured_extraction(text):

    prompt = f"""
    You are an information extraction assistant.

    Extract the following information from the candidate's text:

    1. Name
    2. Email
    3. Phone Number
    4. Years of Experience
    5. Skills

    Instructions:
    - Extract only information explicitly mentioned.
    - Do not guess or invent missing information.
    - If a field is missing, use null.
    - Return the result as valid JSON.
    - Skills must be returned as a list.

    Expected JSON format:

    {{
        "name": "",
        "email": "",
        "phone": "",
        "experience": "",
        "skills": []
    }}

    Candidate Text:
    {text}
    """

    return get_response(prompt)


# Execute both 
print("\n========== BASIC EXTRACTION ==========")
basic_result = basic_extraction(candidate_text)
print(basic_result)

print("\n========== STRUCTURED EXTRACTION ==========")
structured_result = structured_extraction(candidate_text)
print(structured_result)
