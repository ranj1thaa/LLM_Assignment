# Day 7 - AI Agent Orchestration & Workflow Design

## Objective

Build a multi-step customer support workflow using
LangGraph and a Groq-powered LLM.

The workflow uses explicit states, nodes, conditional
routing, retries and human escalation.

## Architecture

Customer Ticket
|
v
Classification
|
v
Conditional Routing
|
+------ Order Lookup
|
+------ FAQ Search
|
+------ Human Escalation
|
v
Draft Response
|
v
Review Response
|
+------+------+
| | |
PASS REVISE FAIL
| | |
v v v
Prepare Draft Human
Reply Again Escalation

## Nodes

1. classify_ticket
2. lookup_order
3. search_faq
4. draft_reply
5. review_reply
6. prepare_reply
7. escalate_to_human

## Workflow patterns implemented

### 1. Routing

Classifies tickets and directs them to order lookup,
FAQ search or human escalation.

### 2. Prompt chaining

Retrieved information is passed to the drafting node,
and the draft is passed to the review node.

### 3. Evaluator-optimizer

A review node evaluates the draft. If improvements
are needed, the workflow returns to drafting.

## Error handling

- Retry LLM calls with exponential backoff.
- Validate classification labels.
- Handle invalid review decisions.
- Escalate when a node fails.
- Limit response revisions to two attempts.
- Maintain execution logs.

## Technologies

- Python
- LangGraph
- Groq API
- OpenAI Python SDK
- python-dotenv

## Installation

```bash
pip install -r day-7/requirements.txt
```

Configure GROQ_API_KEY in the root .env file.

## Run

```bash
python day-7/workflow.py
```

## Example tickets

1. Where is my order ORD-102?
2. I want to return my product. What is the policy?
3. I want to speak to a human about an unusual issue.

## Expected outcomes

- Order questions use order lookup.
- FAQ questions use FAQ search.
- Other questions are escalated.
- Drafted responses go through review.
- Failed reviews can trigger another draft.
- Approved responses are prepared.
- No workflow path runs indefinitely.

## Important

Reply sending is simulated. No actual email or
customer message is sent by this project.
