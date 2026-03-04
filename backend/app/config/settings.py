"""
Configuración centralizada para el módulo G8 - Reportes y KPIs.
URLs de APIs externas, timeouts y configuración de caché.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Configuración del módulo G8."""
    
    # === APIs Externas ===
    # G3 - Módulo de Solicitudes
    G3_API_BASE_URL: str = "http://localhost:8001/api/v1/g3/solicitudes"
    
    # G2 - Módulo de Catálogo
    G2_API_BASE_URL: str = "http://localhost:8002/api/v1/g2/catalogo"
    
    # === Timeouts (segundos) ===
    API_TIMEOUT: float = 30.0
    API_CONNECT_TIMEOUT: float = 10.0
    
    # === Retry Configuration ===
    API_MAX_RETRIES: int = 3
    API_RETRY_DELAY: float = 1.0  # segundos entre reintentos
    
    # === Cache TTL (segundos) ===
    # Datos de solicitudes - caché corto (datos dinámicos)
    CACHE_TTL_SOLICITUDES: int = 300  # 5 minutos
    CACHE_TTL_ALERTAS: int = 60       # 1 minuto (crítico)
    CACHE_TTL_TENDENCIAS: int = 900   # 15 minutos
    
    # Datos de catálogo - caché largo (datos estáticos)
    CACHE_TTL_CATALOGO: int = 86400   # 24 horas
    
    # === Cache Size (número máximo de entradas) ===
    CACHE_MAX_SIZE: int = 1000
    
    # === Modo de operación ===
    USE_MOCK_DATA: bool = True  # True para desarrollo local sin APIs reales
    
    # === Configuración general ===
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Singleton de configuración."""
    return Settings()


# Instancia global para importación directa
settings = get_settings()
