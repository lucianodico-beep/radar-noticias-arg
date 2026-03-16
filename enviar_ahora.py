import asyncio
import os
from telegram import Bot
from telegram.constants import ParseMode
from dotenv import load_dotenv
from bot import extraer_noticias

async def enviar_prueba():
    load_dotenv()
    token = os.environ.get("TELEGRAM_TOKEN")
    chat_id = os.environ.get("CHAT_ID")
    
    if not token or not chat_id:
        print("❌ Faltan TELEGRAM_TOKEN o CHAT_ID en el archivo .env")
        return
        
    print("📡 Recopilando las noticias de los feeds RSS...")
    print("⏳ Por favor, espera unos segundos. Esto puede tardar dependiendo de la conexión a los diarios.")
    mensaje = extraer_noticias()
    
    bot = Bot(token)
    try:
        print("\n🚀 Enviando mensaje a Telegram...")
        await bot.send_message(
            chat_id=chat_id,
            text=mensaje,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True
        )
        print("✅ ¡El radar de noticias de prueba fue enviado con éxito a tu chat!")
    except Exception as e:
        print(f"❌ Error enviando mensaje: {e}")

if __name__ == "__main__":
    # Solución rápida de asyncio para Windows
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    asyncio.run(enviar_prueba())
