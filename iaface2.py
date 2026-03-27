#!/usr/bin/python3

import os
import sqlite3
import requests
import mistune
from flask import Flask, request, render_template, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# Configuración base de datos
DB_PATH = 'historial.db'

# Configuración básica
API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY:
    raise ValueError("No se encontró GEMINI_API_KEY en las variables de entorno") 
# Usamos la URL directa de la API de Google (v1beta es la más estable para esto)
# Opción B: v1beta con el path completo
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

def init_db():
    """Inicializar la base de datos si no existe"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS interacciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prompt TEXT NOT NULL,
            respuesta TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def guardar_interaccion(prompt, respuesta):
    """Guardar una interacción en la base de datos"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO interacciones (prompt, respuesta) VALUES (?, ?)', 
                  (prompt, respuesta))
    conn.commit()
    conn.close()

def obtener_historial():
    """Obtener todo el historial de interacciones"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, prompt, fecha FROM interacciones ORDER BY fecha DESC')
    historial = cursor.fetchall()
    conn.close()
    return [{'id': row[0], 'prompt': row[1][:50] + '...' if len(row[1]) > 50 else row[1], 
             'fecha': row[2]} for row in historial]

def obtener_interaccion(id):
    """Obtener una interacción específica por ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT prompt, respuesta FROM interacciones WHERE id = ?', (id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return {'prompt': result[0], 'respuesta': result[1]}
    return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/preguntar', methods=['POST'])
def preguntar_ia():
    pregunta = request.form.get("consulta") or request.json.get("consulta")

    if not pregunta:
        return "Error: No hay pregunta", 400

    # Estructura de datos estándar que pide Google
    payload = {
        "contents": [{
            "parts": [{"text": pregunta}]
        }],
        "generationConfig": {
            "maxOutputTokens": 3800,
            "temperature": 1
        }
    }

    try:
        # Petición web pura. Esto no consume casi CPU en tu Raspberry.
        response = requests.post(GEMINI_URL, json=payload)
        response.raise_for_status() # Lanza error si la API falla

        datos = response.json()

        # Navegamos por el JSON para sacar solo el texto de la respuesta
        texto_ia = datos['candidates'][0]['content']['parts'][0]['text']
        html = mistune.html(texto_ia)
        
        # Guardar en base de datos (almacenamos markdown original, no html)
        guardar_interaccion(pregunta, texto_ia)

        if request.is_json:
            return jsonify({"respuesta": texto_ia})
        return render_template('index.html', pregunta=pregunta, respuesta=html)

    except Exception as e:
        return f"Error en la conexión: {str(e)}", 500

@app.route('/historial')
def historial():
    """API para obtener el historial de interacciones"""
    return jsonify(obtener_historial())

@app.route('/interaccion/<int:id>')
def obtener_interaccion_endpoint(id):
    """API para obtener una interacción específica"""
    interaccion = obtener_interaccion(id)
    if interaccion:
        # Convertir markdown a HTML para la respuesta
        interaccion['respuesta'] = mistune.html(interaccion['respuesta'])
        return jsonify(interaccion)
    return jsonify({"error": "Interacción no encontrada"}), 404

if __name__ == '__main__':
    # Inicializar base de datos
    init_db()
    # Accede desde tu móvil usando la IP de tu Raspberry (ej: 192.168.1.XX)
    app.run(host='0.0.0.0', port=5002)
