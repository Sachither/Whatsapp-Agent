
import json
import os
from app.logs.logs import logger

def load_products(path: str = "app/data/products.json") -> list:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                products = json.load(file)
                return products
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON from {path}: {e}")
        except FileNotFoundError as e:
            logger.error(f"File not found: {path}. Please ensure the file exists.")
        except Exception as e:
            logger.error(f"Unexpected error loading products from {path}: {e}")
    else:
        logger.debug(f"Loading from: {os.path.abspath(path)}")
        logger.error(f"Products file does not exist at {path}. Please check the path.")
    return []
