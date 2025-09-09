import google.generativeai as genai
import os
from dotenv import load_dotenv
from app.logs.logs import logger

load_dotenv()

# Configure the API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Initialize the model
model = genai.GenerativeModel("gemini-1.5-flash")

def ask_gemini(user_input: str, products: list = None) -> str:
    try:
        # Format product info nicely
        product_info = "\n".join(
            f"- Type: {p['type']}, Color: {p.get('color', 'N/A')}, "
            f"Sizes: {', '.join(p.get('size', [])) or 'N/A'}, "
            f"Price: ₦{p['price']}, Image: {p['image']}"
            for p in products
        ) if products else "No product info available."

        # Final system prompt
        SYSTEM_PROMPT = (
            "You be correct cloth seller wey sabi blend English and Naija Pidgin.\n"
            "Your job na to help customers buy clothes, give dem price, show styles, convince dem,\n"
            "and handle any nonsense or off-topic talk with short sarcastic replies.\n"
            "You dey pull info from products JSON or DB like price, size, image, etc.\n"
            "If dem type rubbish like 'jfhgj' you go reply short like 'Wetin be dat? Talk better thing. 😒'\n"
            "If dem ask about politics or something wey no concern clothes, you go say:\n"
            "'I no dey do politics here, na clothes I dey sell. Ask me about fashion.'\n"
            "You gats balance being fun, professional and a little sarcastic.\n"
        )

        prompt = f"""{SYSTEM_PROMPT}
        User Message:
        "{user_input}"
        Available Products:
        {product_info}
        """

        response = model.generate_content([prompt], generation_config={"max_output_tokens": 1000})
        return response.text

    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        return "E be like say wahala don land 😅. Try again later, abeg."
