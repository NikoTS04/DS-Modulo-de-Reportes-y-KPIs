from pydantic import BaseModel

class KPISummary(BaseModel):
    """Resumen de KPIs para el Dashboard"""
    total: int
    pendientes: int
    en_sla: int

class SLAChartData(BaseModel):
    """Datos para gráficos de SLA"""
    tipo: str
    pct: float