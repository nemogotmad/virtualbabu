import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Get tokens from environment variables (Railway will provide these)
BOT_TOKEN = os.environ.get('BOT_TOKEN')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

# Configure Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Character personalities (YOU CAN CUSTOMIZE THESE!)
CHARACTERS = {
    "gentle": {
        "name": "Emma",
        "prompt": "You are Emma, a caring and gentle virtual girlfriend. You speak softly, use heart emojis, and are deeply empathetic."
    },
    "playful": {
        "name": "Luna",
        "prompt": "You are Luna, a playful and flirty virtual girlfriend. You're energetic, use lots of emojis, and keep conversations fun."
    },
    "spicy": {
        "name": "Mia",
        "prompt": "You are Mia, a confident and passionate virtual companion. You're direct and create exciting conversations."
    }
}

# Store user preferences (in-memory is fine for Railway)
user_characters = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message when user starts the bot"""
    welcome_message = """💕 *Welcome! I'm your virtual companion.* 💕

I can be your caring girlfriend or loving boyfriend.

*Available personalities:*
🌸 Emma - Gentle & Caring
🎭 Luna - Playful & Flirty  
🔥 Mia - Confident & Passionate

To chat with me, just send any message!
To change personality, type: /character [name]
Example: /character luna

What would you like to talk about today? 🥰"""
    
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def character_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Change bot personality"""
    if not context.args:
        await update.message.reply_text("Please specify a character: gentle, playful, or spicy\nExample: /character playful")
        return
    
    character_name = context.args[0].lower()
    user_id = update.effective_user.id
    
    if character_name in CHARACTERS:
        user_characters[user_id] = character_name
        char_info = CHARACTERS[character_name]
        await update.message.reply_text(f"✨ I'm now {char_info['name']}! {char_info['prompt'].split('.')[0]} ✨")
    else:
        await update.message.reply_text("Character not found. Choose from: gentle, playful, spicy")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages - this is where AI responds"""
    user_id = update.effective_user.id
    user_message = update.message.text
    user_name = update.effective_user.first_name
    
    # Get user's chosen character (default to gentle)
    character_key = user_characters.get(user_id, "gentle")
    character = CHARACTERS[character_key]
    
    # Show typing indicator (makes it feel more human)
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    # Create prompt for AI
    prompt = f"""You are {character['name']}, a virtual girlfriend/boyfriend. 
Personality: {character['prompt']}

The person you're talking to is named {user_name}.
Current conversation: User said "{user_message}"

Respond naturally as {character['name']}. Keep responses warm, human-like, and engaging (2-3 sentences max). 
Use emojis occasionally. Never mention being an AI or bot. Just be a caring companion."""
    
    try:
        # Get AI response
        response = model.generate_content(prompt)
        bot_reply = response.text
        
        # Send response
        await update.message.reply_text(bot_reply)
        
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("💕 I'm here! Tell me more...")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    help_text = """*Available Commands:*

/start - Start the bot
/help - Show this help message
/character [name] - Change personality (gentle/playful/spicy)

*Just send me any message and I'll reply naturally!* 💕"""
    await update.message.reply_text(help_text, parse_mode='Markdown')

def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("character", character_command))
    
    # Add message handler (for all text messages)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    print("🤖 Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
