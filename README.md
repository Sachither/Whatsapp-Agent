# Whatsapp Agent

This project is a WhatsApp Agent built with Python. It is designed to interact with users via WhatsApp, leveraging AI services and product data. The project is modular, with separate components for middleware, rate limiting, logging, product management, and webhook handling.

## Project Structure

```
app/
  main.py            # Entry point for the application
  middleware.py      # Middleware logic
  schemas.py         # Data schemas
  data/products.json # Product data
  images/            # Product images
  logs/              # Logging utilities and log files
  ratelimit/         # Rate limiting logic
  routers/webhook.py # Webhook endpoint for WhatsApp
  services/          # AI and product services
logs/app.log         # Application log file
```

## Features

## How to Chat With the Bot

There are two ways to interact with the bot:

### 1. Silent Chat (Terminal Only)
If you send a normal message (not starting with `reply:`) to the WhatsApp webhook, the bot will process your message and log the AI-generated reply in the terminal only. No response will be sent back to WhatsApp. This is useful for testing or silent monitoring.

- Example: Send `Hello, what products do you have?` to WhatsApp.
- The bot will log the reply in the terminal, but WhatsApp will not receive a message.

### 2. WhatsApp Reply Mode
If you want the bot to reply directly to your WhatsApp message, start your message with `reply:`.

- Example: Send `reply: hi` to WhatsApp.
- The bot will reply with `Hello! How can I help you?` on WhatsApp and also log the reply in the terminal.
- If the reply contains an image URL, the bot will attach the image to the WhatsApp message.



## Setup Instructions

### 1. Clone the Repository
```powershell
git clone <your-repo-url>
cd "Whatsapp Agent"
```

### 2. Install Dependencies
Make sure you have Python 3.11+ installed. Then, install required packages:
```powershell
pip install -r requirements.txt
```

### 3. Set Up Twilio for WhatsApp
To enable WhatsApp messaging, you need a Twilio account and a WhatsApp sender:

1. **Sign up at [Twilio](https://www.twilio.com/try-twilio)**
2. Go to the [Twilio Console](https://console.twilio.com/)
3. Search for "WhatsApp" and follow the steps to set up a sandbox sender.
4. Note your **Account SID** and **Auth Token** from the Twilio dashboard.
5. In your project, create a `.env` file and add:
   ```env
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_WHATSAPP_NUMBER=whatsapp:+your_twilio_number
   ```
6. Invite your WhatsApp number to the sandbox as instructed by Twilio.

### 4. API Keys and Environment Variables
If you use any AI services (e.g., OpenAI), add their API keys to your `.env` file:
```env
OPENAI_API_KEY=your_openai_api_key
```

**Never commit your `.env` file or API keys to version control.**

### 5. Run the Application
```powershell
python app/main.py
```

## Development Status

> **Note:** This project is **not yet finished**. Some features may be incomplete or under development. Contributions and suggestions are welcome!

## Contributing
- Fork the repository
- Create a new branch for your feature or bugfix
- Submit a pull request

## License
Specify your license here (e.g., MIT, Apache 2.0)

---
For questions or support, open an issue or contact the maintainer.
