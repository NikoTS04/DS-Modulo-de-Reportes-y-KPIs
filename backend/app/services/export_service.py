"""
Export Service - Handle Excel/CSV exports.
Refactorizado para integrar con repositorio async.
"""
from typing import Any, List, Dict, Optional
from datetime import datetime
import pandas as pd
from io import BytesIO

from app.repositories.kpi_repository import KPIRepository


class ExportService:
    """Service class for exporting data to various formats."""
    
    def __init__(self, repo: KPIRepository = None):
        """
        Inicializa el servicio con un repositorio.
        Si no se proporciona, crea uno por defecto.
        """
        self._repo = repo or KPIRepository()
    
    async def get_export_data(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
        estado: Optional[str] = None,
        limit: int = 1000,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene datos para exportación desde el repositorio.
        """
        return await self._repo.get_solicitudes_for_export(
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            area_id=area_id,
            estado=estado,
            limit=limit,
        )
    
    async def get_staff_performance_data(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene datos de rendimiento del personal para exportación (HU9).
        """
        return await self._repo.get_staff_performance(
            area_id=area_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
        )
    
    def export_to_excel(
        self,
        data: List[Dict[str, Any]],
        filename: str = None,
    ) -> tuple[BytesIO, str]:
        """
        Export data to Excel format.
        
        Args:
            data: List of dictionaries to export
            filename: Name for the Excel file (optional, auto-generated with date)
            
        Returns:
            Tuple of (BytesIO buffer, filename)
        """
        if not filename:
            date_str = datetime.now().strftime('%Y%m%d')
            filename = f"Reporte_{date_str}.xlsx"
        
        df = pd.DataFrame(data)
        buffer = BytesIO()
        df.to_excel(buffer, index=False, engine='openpyxl')
        buffer.seek(0)
        return buffer, filename
    
    def export_to_csv(
        self,
        data: List[Dict[str, Any]],
        filename: str = None,
    ) -> tuple[BytesIO, str]:
        """
        Export data to CSV format.
        
        Args:
            data: List of dictionaries to export
            filename: Name for the CSV file (optional, auto-generated with date)
            
        Returns:
            Tuple of (BytesIO buffer, filename)
        """
        if not filename:
            date_str = datetime.now().strftime('%Y%m%d')
            filename = f"Reporte_{date_str}.csv"
        
        df = pd.DataFrame(data)
        buffer = BytesIO()
        df.to_csv(buffer, index=False)
        buffer.seek(0)
        return buffer, filename


# Factory function para dependency injection
def get_export_service() -> ExportService:
    """Crea una instancia del servicio de exportación."""
    return ExportService()