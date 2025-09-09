import re
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.logs.logs import logger
from fastapi.responses import PlainTextResponse
from twilio.twiml.messaging_response import MessagingResponse
from slowapi.errors import RateLimitExceeded
# from app.main import app

def is_valid_phone_number(phone: str) -> bool:
    """
    Validate if the phone number is in E.164 or WhatsApp format (e.g., whatsapp:+1234567890).
    """
    if not phone:
        logger.debug("Phone number is empty or None")
        return False
    pattern = r"^(whatsapp:)?\+[1-9]\d{1,14}$"
    match = re.match(pattern, phone)
    logger.debug(f"Validating phone: '{phone}', match: {match}")
    return bool(match)


def get_from_key(request: Request) -> str:
    """
    Use the 'from_value' from middleware to rate limit based on the phone number.
    Fallback to IP address if invalid or missing.
    """
    try:
        from_value = getattr(request.state, "from_value", None)
        if from_value:
            if is_valid_phone_number(from_value):
                logger.info(f"Rate limit key: from_={from_value}")
                return from_value
            else:
                logger.warning(f"Rejected from_ field (invalid format): {from_value}")
        logger.warning("Missing 'from_' field, falling back to IP")
    except Exception as e:
        logger.error(f"Error extracting rate limit key: {str(e)}")
    
    ip_address = get_remote_address(request)
    logger.info(f"Rate limit key: ip={ip_address}")
    return ip_address


async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    from_value = getattr(request.state, "from_value", "unknown")
    logger.warning(f"Rate limit exceeded for key: {from_value}")

    response = MessagingResponse()
    response.message("You're sending messages too quickly. Please be patient and try again in 1 minute.")
    
    logger.info(f"[silent] Simulated reply (terminal only): {response}")
    # TODO: Uncomment the next line to enable actual Twilio response in production
    # return PlainTextResponse(content=str(response), status_code=200, media_type="application/xml")
    return PlainTextResponse(content="<?xml version='1.0' encoding='UTF-8'?><Response></Response>", status_code=200, media_type="application/xml")

# Initialize SlowAPI limiter with custom key_func
limiter = Limiter(key_func=get_from_key)

