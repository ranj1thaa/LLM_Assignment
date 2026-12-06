
def calculator(a, b, operation):
    """Perform basic mathematical calculations."""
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

    return "Error: Invalid operation."


def text_analyzer(text):
    """Analyze the words, characters and sentences in text."""

    words = len(text.split())
    characters = len(text)
    sentences = len([s for s in text.split(".") if s.strip()])

    return {
        "word_count": words,
        "character_count": characters,
        "sentence_count": sentences
    }
