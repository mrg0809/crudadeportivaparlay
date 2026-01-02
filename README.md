# 🎙️ Podcast Picks Automation

Herramienta interna para automatizar la gestión de picks deportivos y generación de imágenes para podcasts.

## 🎯 Características

- ✅ Consultar juegos por rango de fechas y deporte
- ✅ Seleccionar juegos para pronósticos del episodio
- ✅ Registrar picks de hasta 4 participantes (3 hosts + invitado)
- ✅ Generar imágenes automáticas:
  - Imagen del juego
  - Imagen de picks por juego
  - Imagen de estadísticas de aciertos
- ✅ Mantener histórico de resultados y aciertos
- ✅ Soporte para NFL, Soccer, NBA y MLB

## 🧱 Stack Tecnológico

- **Frontend:** SvelteKit
- **Base de datos / Auth:** Supabase
- **Backend:** FastAPI (Python)
- **Render de imágenes:** Pillow (Python)
- **APIs deportivas:** API-Sports, API-Football, Ball Don't Lie, MLB Stats API

## 📁 Estructura del Proyecto

```
/
├── frontend/          # SvelteKit application
│   ├── src/
│   │   ├── routes/    # Pages and endpoints
│   │   │   ├── games/                    # Game selection page
│   │   │   └── episode/[id]/
│   │   │       ├── picks/                # Picks registration
│   │   │       ├── images/               # Image generation
│   │   │       └── stats/                # Statistics display
│   │   └── lib/       # Shared utilities and Supabase client
│   └── package.json
│
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── database.py          # Supabase connection
│   │   ├── routers/             # API endpoints
│   │   │   └── render.py        # Image rendering endpoints
│   │   ├── services/            # Business logic
│   │   │   └── image_service.py # Image generation service
│   │   └── models/              # Pydantic models
│   │       └── schemas.py
│   └── requirements.txt
│
├── scripts/           # Data synchronization scripts
│   ├── sync_nfl.py    # Sync NFL data
│   ├── sync_soccer.py # Sync soccer data
│   ├── sync_nba.py    # Sync NBA data
│   ├── sync_mlb.py    # Sync MLB data
│   └── requirements.txt
│
├── assets/            # Static assets
│   ├── templates/     # Image templates (1920x1080 PNG)
│   └── logos/         # Team logos
│
└── docs/              # Documentation
    └── SETUP_GUIDE.md # Complete setup guide
```

## 🚀 Inicio Rápido

### 1. Requisitos Previos

- Node.js v18+
- Python 3.10+
- Cuenta de Supabase
- API keys (ver documentación)

### 2. Configurar Base de Datos

1. Crear un proyecto en [Supabase](https://supabase.com)
2. Ejecutar los scripts SQL del archivo `docs/SETUP_GUIDE.md`
3. Copiar la URL y las API keys

### 3. Configurar Variables de Entorno

**Backend:**
```bash
cd backend
cp .env.example .env
# Editar .env con tus credenciales
```

**Frontend:**
```bash
cd frontend
cp .env.example .env
# Editar .env con tus credenciales
```

**Scripts:**
```bash
cd scripts
cp .env.example .env
# Editar .env con tus credenciales
```

### 4. Instalar Dependencias

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

**Scripts:**
```bash
cd scripts
pip install -r requirements.txt
```

### 5. Sincronizar Datos Deportivos

```bash
cd scripts

# NFL
python sync_nfl.py --season 2024 --weeks 1-18

# Soccer
python sync_soccer.py --leagues liga_mx,premier --from 2024-01-01 --to 2024-12-31

# NBA
python sync_nba.py --season 2024 --from 2024-10-01 --to 2024-12-31

# MLB
python sync_mlb.py --season 2024 --from 2024-04-01 --to 2024-10-31
```

### 6. Ejecutar la Aplicación

**Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

Abrir http://localhost:5173 en el navegador.

## 📖 Flujo de Uso

### 1. Seleccionar Juegos
- Navegar a `/games`
- Filtrar por deporte, liga y fechas
- Seleccionar juegos para el episodio
- Crear episodio con título

### 2. Registrar Picks
- Navegar a `/episode/[id]/picks`
- Seleccionar ganador para cada participante
- Guardar automático

### 3. Generar Imágenes
- Navegar a `/episode/[id]/images`
- Generar imágenes de juegos
- Generar imágenes de picks
- Generar imagen de estadísticas
- Descargar todas las imágenes

### 4. Ver Estadísticas
- Navegar a `/episode/[id]/stats`
- Ver tabla de aciertos
- Visualizar porcentajes de precisión

## 🗄️ Esquema de Base de Datos

Ver el archivo `docs/SETUP_GUIDE.md` para:
- Scripts SQL completos
- Descripción de tablas
- Relaciones entre tablas
- Políticas de seguridad

## 🔑 APIs Deportivas

### NFL
- **API:** API-Sports NFL
- **Costo:** Plan gratuito (100 req/día)
- **Registro:** https://api-sports.io

### Soccer
- **API:** API-Football
- **Costo:** Plan gratuito (100 req/día)
- **Registro:** https://api-football.com

### NBA
- **API:** Ball Don't Lie API
- **Costo:** Gratis
- **Registro:** No requiere

### MLB
- **API:** MLB Stats API
- **Costo:** Gratis
- **Registro:** No requiere

## 🎨 Personalización de Imágenes

Las plantillas de imágenes están en `/assets/templates/`:

1. Crear templates de 1920x1080 en Photoshop/Figma
2. Exportar como PNG
3. Colocar en la carpeta correspondiente
4. El backend automáticamente usará las plantillas

## 🛠️ Desarrollo

### Estructura del Backend

```python
# Endpoints principales
POST /render/game      # Generar imagen de juego
POST /render/picks     # Generar imagen de picks
POST /render/stats     # Generar imagen de estadísticas
```

### Estructura del Frontend

```
/games                        # Selección de juegos
/episode/[id]/picks          # Registro de picks
/episode/[id]/images         # Generación de imágenes
/episode/[id]/stats          # Visualización de estadísticas
```

## 🧪 Testing

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

## 📦 Deployment

### Backend
```bash
# Con Docker
docker build -t podcast-picks-backend ./backend
docker run -p 8000:8000 podcast-picks-backend

# O con uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend
```bash
# Build
cd frontend
npm run build

# Preview
npm run preview
```

## 🐛 Solución de Problemas

Ver la sección "Solución de Problemas" en `docs/SETUP_GUIDE.md` para:
- Errores comunes de conexión
- Problemas con APIs
- Fallos en generación de imágenes
- Troubleshooting de CORS

## 📝 Licencia

Este proyecto es de uso interno. Todos los derechos reservados.

## 🤝 Contribuir

Este es un proyecto interno. Para cambios o mejoras:
1. Crear una rama feature
2. Hacer cambios
3. Crear pull request para revisión

## 📧 Contacto

Para soporte o preguntas, contactar al equipo de desarrollo.

## 🎉 Agradecimientos

- API-Sports por los datos de NFL
- API-Football por los datos de fútbol
- Ball Don't Lie por los datos de NBA
- MLB por su API pública

---

**¡Automatiza tus picks y ahorra tiempo! 🚀**
