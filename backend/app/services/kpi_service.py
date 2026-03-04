"""
Servicio de KPIs - Lógica de negocio para reportes y métricas.
Refactorizado para operaciones async con APIs externas.
"""

from app.repositories.kpi_repository import KPIRepository
from app.schemas.kpi_schema import KPISummary, SLAChartData
from typing import List, Dict, Any, Optional


class KPIService:
    """
    Servicio de KPIs con métodos async.
    Consume el repositorio que a su vez consume APIs externas.
    """
    
    def __init__(self, repo: KPIRepository = None):
        """
        Inicializa el servicio con un repositorio.
        Si no se proporciona, crea uno con clientes por defecto.
        """
        self._repo = repo or KPIRepository()
    
    # =========================================================================
    # Dashboard Summary (HU5)
    # =========================================================================
    
    async def get_summary(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> KPISummary:
        """Obtiene resumen de KPIs para el dashboard."""
        raw = await self._repo.get_solicitudes_summary(
            area_id=area_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
        return KPISummary(**raw)
    
    # =========================================================================
    # SLA Chart (HU2)
    # =========================================================================
    
    async def get_sla_chart_data(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
    ) -> List[SLAChartData]:
        """Obtiene datos para gráfico de SLA."""
        raw = await self._repo.get_sla_stats_by_tipo(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            area_id=area_id,
        )
        return [SLAChartData(**item) for item in raw]
    
    # =========================================================================
    # TAT by Type (HU1)
    # =========================================================================
    
    async def get_tat_by_tipo(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Obtiene TAT promedio por tipo de trámite."""
        return await self._repo.get_tat_by_tipo(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
    
    # =========================================================================
    # Bottlenecks (HU4)
    # =========================================================================
    
    async def get_bottleneck_stats(
        self,
        dias_atras: int = 30,
    ) -> List[Dict[str, Any]]:
        """Obtiene estadísticas de cuellos de botella."""
        return await self._repo.get_bottleneck_stats(dias_atras=dias_atras)
    
    # =========================================================================
    # Critical Requests (HU7)
    # =========================================================================
    
    async def get_critical_requests(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Obtiene las solicitudes más antiguas activas."""
        return await self._repo.get_critical_requests(limit=limit)
    
    # =========================================================================
    # Expiring Soon (HU12)
    # =========================================================================
    
    async def get_expiring_soon(
        self,
        horas: int = 24,
    ) -> List[Dict[str, Any]]:
        """Obtiene solicitudes próximas a vencer."""
        return await self._repo.get_expiring_soon(horas=horas)
    
    # =========================================================================
    # Trends (HU8)
    # =========================================================================
    
    async def get_trends(
        self,
        periodo: str = "6m",
        area_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Obtiene tendencias históricas."""
        return await self._repo.get_trends(
            periodo=periodo,
            area_id=area_id,
        )
    
    # =========================================================================
    # Staff Performance (HU9)
    # =========================================================================
    
    async def get_staff_performance(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Obtiene rendimiento del personal."""
        return await self._repo.get_staff_performance(
            area_id=area_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
    
    # =========================================================================
    # Health Table (HU6)
    # =========================================================================
    
    async def get_health_by_tipo(
        self,
        area_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene tabla de salud por tipo de trámite.
        Incluye: tipo, pendientes, % cumplimiento SLA, indicador color.
        """
        sla_stats = await self._repo.get_sla_stats_by_tipo(area_id=area_id)
        
        result = []
        for stats in sla_stats:
            # Determinar color según % cumplimiento
            pct = stats.get("pct", 0)
            if pct >= 90:
                color = "verde"
            elif pct >= 70:
                color = "amarillo"
            else:
                color = "rojo"
            
            result.append({
                "tipo_tramite": stats.get("tipo", ""),
                "total_pendientes": stats.get("pendientes", 0),
                "porcentaje_sla": pct,
                "indicador_color": color,
            })
        
        return result
    
    # =========================================================================
    # Catalog Data (Filters)
    # =========================================================================
    
    async def get_areas(self) -> List[Dict[str, Any]]:
        """Obtiene lista de áreas para filtros."""
        return await self._repo.get_areas()
    
    async def get_estados(self) -> List[Dict[str, Any]]:
        """Obtiene lista de estados para filtros."""
        return await self._repo.get_estados()
    
    async def get_tipos_tramite(self) -> List[Dict[str, Any]]:
        """Obtiene lista de tipos de trámite."""
        return await self._repo.get_tipos_tramite()
    
    async def get_categorias(self) -> List[Dict[str, Any]]:
        """Obtiene lista de categorías."""
        return await self._repo.get_categorias()


# Factory function para dependency injection
def get_kpi_service() -> KPIService:
    """Crea una instancia del servicio KPI."""
    return KPIService()