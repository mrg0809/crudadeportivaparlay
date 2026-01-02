# 🎙️ Guía de Configuración - Podcast Picks Automation

Esta guía te ayudará a configurar y empezar a usar la herramienta de automatización de picks para el podcast.

---

## 📋 Requisitos Previos

- **Node.js** v18 o superior
- **Python** 3.10 o superior
- **Cuenta de Supabase** (https://supabase.com)
- **API Keys** para servicios deportivos (detalles abajo)

---

## 🗄️ Configuración de Base de Datos (Supabase)

### Paso 1: Crear un Proyecto en Supabase

1. Ingresa a https://supabase.com
2. Crea un nuevo proyecto
3. Guarda la **URL del proyecto** y la **Service Key** (anon key)

### Paso 2: Crear las Tablas

Ejecuta los siguientes scripts SQL en el **SQL Editor** de Supabase:

#### Tabla: sports

```sql
CREATE TABLE sports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insertar deportes iniciales
INSERT INTO sports (code, name) VALUES
    ('nfl', 'NFL'),
    ('soccer', 'Fútbol'),
    ('nba', 'NBA'),
    ('mlb', 'MLB');
```

#### Tabla: leagues

```sql
CREATE TABLE leagues (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sport_id UUID REFERENCES sports(id) ON DELETE CASCADE,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índice para búsquedas
CREATE INDEX idx_leagues_sport_id ON leagues(sport_id);
```

#### Tabla: teams

```sql
CREATE TABLE teams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    league_id UUID REFERENCES leagues(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    short_name VARCHAR(50),
    logo_url TEXT,
    external_id VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índices
CREATE INDEX idx_teams_league_id ON teams(league_id);
CREATE INDEX idx_teams_external_id ON teams(external_id);
```

#### Tabla: games

```sql
CREATE TABLE games (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sport_id UUID REFERENCES sports(id) ON DELETE CASCADE,
    league_id UUID REFERENCES leagues(id) ON DELETE CASCADE,
    home_team_id UUID REFERENCES teams(id),
    away_team_id UUID REFERENCES teams(id),
    game_datetime TIMESTAMP WITH TIME ZONE NOT NULL,
    season VARCHAR(20),
    week VARCHAR(20),
    venue VARCHAR(200),
    status VARCHAR(20) DEFAULT 'scheduled',
    external_id VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índices para búsquedas frecuentes
CREATE INDEX idx_games_sport_id ON games(sport_id);
CREATE INDEX idx_games_league_id ON games(league_id);
CREATE INDEX idx_games_datetime ON games(game_datetime);
CREATE INDEX idx_games_status ON games(status);
CREATE INDEX idx_games_external_id ON games(external_id);
```

#### Tabla: episodes

```sql
CREATE TABLE episodes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL,
    week VARCHAR(20),
    season VARCHAR(20),
    published_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Tabla: episode_games

```sql
CREATE TABLE episode_games (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    episode_id UUID REFERENCES episodes(id) ON DELETE CASCADE,
    game_id UUID REFERENCES games(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(episode_id, game_id)
);

-- Índices
CREATE INDEX idx_episode_games_episode_id ON episode_games(episode_id);
CREATE INDEX idx_episode_games_game_id ON episode_games(game_id);
```

#### Tabla: participants

```sql
CREATE TABLE participants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL UNIQUE,
    role VARCHAR(20) DEFAULT 'host',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insertar participantes iniciales (ajustar según necesidad)
INSERT INTO participants (name, role) VALUES
    ('Host 1', 'host'),
    ('Host 2', 'host'),
    ('Host 3', 'host');
```

#### Tabla: predictions

```sql
CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    episode_id UUID REFERENCES episodes(id) ON DELETE CASCADE,
    game_id UUID REFERENCES games(id) ON DELETE CASCADE,
    participant_id UUID REFERENCES participants(id) ON DELETE CASCADE,
    picked_team_id UUID REFERENCES teams(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(episode_id, game_id, participant_id)
);

-- Índices
CREATE INDEX idx_predictions_episode_id ON predictions(episode_id);
CREATE INDEX idx_predictions_game_id ON predictions(game_id);
CREATE INDEX idx_predictions_participant_id ON predictions(participant_id);
```

#### Tabla: results

```sql
CREATE TABLE results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    game_id UUID REFERENCES games(id) ON DELETE CASCADE UNIQUE,
    winner_team_id UUID REFERENCES teams(id),
    home_score INTEGER,
    away_score INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índice
CREATE INDEX idx_results_game_id ON results(game_id);
```

### Paso 3: Configurar Políticas de Seguridad (RLS)

Para uso interno, puedes deshabilitar RLS temporalmente o configurar políticas básicas:

```sql
-- Deshabilitar RLS para uso interno (no recomendado para producción)
ALTER TABLE sports DISABLE ROW LEVEL SECURITY;
ALTER TABLE leagues DISABLE ROW LEVEL SECURITY;
ALTER TABLE teams DISABLE ROW LEVEL SECURITY;
ALTER TABLE games DISABLE ROW LEVEL SECURITY;
ALTER TABLE episodes DISABLE ROW LEVEL SECURITY;
ALTER TABLE episode_games DISABLE ROW LEVEL SECURITY;
ALTER TABLE participants DISABLE ROW LEVEL SECURITY;
ALTER TABLE predictions DISABLE ROW LEVEL SECURITY;
ALTER TABLE results DISABLE ROW LEVEL SECURITY;
```

---

## 🔑 Obtención de API Keys

### API-Sports (NFL)

1. Regístrate en https://api-sports.io
2. Suscríbete al plan **gratuito** de NFL API
3. Copia tu API key desde el dashboard
4. Límite: 100 requests/día (suficiente para sync semanal)

### API-Football (Soccer)

1. Regístrate en https://api-football.com
2. Suscríbete al plan **gratuito**
3. Copia tu API key
4. Límite: 100 requests/día
5. Ligas soportadas: Liga MX, Premier League, La Liga, Serie A, Bundesliga, UEFA

### Ball Don't Lie API (NBA)

- **No requiere API key**
- Endpoint: https://www.balldontlie.io/api/v1
- Gratis y sin límites estrictos

### MLB Stats API (MLB)

- **No requiere API key**
- API pública oficial de MLB
- Endpoint: https://statsapi.mlb.com/api/v1

---

## 📝 Configuración de Variables de Entorno

### Backend (FastAPI)

Crea el archivo `/backend/.env`:

```env
# Supabase
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_SERVICE_KEY=tu-service-key-aqui

# API Keys Deportivas
API_SPORTS_KEY=tu-api-sports-key
API_FOOTBALL_KEY=tu-api-football-key

# Configuración del servidor
HOST=0.0.0.0
PORT=8000
```

### Frontend (SvelteKit)

Crea el archivo `/frontend/.env`:

```env
# Supabase (usando anon key para frontend)
PUBLIC_SUPABASE_URL=https://tu-proyecto.supabase.co
PUBLIC_SUPABASE_ANON_KEY=tu-anon-key-aqui

# Backend API
PUBLIC_BACKEND_URL=http://localhost:8000
```

### Scripts de Sincronización

Los scripts usan el mismo `.env` del backend, o puedes crear `/scripts/.env`:

```env
# Supabase
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_SERVICE_KEY=tu-service-key-aqui

# API Keys
API_SPORTS_KEY=tu-api-sports-key
API_FOOTBALL_KEY=tu-api-football-key
```

---

## 🚀 Instalación

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Frontend (SvelteKit)

```bash
cd frontend
npm install
```

### 3. Scripts de Sincronización

```bash
cd scripts
pip install -r requirements.txt
```

---

## ▶️ Ejecución

### Iniciar Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend disponible en: http://localhost:8000

### Iniciar Frontend

```bash
cd frontend
npm run dev
```

Frontend disponible en: http://localhost:5173

---

## 🔄 Sincronización de Datos Deportivos

### Sincronizar NFL

```bash
cd scripts
python sync_nfl.py --weeks 1-18 --season 2024
```

### Sincronizar Soccer

```bash
cd scripts
python sync_soccer.py --leagues liga_mx,premier --from 2024-01-01 --to 2024-12-31
```

### Sincronizar NBA

```bash
cd scripts
python sync_nba.py --season 2024 --from 2024-10-01 --to 2024-12-31
```

### Sincronizar MLB

```bash
cd scripts
python sync_mlb.py --season 2024 --from 2024-04-01 --to 2024-10-31
```

**Recomendación:** Ejecutar los scripts **una vez por semana** antes de grabar el podcast.

---

## 📖 Uso de la Herramienta

### 1. Seleccionar Juegos para el Episodio

1. Abre el frontend: http://localhost:5173/games
2. Filtra por:
   - Deporte (NFL, Soccer, NBA, MLB)
   - Liga
   - Rango de fechas
3. Marca los juegos que serán discutidos en el episodio
4. Haz clic en **"Crear Episodio"**
5. Ingresa el título del episodio

### 2. Registrar Picks

1. Navega a `/episode/[id]/picks`
2. Verás una tabla con:
   - Filas: Juegos seleccionados
   - Columnas: Participantes
3. Haz clic en el equipo ganador por cada participante
4. Los picks se guardan automáticamente

### 3. Generar Imágenes

1. Navega a `/episode/[id]/images`
2. Opciones disponibles:
   - **Generar imágenes de juegos:** Imagen base de cada juego
   - **Generar imágenes de picks:** Picks de todos los participantes por juego
   - **Generar imagen de estadísticas:** Tabla de aciertos acumulados
3. Haz clic en **"Descargar ZIP"** para obtener todas las imágenes

### 4. Ver Estadísticas

1. Navega a `/episode/[id]/stats`
2. Verás:
   - Nombre del participante
   - Aciertos
   - Total de picks
   - Porcentaje de acierto

---

## 🖼️ Plantillas de Imágenes

Las plantillas están en `/assets/templates/`:

- `nfl_game.png` - Template para juegos de NFL
- `soccer_game.png` - Template para juegos de fútbol
- `nba_game.png` - Template para juegos de NBA
- `mlb_game.png` - Template para juegos de MLB
- `picks_template.png` - Template para picks
- `stats_template.png` - Template para estadísticas

**Nota:** Puedes personalizar las plantillas con tu diseño en Photoshop/Figma y guardarlas como PNG de 1920x1080.

---

## 🔧 Solución de Problemas

### Error: "Supabase connection failed"

- Verifica que `SUPABASE_URL` y `SUPABASE_SERVICE_KEY` estén correctos
- Asegúrate de que las tablas estén creadas
- Verifica que RLS esté deshabilitado o configurado correctamente

### Error: "API rate limit exceeded"

- Has excedido el límite diario de la API
- Espera 24 horas o considera actualizar a un plan de pago
- Reduce la frecuencia de sincronización

### Las imágenes no se generan

- Verifica que el backend esté corriendo
- Verifica que existan las plantillas en `/assets/templates/`
- Revisa los logs del backend para más detalles

### Frontend no se conecta al backend

- Verifica que `PUBLIC_BACKEND_URL` apunte al backend correcto
- Asegúrate de que el backend esté corriendo
- Verifica CORS en el backend

---

## 📚 Recursos Adicionales

- [Documentación de Supabase](https://supabase.com/docs)
- [Documentación de SvelteKit](https://kit.svelte.dev/docs)
- [Documentación de FastAPI](https://fastapi.tiangolo.com)
- [API-Sports Docs](https://api-sports.io/documentation)
- [API-Football Docs](https://api-football.com/documentation)

---

## 🆘 Soporte

Para preguntas o problemas:
1. Revisa esta guía completa
2. Verifica los logs del backend y frontend
3. Consulta la documentación de las APIs
4. Abre un issue en el repositorio

---

**¡Listo para automatizar tus picks del podcast! 🎉**
