# 🤖 Bot de Telegram - Nomenclador PAMI

Bot de Telegram para consultar el Nomenclador PAMI desde cualquier dispositivo.

## 🚀 Despliegue Rápido

### Heroku (Recomendado)
[![Deploy](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

1. Haz clic en "Deploy to Heroku"
2. Configura `TELEGRAM_TOKEN` con tu token de @BotFather
3. ¡Listo! Tu bot estará funcionando 24/7

### Railway
1. Conecta este repositorio a Railway
2. Configura la variable `TELEGRAM_TOKEN`
3. Deploy automático

### Render
1. Conecta este repositorio a Render
2. Configura la variable `TELEGRAM_TOKEN`
3. Deploy automático

## 🔧 Configuración

### Obtener Token de Telegram:
1. Habla con @BotFather en Telegram
2. Envía `/newbot`
3. Sigue las instrucciones
4. Copia el token

### Variables de Entorno:
- `TELEGRAM_TOKEN`: Token obtenido de @BotFather

## 📱 Uso

1. Busca tu bot en Telegram
2. Envía `/start`
3. Busca prácticas:
   - `410101` (código específico)
   - `consulta` (descripción)
   - `420` (código parcial)

## 🎯 Comandos

- `/start` - Bienvenida
- `/help` - Ayuda
- `/stats` - Estadísticas
- `/ejemplos` - Ejemplos interactivos

## 🔄 Actualizar Datos

Para actualizar el nomenclador, modifica los datos en `bot_telegram_nomenclador.py` y redespliega.
