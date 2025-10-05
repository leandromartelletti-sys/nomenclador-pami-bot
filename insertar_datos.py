#!/usr/bin/env python3
"""
Script para insertar datos del nomenclador en el bot
"""

import json
import re

def insertar_datos_nomenclador():
    """Insertar datos del nomenclador en el archivo del bot"""
    
    # Cargar datos del nomenclador
    try:
        with open('../nomenclador_data.json', 'r', encoding='utf-8') as f:
            datos = json.load(f)
    except FileNotFoundError:
        print("❌ No se encontró nomenclador_data.json")
        print("💡 Primero procesa tu nomenclador con: ./usar_nomenclador.sh")
        return False
    
    # Leer archivo del bot
    with open('bot_telegram_nomenclador.py', 'r', encoding='utf-8') as f:
        contenido = f.read()
    
    # Convertir datos a string de Python
    datos_str = json.dumps(datos, ensure_ascii=False, indent=2)
    
    # Reemplazar placeholder
    contenido = re.sub(
        r'NOMENCLADOR_DATA = {}',
        f'NOMENCLADOR_DATA = {datos_str}',
        contenido
    )
    
    # Guardar archivo
    with open('bot_telegram_nomenclador.py', 'w', encoding='utf-8') as f:
        f.write(contenido)
    
    print("✅ Datos del nomenclador insertados correctamente")
    print(f"📊 Total prácticas: {len(datos['nomenclador'])}")
    return True

if __name__ == "__main__":
    insertar_datos_nomenclador()
