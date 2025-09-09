import re
from urllib.parse import urlparse
from fastapi import Request, APIRouter
from fastapi.responses import PlainTextResponse
import pydantic
from app.logs.logs import logger
from app.ratelimit.ratelimit import limiter
from twilio.twiml.messaging_response import MessagingResponse
from app.schemas import TwilioPayload, is_body_empty, is_num_media_integer
from app.services.ai_service import ask_gemini
from app.services.product_loader import load_products

router = APIRouter(
    prefix="/webhook",
    tags=["Webhook"]
)

@router.post("")
@limiter.limit("5/minute")
async def webhook(request: Request):
    try:
        # Log content-type and raw request body
        content_type = request.headers.get("content-type", "")
        logger.debug(f"Webhook Content-Type: {content_type}")
        raw_body = await request.body()
        logger.debug(f"Raw request body: {raw_body.decode('utf-8', errors='ignore')}")

        if "application/x-www-form-urlencoded" not in content_type:
            logger.error(f"Invalid content-type: {content_type}")
            response = MessagingResponse()
            response.message("Invalid request format.")
            return PlainTextResponse(content=str(response), media_type="application/xml", status_code=400)

        # Parse form data safely
        try:
            # form = await request.form()
            # form_dict = dict(form)
            form = getattr(request.state, "form_data", {})
            form_dict = dict(form) if form else {}
            logger.debug(f"Received form data: {form_dict}")
        except Exception as e:
            logger.error(f"Error parsing form: {e}")
            form_dict = {}

        if not form_dict:
            logger.error("Empty or invalid form data received")
            response = MessagingResponse()
            response.message("No data provided in the request.")
            return PlainTextResponse(content=str(response), media_type="application/xml", status_code=400)

        # Check body length
        body = form_dict.get("Body", "")
        if len(body) > 1000:
            logger.warning("Body truncated to 1000 characters")
            response = MessagingResponse()
            response.message("Your message was too long and was truncated to 1000 characters.")
            return PlainTextResponse(content=str(response), media_type="application/xml")

        payload = TwilioPayload(**form_dict)

        logger.info(f"Incoming payload: Body='{payload.body}', From='{payload.from_}', NumMedia='{payload.num_media}', MediaUrl='{payload.media_url}'")

        response = MessagingResponse()

        if is_body_empty(payload):
            logger.error("Validation failed: Body is empty")
            response.message("Please send a valid message.")
            return PlainTextResponse(content=str(response), media_type="application/xml")

        if not is_num_media_integer(payload):
            logger.error("Validation failed: NumMedia is not an integer")
            response.message("Sorry, there was an issue with your phone number. Please try again.")
            return PlainTextResponse(content=str(response), media_type="application/xml")
        
        # TODO: Change this to normal message instead of reply:
        # Extract user message
        user_input = payload.body.strip()
        response = MessagingResponse()
        products = load_products()

        # Check if the user wants a reply (triggered with "reply:")
        if user_input.lower().startswith("reply:"):
            actual_message = user_input[len("reply:"):].strip()
            logger.debug(f"Triggering reply to: {actual_message}")

            # If it's just "hi", send static greeting
            if actual_message.lower() == "hi":
                reply_text = "Hello! How can I help you?"
            else:
                reply_text = ask_gemini(actual_message, products)

            # Show in both terminal and WhatsApp
            logger.info(f"[reply] Sending to user and terminal: {reply_text}")
            # response.message(reply_text)
            msg = response.message(reply_text)
            
            # Extract any direct image URLs from reply text
            urls = re.findall(r'(https?://[^\s\)]+)', reply_text)
            for url in urls:
                parsed = urlparse(url)
                if parsed.path.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
                    msg.media(url)
                    logger.debug(f"Image attached to WhatsApp reply: {url}")
                    break  # Attach only one image max
            return PlainTextResponse(content=str(response), media_type="application/xml")

        # Silent mode (log only, no WhatsApp reply)
        if user_input.lower() == "hi":
            reply_text = "Hello! How can I help you?"
        else:
            reply_text = ask_gemini(user_input, products)

        logger.info(f"[silent] Simulated reply (terminal only): {reply_text}")
        # Send no message to Twilio/WhatsApp, just a silent TwiML response
        return PlainTextResponse(content="<?xml version='1.0' encoding='UTF-8'?><Response></Response>", media_type="application/xml")


    except pydantic.ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        response = MessagingResponse()
        response.message("Invalid request data. Please try again.")
        return PlainTextResponse(content=str(response), media_type="application/xml", status_code=422)

    except Exception as e:
        logger.error(f"Unhandled server error: {str(e)}")
        response = MessagingResponse()
        response.message("An unexpected error occurred. Please try again later.")
        return PlainTextResponse(content=str(response), media_type="application/xml", status_code=500)
