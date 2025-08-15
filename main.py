from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters, JobQueue
import logging
import datetime
import os
import random
from gtts import gTTS
from deep_translator import GoogleTranslator
from collections import deque
import tempfile

# === CONFIGURATION ===
# Replace with your actual bot token
BOT_TOKEN = "8212400065:AAELcPyhChw8TZyMTR_V5CynexgwtXjN2v4"

# Corrected Chat IDs - must be integers
CHANNEL_ID = -1001340067603
GROUP_ID = -1002167451566
BOT_NAME = "@LexifactsBot"

# === LOGGING ===
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# === NEW STATIC DATA FOR SERVICES ===

# Word of the Day List
WORD_OF_THE_DAY_LIST = [
    {"word": "Ephemeral", "definition": "Lasting for a very short time.",
     "example": "The beauty of the sunset was ephemeral."},
    {"word": "Ubiquitous", "definition": "Present, appearing, or found everywhere.",
     "example": "In the modern world, smartphones have become ubiquitous."},
    {"word": "Serendipity",
     "definition": "The occurrence and development of events by chance in a happy or beneficial way.",
     "example": "Meeting her was a moment of pure serendipity."},
]

# Vocabulary Lists
VERBS_LIST = "Here are some common English verbs:\n\n- To go\n- To be\n- To have\n- To do\n- To say"
ADJECTIVES_LIST = "Here are some common English adjectives:\n\n- Beautiful\n- Happy\n- Sad\n- Big\n- Small"

# Quiz Questions
QUIZ_QUESTIONS = [
    {
        "question": "Which of these is the correct past tense of 'run'?",
        "options": ["ran", "runned", "runned", "running"],
        "correct_answer": "ran"
    },
    {
        "question": "What is the opposite of 'optimistic'?",
        "options": ["pessimistic", "joyful", "calm", "energetic"],
        "correct_answer": "pessimistic"
    },
]
quiz_state = {}  # Stores the current quiz for each chat


# === COMMAND HANDLERS ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hi! 👋 I'm Lexifacts Bot.\n"
        "This group is for learning English and improving your IELTS/TOEFL skills.\n\n"
        "Type /help to learn how to use this group."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 How to use Lexifacts Bot:\n"
        "- /wordoftheday: Get a new vocabulary word.\n"
        "- /quiz: Take a quick quiz.\n"
        "- /verbs: Get a list of common verbs.\n"
        "- /adjectives: Get a list of common adjectives.\n"
        "- /pronounce [word]: Get the pronunciation for a word.\n"
        "- /translate [text]: Translate text to English.\n"
        "- Use commands /placement1 and /placement2 for placement tests."
    )


async def placement1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Placement Test 1: [https://docs.google.com/forms/d/e/1FAIpQLSeppmZt1VL8GB9CW_TTYplKBMwBmsdrSCdjLSydn8wUw0uk-A/viewform?usp=sf_link]")


async def placement2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Placement Test 2: [https://www.efset.org/]")


# === NEW SERVICES ===
async def word_of_the_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    word_data = random.choice(WORD_OF_THE_DAY_LIST)
    await update.message.reply_text(
        f"📚 **Word of the Day** 📚\n\n"
        f"**Word:** {word_data['word']}\n"
        f"**Definition:** {word_data['definition']}\n"
        f"**Example:** _{word_data['example']}_"
    )


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    # Select a random question and store it
    question_data = random.choice(QUIZ_QUESTIONS)
    quiz_state[chat_id] = question_data

    # Send the quiz as a Telegram Poll
    await context.bot.send_poll(
        chat_id=chat_id,
        question=question_data['question'],
        options=question_data['options'],
        is_anonymous=False,
        type='quiz',
        correct_option_id=question_data['options'].index(question_data['correct_answer'])
    )


async def verbs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(VERBS_LIST)


async def adjectives(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ADJECTIVES_LIST)


async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Please provide text to translate. Example: /translate Hello world")
        return

    text_to_translate = " ".join(context.args)
    try:
        # Translate to English by default
        translated_text = GoogleTranslator(source='auto', target='en').translate(text_to_translate)
        await update.message.reply_text(f"Translated to English:\n\n{translated_text}")
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        await update.message.reply_text("Sorry, I could not translate that. Please try again.")


async def pronounce(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Please provide a word to pronounce. Example: /pronounce hello")
        return

    word_to_pronounce = " ".join(context.args)
    try:
        tts = gTTS(text=word_to_pronounce, lang='en')
        # Save the audio file to a temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            temp_file_path = fp.name
            tts.save(temp_file_path)

        # Send the audio file as a voice message
        with open(temp_file_path, 'rb') as audio_file:
            await update.message.reply_voice(voice=audio_file, caption=f"Pronunciation of '{word_to_pronounce}'")

        os.remove(temp_file_path)  # Clean up the temporary file
    except Exception as e:
        logger.error(f"TTS failed: {e}")
        await update.message.reply_text("Sorry, I could not generate the pronunciation.")


# === MAIN ===
def main():
    """Start the bot."""
    job_queue = JobQueue()
    app = ApplicationBuilder().token(BOT_TOKEN).job_queue(job_queue).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("placement1", placement1))
    app.add_handler(CommandHandler("placement2", placement2))

    # Handlers for new services
    app.add_handler(CommandHandler("wordoftheday", word_of_the_day))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("verbs", verbs))
    app.add_handler(CommandHandler("adjectives", adjectives))
    app.add_handler(CommandHandler("translate", translate))
    app.add_handler(CommandHandler("pronounce", pronounce))

    # There are no AI-based message handlers left. The bot only responds to commands.

    # Schedule daily posts 3 times a day using a pre-defined word list
    def send_static_daily_post(context: ContextTypes.DEFAULT_TYPE):
        word_data = random.choice(WORD_OF_THE_DAY_LIST)
        daily_text = (
            f"📚 **Word of the Day** 📚\n\n"
            f"**Word:** {word_data['word']}\n"
            f"**Definition:** {word_data['definition']}\n"
            f"**Example:** _{word_data['example']}_"
        )
        context.bot.send_message(chat_id=CHANNEL_ID, text=daily_text)

    app.job_queue.run_daily(send_static_daily_post, time=datetime.time(hour=9, minute=0, tzinfo=datetime.timezone.utc))
    app.job_queue.run_daily(send_static_daily_post, time=datetime.time(hour=14, minute=0, tzinfo=datetime.timezone.utc))
    app.job_queue.run_daily(send_static_daily_post, time=datetime.time(hour=19, minute=0, tzinfo=datetime.timezone.utc))

    # Start the bot by polling for updates
    app.run_polling()


if __name__ == '__main__':
    main()