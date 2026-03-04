"""
Cliente para el módulo G2 - Catálogo y Reglas.
Consume la API REST de catálogos (tipos de trámite, áreas, estados).
Los datos de catálogo se cachean por 24 horas (datos estáticos).
"""

from typing import Any, Dict, List, Optional

from app.clients.base_client import BaseAPIClient
from app.clients.cache import cached
from app.config import settings


class G2CatalogoClient(BaseAPIClient):
    """
    Cliente para consumir la API de Catálogo (G2).
    Caché largo (24h) para datos de referencia estáticos.
    """
    
    def __init__(self):
        super().__init__(settings.G2_API_BASE_URL)
    
    # =========================================================================
    # DATOS MOCK (para desarrollo local)
    # =========================================================================
    
    def _get_mock_tipos_tramite(self) -> List[Dict[str, Any]]:
        """Datos mock de tipos de trámite."""
        return [
            {
                "id": 1,
                "codigo": "CONST-EST",
                "nombre": "Constancia de Estudios",
                "descripcion": "Documento que acredita la condición de estudiante",
                "categoria": "academico",
                "sla_horas": 168,  # 7 días
                "sla_dias": 7,
                "activo": True,
                "area_responsable_id": 1,
            },
            {
                "id": 2,
                "codigo": "RES-MAT",
                "nombre": "Reserva de Matrícula",
                "descripcion": "Proceso para reservar matrícula del semestre",
                "categoria": "academico",
                "sla_horas": 168,
                "sla_dias": 7,
                "activo": True,
                "area_responsable_id": 1,
            },
            {
                "id": 3,
                "codigo": "CERT-NOT",
                "nombre": "Certificado de Notas",
                "descripcion": "Documento oficial con el historial de notas",
                "categoria": "certificados",
                "sla_horas": 168,
                "sla_dias": 7,
                "activo": True,
                "area_responsable_id": 2,
            },
            {
                "id": 4,
                "codigo": "RET-CUR",
                "nombre": "Retiro de Curso",
                "descripcion": "Solicitud para retirarse de un curso inscrito",
                "categoria": "academico",
                "sla_horas": 120,  # 5 días
                "sla_dias": 5,
                "activo": True,
                "area_responsable_id": 1,
            },
            {
                "id": 5,
                "codigo": "EXAM-SUB",
                "nombre": "Examen de Subsanación",
                "descripcion": "Solicitud para rendir examen de subsanación",
                "categoria": "evaluacion",
                "sla_horas": 240,  # 10 días
                "sla_dias": 10,
                "activo": True,
                "area_responsable_id": 3,
            },
        ]
    
    def _get_mock_areas(self) -> List[Dict[str, Any]]:
        """Datos mock de áreas."""
        return [
            {"id": 1, "codigo": "ACAD", "nombre": "Académico"},
            {"id": 2, "codigo": "CERT", "nombre": "Certificados"},
            {"id": 3, "codigo": "EVAL", "nombre": "Evaluación"},
            {"id": 4, "codigo": "ADMIN", "nombre": "Administrativo"},
        ]
    
    def _get_mock_estados(self) -> List[Dict[str, Any]]:
        """Datos mock de estados."""
        return [
            {"codigo": "abierto", "nombre": "Abierto", "es_activo": True},
            {"codigo": "en_proceso", "nombre": "En Proceso", "es_activo": True},
            {"codigo": "observado", "nombre": "Observado", "es_activo": True},
            {"codigo": "completado", "nombre": "Completado", "es_activo": False},
            {"codigo": "rechazado", "nombre": "Rechazado", "es_activo": False},
        ]
    
    def _get_mock_categorias(self) -> List[Dict[str, Any]]:
        """Datos mock de categorías de servicio."""
        return [
            {"codigo": "academico", "nombre": "Académico"},
            {"codigo": "certificados", "nombre": "Certificados"},
            {"codigo": "evaluacion", "nombre": "Evaluación"},
            {"codigo": "administrativo", "nombre": "Administrativo"},
        ]
    
    def _get_mock_etapas(self, tipo_tramite_id: int) -> Dict[str, Any]:
        """Datos mock de etapas del flujo."""
        etapas_default = [
            {"id": 1, "nombre": "inicio", "nombre_display": "Recepción", "orden": 1, "sla_horas_etapa": 8},
            {"id": 2, "nombre": "validacion", "nombre_display": "Validación de Documentos", "orden": 2, "sla_horas_etapa": 24},
            {"id": 3, "nombre": "revision", "nombre_display": "Revisión Académica", "orden": 3, "sla_horas_etapa": 48},
            {"id": 4, "nombre": "aprobacion", "nombre_display": "Aprobación", "orden": 4, "sla_horas_etapa": 24},
            {"id": 5, "nombre": "cierre", "nombre_display": "Cierre y Notificación", "orden": 5, "sla_horas_etapa": 8},
        ]
        
        tipos = self._get_mock_tipos_tramite()
        tipo = next((t for t in tipos if t["id"] == tipo_tramite_id), None)
        
        return {
            "tipo_tramite_id": tipo_tramite_id,
            "tipo_tramite_nombre": tipo["nombre"] if tipo else "Desconocido",
            "etapas": etapas_default,
        }
    
    # =========================================================================
    # MÉTODOS PÚBLICOS
    # =========================================================================
    
    @cached(namespace="catalogo", key_prefix="tipos_tramite")
    async def get_tipos_tramite(
        self,
        activo: Optional[bool] = True,
        area_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Lista todos los tipos de trámite con sus reglas SLA.
        Caché: 24 horas.
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_tipos_tramite()
            
            if activo is not None:
                data = [t for t in data if t["activo"] == activo]
            if area_id:
                data = [t for t in data if t["area_responsable_id"] == area_id]
            
            return {"data": data}
        
        params = {"activo": activo, "area_id": area_id}
        return await self.get("/tipos-tramite", params=params)
    
    @cached(namespace="catalogo", key_prefix="etapas")
    async def get_etapas_tramite(
        self,
        tipo_tramite_id: int,
    ) -> Dict[str, Any]:
        """
        Obtiene las etapas del flujo de un tipo de trámite (HU4).
        Caché: 24 horas.
        """
        if settings.USE_MOCK_DATA:
            return self._get_mock_etapas(tipo_tramite_id)
        
        return await self.get(f"/tipos-tramite/{tipo_tramite_id}/etapas")
    
    @cached(namespace="catalogo", key_prefix="areas")
    async def get_areas(self) -> Dict[str, Any]:
        """
        Lista de áreas para filtros.
        Caché: 24 horas.
        """
        if settings.USE_MOCK_DATA:
            return {"data": self._get_mock_areas()}
        
        return await self.get("/areas")
    
    @cached(namespace="catalogo", key_prefix="estados")
    async def get_estados(self) -> Dict[str, Any]:
        """
        Lista de estados válidos para filtros.
        Caché: 24 horas.
        """
        if settings.USE_MOCK_DATA:
            return {"data": self._get_mock_estados()}
        
        return await self.get("/estados")
    
    @cached(namespace="catalogo", key_prefix="categorias")
    async def get_categorias(self) -> Dict[str, Any]:
        """
        Lista de categorías de servicio (HU5).
        Caché: 24 horas.
        """
        if settings.USE_MOCK_DATA:
            return {"data": self._get_mock_categorias()}
        
        return await self.get("/categorias")


# Instancia global (singleton)
g2_client = G2CatalogoClient()
