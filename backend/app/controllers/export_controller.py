# backend/app/controllers/export_controller.py
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from datetime import datetime
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/v1/export", tags=["Exportación"])
export_service = ExportService()

# MOCK_DATA Maestro: Estructura para cumplir HU1 a HU12
MOCK_DATA = [
    {"ID": "REQ-001", "Tipo": "Reserva de Matrícula", "Alumno": "Palacios, Marcelo", "Inicio": "2026-02-10", "Estado": "Observado", "Dias": 22, "Responsable": "Ana Torres", "TAT": 5.2, "Etapa": "Validación", "Categoria": "Académico"},
    {"ID": "REQ-002", "Tipo": "Constancia de Estudios", "Alumno": "Quispe, Rodrigo", "Inicio": "2026-03-01", "Estado": "Completado", "SLA": "OK", "Dias": 3, "Responsable": "Juan Pérez", "TAT": 2.1, "Etapa": "Cierre", "Categoria": "Certificados"},
    {"ID": "REQ-003", "Tipo": "Rectificación de Nota", "Alumno": "Tarqui, Nicolás", "Inicio": "2026-02-25", "Estado": "En Proceso", "SLA": "Proceso", "Dias": 7, "Responsable": "Ana Torres", "TAT": 4.5, "Etapa": "Firma", "Categoria": "Académico"},
    {"ID": "REQ-004", "Tipo": "Examen de Subsanación", "Alumno": "Lopez, Leonardo", "Inicio": "2026-03-02", "Estado": "Abierto", "Dias": 2, "Responsable": "Luis Ganoza", "TAT": 1.8, "Etapa": "Validación", "Categoria": "Evaluación"},
    {"ID": "REQ-005", "Tipo": "Reserva de Matrícula", "Alumno": "Cordero, Renzo", "Inicio": "2026-01-15", "Estado": "En Proceso", "Dias": 48, "Responsable": "Juan Pérez", "TAT": 7.0, "Etapa": "Revision", "Categoria": "Académico"},
]

def aplicar_filtros(area, inicio, fin, estado):
    data = MOCK_DATA
    if area and area != "Todas": data = [d for d in data if d.get("Categoria") == area]
    if estado and estado != "Todos": data = [d for d in data if d["Estado"] == estado]
    if inicio: data = [d for d in data if d["Inicio"] >= inicio]
    if fin: data = [d for d in data if d["Inicio"] <= fin]
    return data

@router.get("/data")
def get_data(area: Optional[str] = None, estado: Optional[str] = None, inicio: Optional[str] = None, fin: Optional[str] = None):
    registros = aplicar_filtros(area, inicio, fin, estado)
    return {"total": len(registros), "registros": registros}

@router.get("/excel")
def export_excel(area: Optional[str] = None, estado: Optional[str] = None, inicio: Optional[str] = None, fin: Optional[str] = None):
    data = aplicar_filtros(area, inicio, fin, estado)
    buffer = export_service.export_to_excel(data)
    filename = f"Reporte_{datetime.now().strftime('%Y%m%d')}.xlsx"
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f"attachment; filename={filename}"})

@router.get("/csv")
def export_csv(area: Optional[str] = None, estado: Optional[str] = None, inicio: Optional[str] = None, fin: Optional[str] = None):
    data = aplicar_filtros(area, inicio, fin, estado)
    buffer = export_service.export_to_csv(data)
    filename = f"Reporte_{datetime.now().strftime('%Y%m%d')}.csv"
    return StreamingResponse(buffer, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={filename}"})

@router.get("/trends")
def get_trends():
    return [{"mes": "Oct", "recibidas": 100, "atendidas": 80}, {"mes": "Nov", "recibidas": 120, "atendidas": 110}, {"mes": "Dic", "recibidas": 150, "atendidas": 140}, {"mes": "Ene", "recibidas": 180, "atendidas": 160}, {"mes": "Feb", "recibidas": 210, "atendidas": 195}]