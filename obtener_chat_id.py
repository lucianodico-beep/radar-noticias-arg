import asyncio
from telegram import Bot

async def main():
    # Usamos el token que nos pasaste
    token = "7968469134:AAHSH9LCm5IGoPC2QqEJiTr8T3GZtJg5G94"
    bot = Bot(token)
    
    print("Buscando mensajes recientes en el bot @NoticasDico_bot...")
    try:
        updates = await bot.get_updates()
    except Exception as e:
        print(f"Error al conectar con Telegram: {e}")
        return

    if not updates:
        print("\n⚠️ No se encontraron mensajes.")
        print("Por favor, ve a Telegram, abre el bot @NoticasDico_bot")
        print("y envíale un mensaje cualquiera (por ejemplo: 'Hola').")
        print("Luego, vuelve a ejecutar este archivo.")
        return

    print("\n✅ Mensajes encontrados:")
    chat_id_encontrado = None
    for update in updates:
        if update.message:
            chat_id = update.message.chat_id
            nombre = update.message.chat.first_name or "Usuario"
            texto = update.message.text or "Sin texto"
            print(f" - {nombre} dijo: '{texto}' -> CHAT_ID: {chat_id}")
            chat_id_encontrado = chat_id

    if chat_id_encontrado:
        print(f"\n👉 TU CHAT_ID ES: {chat_id_encontrado}")
        print("Copia ese número (puede tener un signo menos si es un grupo) y colócalo en tu entorno.")
        
if __name__ == "__main__":
    asyncio.run(main())
