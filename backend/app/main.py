from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import render
import os

app = FastAPI(
    title="Podcast Picks API",
    description="API for rendering sports picks images",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(render.router)


@app.get("/")
async def root():
    return {
        "message": "Podcast Picks API",
        "version": "1.0.0",
        "endpoints": {
            "render_game": "/render/game",
            "render_picks": "/render/picks",
            "render_stats": "/render/stats"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run(app, host=host, port=port)
