"""
Repositorio de KPIs - Refactorizado para consumir APIs REST externas.
Ya no accede directamente a base de datos, sino a través de clientes HTTP.
"""

from typing import List, Dict, Any, Optional

from app.clients.g3_client import g3_client, G3SolicitudesClient
from app.clients.g2_client import g2_client, G2CatalogoClient


class KPIRepository:
    """
    Repositorio de datos para KPIs.
    Consume APIs externas de G3 (Solicitudes) y G2 (Catálogo).
    """
    
    def __init__(
        self,
        g3: G3SolicitudesClient = None,
        g2: G2CatalogoClient = None,
    ):
        """
        Inicializa el repositorio con los clientes de API.
        Si no se proporcionan, usa las instancias globales.
        """
        self.g3 = g3 or g3_client
        self.g2 = g2 or g2_client
    
    # =========================================================================
    # KPI Summary (HU5)
    # =========================================================================
    
    async def get_solicitudes_summary(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene resumen de solicitudes para el dashboard.
        Incluye: total, pendientes, en_sla, por_estado, por_categoria.
        """
        summary = await self.g3.get_summary(
            area_id=area_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
        
        return {
            "total": summary.get("total", 0),
            "pendientes": summary.get("pendientes", 0),
            "en_sla": summary.get("en_sla", 0),
            "vencidas": summary.get("vencidas", 0),
            "por_estado": summary.get("por_estado", {}),
            "por_categoria": summary.get("por_categoria", {}),
            "tat_promedio_horas": summary.get("tat_promedio_horas", 0.0),
            "total_mes": summary.get("total_mes", 0),
        }
    
    # =========================================================================
    # SLA Stats (HU2, HU6)
    # =========================================================================
    
    async def get_sla_stats_by_tipo(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene estadísticas de SLA agrupadas por tipo de trámite.
        Retorna: tipo, total, en_sla, vencidas, porcentaje_cumplimiento.
        """
        response = await self.g3.get_sla_stats(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            area_id=area_id,
        )
        
        # Transformar al formato esperado por el servicio
        result = []
        for item in response.get("data", []):
            total = item.get("en_sla", 0) + item.get("vencidas", 0)
            pct = item.get("porcentaje_cumplimiento", 0)
            
            result.append({
                "tipo": item.get("tipo_tramite_nombre", ""),
                "pct": pct,
                "total": total,
                "en_sla": item.get("en_sla", 0),
                "vencidas": item.get("vencidas", 0),
                "pendientes": item.get("pendientes_activos", 0),
            })
        
        return result
    
    # =========================================================================
    # TAT Stats (HU1)
    # =========================================================================
    
    async def get_tat_by_tipo(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene tiempo promedio de atención por tipo de trámite.
        Ordenado de mayor a menor TAT.
        """
        response = await self.g3.get_tat_stats(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
        
        return response.get("data", [])
    
    # =========================================================================
    # Bottleneck Stats (HU4)
    # =========================================================================
    
    async def get_bottleneck_stats(
        self,
        dias_atras: int = 30,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene tiempo promedio por etapa del flujo.
        Para identificar cuellos de botella.
        """
        response = await self.g3.get_bottleneck_stats(dias_atras=dias_atras)
        return response.get("data", [])
    
    # =========================================================================
    # Critical Requests (HU7)
    # =========================================================================
    
    async def get_critical_requests(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene las solicitudes más antiguas aún activas.
        """
        response = await self.g3.get_criticas(limit=limit)
        return response.get("data", [])
    
    # =========================================================================
    # Expiring Soon (HU12)
    # =========================================================================
    
    async def get_expiring_soon(
        self,
        horas: int = 24,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene solicitudes próximas a vencer su SLA.
        """
        response = await self.g3.get_proximas_vencer(horas=horas)
        return response.get("data", [])
    
    # =========================================================================
    # Trends (HU8)
    # =========================================================================
    
    async def get_trends(
        self,
        periodo: str = "6m",
        area_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene tendencia histórica de solicitudes.
        Periodo: '30d' o '6m'.
        """
        response = await self.g3.get_tendencia(
            periodo=periodo,
            area_id=area_id,
        )
        return response
    
    # =========================================================================
    # Staff Performance (HU9)
    # =========================================================================
    
    async def get_staff_performance(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene métricas de rendimiento por responsable.
        """
        response = await self.g3.get_rendimiento_personal(
            area_id=area_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
        return response.get("data", [])
    
    # =========================================================================
    # Export Data (HU3)
    # =========================================================================
    
    async def get_solicitudes_for_export(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
        estado: Optional[str] = None,
        limit: int = 1000,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene lista de solicitudes para exportación.
        """
        response = await self.g3.get_solicitudes(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            area_id=area_id,
            estado=estado,
            limit=limit,
        )
        
        # Transformar al formato de exportación
        result = []
        for s in response.get("data", []):
            result.append({
                "ID_Solicitud": s.get("id", ""),
                "Tipo": s.get("tipo_tramite_nombre", ""),
                "Alumno": s.get("alumno", {}).get("nombre_completo", ""),
                "Fecha_Inicio": s.get("fecha_creacion", ""),
                "Estado": s.get("estado", ""),
                "Area": s.get("area_nombre", ""),
                "Dias": s.get("dias_transcurridos", 0),
                "Responsable": s.get("responsable", {}).get("nombre", ""),
            })
        
        return result
    
    # =========================================================================
    # Catalog Data (Filtros)
    # =========================================================================
    
    async def get_areas(self) -> List[Dict[str, Any]]:
        """Obtiene lista de áreas para filtros."""
        response = await self.g2.get_areas()
        return response.get("data", [])
    
    async def get_estados(self) -> List[Dict[str, Any]]:
        """Obtiene lista de estados para filtros."""
        response = await self.g2.get_estados()
        return response.get("data", [])
    
    async def get_tipos_tramite(self) -> List[Dict[str, Any]]:
        """Obtiene lista de tipos de trámite."""
        response = await self.g2.get_tipos_tramite()
        return response.get("data", [])
    
    async def get_categorias(self) -> List[Dict[str, Any]]:
        """Obtiene lista de categorías."""
        response = await self.g2.get_categorias()
        return response.get("data", [])