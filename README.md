# Radar Matutino de Noticias - Argentina 🌅🇦🇷

Un bot de Telegram en Python diseñado para recopilar y automatizar la extracción de noticias de los principales diarios y portales argentinos mediante RSS, enviando un reporte consolidado todos los días a las 08:00 AM (ART).

## Portales Integrados actuales:
- Clarín
- La Nación (Política, Deportes, Cultura)
- Infobae (Política, Deportes, Cultura)
- Página 12
- La Política Online
- Mundo Gremial
- Perfil

*(Nota: TN y El Destape se han excluido momentáneamente debido a restricciones de Cloudflare 403 y eliminación de sus XML 404).*

---

## 🚀 1. Instalación de dependencias

Abre una terminal en esta carpeta y ejecuta:
```bash
pip install -r requirements.txt
```

*(Nota: Se utiliza `httpx` para evadir bloqueos de User-Agent y `python-telegram-bot[job-queue]` para el envío automatizado diario).*

## ⚙️ 2. Configurar Variables de Entorno

El script requiere 2 variables esenciales para funcionar dentro de un archivo local llamado `.env`.
Si clonaste este repositorio, crea el archivo `.env` en la raíz del proyecto y agrega tus datos:

```env
TELEGRAM_TOKEN=tu_token_obtenido_en_BotFather
CHAT_ID=tu_chat_id_numerico
```

**Tip:** Si no sabes cuál es tu `CHAT_ID`, puedes ejecutar el script de ayuda incluido `obtener_chat_id.py` tras enviarle un mensaje a tu bot en Telegram.

## ▶️ 3. Ejecutar el script

Para dejarlo corriendo, simplemente ejecuta el archivo en tu consola:
```bash
python bot.py
```

Vas a ver que inicia sin errores indicando: `Programado para ejecutarse cada día a las 08:00 America/Argentina/Buenos_Aires`. 

**Para mantenerlo de forma continua:** 
Deberás dejar la consola con ese proceso abierto, o mejor aún, puedes hospedar toda esta carpeta en una plataforma o servidor VPS 24/7 (como Render, Railway, un Raspberry Pi o Amazon EC2).

