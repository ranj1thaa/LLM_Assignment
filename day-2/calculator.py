
import os
import json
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


# Fn
def calculate(a, b, operation):

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            return "Error: Division by zero is not allowed."
        return a / b

    else:
        return "Error: Unsupported operation."


# Describe the calculator tool to the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform basic mathematical calculations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    },
                    "operation": {
                        "type": "string",
                        "enum": [
                            "add",
                            "subtract",
                            "multiply",
                            "divide"
                        ],
                        "description": "Mathematical operation"
                    }
                },
                "required": ["a", "b", "operation"],
                "additionalProperties": False
            }
        }
    }
]


# Chat function with tool calling
def chat(user_question):

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Use the calculator tool for mathematical calculations."
        },
        {
            "role": "user",
            "content": user_question
        }
    ]

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message

    # Check whether the LLM requested a tool
    if assistant_message.tool_calls:

        messages.append(assistant_message)

        # Execute each requested tool call
        for tool_call in assistant_message.tool_calls:

            if tool_call.function.name == "calculate":

                arguments = json.loads(
                    tool_call.function.arguments
                )

                result = calculate(
                    arguments["a"],
                    arguments["b"],
                    arguments["operation"]
                )

                print("\nTool called: calculate")
                print("Arguments:", arguments)
                print("Tool result:", result)

                # Send the tool result back to the LLM
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })

        # Second API call to generate the final answer
        final_response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=tools
        )

        return final_response.choices[0].message.content

    else:
        return assistant_message.content


# Interactive calculator chat
print("LLM Calculator")
print("Type 'exit' to quit.")

while True:

    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        print("Goodbye!")
        break

    if not question:
        continue

    try:
        answer = chat(question)
        print("\nAssistant:", answer)

    except Exception as error:
        print("\nError:", error)
