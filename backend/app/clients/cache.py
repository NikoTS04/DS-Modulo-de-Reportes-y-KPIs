"""
Sistema de caché en memoria con TTL para reducir llamadas a APIs externas.
Usa cachetools para caché thread-safe con expiración automática.
"""

from typing import Any, Optional, Callable
from functools import wraps
import hashlib
import json
from cachetools import TTLCache
import threading

from app.config import settings


class CacheManager:
    """
    Gestor de caché centralizado con múltiples namespaces.
    Cada namespace tiene su propio TTL configurado.
    """
    
    def __init__(self):
        self._lock = threading.Lock()
        
        # Caché para datos de solicitudes (TTL corto - 5 min)
        self._solicitudes_cache: TTLCache = TTLCache(
            maxsize=settings.CACHE_MAX_SIZE,
            ttl=settings.CACHE_TTL_SOLICITUDES
        )
        
        # Caché para alertas (TTL muy corto - 1 min)
        self._alertas_cache: TTLCache = TTLCache(
            maxsize=100,
            ttl=settings.CACHE_TTL_ALERTAS
        )
        
        # Caché para tendencias (TTL medio - 15 min)
        self._tendencias_cache: TTLCache = TTLCache(
            maxsize=50,
            ttl=settings.CACHE_TTL_TENDENCIAS
        )
        
        # Caché para catálogo (TTL largo - 24h)
        self._catalogo_cache: TTLCache = TTLCache(
            maxsize=200,
            ttl=settings.CACHE_TTL_CATALOGO
        )
        
        # Mapeo de namespaces a caches
        self._caches = {
            "solicitudes": self._solicitudes_cache,
            "alertas": self._alertas_cache,
            "tendencias": self._tendencias_cache,
            "catalogo": self._catalogo_cache,
        }
    
    def _generate_key(self, prefix: str, **kwargs) -> str:
        """Genera una clave única basada en los parámetros."""
        params_str = json.dumps(kwargs, sort_keys=True, default=str)
        hash_suffix = hashlib.md5(params_str.encode()).hexdigest()[:12]
        return f"{prefix}:{hash_suffix}"
    
    def get(self, namespace: str, key: str) -> Optional[Any]:
        """Obtiene un valor del caché."""
        cache = self._caches.get(namespace)
        if cache is None:
            return None
        
        with self._lock:
            return cache.get(key)
    
    def set(self, namespace: str, key: str, value: Any) -> None:
        """Guarda un valor en el caché."""
        cache = self._caches.get(namespace)
        if cache is None:
            return
        
        with self._lock:
            cache[key] = value
    
    def delete(self, namespace: str, key: str) -> None:
        """Elimina un valor del caché."""
        cache = self._caches.get(namespace)
        if cache is None:
            return
        
        with self._lock:
            cache.pop(key, None)
    
    def clear_namespace(self, namespace: str) -> None:
        """Limpia todos los valores de un namespace."""
        cache = self._caches.get(namespace)
        if cache is None:
            return
        
        with self._lock:
            cache.clear()
    
    def clear_all(self) -> None:
        """Limpia todos los cachés."""
        with self._lock:
            for cache in self._caches.values():
                cache.clear()
    
    def get_stats(self) -> dict:
        """Retorna estadísticas de uso de caché."""
        stats = {}
        with self._lock:
            for name, cache in self._caches.items():
                stats[name] = {
                    "size": len(cache),
                    "maxsize": cache.maxsize,
                    "ttl": cache.ttl,
                }
        return stats


# Instancia global del gestor de caché
cache_manager = CacheManager()


def cached(namespace: str, key_prefix: str):
    """
    Decorador para cachear resultados de funciones async.
    
    Uso:
        @cached(namespace="solicitudes", key_prefix="summary")
        async def get_summary(self, area_id: int = None):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generar clave única
            cache_key = cache_manager._generate_key(key_prefix, **kwargs)
            
            # Intentar obtener del caché
            cached_value = cache_manager.get(namespace, cache_key)
            if cached_value is not None:
                return cached_value
            
            # Ejecutar función y cachear resultado
            result = await func(*args, **kwargs)
            cache_manager.set(namespace, cache_key, result)
            
            return result
        
        return wrapper
    return decorator
