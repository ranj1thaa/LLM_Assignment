# Day 2 – Prompt Engineering and Tool Calling

## Objective

The objective of Day 2 is to understand prompt engineering, compare basic and structured prompts, perform information extraction, and implement an external calculator tool that an LLM can call.

## Technologies Used

Python
Groq API
OpenAI Python SDK
python-dotenv
JSON

## Project Structure

day-2/
├── summarization.py
├── classification.py
├── extraction.py
├── calculator.py
├── requirements.txt
└── README.md

## Task 1 – Text Summarisation

Implemented text summarisation using two prompting approaches.

**Basic Prompt:**
Uses a simple instruction to summarise the given text.
Allows the model to decide the summary format and length.

**Structured Prompt:**
Specifies the maximum word count.
Requests simple English.
Instructs the model to include only the main points.
Prevents adding information not present in the original text.

**Comparison:**
Both approaches generated meaningful summaries. The structured prompt produced a more concise and controlled response because it included explicit instructions and constraints.

**Learning:** Structured prompts help guide the model towards a specific output.

## Task 2 – Text Classification

Implemented sentiment classification on customer reviews.

The reviews were classified into:
Positive
Negative
Neutral

**Basic Prompt:**
Asked the LLM to identify the sentiment of a customer review.

**Structured Prompt:**
Defined the sentiment categories, classification rules, and expected output format. It also requested a brief explanation for each classification.

**Comparison:**
Both approaches classified straightforward reviews successfully. The structured prompt produced more predictable results and included explanations.

For mixed-sentiment reviews, the basic prompt could return a mixed classification, while the structured prompt followed the instruction to select one overall category.

**Learning:** Defining categories and rules helps improve output consistency and reduce ambiguity.

## Task 3 – Information Extraction

Implemented information extraction from unstructured candidate information.

The application extracts:
Candidate name
Email address
Phone number
Years of experience
Technical skills

**Basic Prompt:**
Asked the LLM to extract the required candidate information without specifying a strict output structure.

**Structured Prompt:**
Specified the exact fields to extract, instructed the model not to invent missing information, and requested a JSON response.

**Comparison:**
Both approaches extracted the requested candidate information. The structured prompt returned the information in a predictable JSON format, making it easier for other applications to process.

**Learning:** Structured information extraction is useful for converting unstructured text into application-ready data, such as filling candidate registration forms.

## Task 4 – Calculator Tool

Implemented a Python calculator function and integrated it with the LLM through function/tool calling.

The calculator supports:
Addition
Subtraction
Multiplication
Division

**How it works:**

1. The user asks a mathematical question.
2. The LLM identifies whether the calculator tool is needed.
3. The LLM requests a function call with the required arguments.
4. The Python application executes the calculator function.
5. The result is sent back to the LLM.
6. The LLM generates the final response.

**Important concepts:**

- `tools`: Describes the available function to the model.
- `tool_choice`: Controls whether the model can select a tool.
- `tool_calls`: Contains the requested function calls.
- `json.loads()`: Converts function arguments from JSON into a Python dictionary.
- `role: tool`: Sends the execution result back to the model.

**Learning:** The LLM decides when to use a tool, but the Python application executes the actual function. This allows an LLM to use external functionality rather than relying only on its own text generation.

## Overall Learning Outcomes

Through Day 2, I learned:

1. The difference between basic and structured prompting.
2. How prompt instructions influence LLM outputs.
3. How to perform text summarisation and sentiment classification.
4. How to extract structured information from unstructured text.
5. How to use JSON as a structured output format.
6. How LLM function/tool calling works.
7. How to connect an LLM with Python functions to perform calculations.

## Conclusion

Day 2 introduced prompt engineering and tool integration. I learned that clear instructions help produce more consistent outputs and that external tools allow LLM applications to perform tasks such as mathematical calculations using Python.
