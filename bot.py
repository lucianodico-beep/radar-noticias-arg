import os
import logging
from datetime import time
import feedparser
import pytz
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, ContextTypes
from dotenv import load_dotenv

# --- Configuración de Logging ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Diccionario de Feeds RSS ---
# Utilizando exactamente las URLs solicitadas
FEEDS = {
    "Clarín": "https://www.clarin.com/rss/lo-ultimo/",
    "La Nación Política": "https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/politica/?outputType=xml",
    "La Nación Deportes": "https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/deportes/?outputType=xml",
    "La Nación Cultura": "https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/cultura/?outputType=xml",
    "Infobae Política": "https://www.infobae.com/arc/outboundfeeds/rss/category/politica/?outputType=xml",
    "Infobae Deportes": "https://www.infobae.com/arc/outboundfeeds/rss/category/deportes/?outputType=xml",
    "Infobae Cultura": "https://www.infobae.com/arc/outboundfeeds/rss/category/cultura/?outputType=xml",
    "Página 12": "https://www.pagina12.com.ar/arc/outboundfeeds/rss/portada",
    "La Política Online": "https://www.lapoliticaonline.com/files/rss/ultimasnoticias.xml",
    "Mundo Gremial": "https://mundogremial.com/feed/",
    "Perfil": "https://www.perfil.com/feed",
    # El Destape deshabilitó sus RSS públicos (devuelven 404).
    # TN bloquea el acceso automatizado a sus RSS (devuelven 403 Forbidden).
}

import httpx

def extraer_noticias() -> str:
    """
    Lee los feeds RSS, extrae las 3 noticias más recientes de cada uno
    y construye un mensaje consolidado en formato HTML.
    """
    mensaje = "🌅 <b>Radar Matutino de Noticias - Argentina</b>\n\n"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3",
    }
    
    for diario, url in FEEDS.items():
        try:
            logger.info(f"Leyendo feed de {diario}...")
            # Descargamos el XML manualmente con httpx para evitar bloqueos
            with httpx.Client(headers=headers, follow_redirects=True, timeout=10.0) as client:
                response = client.get(url)
                response.raise_for_status()
                xml_content = response.text
                
            # Parseamos el contenido crudo
            feed = feedparser.parse(xml_content)
            
            if feed.get('bozo', 0) == 1 and hasattr(feed, 'bozo_exception'):
                logger.warning(f"Advertencia de parseo en {diario}: {feed.bozo_exception}")
            
            entradas = feed.entries[:3]
            if not entradas:
                logger.warning(f"Advertencia: No se encontraron noticias para {diario}. XML obtenido probablemente no tiene entradas válidas.")
                continue
                
            mensaje += f"<b>{diario}</b>\n"
            for entry in entradas:
                titulo = getattr(entry, 'title', 'Sin título').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                link = getattr(entry, 'link', url) 
                mensaje += f"• <a href='{link}'>{titulo}</a>\n"
            
            mensaje += "\n"
            
        except httpx.HTTPError as he:
            logger.error(f"Error HTTP descargando feed de {diario}: {he}")
            continue
        except Exception as e:
            logger.error(f"Excepción general procesando el diario {diario}: {e}")
            continue
            
    return mensaje

async def tarea_matutina(context: ContextTypes.DEFAULT_TYPE):
    """
    Función que envía el reporte al chat designado todos los días a las 08:00 AM.
    """
    chat_id = os.environ.get("CHAT_ID")
    if not chat_id:
        logger.error("No se definió la variable de entorno CHAT_ID. Imposible enviar mensaje.")
        return
        
    logger.info("Generando reporte de noticias...")
    mensaje = extraer_noticias()
    
    try:
        # Enviamos el mensaje utilizando HTML
        await context.bot.send_message(
            chat_id=chat_id,
            text=mensaje,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True # Evita generar previas masivas que molesten en el chat
        )
        logger.info("Reporte matutino enviado exitosamente al chat objetivo.")
    except Exception as e:
        logger.error(f"Fallo al enviar el mensaje vía API de Telegram: {e}")

def main():
    """Punto de entrada principal para iniciar el bot."""
    load_dotenv() # Cargar variables de entorno desde .env
    token = os.environ.get("TELEGRAM_TOKEN")
    
    if not token:
        logger.error("Error: La variable de entorno TELEGRAM_TOKEN no está definida.")
        return
        
    # Inicializamos la Aplicación del bot según la arquitectura PTB v20.x+
    application = Application.builder().token(token).build()
    
    # Configuramos la zona horaria a Buenos Aires, Argentina
    tz = pytz.timezone("America/Argentina/Buenos_Aires")
    
    # Programamos el JobQueue para lanzar la tarea todos los días a las 08:00 AM
    hora_envio = time(hour=8, minute=0, second=0, tzinfo=tz)
    
    # job_queue es parte nativa de PTB (que por debajo utiliza APScheduler como fue requerido)
    job_queue = application.job_queue
    job_queue.run_daily(
        tarea_matutina,
        time=hora_envio,
        name="RadarMatutinoBA"
    )
    
    logger.info("📡 Bot Radar de Noticias inicializado correctamente.")
    logger.info(f"⏰ Programado para ejecutarse cada día a las {hora_envio.strftime('%H:%M %Z')}.")
    
    # Inicia el ciclo de escucha de Telegram para mantener activo el sistema y los schedulers
    application.run_polling()

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    main()
