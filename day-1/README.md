# Day 1 – Basic LLM Chat Application

## Objective

Build a basic chat application using a Large Language Model (LLM) that accepts questions, generates responses, and maintains conversation history across multiple interactions.

## Technologies Used

Python
Groq API
OpenAI Python SDK
python-dotenv

## Features

Accepts user input through the terminal
Generates responses using an LLM
Maintains conversation history
Supports multiple questions in one session
Exits when the user enters `exit`

## Project Structure

day-1/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

## Setup and Installation

1. Create and activate a virtual environment:
   python3 -m venv venv
   source venv/bin/activate

2. Install dependencies:
   pip install -r requirements.txt

3. Create a `.env` file and add your Groq API key:
   GROQ_API_KEY=your_api_key

4. Run the application:
   python main.py

## How Conversation History Works

The application maintains conversation history using a Python list called `messages`.
It stores three types of messages:

`system`: Defines the assistant's behaviour.
`user`: Stores the user's questions.
`assistant`: Stores the model's responses.

Whenever user asks a question, it is appended to messages list. After receiving the response, the assistant's answer is also appended.

The complete message history is sent with every API request. This allows the LLM to understand previous interactions and answer follow-up questions.

## Understanding the LLM Token-Generation Loop

An LLM generates text one token at a time rather than producing an entire response at once.

The process works as follows:

1. **Tokenization:** The input text is converted into smaller units called tokens.
2. **Processing:** The model processes the input tokens.
3. **Prediction:** The model predicts probabilities for the next token.
4. **Token Selection:** A token is selected based on the model's generation settings.
5. **Iteration:** The selected token is added to the sequence, and the model predicts the next token.
6. **Stopping:** This process continues until a stopping condition is reached or the output limit is met.

The generated tokens are then converted into readable text.

The token-generation loop happens internally within the LLM. In this project, the Python `while True` loop is different: it allows users to ask multiple questions during one chat session.

## Learning Outcome

Through this assignment, I learned:
How to connect a Python application to an LLM API.
How to send prompts and receive model-generated responses.
How conversation history is maintained.
The difference between an application-level chat loop and an LLM's internal token-generation loop.
