"""
Controller de Exportación - Endpoints para exportar datos a Excel/CSV.
Refactorizado para usar servicios async con APIs externas.
"""

from fastapi import APIRouter, Query, Depends
from fastapi.responses import StreamingResponse
from typing import Optional, List, Dict, Any

from app.services.export_service import ExportService, get_export_service
from app.services.kpi_service import KPIService, get_kpi_service

router = APIRouter(prefix="/api/v1/export", tags=["Exportación"])


# =========================================================================
# HU3, HU10 - Export Data with Filters
# =========================================================================

@router.get("/data")
async def get_data(
    area: Optional[str] = Query(None, description="Filtrar por área"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    limit: int = Query(100, description="Límite de resultados"),
    service: ExportService = Depends(get_export_service),
) -> Dict[str, Any]:
    """
    Obtiene datos filtrados para visualización en tabla.
    Soporta filtros multicriterio (HU10).
    """
    # Convertir área texto a ID si es necesario
    area_id = None
    if area and area not in ["Todas", "todas", ""]:
        # Mapeo simple para mock data - en producción usar catálogo
        area_mapping = {
            "Académico": 1, "academico": 1,
            "Certificados": 2, "certificados": 2,
            "Evaluación": 3, "evaluacion": 3,
        }
        area_id = area_mapping.get(area)
    
    registros = await service.get_export_data(
        fecha_inicio=inicio,
        fecha_fin=fin,
        area_id=area_id,
        estado=estado if estado not in ["Todos", "todos", ""] else None,
        limit=limit,
    )
    
    return {"total": len(registros), "registros": registros}


@router.get("/excel")
async def export_excel(
    area: Optional[str] = Query(None, description="Filtrar por área"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: ExportService = Depends(get_export_service),
):
    """
    Exporta datos a formato Excel (.xlsx).
    Nombre del archivo incluye fecha actual (HU3).
    """
    # Convertir área a ID
    area_id = None
    if area and area not in ["Todas", "todas", ""]:
        area_mapping = {"Académico": 1, "Certificados": 2, "Evaluación": 3}
        area_id = area_mapping.get(area)
    
    data = await service.get_export_data(
        fecha_inicio=inicio,
        fecha_fin=fin,
        area_id=area_id,
        estado=estado if estado not in ["Todos", "todos", ""] else None,
        limit=1000,
    )
    
    buffer, filename = service.export_to_excel(data)
    
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/csv")
async def export_csv(
    area: Optional[str] = Query(None, description="Filtrar por área"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: ExportService = Depends(get_export_service),
):
    """
    Exporta datos a formato CSV.
    Nombre del archivo incluye fecha actual (HU3).
    """
    # Convertir área a ID
    area_id = None
    if area and area not in ["Todas", "todas", ""]:
        area_mapping = {"Académico": 1, "Certificados": 2, "Evaluación": 3}
        area_id = area_mapping.get(area)
    
    data = await service.get_export_data(
        fecha_inicio=inicio,
        fecha_fin=fin,
        area_id=area_id,
        estado=estado if estado not in ["Todos", "todos", ""] else None,
        limit=1000,
    )
    
    buffer, filename = service.export_to_csv(data)
    
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# =========================================================================
# HU9 - Export Staff Performance to CSV
# =========================================================================

@router.get("/staff-csv")
async def export_staff_csv(
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    fecha_inicio: Optional[str] = Query(None, description="Fecha inicio ISO 8601"),
    fecha_fin: Optional[str] = Query(None, description="Fecha fin ISO 8601"),
    service: ExportService = Depends(get_export_service),
):
    """
    Exporta rendimiento del personal a CSV (HU9).
    Tabla específica con métricas por responsable.
    """
    data = await service.get_staff_performance_data(
        area_id=area_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
    )
    
    buffer, filename = service.export_to_csv(
        data,
        filename=None,  # Auto-generate with date
    )
    
    # Override filename para staff
    from datetime import datetime
    filename = f"Rendimiento_Personal_{datetime.now().strftime('%Y%m%d')}.csv"
    
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# =========================================================================
# HU8 - Trends (now uses KPI service)
# =========================================================================

@router.get("/trends")
async def get_trends(
    periodo: str = Query("6m", description="Periodo: '30d' o '6m'"),
    area_id: Optional[int] = Query(None, description="Filtrar por área"),
    kpi_service: KPIService = Depends(get_kpi_service),
) -> Dict[str, Any]:
    """
    Obtiene tendencia histórica de solicitudes.
    Soporta vista de 30 días o 6 meses (HU8).
    """
    return await kpi_service.get_trends(
        periodo=periodo,
        area_id=area_id,
    )