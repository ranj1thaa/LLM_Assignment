# Day 6 - Model Context Protocol (MCP)

## Objective

Build an MCP server and connect a Python AI agent to it using
the Model Context Protocol.

## Architecture

User
|
v
Python AI Agent (Groq LLM)
|
v
MCP Client
|
| JSON-RPC over stdio
v
MCP Server
|
v
Order Management System

## Tools exposed by the MCP server

### 1. get_order_status

Input:

- order_id: string

Returns the customer, item, and delivery status of an order.

### 2. list_orders

Input:

- status: string (optional)

Returns all orders or filters orders by delivery status.

## Technologies

- Python
- Model Context Protocol (MCP)
- FastMCP
- Groq API
- OpenAI Python SDK
- JSON-RPC
- stdio transport

## Installation

Install dependencies:

```bash
pip install -r day-6/requirements.txt
```

Configure GROQ_API_KEY in the root .env file.

## Run MCP Client

```bash
python day-6/client.py
```

## Run AI Agent

```bash
python day-6/agent.py
```

The agent automatically connects to the MCP server,
discovers available tools, and lets the LLM decide
when to invoke them.

## Example Questions

1. What is the status of order ORD-102?
2. Show me all orders.
3. List all delivered orders.
4. Is order ORD-999 available?

## MCP Workflow

1. Initialize connection.
2. Discover tools using tools/list.
3. Convert MCP tool definitions into LLM tool schemas.
4. LLM decides whether a tool is needed.
5. Client invokes the selected tool using tools/call.
6. Server executes the function.
7. Tool result is returned to the LLM.
8. LLM generates the final response.

## Key Learning

MCP standardizes how AI applications connect to external
tools and data sources.

The server exposes tools independently of the AI application.
Any compatible MCP client can discover and use those tools.
