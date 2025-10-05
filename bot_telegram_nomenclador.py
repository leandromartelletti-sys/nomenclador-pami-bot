#!/usr/bin/env python3
"""
Bot de Telegram para Nomenclador PAMI - Versión Cloud
"""

import json
import re
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import logging
from fuzzywuzzy import fuzz, process

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class NomencladorBot:
    def __init__(self, token, nomenclador_data):
        self.token = token
        self.datos = nomenclador_data
        
    def formatear_valor(self, valor):
        """Formatear valor con separación de miles argentina"""
        return f"${valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    
    def buscar_por_codigo(self, codigo):
        """Buscar práctica por código exacto o parcial"""
        resultados = []
        codigo_clean = str(codigo).strip()
        
        for practica in self.datos['nomenclador']:
            if practica['codigo'].startswith(codigo_clean):
                resultados.append(practica)
        
        return resultados[:10]
    
    def buscar_por_descripcion(self, termino):
        """Buscar práctica por descripción usando fuzzy matching"""
        if len(termino) < 3:
            return []
        
        descripciones = [(p['descripcion'], i) for i, p in enumerate(self.datos['nomenclador'])]
        matches = process.extract(termino, [d[0] for d in descripciones], limit=10, scorer=fuzz.partial_ratio)
        
        resultados = []
        for match, score in matches:
            if score > 60:
                for desc, idx in descripciones:
                    if desc == match:
                        practica = self.datos['nomenclador'][idx].copy()
                        practica['score'] = score
                        resultados.append(practica)
                        break
        
        return resultados
    
    def crear_mensaje_practica(self, practica, incluir_score=False):
        """Crear mensaje formateado para una práctica"""
        mensaje = f"🏥 *Código:* `{practica['codigo']}`\n"
        mensaje += f"📋 *Descripción:* {practica['descripcion'][:100]}{'...' if len(practica['descripcion']) > 100 else ''}\n"
        mensaje += f"💰 *Valor:* {self.formatear_valor(practica['valor'])}\n"
        
        if incluir_score and 'score' in practica:
            mensaje += f"🎯 *Coincidencia:* {practica['score']}%\n"
        
        return mensaje
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        mensaje = """🏥 *¡Bienvenido al Bot del Nomenclador PAMI!*

🔍 *Cómo buscar:*
• Envía un código: `410101`
• Envía una descripción: `consulta`
• Código parcial: `420`

📊 *Comandos disponibles:*
/stats \- Estadísticas del nomenclador
/help \- Ayuda detallada
/ejemplos \- Ejemplos de búsqueda

💡 *Ejemplos rápidos:*
• `radiografia`
• `endoscopia`
• `410101`
• `consulta especializada`

¡Envía tu consulta y te respondo al instante! 🚀"""

        await update.message.reply_text(mensaje, parse_mode='MarkdownV2')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help"""
        mensaje = """📖 *AYUDA \- Nomenclador PAMI Bot*

🔍 *TIPOS DE BÚSQUEDA:*

*1\. Por Código Exacto:*
`410101` → Práctica específica

*2\. Por Código Parcial:*
`410` → Todas las prácticas 410xxx
`420` → Todas las prácticas 420xxx

*3\. Por Descripción:*
`consulta` → Todas las consultas
`radiografia` → Todas las radiografías
`endoscopia` → Todas las endoscopias

*4\. Búsqueda Específica:*
`consulta especializada`
`alta complejidad`
`video digestiva`

💡 *CONSEJOS:*
• No necesitas escribir exacto
• Usa palabras clave
• Prueba términos más cortos si no encuentra

📊 *COMANDOS:*
/stats \- Ver estadísticas
/ejemplos \- Ver más ejemplos
/help \- Esta ayuda

🎯 *El bot encuentra automáticamente las mejores coincidencias\!*"""

        await update.message.reply_text(mensaje, parse_mode='MarkdownV2')
    
    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /stats"""
        stats = self.datos.get('estadisticas', {})
        
        total = stats.get('total_practicas', 0)
        promedio = self.formatear_valor(stats.get('valor_promedio', 0))
        minimo = self.formatear_valor(stats.get('valor_minimo', 0))
        maximo = self.formatear_valor(stats.get('valor_maximo', 0))
        fecha = self.datos.get('fecha_actualizacion', 'No disponible')[:10]
        
        mensaje = f"""📊 *ESTADÍSTICAS DEL NOMENCLADOR*

📋 *Total de Prácticas:* {total:,}
💰 *Valor Promedio:* {promedio}
📉 *Valor Mínimo:* {minimo}
📈 *Valor Máximo:* {maximo}

🗓️ *Última Actualización:* {fecha}

💡 *Envía cualquier código o descripción para buscar\!*"""

        await update.message.reply_text(mensaje, parse_mode='MarkdownV2')
    
    async def ejemplos(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /ejemplos"""
        keyboard = [
            [InlineKeyboardButton("🔍 410101", callback_data="search_410101")],
            [InlineKeyboardButton("🔍 consulta", callback_data="search_consulta")],
            [InlineKeyboardButton("🔍 radiografia", callback_data="search_radiografia")],
            [InlineKeyboardButton("🔍 endoscopia", callback_data="search_endoscopia")],
            [InlineKeyboardButton("🔍 420", callback_data="search_420")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        mensaje = """🎯 *EJEMPLOS DE BÚSQUEDA*

Haz clic en cualquier botón para probar:"""

        await update.message.reply_text(mensaje, parse_mode='MarkdownV2', reply_markup=reply_markup)
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manejar clicks en botones"""
        query = update.callback_query
        await query.answer()
        
        if query.data.startswith("search_"):
            termino = query.data.replace("search_", "")
            await self.procesar_busqueda(termino, query.message)
    
    async def procesar_busqueda(self, texto, message):
        """Procesar búsqueda y enviar resultados"""
        texto = texto.strip()
        
        if not texto:
            await message.reply_text("❌ Por favor envía un código o descripción para buscar\.", parse_mode='MarkdownV2')
            return
        
        # Determinar tipo de búsqueda
        if re.match(r'^\d+$', texto):
            resultados = self.buscar_por_codigo(texto)
            tipo_busqueda = f"código '{texto}'"
        else:
            resultados = self.buscar_por_descripcion(texto)
            tipo_busqueda = f"descripción '{texto}'"
        
        if not resultados:
            mensaje = f"❌ No se encontraron resultados para {tipo_busqueda}\n\n"
            mensaje += "💡 *Sugerencias:*\n"
            mensaje += "• Intenta con términos más cortos\n"
            mensaje += "• Verifica la ortografía\n"
            mensaje += "• Usa códigos parciales \(ej: `420`\)\n"
            mensaje += "• Prueba palabras clave \(ej: `consulta`, `radio`\)"
            
            await message.reply_text(mensaje, parse_mode='MarkdownV2')
            return
        
        # Enviar resultados
        mensaje = f"🔍 *Resultados para {tipo_busqueda}:*\n"
        mensaje += f"📊 *Encontrados:* {len(resultados)} resultado\(s\)\n\n"
        
        for i, practica in enumerate(resultados[:5], 1):
            mensaje += f"*{i}\.* {self.crear_mensaje_practica(practica, incluir_score='score' in practica)}\n"
        
        if len(resultados) > 5:
            mensaje += f"\n📋 *Y {len(resultados) - 5} resultado\(s\) más\.\.\.*\n"
            mensaje += "💡 *Usa términos más específicos para menos resultados*"
        
        await message.reply_text(mensaje, parse_mode='MarkdownV2')
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manejar mensajes de texto"""
        await self.procesar_busqueda(update.message.text, update.message)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manejar errores"""
        logger.error(f"Error: {context.error}")
        if update and update.message:
            await update.message.reply_text("❌ Ocurrió un error\. Intenta de nuevo\.", parse_mode='MarkdownV2')
    
    def run(self):
        """Ejecutar el bot"""
        application = Application.builder().token(self.token).build()
        
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("stats", self.stats))
        application.add_handler(CommandHandler("ejemplos", self.ejemplos))
        application.add_handler(CallbackQueryHandler(self.button_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        application.add_error_handler(self.error_handler)
        
        print("🤖 Bot de Telegram iniciado en la nube...")
        application.run_polling()

def main():
    # Obtener token desde variable de entorno
    token = os.getenv('TELEGRAM_TOKEN')
    
    if not token:
        print("❌ ERROR: Variable TELEGRAM_TOKEN no configurada")
        print("💡 Configura la variable de entorno en tu plataforma de despliegue")
        return
    
    # Cargar datos del nomenclador (embebidos en el código)
    nomenclador_data = NOMENCLADOR_DATA
    
    # Crear y ejecutar bot
    bot = NomencladorBot(token, nomenclador_data)
    bot.run()

# Los datos del nomenclador se insertarán aquí automáticamente
NOMENCLADOR_DATA = {}

if __name__ == "__main__":
    main()
