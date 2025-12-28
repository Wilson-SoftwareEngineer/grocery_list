import asyncio
import logging
import os
import re
import tempfile
from dataclasses import dataclass, field
from typing import Dict, Optional
from functools import wraps

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# Importing buttons and keyboards
from keyboard import (
    REPLY_KEYBOARD_NORMAL,
    REPLY_KEYBOARD_SHOPPING,
    REPLY_KEYBOARD_CANCEL,
    BTN_VIEW_LIST,
    BTN_ADD_ITEM,
    BTN_REMOVE_ITEM,
    BTN_CLEAR_LIST,
    BTN_SHOPPING_MODE,
    BTN_EXIT_SHOPPING,
    BTN_HELP,
    BTN_CANCEL
)

# =============== BASIC CONFIGURATION ===============
load_dotenv()
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# =============== SECURITY ===============
try:
    ALLOWED_USERS = [int(i) for i in os.getenv("ALLOWED_USERS", "").split(",") if i.strip()]
except ValueError:
    ALLOWED_USERS = []

def restricted(func):
    @wraps(func)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user = update.effective_user
        if user and user.id not in ALLOWED_USERS:
            await update.message.reply_text("⛔ Access denied.")
            return
        return await func(update, context, *args, **kwargs)
    return wrapped

# =============== DATA MODEL ===============
@dataclass
class ListItem:
    name: str
    in_cart: bool = False
    price: Optional[float] = None

@dataclass
class UserState:
    items: Dict[str, ListItem] = field(default_factory=dict)
    shopping_mode: bool = False
    pending_action: Optional[str] = None 

# =============== TRANSCRIPTION FUNCTION (STT) ===============
def transcribe_voice(file_path: str) -> str:
    """Uses OpenAI's Whisper to convert voice to text."""
    from openai import OpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.error("OPENAI_API_KEY not found in .env")
        return ""
    
    client = OpenAI(api_key=api_key)
    with open(file_path, "rb") as f:
        transcription = client.audio.transcriptions.create(
            model="whisper-1", 
            file=f, 
            language="en"
        )
    return transcription.text

# =============== BUSINESS LOGIC ===============
def get_user_state(context: ContextTypes.DEFAULT_TYPE) -> UserState:
    if "state" not in context.user_data:
        context.user_data["state"] = UserState()
    return context.user_data["state"]

def list_items_logic(state: UserState) -> str:
    if not state.items: return "Your list is empty. 🦗"
    pending, bought, total = [], [], 0.0
    for item in state.items.values():
        if item.in_cart:
            price_txt = f"${item.price:.2f}" if item.price is not None else "-"
            bought.append(f"✅ {item.name} ({price_txt})")
            if item.price is not None: total += item.price
        else:
            pending.append(f"⬜ {item.name}")
    
    msg = ["📝 *CURRENT STATUS*\n"]
    if pending:
        msg.append("*Still Pending:*")
        msg.extend(pending)
    if bought:
        msg.append("\n*Inside the Cart:*")
        msg.extend(bought)
        msg.append(f"\n💰 *Total Shopping:* ${total:.2f}")
    return "\n".join(msg)

def mark_item_bought(state: UserState, text: str) -> str:
    matches = re.findall(r"(\d+[.,]\d+|\d+)", text)
    if not matches: return "⚠️ I couldn't find a price. Ex: 'milk 5.00'"
    
    price = float(matches[-1].replace(",", "."))
    item_raw = text.replace(matches[-1], "").lower()
    
    # Limpa comandos de voz comuns
    for p in ["got ", "bought ", "mark ", "picked up ", "take ", "add "]:
        item_raw = item_raw.replace(p, "")
    
    for s in [" for", " at", " cost"]:
        item_raw = item_raw.strip().removesuffix(s)

    item_name = item_raw.strip()
    if not item_name: return "⚠️ Product name not identified."

    key = item_name.lower()
    if key in state.items:
        state.items[key].in_cart = True
        state.items[key].price = price
        status_msg = f"✅ '{state.items[key].name}' moved to cart!"
    else:
        state.items[key] = ListItem(name=item_name.capitalize(), in_cart=True, price=price)
        status_msg = f"➕ '{item_name}' added directly to cart!"

    return f"{status_msg}\n\n{list_items_logic(state)}"

# =============== MESSAGE PROCESSING ===============
@restricted
async def process_natural_language(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if not text: return
    state = get_user_state(context)
    text_orig = text.strip()
    text_low = text_orig.lower()
    current_kb = REPLY_KEYBOARD_SHOPPING if state.shopping_mode else REPLY_KEYBOARD_NORMAL

    # Menu Buttons
    if text_orig == BTN_CANCEL:
        state.pending_action = None
        await update.message.reply_text("Action canceled.", reply_markup=current_kb)
        return
    if text_orig == BTN_VIEW_LIST:
        await update.message.reply_text(list_items_logic(state), parse_mode="Markdown", reply_markup=current_kb)
        return
    if text_orig == BTN_CLEAR_LIST:
        state.items.clear()
        await update.message.reply_text("🗑️ List cleared!", reply_markup=REPLY_KEYBOARD_NORMAL)
        return
    if text_orig == BTN_SHOPPING_MODE:
        state.shopping_mode = True
        await update.message.reply_text("🛒 Shopping Mode Active!", reply_markup=REPLY_KEYBOARD_SHOPPING)
        return
    if text_orig == BTN_EXIT_SHOPPING:
        state.shopping_mode = False
        await update.message.reply_text("🏠 Mode closed.", reply_markup=REPLY_KEYBOARD_NORMAL)
        return

    # Action Buttons
    if text_orig == BTN_ADD_ITEM:
        state.pending_action = "add"
        await update.message.reply_text("✍️ Item name (or say it):", reply_markup=REPLY_KEYBOARD_CANCEL)
        return
    if text_orig == BTN_REMOVE_ITEM:
        state.pending_action = "remove"
        await update.message.reply_text("🗑️ Item to remove:", reply_markup=REPLY_KEYBOARD_CANCEL)
        return

    # If waiting for name input (after clicking Add Item)
    if state.pending_action:
        name = text_orig.strip()
        if state.pending_action == "add":
            # Detect if the user said "Add milk 5" instead of just "milk"
            if any(char.isdigit() for char in name) and state.shopping_mode:
                msg = mark_item_bought(state, name)
            else:
                state.items[name.lower()] = ListItem(name=name)
                msg = f"✅ '{name}' added."
        else:
            state.items.pop(name.lower(), None)
            msg = f"🗑️ '{name}' removed."
        state.pending_action = None
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=current_kb)
        return

    # Shopping Mode Logic (Price marking by voice/text)
    if state.shopping_mode:
        msg = mark_item_bought(state, text_orig)
        await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=REPLY_KEYBOARD_SHOPPING)
        return

    await update.message.reply_text("🤔 I didn't understand. Use the buttons or say 'Add [item]'.", reply_markup=current_kb)

# =============== HANDLERS ===============
@restricted
async def voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not (update.message.voice or update.message.audio): return
    
    file = await (update.message.voice or update.message.audio).get_file()
    with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp:
        await file.download_to_drive(tmp.name)
        tmp_path = tmp.name

    try:
        text = transcribe_voice(tmp_path)
        logger.info(f"Voz transcrita: {text}")
        await process_natural_language(update, context, text)
    except Exception as e:
        logger.error(f"Erro no STT: {e}")
        await update.message.reply_text("❌ Error processing audio.")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

@restricted
async def text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await process_natural_language(update, context, update.message.text)

def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    app = ApplicationBuilder().token(token).build()
    
    app.add_handler(CommandHandler("start", lambda u, c: u.message.reply_text("Ready! 🛒", reply_markup=REPLY_KEYBOARD_NORMAL)))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), text_message))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, voice_message))
    
    print("Bot working! 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()