class DataRepository:
    """Repositorio para acceso a datos (stub)"""
    
    def get_kpi_summary(self):
        """Retorna datos dummy de KPIs"""
        return {
            "total": 150,
            "pendientes": 45,
            "en_sla": 120
        }
    
    def get_sla_stats(self):
        """Retorna datos dummy de estadísticas SLA"""
        return [
            {"tipo": "Licencias", "pct": 92.0},
            {"tipo": "Viaticos", "pct": 85.5}
        ]