from starlette.requests import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send
from slowapi.util import get_remote_address
from app.logs.logs import logger

class ExtractFromFieldMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            # Default: fallback to IP address
            request.state.from_value = get_remote_address(request)

            # If it's a Twilio-style POST with form data, try to extract 'From'
            if request.method == "POST":
                content_type = request.headers.get("content-type", "")
                if "application/x-www-form-urlencoded" in content_type:
                    form = await request.form()
                    from_value = form.get("From")
                    if from_value:
                        request.state.from_value = from_value
                        logger.debug(f"Middleware set from_value: {from_value}")
                    # Store form data in state for later use
                    request.state.form_data = form 
        except Exception as e:
            logger.error(f"Error in extract_from_field middleware: {str(e)}")

        return await call_next(request)

extract_from_field = ExtractFromFieldMiddleware
