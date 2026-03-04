"""
Módulo G8: Reportes y KPIs
API REST para visualización de métricas y exportación de datos.
Refactorizado para consumir APIs externas (G3 Solicitudes, G2 Catálogo).
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import kpi_controller, export_controller
from app.clients.g3_client import g3_client
from app.clients.g2_client import g2_client
from app.clients.cache import cache_manager
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager para el servidor.
    Inicializa y cierra conexiones HTTP de los clientes.
    """
    # Startup: Los clientes se inicializan lazy, nada que hacer aquí
    print(f"[INFO] G8 Reportes y KPIs iniciando...")
    print(f"[INFO] Modo Mock: {settings.USE_MOCK_DATA}")
    if not settings.USE_MOCK_DATA:
        print(f"[INFO] G3 API: {settings.G3_API_BASE_URL}")
        print(f"[INFO] G2 API: {settings.G2_API_BASE_URL}")
    
    yield
    
    # Shutdown: Cerrar clientes HTTP
    print("[INFO] Cerrando conexiones HTTP...")
    await g3_client.close()
    await g2_client.close()
    cache_manager.clear_all()
    print("[INFO] G8 Reportes y KPIs finalizado.")


app = FastAPI(
    title="Modulo G8: Reportes y KPIs",
    description="API para visualización de métricas de solicitudes y exportación de reportes",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware para frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:5174",  # Vite alternate port
        "http://localhost:5175",  # Vite alternate port 2
        "http://localhost:3000",  # Alternativo
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(kpi_controller.router, prefix="/api/v1/kpi", tags=["KPI"])
app.include_router(export_controller.router)


@app.get("/")
async def root():
    """Health check básico."""
    return {
        "status": "G8 Operativo",
        "version": "2.0.0",
        "mode": "mock" if settings.USE_MOCK_DATA else "api",
    }


@app.get("/health")
async def health():
    """
    Health check detallado.
    Verifica estado del caché y configuración.
    """
    return {
        "status": "healthy",
        "cache_stats": cache_manager.get_stats(),
        "config": {
            "mock_mode": settings.USE_MOCK_DATA,
            "g3_url": settings.G3_API_BASE_URL if not settings.USE_MOCK_DATA else "N/A (mock)",
            "g2_url": settings.G2_API_BASE_URL if not settings.USE_MOCK_DATA else "N/A (mock)",
        },
    }


@app.post("/cache/clear")
async def clear_cache():
    """Endpoint para limpiar todo el caché manualmente."""
    cache_manager.clear_all()
    return {"message": "Cache cleared successfully"}

