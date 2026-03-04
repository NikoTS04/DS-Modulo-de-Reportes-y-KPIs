"""
Controller de KPIs - Endpoints REST para reportes y métricas.
Refactorizado para usar servicios async sin dependencia de base de datos.
"""

from fastapi import APIRouter, Depends, Query
from typing import List, Dict, Any, Optional

from app.services.kpi_service import KPIService, get_kpi_service
from app.schemas.kpi_schema import KPISummary, SLAChartData

router = APIRouter()


# =========================================================================
# HU5 - Dashboard Summary
# =========================================================================

@router.get("/summary", response_model=KPISummary)
async def get_summary(
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: KPIService = Depends(get_kpi_service),
):
    """
    Obtiene resumen de KPIs para el dashboard principal.
    Incluye: total, pendientes, en_sla, vencidas.
    """
    return await service.get_summary(
        area_id=area_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )


# =========================================================================
# HU2 - SLA Analysis Chart
# =========================================================================

@router.get("/charts/sla-stats", response_model=List[SLAChartData])
async def get_sla_stats(
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    service: KPIService = Depends(get_kpi_service),
):
    """
    Obtiene estadísticas de SLA para gráfico circular.
    Retorna porcentaje de cumplimiento por tipo de trámite.
    """
    return await service.get_sla_chart_data(
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        area_id=area_id,
    )


# =========================================================================
# HU1 - TAT by Type
# =========================================================================

@router.get("/charts/tat-stats")
async def get_tat_stats(
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene TAT promedio por tipo de trámite.
    Ordenado de mayor a menor tiempo de atención.
    """
    return await service.get_tat_by_tipo(
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )


# =========================================================================
# HU4 - Bottleneck Analysis
# =========================================================================

@router.get("/charts/bottleneck-stats")
async def get_bottleneck_stats(
    dias_atras: int = Query(30, description="Días hacia atrás para el análisis"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene tiempo promedio por etapa del flujo.
    Para identificar cuellos de botella.
    """
    return await service.get_bottleneck_stats(dias_atras=dias_atras)


# =========================================================================
# HU6 - Health Table by Type
# =========================================================================

@router.get("/health-by-tipo")
async def get_health_by_tipo(
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene tabla de salud por tipo de trámite.
    Incluye: tipo, pendientes, % SLA, indicador de color.
    """
    return await service.get_health_by_tipo(area_id=area_id)


# =========================================================================
# HU7 - Critical Requests
# =========================================================================

@router.get("/critical")
async def get_critical_requests(
    limit: int = Query(10, description="Número máximo de resultados"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene las solicitudes más antiguas que siguen activas.
    Top 10 por defecto.
    """
    return await service.get_critical_requests(limit=limit)


# =========================================================================
# HU8 - Historical Trends
# =========================================================================

@router.get("/trends")
async def get_trends(
    periodo: str = Query("6m", description="Periodo: '30d' o '6m'"),
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    service: KPIService = Depends(get_kpi_service),
) -> Dict[str, Any]:
    """
    Obtiene tendencia histórica de solicitudes.
    Recibidas vs Atendidas por período.
    """
    return await service.get_trends(
        periodo=periodo,
        area_id=area_id,
    )


# =========================================================================
# HU9 - Staff Performance
# =========================================================================

@router.get("/staff-performance")
async def get_staff_performance(
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene rendimiento por responsable.
    Incluye: asignadas, cerradas, promedio días.
    """
    return await service.get_staff_performance(
        area_id=area_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )


# =========================================================================
# HU12 - Expiring Soon Alerts
# =========================================================================

@router.get("/expiring-soon")
async def get_expiring_soon(
    horas: int = Query(24, description="Horas de anticipación"),
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """
    Obtiene solicitudes próximas a vencer su SLA.
    Por defecto, las que vencen en las próximas 24 horas.
    """
    return await service.get_expiring_soon(horas=horas)


# =========================================================================
# Catalog Data (for filters)
# =========================================================================

@router.get("/filters/areas")
async def get_areas(
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """Obtiene lista de áreas para filtros."""
    return await service.get_areas()


@router.get("/filters/estados")
async def get_estados(
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """Obtiene lista de estados para filtros."""
    return await service.get_estados()


@router.get("/filters/tipos-tramite")
async def get_tipos_tramite(
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """Obtiene lista de tipos de trámite para filtros."""
    return await service.get_tipos_tramite()


@router.get("/filters/categorias")
async def get_categorias(
    service: KPIService = Depends(get_kpi_service),
) -> List[Dict[str, Any]]:
    """Obtiene lista de categorías para filtros."""
    return await service.get_categorias()