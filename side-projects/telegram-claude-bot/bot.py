"""Telegram bot powered by Claude with file operation tools."""

import logging
import mimetypes
import os

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.constants import ChatAction, ParseMode

from config import TELEGRAM_BOT_TOKEN, ALLOWED_USER_IDS, MAX_FILE_SIZE
from claude_client import ClaudeClient

logging.basicConfig(
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

claude = ClaudeClient()


# ---------------------------------------------------------------------------
# Auth check
# ---------------------------------------------------------------------------

def is_authorized(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True  # No restriction if list is empty
    return user_id in ALLOWED_USER_IDS


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        await update.message.reply_text("⛔ You are not authorized to use this bot.")
        return

    await update.message.reply_text(
        "👋 Hi! I'm your personal Claude assistant.\n\n"
        "I can:\n"
        "• Chat about anything\n"
        "• Analyze images you send\n"
        "• Read and analyze files you upload\n"
        "• Operate files on your computer\n\n"
        "Commands:\n"
        "/mode — Switch between API and CLI mode\n"
        "/clear — Reset conversation history\n"
        "/id — Show your Telegram User ID\n"
        "/help — Show this message\n\n"
        "Modes:\n"
        "• *api* — Fast direct LLM (supports images)\n"
        "• *cli* — Claude Code with all skills\n\n"
        f"Current mode: *{claude.get_mode(uid)}*\n"
        f"Your User ID: `{uid}`",
        parse_mode=ParseMode.MARKDOWN,
    )


async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        return
    claude.clear_history(uid)
    await update.message.reply_text("🗑 Conversation history cleared.")


async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"Your Telegram User ID: `{uid}`", parse_mode=ParseMode.MARKDOWN)


async def cmd_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        return

    args = context.args
    if not args:
        current = claude.get_mode(uid)
        await update.message.reply_text(
            f"Current mode: *{current}*\n\n"
            "*api* — Direct LLM call (fast, supports images)\n"
            "*cli* — Claude Code CLI (has skills, slower)\n\n"
            "Switch: `/mode api` or `/mode cli`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    result = claude.set_mode(uid, args[0].lower())
    await update.message.reply_text(result)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await cmd_start(update, context)


# ---------------------------------------------------------------------------
# Message handlers
# ---------------------------------------------------------------------------

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        await update.message.reply_text("⛔ You are not authorized.")
        return

    await update.message.chat.send_action(ChatAction.TYPING)

    mode = claude.get_mode(uid)
    if mode == "cli":
        reply = await claude.claude_code_chat(update.message.text)
    else:
        reply = await claude.chat(user_id=uid, text=update.message.text)
    await _send_reply(update, reply)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        return

    await update.message.chat.send_action(ChatAction.TYPING)

    # Get the largest photo
    photo = update.message.photo[-1]
    file = await photo.get_file()
    image_bytes = await file.download_as_bytearray()

    caption = update.message.caption or "Please analyze this image."

    reply = await claude.chat(
        user_id=uid,
        text=caption,
        image_data=bytes(image_bytes),
        image_media_type="image/jpeg",
    )
    await _send_reply(update, reply)


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_authorized(uid):
        return

    doc = update.message.document
    if doc.file_size and doc.file_size > MAX_FILE_SIZE:
        await update.message.reply_text(
            f"⚠️ File too large ({doc.file_size / 1024 / 1024:.1f} MB). Max 10 MB."
        )
        return

    await update.message.chat.send_action(ChatAction.TYPING)

    file = await doc.get_file()
    file_bytes = await file.download_as_bytearray()

    # Determine if it's an image
    mime = doc.mime_type or mimetypes.guess_type(doc.file_name or "")[0] or ""

    if mime.startswith("image/"):
        caption = update.message.caption or "Please analyze this image."
        reply = await claude.chat(
            user_id=uid,
            text=caption,
            image_data=bytes(file_bytes),
            image_media_type=mime,
        )
    else:
        # Try to read as text
        try:
            text_content = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text_content = f"(Binary file, {len(file_bytes)} bytes — cannot display as text)"

        caption = update.message.caption or "Please analyze this file."
        reply = await claude.chat(
            user_id=uid,
            text=caption,
            file_content=text_content,
            file_name=doc.file_name,
        )

    await _send_reply(update, reply)


# ---------------------------------------------------------------------------
# Reply helper
# ---------------------------------------------------------------------------

async def _send_reply(update: Update, result):
    """Send text reply and any files. result is {"text": str, "files": [path]}."""
    if isinstance(result, str):
        result = {"text": result, "files": []}

    text = result.get("text", "")
    files = result.get("files", [])

    # Send files first
    for fpath in files:
        try:
            with open(fpath, "rb") as f:
                await update.message.reply_document(
                    document=f,
                    filename=os.path.basename(fpath),
                )
        except Exception as e:
            await update.message.reply_text(f"Failed to send file {fpath}: {e}")

    # Send text
    if text:
        max_len = 4000
        chunks = [text[i : i + max_len] for i in range(0, len(text), max_len)]
        for chunk in chunks:
            await update.message.reply_text(chunk)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN is not set. Check your .env file.")
        return
    if not ALLOWED_USER_IDS:
        print("⚠️  ALLOWED_USER_IDS is empty — bot is open to everyone!")
        print("   Send /id to the bot to get your User ID, then add it to .env")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CommandHandler("mode", cmd_mode))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("🤖 Bot is running! Press Ctrl+C to stop.")
    print(f"   Model: {__import__('config').CLAUDE_MODEL}")
    print(f"   Allowed users: {ALLOWED_USER_IDS or 'ALL (no restriction)'}")
    print(f"   File root: {__import__('config').ALLOWED_FILE_ROOT}")
    app.run_polling()


if __name__ == "__main__":
    main()
