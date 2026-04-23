from enum import Enum
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()


class Intent(str, Enum):
    GREETING = "GREETING"
    PRODUCT_INQUIRY = "PRODUCT_INQUIRY"
    HIGH_INTENT = "HIGH_INTENT"


_GREETING_KEYWORDS = {
    "hi", "hello", "hey", "good morning", "good evening", "what's up"
}

_HIGH_INTENT_KEYWORDS = {
    "sign up", "signup", "buy", "purchase", "get started",
    "i want to try", "i'm in", "sign me up", "subscribe"
}

_PRODUCT_KEYWORDS = {
    "price", "pricing", "plan", "features", "cost",
    "refund", "support", "4k", "720p", "pro", "basic"
}


def classify_intent_heuristic(message: str) -> Intent | None:
    text = message.lower()

    if any(k in text for k in _HIGH_INTENT_KEYWORDS):
        return Intent.HIGH_INTENT

    if any(k in text for k in _PRODUCT_KEYWORDS):
        return Intent.PRODUCT_INQUIRY

    if any(k in text for k in _GREETING_KEYWORDS):
        return Intent.GREETING

    return None  # fallback to LLM


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)


prompt = ChatPromptTemplate.from_template("""
Classify the user message into exactly ONE category:

- GREETING
- PRODUCT_INQUIRY
- HIGH_INTENT

Rules:
- GREETING → hello, hi, casual talk
- PRODUCT_INQUIRY → asking about pricing, features, policies
- HIGH_INTENT → wants to buy, sign up, start trial

User message:
{message}

Return ONLY one label.
""")

chain = prompt | llm | StrOutputParser()


def classify_intent_llm(message: str) -> Intent:
    try:
        result = chain.invoke({"message": message}).strip().upper()

        if "HIGH_INTENT" in result:
            return Intent.HIGH_INTENT
        if "PRODUCT_INQUIRY" in result:
            return Intent.PRODUCT_INQUIRY
        return Intent.GREETING

    except Exception:
        return Intent.PRODUCT_INQUIRY  # safe fallback


def classify_intent(message: str) -> Intent:
    heuristic = classify_intent_heuristic(message)

    if heuristic:
        return heuristic

    return classify_intent_llm(message)



def get_intent_instruction() -> str:
    return """
INTENT RULES:
- GREETING → respond friendly
- PRODUCT_INQUIRY → answer from knowledge base only
- HIGH_INTENT → start lead collection flow immediately
"""