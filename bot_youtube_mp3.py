import os
import tempfile
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Reemplaza con el token de tu bot de Telegram
TELEGRAM_BOT_TOKEN = "8042432873:AAGTliaK7mB8wuSPKU1VyKPxBM0kY5CPVQY"

# Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = (
        "🎵 *Bienvenido al bot de música de YouTube*\n\n"
        "Envíame un enlace de YouTube y descargaré el audio en MP3 para ti.\n"
        "📌 También puedes reenviar un mensaje que contenga un enlace."
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")

# Función para descargar audio de YouTube
def descargar_mp3(url: str, output_path: str):
    opciones = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "quiet": True,
        "noplaylist": True
    }

    with yt_dlp.YoutubeDL(opciones) as ydl:
        ydl.download([url])

# Manejar mensajes con enlaces de YouTube
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip() if update.message.text else ""

    if "youtube.com" not in text and "youtu.be" not in text:
        await update.message.reply_text("❌ No parece ser un enlace válido de YouTube.")
        return

    await update.message.reply_text("⏳ Descargando audio... por favor espera.")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, "%(title)s.%(ext)s")
            descargar_mp3(text, output_file)

            # Buscar el archivo MP3 generado
            for file in os.listdir(tmpdir):
                file_path = os.path.join(tmpdir, file)
                if file.lower().endswith(".mp3"):
                    await update.message.reply_audio(audio=open(file_path, "rb"), title=file)
                    break

    except Exception as e:
        await update.message.reply_text(f"⚠️ Error al descargar: {str(e)}")

# Main
if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Bot ejecutándose...")
    app.run_polling()
