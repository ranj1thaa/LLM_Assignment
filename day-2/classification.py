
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

reviews = [
    "The product is amazing. I absolutely love it!",
    "Very poor quality. Waste of money.",
    "The product arrived yesterday.",
    "The delivery was late, but the product is excellent.",
    "I am extremely disappointed with this purchase."
]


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


# Basic classification
def basic_classification(review):

    prompt = f"""
    Classify the sentiment of this customer review:

    {review}

    """

    return get_response(prompt)


# Structured classification
def structured_classification(review):

    prompt = f"""
    You are a customer feedback sentiment classification assistant.

    Classify the given customer review into exactly one of these categories:

    1. Positive: The customer expresses satisfaction, happiness,
       or appreciation.

    2. Negative: The customer expresses dissatisfaction,
       complaints, or disappointment.

    3. Neutral: The customer expresses facts or information
       without clear positive or negative feelings.

    Instructions:
    - Choose only one category.
    - Consider the overall meaning of the review.
    - If the review contains mixed opinions, classify based on
      its overall sentiment.
    - Do not invent information.

    Return the result in this format:

    Sentiment: <Positive/Negative/Neutral>
    Reason: <Brief explanation>

    Customer Review:
    {review}
    """

    return get_response(prompt)


# Run both approaches
for index, review in enumerate(reviews, start=1):

    print("\n" + "=" * 60)
    print(f"REVIEW {index}")
    print("=" * 60)

    print("\nCustomer Review:")
    print(review)

    print("\n--- BASIC PROMPT ---")
    basic_result = basic_classification(review)
    print(basic_result)

    print("\n--- STRUCTURED PROMPT ---")
    structured_result = structured_classification(review)
    print(structured_result)
