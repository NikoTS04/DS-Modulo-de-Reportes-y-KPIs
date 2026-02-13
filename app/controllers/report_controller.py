from fastapi import APIRouter
from typing import List
from app.schemas import KPISummary, SLAChartData
from app.services import KPIService

router = APIRouter(prefix="/api/v1", tags=["reportes"])

# Instancia del servicio
service = KPIService()

@router.get("/kpi/summary", response_model=KPISummary)
async def get_kpi_summary():
    """Endpoint UC1: Resumen de KPIs"""
    data = service.get_summary()
    return KPISummary(**data)

@router.get("/charts/sla-stats", response_model=List[SLAChartData])
async def get_sla_stats():
    """Endpoint para gráficos de SLA"""
    data = service.get_sla_statistics()
    return [SLAChartData(**item) for item in data]