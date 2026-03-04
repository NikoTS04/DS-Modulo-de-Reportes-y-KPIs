import pytest
from unittest.mock import MagicMock
from app.services.kpi_service import KPIService
from app.schemas.kpi_schema import KPISummary, SLAChartData

def test_get_summary_calls_solicitudes_repo():
    # 1. Setup: Crear un mock para la sesión de base de datos
    mock_db = MagicMock()
    
    # 2. Inicializar el servicio con el repositorio inyectado
    service = KPIService(mock_db)
    
    # 3. Mockear el método del repositorio de solicitudes
    # Nota: Como ahora KPIService usa self.solicitudes_repo, mockeamos ese atributo
    service.solicitudes_repo.get_solicitudes_summary = MagicMock(
        return_value={"total": 10, "pendientes": 2, "en_sla": 8}
    )
    
    # 4. Ejecutar
    resultado = service.get_summary(area_id=1)
    
    # 5. Assertions
    assert isinstance(resultado, KPISummary)
    assert resultado.total == 10
    service.solicitudes_repo.get_solicitudes_summary.assert_called_once_with(1)

def test_get_sla_chart_data_calls_stats_repo():
    # 1. Setup
    mock_db = MagicMock()
    service = KPIService(mock_db)
    
    # 2. Mockear el repositorio de stats
    service.stats_repo.get_sla_stats_by_tipo = MagicMock(
        return_value=[{"tipo": "Licencias", "pct": 90.0}]
    )
    
    # 3. Ejecutar
    resultado = service.get_sla_chart_data()
    
    # 4. Assertions
    assert len(resultado) == 1
    assert isinstance(resultado[0], SLAChartData)
    assert resultado[0].tipo == "Licencias"
    service.stats_repo.get_sla_stats_by_tipo.assert_called_once()