from telegram import KeyboardButton, ReplyKeyboardMarkup

# --- Button Labels (English) ---
BTN_VIEW_LIST = "📝 View List"
BTN_ADD_ITEM = "➕ Add Item"
BTN_REMOVE_ITEM = "➖ Remove Item"
BTN_CLEAR_LIST = "🗑️ Clear List"
BTN_SHOPPING_MODE = "🛒 Start Shopping"
BTN_EXIT_SHOPPING = "🏠 Main Menu"
BTN_HELP = "❓ Help"
BTN_CANCEL = "❌ Cancel Action"

# --- Main Menu Keyboard ---
REPLY_KEYBOARD_NORMAL = ReplyKeyboardMarkup(
    [
        [KeyboardButton(BTN_ADD_ITEM), KeyboardButton(BTN_REMOVE_ITEM)],
        [KeyboardButton(BTN_VIEW_LIST), KeyboardButton(BTN_SHOPPING_MODE)],
        [KeyboardButton(BTN_CLEAR_LIST), KeyboardButton(BTN_HELP)]
    ],
    resize_keyboard=True
)

# --- Shopping Mode Keyboard ---
REPLY_KEYBOARD_SHOPPING = ReplyKeyboardMarkup(
    [
        [KeyboardButton(BTN_VIEW_LIST), KeyboardButton(BTN_ADD_ITEM)],
        [KeyboardButton(BTN_EXIT_SHOPPING), KeyboardButton(BTN_HELP)],
    ],
    resize_keyboard=True
)

# --- Cancel Keyboard ---
REPLY_KEYBOARD_CANCEL = ReplyKeyboardMarkup(
    [[KeyboardButton(BTN_CANCEL)]],
    resize_keyboard=True,
    one_time_keyboard=True
)