from app.repositories import DataRepository

class KPIService:
    """Servicio de lógica de negocio para KPIs"""
    
    def __init__(self):
        self.repository = DataRepository()
    
    def get_summary(self):
        """Obtiene resumen de KPIs"""
        return self.repository.get_kpi_summary()
    
    def get_sla_statistics(self):
        """Obtiene estadísticas de SLA"""
        return self.repository.get_sla_stats()