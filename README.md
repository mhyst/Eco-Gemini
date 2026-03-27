# Eco-Gemini Proxy

Interfaz web simple y de bajo consumo para consultar la API de Google Gemini 2.5 Flash.

## Características

- **Diseño minimalista**: Interfaz oscura y ligera ideal para dispositivos de bajos recursos
- **Historial local**: Almacena interacciones en base de datos SQLite
- **Responsive**: Funciona en escritorio y móviles
- **Bajo consumo**: Optimizado para Raspberry Pi y dispositivos similares

## Instalación

1. Clonar el repositorio:
```bash
git clone <url-del-repositorio>
cd iaface
```

2. Instalar dependencias:
```bash
pip install flask requests mistune python-dotenv
```

3. Configurar la API key:
```bash
cp .env.example .env
# Editar .env y añadir tu API key de Google Gemini
```

4. Ejecutar:
```bash
python iaface2.py
```

La aplicación estará disponible en `http://localhost:5002` o en la IP de tu dispositivo.

## Configuración

Crear un archivo `.env` con:
```
GEMINI_API_KEY=tu_api_key_aqui
```

## Estructura

- `iaface2.py`: Aplicación Flask principal
- `templates/index.html`: Interfaz web
- `historial.db`: Base de datos SQLite (se crea automáticamente)
- `.env`: Configuración local (no versionar)

## Seguridad

- La API key se carga desde variables de entorno
- El archivo `.env` está excluido del control de versiones
- No se almacenan datos sensibles en el código

## Licencia

MIT License - puedes usar y modificar libremente.
