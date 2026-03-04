"""
Cliente HTTP base para consumir APIs externas.
Maneja timeouts, retries, logging y errores de forma centralizada.
"""

import httpx
import asyncio
import logging
from typing import Any, Dict, Optional
from app.config import settings

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Excepción personalizada para errores de API."""
    
    def __init__(self, message: str, status_code: int = None, response_body: Any = None):
        self.message = message
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(self.message)


class BaseAPIClient:
    """
    Cliente HTTP base con httpx async.
    Incluye manejo de timeouts, retries con backoff y logging.
    """
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None
        
        self.timeout = httpx.Timeout(
            timeout=settings.API_TIMEOUT,
            connect=settings.API_CONNECT_TIMEOUT,
        )
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Obtiene o crea el cliente HTTP async."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                http2=True,
                follow_redirects=True,
            )
        return self._client
    
    async def close(self) -> None:
        """Cierra el cliente HTTP."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None
    
    async def _request_with_retry(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        max_retries: int = None,
    ) -> Dict[str, Any]:
        """
        Ejecuta una petición HTTP con reintentos automáticos.
        Implementa exponential backoff para resiliencia.
        """
        max_retries = max_retries or settings.API_MAX_RETRIES
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                client = await self._get_client()
                
                response = await client.request(
                    method=method,
                    url=endpoint,
                    params=params,
                    json=json_data,
                )
                
                # Log de debug
                logger.debug(f"API {method} {self.base_url}{endpoint} -> {response.status_code}")
                
                # Manejar respuestas de error
                if response.status_code >= 400:
                    error_body = None
                    try:
                        error_body = response.json()
                    except Exception:
                        error_body = response.text
                    
                    # No reintentar errores 4xx (client errors)
                    if 400 <= response.status_code < 500:
                        raise APIError(
                            f"Client error: {response.status_code}",
                            status_code=response.status_code,
                            response_body=error_body,
                        )
                    
                    # Reintentar errores 5xx (server errors)
                    raise APIError(
                        f"Server error: {response.status_code}",
                        status_code=response.status_code,
                        response_body=error_body,
                    )
                
                return response.json()
                
            except httpx.TimeoutException as e:
                last_exception = e
                logger.warning(f"Timeout en intento {attempt + 1}/{max_retries}: {endpoint}")
                
            except httpx.ConnectError as e:
                last_exception = e
                logger.warning(f"Error de conexión en intento {attempt + 1}/{max_retries}: {endpoint}")
                
            except APIError as e:
                if e.status_code and 400 <= e.status_code < 500:
                    raise  # No reintentar errores de cliente
                last_exception = e
                logger.warning(f"Error de servidor en intento {attempt + 1}/{max_retries}: {e.message}")
            
            # Esperar antes de reintentar (exponential backoff)
            if attempt < max_retries - 1:
                delay = settings.API_RETRY_DELAY * (2 ** attempt)
                await asyncio.sleep(delay)
        
        # Si llegamos aquí, todos los reintentos fallaron
        logger.error(f"Todos los reintentos fallaron para {endpoint}")
        raise APIError(
            f"API no disponible después de {max_retries} intentos",
            response_body=str(last_exception),
        )
    
    async def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Ejecuta una petición GET."""
        # Limpiar parámetros None
        if params:
            params = {k: v for k, v in params.items() if v is not None}
        
        return await self._request_with_retry("GET", endpoint, params=params)
    
    async def post(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Ejecuta una petición POST."""
        return await self._request_with_retry("POST", endpoint, params=params, json_data=json_data)
