🛒 AI-Powered Grocery List Bot

A smart Telegram bot that helps you manage your grocery shopping list using voice commands and text. Built with Python and OpenAI's Whisper technology, it understands natural language to add items, remove them, and track prices while you shop.

✨ Features

🗣️ Voice Control: Just send a voice note saying "Add milk and coffee" or "I bought bread for 3 dollars".

🛒 Shopping Mode: A dedicated mode for when you are at the store. It tracks what you pick up and calculates the total price in real-time.

🔒 Private & Secure: The bot is restricted to your specific Telegram User ID, so no one else can mess with your list.

📱 Interactive Buttons: Easy-to-use menu for adding/removing items and viewing your list.

📝 Smart Parsing: It ignores filler words and understands context (e.g., distinguishing between item quantity and price).

🛠️ Prerequisites

Before running the bot, you need:

Python 3.8+ installed on your computer.

A Telegram Bot Token (from @BotFather).

An OpenAI API Key (from OpenAI Platform).

Your Telegram User ID (from @userinfobot).

🚀 Installation Guide

1. Clone or Download

Download this repository to your computer and extract the files.

2. Set Up Virtual Environment

It is recommended to use a virtual environment to keep your project clean.

Windows:

python -m venv .venv
.venv\Scripts\activate


Mac/Linux:

python3 -m venv .venv
source .venv/bin/activate


3. Install Dependencies

Install the required libraries using pip:

pip install -r requirements.txt


⚙️ Configuration (.env)

Create a new file named .env in the project root folder. Open it with a text editor and add your keys:

TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
OPENAI_API_KEY=your_openai_api_key_here
ALLOWED_USERS=12345678,87654321


TELEGRAM_BOT_TOKEN: The token you got from BotFather.

OPENAI_API_KEY: Your secret key from OpenAI (starts with sk-...).

ALLOWED_USERS: Your numeric Telegram ID. You can add multiple IDs separated by commas.

▶️ How to Run

Make sure your virtual environment is active (you should see (.venv) in your terminal).

Run the main script:

python main.py


Open your bot in Telegram and click Start!

💡 How to Use

Basic Commands

Add Item: Click the ➕ Add Item button or say/type "Add [item name]".

Remove Item: Click the ➖ Remove Item button or say/type "Remove [item name]".

View List: Click 📝 View List to see what's pending.

🛒 Shopping Mode

When you arrive at the grocery store:

Click 🛒 Start Shopping.

As you pick up items, send voice notes or text:

"Got milk for 4.50"

"Picked up apples, they cost 2 dollars"

The bot will mark them as "In Cart" and update your running total.

⚠️ Troubleshooting

Error 401 (Unauthorized): This means your OpenAI API Key is incorrect or you copied the Project ID instead of the Secret Key. Generate a new key at OpenAI and update your .env file.

Bot doesn't reply: Check if your User ID is correctly added to ALLOWED_USERS in the .env file.

Voice not working: Ensure you have ffmpeg installed on your system (usually not required for basic Whisper API usage, but good to have) and that your internet connection is stable.

📜 License

This project is open-source. Feel free to modify and improve it!