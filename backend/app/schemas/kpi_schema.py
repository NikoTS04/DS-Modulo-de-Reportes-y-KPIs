"""
Schemas Pydantic para validación de datos de KPIs.
Actualizados para soportar todas las HUs.
"""

from pydantic import BaseModel, Field, computed_field
from typing import List, Optional, Dict, Any


# =========================================================================
# HU5 - Dashboard Summary
# =========================================================================

class KPISummary(BaseModel):
    """Resumen de KPIs para dashboard principal."""
    total: int = Field(default=0, description="Total de solicitudes")
    pendientes: int = Field(default=0, description="Solicitudes pendientes (activas)")
    en_sla: int = Field(default=0, description="Solicitudes completadas dentro del SLA")
    vencidas: int = Field(default=0, description="Solicitudes vencidas o fuera de SLA")
    por_estado: Dict[str, int] = Field(default_factory=dict, description="Desglose por estado")
    por_categoria: Dict[str, int] = Field(default_factory=dict, description="Desglose por categoría (HU5)")
    tat_promedio_horas: float = Field(default=0.0, description="TAT promedio en horas")
    total_mes: int = Field(default=0, description="Total de solicitudes del mes actual")

    @computed_field
    @property
    def total_pendientes(self) -> int:
        """Alias for pendientes for frontend compatibility."""
        return self.pendientes
    
    @computed_field
    @property
    def porcentaje_sla(self) -> float:
        """Porcentaje de SLA calculado."""
        total_cerradas = self.en_sla + self.vencidas
        if total_cerradas == 0:
            return 100.0
        return round((self.en_sla / total_cerradas) * 100, 1)


# =========================================================================
# HU2 - SLA Chart Data
# =========================================================================

class SLAChartData(BaseModel):
    """Datos para gráfico circular de SLA."""
    tipo: str = Field(..., description="Nombre del tipo de trámite")
    pct: float = Field(..., ge=0, le=100, description="Porcentaje de cumplimiento SLA")
    total: int = Field(default=0, description="Total de solicitudes cerradas")
    en_sla: int = Field(default=0, description="Cerradas dentro de SLA")
    vencidas: int = Field(default=0, description="Cerradas fuera de SLA")
    pendientes: int = Field(default=0, description="Pendientes activos")


# =========================================================================
# HU1 - TAT Stats
# =========================================================================

class TATStats(BaseModel):
    """Estadísticas de TAT por tipo de trámite."""
    tipo_tramite_id: int
    tipo_tramite_nombre: str
    total_cerradas: int
    tat_promedio_horas: float
    tat_promedio_dias: float


# =========================================================================
# HU4 - Bottleneck Stats
# =========================================================================

class BottleneckStats(BaseModel):
    """Tiempo promedio por etapa del flujo."""
    etapa: str
    etapa_orden: int
    promedio_horas: float
    promedio_dias: float
    total_solicitudes: int


# =========================================================================
# HU6 - Health by Type
# =========================================================================

class TramiteHealth(BaseModel):
    """Salud de un tipo de trámite."""
    tipo_tramite: str
    total_pendientes: int
    porcentaje_sla: float
    indicador_color: str = Field(..., description="verde, amarillo, rojo")


# =========================================================================
# HU7 - Critical Request
# =========================================================================

class CriticalRequest(BaseModel):
    """Solicitud crítica (antigua activa)."""
    id: str
    tipo_tramite_nombre: str
    alumno_nombre: str
    fecha_creacion: str
    dias_antiguedad: int
    estado: str
    responsable_nombre: str


# =========================================================================
# HU8 - Trend Data
# =========================================================================

class TrendDataPoint(BaseModel):
    """Punto de datos para gráfico de tendencia."""
    periodo_label: str
    recibidas: int
    atendidas: int


class TrendResponse(BaseModel):
    """Respuesta de tendencias históricas."""
    periodo: str
    data: List[TrendDataPoint]


# =========================================================================
# HU9 - Staff Performance
# =========================================================================

class StaffPerformance(BaseModel):
    """Rendimiento de un responsable."""
    responsable_id: int
    responsable_nombre: str
    asignadas: int
    cerradas: int
    promedio_dias_cierre: float


# =========================================================================
# HU12 - Expiring Soon
# =========================================================================

class ExpiringSoon(BaseModel):
    """Solicitud próxima a vencer."""
    id: str
    tipo_tramite_nombre: str
    alumno_nombre: str
    fecha_limite_sla: str
    horas_restantes: float
    estado: str
    responsable_nombre: str


# =========================================================================
# Filters
# =========================================================================

class DateFilter(BaseModel):
    """UC2: Filtrar por Fechas/Áreas — ISO 8601 (YYYY-MM-DD)"""
    inicio: str
    fin: str


# =========================================================================
# Export
# =========================================================================

class ExportRecord(BaseModel):
    """Registro para exportación."""
    ID_Solicitud: str
    Tipo: str
    Alumno: str
    Fecha_Inicio: str
    Estado: str
    Area: str
    Dias: int
    Responsable: str


class ExportResponse(BaseModel):
    """Respuesta JSON del endpoint /export/data"""
    total: int
    registros: List[Dict[str, Any]]


# =========================================================================
# Catalog Items (for filters)
# =========================================================================

class AreaItem(BaseModel):
    """Área para dropdown de filtros."""
    id: int
    codigo: str
    nombre: str


class EstadoItem(BaseModel):
    """Estado para dropdown de filtros."""
    codigo: str
    nombre: str
    es_activo: bool


class TipoTramiteItem(BaseModel):
    """Tipo de trámite para dropdown de filtros."""
    id: int
    codigo: str
    nombre: str
    categoria: str
    sla_dias: int


class CategoriaItem(BaseModel):
    """Categoría para dropdown de filtros."""
    codigo: str
    nombre: str