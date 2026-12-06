
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from tools import calculator, text_analyzer

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"


# Define available tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"]
                    }
                },
                "required": ["a", "b", "operation"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "text_analyzer",
            "description": "Analyze text and return word, character and sentence counts.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"}
                },
                "required": ["text"]
            }
        }
    }
]

# Map tool names to Python functions
available_functions = {
    "calculator": calculator,
    "text_analyzer": text_analyzer
}


def run_agent(user_input, max_steps=5):

    messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant. Use available tools when needed. Answer directly when tools are not required."
        },
        {
            "role": "user",
            "content": user_input
        }
    ]

    # Think -> Act -> Observe loop
    for step in range(max_steps):

        print(f"\nStep {step + 1}: THINK")

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # Add LLM response to conversation
        messages.append(message)

        # Check whether LLM wants to call a tool
        if not message.tool_calls:

            print("\nFinal Answer:")
            print(message.content)

            return

        # ACT: Execute requested tools
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            print(f"ACT: Calling {tool_name}")
            print("Arguments:", arguments)

            function = available_functions.get(tool_name)

            if function is None:
                result = "Error: Unknown tool."
            else:
                result = function(**arguments)

            print("OBSERVE: Tool result:", result)

            # Send tool result back to LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    print("\nMaximum steps reached. Stopping agent.")


# Run the agent
while True:

    user_input = input("\nYou: ")

    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    run_agent(user_input)
