
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SERVER_PATH = Path(__file__).parent / "server.py"

load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

llm = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"


def convert_mcp_tools(mcp_tools):
    """
    Convert MCP tool definitions into OpenAI-compatible
    function calling schemas.
    """

    tools = []

    for tool in mcp_tools:

        tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return tools


async def run_agent(session, user_question, tools):

    messages = [
        {
            "role": "system",
            "content": (
                "You are an order management assistant. "
                "Use the available tools whenever order information "
                "is requested. Do not invent order details. "
                "If an order is not found, explain that clearly."
            )
        },
        {
            "role": "user",
            "content": user_question
        }
    ]

    # Allow multiple tool-call rounds
    for step in range(5):

        response = llm.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # No tool call: return final answer
        if not assistant_message.tool_calls:

            return assistant_message.content or "No response generated."

        # Execute every tool selected by the model
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nCalling MCP tool: {tool_name}")
            print("Arguments:", arguments)

            result = await session.call_tool(
                tool_name,
                arguments
            )

            tool_output = "\n".join(
                item.text
                for item in result.content
                if hasattr(item, "text")
            )

            if result.isError:
                tool_output = f"Tool error: {tool_output}"

            print("Tool result:", tool_output)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_output
            })

    return "Maximum tool-call steps reached."


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("Connected to Order Management MCP Server!")

            # Discover tools dynamically
            mcp_result = await session.list_tools()

            tools = convert_mcp_tools(mcp_result.tools)

            print("\nDiscovered tools:")

            for tool in tools:
                print("-", tool["function"]["name"])

            print("\nOrder Management AI Agent")
            print("Type 'exit' to stop.")

            while True:

                question = input("\nYou: ").strip()

                if question.lower() in ["exit", "quit"]:
                    print("Goodbye!")
                    break

                if not question:
                    continue

                answer = await run_agent(
                    session,
                    question,
                    tools
                )

                print("\nAssistant:", answer)


if __name__ == "__main__":
    asyncio.run(main())
