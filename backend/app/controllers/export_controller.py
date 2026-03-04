# backend/app/controllers/export_controller.py
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/v1/export", tags=["Exportación"])
export_service = ExportService()

# MOCK_DATA con todos los campos necesarios para las 12 HUs
MOCK_DATA = [
    {"ID_Solicitud": "REQ-001", "Area": "RRHH", "Estado": "Pendiente", "SLA": "Rojo", "Dias": 15, "Fecha": "2026-02-10", "Responsable": "Ana Torres", "TAT": 5.2, "Etapa": "Validación", "Tipo": "Licencia"},
    {"ID_Solicitud": "REQ-002", "Area": "TI", "Estado": "Completado", "SLA": "Cumple", "Dias": 3, "Fecha": "2026-02-15", "Responsable": "Juan Pérez", "TAT": 2.1, "Etapa": "Cierre", "Tipo": "Soporte"},
    {"ID_Solicitud": "REQ-003", "Area": "Finanzas", "Estado": "En Proceso", "SLA": "Vencido", "Dias": 8, "Fecha": "2026-02-18", "Responsable": "Ana Torres", "TAT": 4.5, "Etapa": "Firma", "Tipo": "Viáticos"},
    {"ID_Solicitud": "REQ-004", "Area": "Operaciones", "Estado": "Completado", "SLA": "Cumple", "Dias": 2, "Fecha": "2026-03-01", "Responsable": "Luis Ganoza", "TAT": 1.8, "Etapa": "Cierre", "Tipo": "Logística"},
    {"ID_Solicitud": "REQ-005", "Area": "RRHH", "Estado": "Pendiente", "SLA": "Rojo", "Dias": 20, "Fecha": "2026-01-20", "Responsable": "Juan Pérez", "TAT": 7.0, "Etapa": "Validación", "Tipo": "Licencia"},
]

def aplicar_filtros(area, inicio, fin, estado):
    filtered = MOCK_DATA
    if area and area != "Todas":
        filtered = [d for d in filtered if d["Area"] == area]
    if estado and estado != "Todos":
        filtered = [d for d in filtered if d["Estado"] == estado]
    if inicio:
        filtered = [d for d in filtered if d["Fecha"] >= inicio]
    if fin:
        filtered = [d for d in filtered if d["Fecha"] <= fin]
    return filtered

@router.get("/data")
def get_export_data(area: Optional[str] = Query(None), estado: Optional[str] = Query(None), fecha_inicio: Optional[str] = Query(None), fecha_fin: Optional[str] = Query(None)):
    registros = aplicar_filtros(area, fecha_inicio, fecha_fin, estado)
    return {"total": len(registros), "registros": registros}

@router.get("/excel")
def exportar_datos_excel(area: Optional[str] = Query(None), estado: Optional[str] = Query(None), fecha_inicio: Optional[str] = Query(None), fecha_fin: Optional[str] = Query(None)):
    data_filtrada = aplicar_filtros(area, fecha_inicio, fecha_fin, estado)
    buffer = export_service.export_to_excel(data_filtrada)
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=Reporte_G8.xlsx"})

@router.get("/csv")
def exportar_datos_csv(area: Optional[str] = Query(None), estado: Optional[str] = Query(None), fecha_inicio: Optional[str] = Query(None), fecha_fin: Optional[str] = Query(None)):
    data_filtrada = aplicar_filtros(area, fecha_inicio, fecha_fin, estado)
    buffer = export_service.export_to_csv(data_filtrada)
    return StreamingResponse(buffer, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=Reporte_G8.csv"})

@router.get("/trends")
def get_trends():
    return [{"mes": "Oct", "recibidas": 100, "atendidas": 80}, {"mes": "Nov", "recibidas": 120, "atendidas": 110}, {"mes": "Dic", "recibidas": 150, "atendidas": 140}, {"mes": "Ene", "recibidas": 180, "atendidas": 160}, {"mes": "Feb", "recibidas": 210, "atendidas": 195}]