from difflib import get_close_matches
import random
import re
from app.logs.logs import logger
from app.services.ai_service import ask_gemini
from app.services.product_loader import load_products

INTENT_KEYWORDS = {
    "buy": ["buy", "purchase", "get", "wan buy", "order"],
    "cloth": ["cloth", "clothes", "wear", "outfit", "fashion"],
    "price": ["price", "cost", "how much", "amount", "money"],
    "jean": ["jean", "jeans", "denim"],
    "ankara": ["ankara", "native", "african wear"],
}

NONSENSE_RESPONSES = [
    "Wetin be this one now? 😂 Try talk like person wey wan buy cloth.",
    "Oga, I no dey decode nonsense o. 😅",
    "Abeg talk well make I fit help you jare.",
]

OFFTOPIC_KEYWORDS = ["news", "weather", "music", "traffic", "joke", "game"]

def is_gibberish(message: str) -> bool:
    
    message = message.lower()
    
    # Basic gibberish check
    if not re.search(r"[a-zA-Z]", message) or len(message.strip()) < 3:
        return True

    # Allow off-topic questions like "what's your name"
    if any(keyword in message for keyword in OFFTOPIC_KEYWORDS):
        return False

    # If it lacks buying intent, treat it as gibberish
    if all(keyword not in message for keyword in INTENT_KEYWORDS["buy"]):
        return True

    return False

def is_off_topic(message: str) -> bool:
    message = message.lower()
    return any(keyword in message for keyword in OFFTOPIC_KEYWORDS)

def is_buying_intent(message: str) -> bool:
    words = message.lower().split()
    for _, keywords in INTENT_KEYWORDS.items():
        for word in words:
            if word in keywords:
                return True
            if get_close_matches(word, keywords, n=1, cutoff=0.8):
                return True
    return False

def handle_user_input(user_input: str) -> str:
    """
    Process user input to determine intent and generate appropriate response.
    """
    if is_gibberish(user_input):
        return random.choice(NONSENSE_RESPONSES)
    
    if is_off_topic(user_input):
        return "I dey sell cloth o, no be Google Assistant I be 😅. Talk clothes talk."
    
    products = load_products()
    
    if is_buying_intent(user_input):
        return ask_gemini(user_input, products)
    
    # If we can't tell, assume vague buying intent
    vague_responses = [
        "You dey reason cloth but I no sure wetin exactly. Talk say 'how much be jean'.",
        "I fit help you wella, but help me understand you first. Jean? Ankara?",
    ]
    return random.choice(vague_responses)
