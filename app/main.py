import sys
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from app.middleware import extract_from_field
from app.ratelimit.ratelimit import custom_rate_limit_handler, limiter
# from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.routers import webhook
from app.logs.logs import logger
import dotenv
import os

dotenv.load_dotenv()

# Load environment variables
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
if not all([TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER]):
    raise ValueError("Missing required Twilio environment variables. Please set TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER.")

# Force UTF-8 encoding for Windows terminals
if os.name == 'nt':
    sys.stdout.reconfigure(encoding='utf-8') 
    sys.stderr.reconfigure(encoding='utf-8')

app = FastAPI()

# Serve images from /images URL path
images_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "images"))
logger.info(f"Serving images from: {images_path}")
app.mount("/images", StaticFiles(directory=images_path), name="images")

# Middleware
app.add_middleware(extract_from_field)

# Set limiter state
app.state.limiter = limiter

# Register the custom handler
app.add_exception_handler(RateLimitExceeded, custom_rate_limit_handler)


app.include_router(webhook.router)


@app.get("/")
def check():
    return {"status": "ok"}

@app.post("/debug")
async def debug(request: Request):
    form = await request.form()
    return {k: v for k, v in form.items()}


@app.get("/test-image")
def test_image():
    return {"exists": os.path.exists(os.path.join(images_path, "ankara.jpg"))}
