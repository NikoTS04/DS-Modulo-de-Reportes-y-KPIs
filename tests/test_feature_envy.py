from pydantic import BaseModel
from datetime import datetime
from app.schemas.kpi_schema import SLAChartData


def test_porcentaje_sla_calculado_en_modelo():
    # Creamos el objeto
    data = SLAChartData(tipo="Licencias", cumplidos=90, total=100)
    
    # Validamos que el cálculo sea correcto llamando a la propiedad
    assert data.porcentaje == 90.0

def test_porcentaje_evita_division_por_cero():
    data = SLAChartData(tipo="Nada", cumplidos=0, total=0)
    assert data.porcentaje == 0.0

class SLAChartData(BaseModel):
    tipo: str
    cumplidos: int
    total: int

    # En lugar de calcular esto en el controlador, lo hacemos aquí
    @property
    def porcentaje(self) -> float:
        if self.total == 0: return 0.0
        return round((self.cumplidos / self.total) * 100, 2)