"""
Rule-based chatbot engine for SmartBot – Customer Support Assistant.

Processes user messages using deterministic Python functions and if-elif
conditions without external AI APIs.
"""


DEFAULT_FALLBACK_RESPONSE = (
    "Sorry, I didn't understand that. Could you please ask something else?"
)

WELCOME_MESSAGE = (
    "Hi! Welcome to SmartBot, your Customer Support Assistant. "
    "Ask me a question or choose one of the quick prompts below to get started."
)


def normalize_message(message: str) -> str:
    """Normalize user input for case-insensitive rule matching."""
    if not isinstance(message, str):
        return ""

    # Trim outer whitespace, collapse extra internal spaces, and lowercase
    cleaned = " ".join(message.strip().lower().split())
    # Remove trailing sentence punctuation so "Hello!" or "How are you?" match
    cleaned = cleaned.rstrip("?!.,")
    return cleaned


def get_bot_response(user_message: str) -> str:
    """Return a rule-based response for the given user message."""
    normalized = normalize_message(user_message)

    if normalized == "hello":
        return "Hi! Welcome to SmartBot. How can I help you?"
    elif normalized == "how are you":
        return "I'm doing great! Thanks for asking."
    elif normalized == "what is your name":
        return "I'm SmartBot, your virtual assistant."
    elif normalized == "help":
        return "Sure! Tell me what you need help with."
    elif normalized == "what services do you provide":
        return "I can answer basic questions and assist you with general information."
    elif normalized == "thank you":
        return "You're welcome! Have a great day."
    elif normalized == "bye":
        return "Goodbye! Have a wonderful day."
    else:
        return DEFAULT_FALLBACK_RESPONSE
