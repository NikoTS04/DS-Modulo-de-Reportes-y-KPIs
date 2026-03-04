"""
Cliente para el módulo G3 - Gestión de Solicitudes.
Consume la API REST de solicitudes y retorna datos para KPIs.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

from app.clients.base_client import BaseAPIClient
from app.clients.cache import cached, cache_manager
from app.config import settings


class G3SolicitudesClient(BaseAPIClient):
    """
    Cliente para consumir la API de Solicitudes (G3).
    Incluye caché automático para reducir llamadas.
    """
    
    def __init__(self):
        super().__init__(settings.G3_API_BASE_URL)
        self._mock_data_cache = None  # Cache para datos mock generados
    
    # =========================================================================
    # MÉTODOS CON DATOS MOCK (para desarrollo local)
    # =========================================================================
    
    def _generate_mock_solicitudes(self) -> List[Dict[str, Any]]:
        """
        Genera datos mock de solicitudes para los últimos 2 años.
        Distribución realista con variación mensual y estacional.
        """
        import random
        random.seed(42)  # Reproducibilidad
        
        # Configuración de tipos de trámite
        tipos_tramite = [
            {"id": 1, "nombre": "Constancia de Estudios", "sla_dias": 7, "area_id": 1, "area": "Académico"},
            {"id": 2, "nombre": "Reserva de Matrícula", "sla_dias": 7, "area_id": 1, "area": "Académico"},
            {"id": 3, "nombre": "Certificado de Notas", "sla_dias": 7, "area_id": 2, "area": "Certificados"},
            {"id": 4, "nombre": "Retiro de Curso", "sla_dias": 7, "area_id": 1, "area": "Académico"},
            {"id": 5, "nombre": "Examen de Subsanación", "sla_dias": 14, "area_id": 3, "area": "Evaluación"},
            {"id": 6, "nombre": "Convalidación", "sla_dias": 21, "area_id": 1, "area": "Académico"},
            {"id": 7, "nombre": "Traslado Interno", "sla_dias": 14, "area_id": 1, "area": "Académico"},
            {"id": 8, "nombre": "Rectificación de Notas", "sla_dias": 10, "area_id": 3, "area": "Evaluación"},
        ]
        
        responsables = [
            {"id": 1, "nombre": "Ana Torres"},
            {"id": 2, "nombre": "Juan Pérez"},
            {"id": 3, "nombre": "Luis Ganoza"},
            {"id": 4, "nombre": "María Sánchez"},
            {"id": 5, "nombre": "Carlos Mendoza"},
        ]
        
        nombres = [
            "García López, María", "Rodríguez Pérez, Carlos", "Martínez Ruiz, Ana",
            "López Vargas, Diego", "Cordero Ramos, Renzo", "Sánchez Torres, Lucía",
            "Fernández Luna, Pedro", "Ramírez Costa, Elena", "Vega Mendoza, Roberto",
            "Castro Díaz, Sofía", "Huamán Quispe, José", "Flores Reyes, Carmen",
            "Torres Medina, Alberto", "Chávez Rojas, Paola", "Ruiz Herrera, Fernando",
            "Díaz Campos, Valentina", "Morales Cruz, Sebastián", "Guzmán Vera, Andrea",
            "Ortiz Salazar, Ricardo", "Vargas Luna, Camila", "Paredes Núñez, Miguel",
            "Ramos Espinoza, Daniela", "Mendez Prado, Alejandro", "Suárez Ríos, Isabella",
            "Jiménez Aguilar, Mateo", "Reyes Moreno, Valeria", "Peña Silva, Nicolás",
            "Herrera Guzmán, Antonella", "Aguirre Castillo, Gabriel", "Navarro Delgado, Mariana",
        ]
        
        estados = ["completado", "en_proceso", "observado", "abierto"]
        etapas = ["inicio", "validacion", "revision", "aprobacion", "cierre"]
        
        solicitudes = []
        req_counter = 1
        
        # Fecha actual (4 marzo 2026) y hace 2 años
        fecha_actual = datetime(2026, 3, 4)
        fecha_inicio = datetime(2024, 3, 1)
        
        # Generar solicitudes mes por mes
        mes_actual = fecha_inicio
        while mes_actual <= fecha_actual:
            # Variación estacional: más solicitudes en inicio de ciclo (marzo, agosto)
            mes = mes_actual.month
            if mes in [3, 8]:  # Inicio de ciclo
                solicitudes_mes = random.randint(35, 50)
            elif mes in [4, 9]:  # Segundo mes de ciclo
                solicitudes_mes = random.randint(25, 40)
            elif mes in [7, 12]:  # Fin de ciclo/vacaciones
                solicitudes_mes = random.randint(10, 20)
            else:
                solicitudes_mes = random.randint(15, 30)
            
            # Determinar días del mes
            if mes_actual.month == fecha_actual.month and mes_actual.year == fecha_actual.year:
                dias_mes = fecha_actual.day  # Solo hasta hoy
            else:
                # Último día del mes
                if mes_actual.month == 12:
                    siguiente_mes = datetime(mes_actual.year + 1, 1, 1)
                else:
                    siguiente_mes = datetime(mes_actual.year, mes_actual.month + 1, 1)
                dias_mes = (siguiente_mes - timedelta(days=1)).day
            
            for _ in range(solicitudes_mes):
                tipo = random.choice(tipos_tramite)
                responsable = random.choice(responsables)
                alumno_nombre = random.choice(nombres)
                
                # Fecha de creación aleatoria dentro del mes
                dia = random.randint(1, dias_mes)
                hora = random.randint(8, 17)
                minuto = random.randint(0, 59)
                fecha_creacion = datetime(mes_actual.year, mes_actual.month, dia, hora, minuto, 0)
                
                # Fecha límite SLA
                fecha_limite = fecha_creacion + timedelta(days=tipo["sla_dias"])
                
                # Determinar estado basado en antigüedad
                dias_desde_creacion = (fecha_actual - fecha_creacion).days
                
                if dias_desde_creacion > 14:
                    # Solicitudes antiguas: mayoría completadas
                    estado = random.choices(
                        ["completado", "en_proceso", "observado", "abierto"],
                        weights=[85, 8, 5, 2]
                    )[0]
                elif dias_desde_creacion > 7:
                    # Solicitudes de hace 1-2 semanas
                    estado = random.choices(
                        ["completado", "en_proceso", "observado", "abierto"],
                        weights=[60, 25, 10, 5]
                    )[0]
                else:
                    # Solicitudes recientes
                    estado = random.choices(
                        ["completado", "en_proceso", "observado", "abierto"],
                        weights=[20, 40, 15, 25]
                    )[0]
                
                # Fecha de cierre para completadas
                fecha_cierre = None
                if estado == "completado":
                    # TAT variable: 1-10 días, tendiendo a mejorar con el tiempo
                    año_progreso = (fecha_creacion.year - 2024) + (fecha_creacion.month / 12)
                    tat_base = max(1, 5 - año_progreso)  # Mejora gradual
                    tat_dias = random.uniform(tat_base, tat_base + 5)
                    fecha_cierre = fecha_creacion + timedelta(days=tat_dias)
                    if fecha_cierre > fecha_actual:
                        fecha_cierre = fecha_actual - timedelta(hours=random.randint(1, 48))
                
                # Etapa según estado
                if estado == "completado":
                    etapa = "cierre"
                elif estado == "abierto":
                    etapa = "inicio"
                else:
                    etapa = random.choice(["validacion", "revision", "aprobacion"])
                
                solicitud = {
                    "id": f"REQ-{req_counter:04d}",
                    "tipo_tramite_id": tipo["id"],
                    "tipo_tramite_nombre": tipo["nombre"],
                    "alumno": {
                        "id": f"A{2020 + random.randint(0, 5)}{random.randint(1000, 9999)}",
                        "nombre_completo": alumno_nombre
                    },
                    "fecha_creacion": fecha_creacion.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "fecha_cierre": fecha_cierre.strftime("%Y-%m-%dT%H:%M:%SZ") if fecha_cierre else None,
                    "fecha_limite_sla": fecha_limite.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "estado": estado,
                    "etapa_actual": etapa,
                    "responsable": responsable,
                    "area_id": tipo["area_id"],
                    "area_nombre": tipo["area"],
                    "dias_transcurridos": dias_desde_creacion if estado != "completado" else (fecha_cierre - fecha_creacion).days if fecha_cierre else 0,
                }
                solicitudes.append(solicitud)
                req_counter += 1
            
            # Avanzar al siguiente mes
            if mes_actual.month == 12:
                mes_actual = datetime(mes_actual.year + 1, 1, 1)
            else:
                mes_actual = datetime(mes_actual.year, mes_actual.month + 1, 1)
        
        return solicitudes
    
    def _get_mock_solicitudes(self) -> List[Dict[str, Any]]:
        """Retorna datos mock cacheados para consistencia."""
        if self._mock_data_cache is None:
            self._mock_data_cache = self._generate_mock_solicitudes()
        return self._mock_data_cache
    
    # =========================================================================
    # MÉTODOS PÚBLICOS (API o Mock según configuración)
    # =========================================================================
    
    @cached(namespace="solicitudes", key_prefix="list")
    async def get_solicitudes(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
        estado: Optional[str] = None,
        tipo_tramite_id: Optional[int] = None,
        solo_activos: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """
        Obtiene lista paginada de solicitudes con filtros.
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Aplicar filtros
            if estado:
                estados = estado.split(",")
                data = [s for s in data if s["estado"] in estados]
            if area_id:
                data = [s for s in data if s["area_id"] == area_id]
            if solo_activos:
                activos = ["abierto", "en_proceso", "observado"]
                data = [s for s in data if s["estado"] in activos]
            
            return {
                "total": len(data),
                "limit": limit,
                "offset": offset,
                "data": data[offset:offset + limit],
            }
        
        # Llamada real a API
        params = {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "area_id": area_id,
            "estado": estado,
            "tipo_tramite_id": tipo_tramite_id,
            "solo_activos": solo_activos,
            "limit": limit,
            "offset": offset,
        }
        return await self.get("/", params=params)
    
    @cached(namespace="solicitudes", key_prefix="summary")
    async def get_summary(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene resumen agregado para dashboard (HU5).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Contar por estado
            por_estado = {}
            for s in data:
                estado = s["estado"]
                por_estado[estado] = por_estado.get(estado, 0) + 1
            
            # Contar por categoría (área)
            por_categoria = {}
            for s in data:
                cat = s["area_nombre"].lower()
                por_categoria[cat] = por_categoria.get(cat, 0) + 1
            
            activos = ["abierto", "en_proceso", "observado"]
            pendientes = sum(1 for s in data if s["estado"] in activos)
            
            # Calcular en SLA vs vencidas
            en_sla = sum(1 for s in data if s["fecha_cierre"] and s["fecha_cierre"] <= s["fecha_limite_sla"])
            vencidas = sum(1 for s in data if s["fecha_cierre"] is None and s["estado"] in activos)
            
            # Calcular TAT promedio (en horas)
            from datetime import datetime, timezone
            cerradas = [s for s in data if s["fecha_cierre"]]
            if cerradas:
                total_horas = 0
                for s in cerradas:
                    # Parse dates removing timezone for comparison
                    inicio_str = s["fecha_creacion"].replace("Z", "").replace("+00:00", "")
                    cierre_str = s["fecha_cierre"].replace("Z", "").replace("+00:00", "")
                    inicio = datetime.fromisoformat(inicio_str)
                    cierre = datetime.fromisoformat(cierre_str)
                    horas = (cierre - inicio).total_seconds() / 3600
                    total_horas += horas
                tat_promedio_horas = round(total_horas / len(cerradas), 1)
            else:
                tat_promedio_horas = 0.0
            
            # Contar total del mes actual
            now = datetime.now()
            current_month = now.month
            current_year = now.year
            total_mes = sum(
                1 for s in data 
                if datetime.fromisoformat(s["fecha_creacion"].replace("Z", "").replace("+00:00", "")).month == current_month
                and datetime.fromisoformat(s["fecha_creacion"].replace("Z", "").replace("+00:00", "")).year == current_year
            )
            
            return {
                "total": len(data),
                "por_estado": por_estado,
                "pendientes": pendientes,
                "en_sla": en_sla,
                "vencidas": vencidas,
                "por_categoria": por_categoria,
                "tat_promedio_horas": tat_promedio_horas,
                "total_mes": total_mes,
            }
        
        params = {
            "area_id": area_id,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
        }
        return await self.get("/summary", params=params)
    
    @cached(namespace="solicitudes", key_prefix="sla_stats")
    async def get_sla_stats(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
        area_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene estadísticas SLA por tipo de trámite (HU2, HU6).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Agrupar por tipo de trámite
            stats_by_tipo = {}
            for s in data:
                tipo_id = s["tipo_tramite_id"]
                tipo_nombre = s["tipo_tramite_nombre"]
                
                if tipo_id not in stats_by_tipo:
                    stats_by_tipo[tipo_id] = {
                        "tipo_tramite_id": tipo_id,
                        "tipo_tramite_nombre": tipo_nombre,
                        "total": 0,
                        "en_sla": 0,
                        "vencidas": 0,
                        "pendientes_activos": 0,
                    }
                
                stats_by_tipo[tipo_id]["total"] += 1
                
                if s["estado"] == "completado":
                    # Comparar fecha cierre vs fecha límite
                    if s["fecha_cierre"] and s["fecha_limite_sla"]:
                        if s["fecha_cierre"] <= s["fecha_limite_sla"]:
                            stats_by_tipo[tipo_id]["en_sla"] += 1
                        else:
                            stats_by_tipo[tipo_id]["vencidas"] += 1
                elif s["estado"] in ["abierto", "en_proceso", "observado"]:
                    stats_by_tipo[tipo_id]["pendientes_activos"] += 1
                    # Verificar si ya está vencido
                    if datetime.now().isoformat() > s["fecha_limite_sla"]:
                        stats_by_tipo[tipo_id]["vencidas"] += 1
            
            # Calcular porcentaje de cumplimiento
            result = []
            for stats in stats_by_tipo.values():
                cerradas = stats["en_sla"] + stats["vencidas"]
                if cerradas > 0:
                    stats["porcentaje_cumplimiento"] = round(
                        (stats["en_sla"] / cerradas) * 100, 2
                    )
                else:
                    stats["porcentaje_cumplimiento"] = 100.0
                result.append(stats)
            
            return {"data": result}
        
        params = {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
            "area_id": area_id,
        }
        return await self.get("/sla-stats", params=params)
    
    @cached(namespace="solicitudes", key_prefix="tat_stats")
    async def get_tat_stats(
        self,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene tiempo promedio de atención por tipo de trámite (HU1).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Solo solicitudes cerradas
            cerradas = [s for s in data if s["estado"] == "completado" and s["fecha_cierre"]]
            
            # Agrupar por tipo
            tat_by_tipo = {}
            for s in cerradas:
                tipo_id = s["tipo_tramite_id"]
                tipo_nombre = s["tipo_tramite_nombre"]
                
                if tipo_id not in tat_by_tipo:
                    tat_by_tipo[tipo_id] = {
                        "tipo_tramite_id": tipo_id,
                        "tipo_tramite_nombre": tipo_nombre,
                        "total_cerradas": 0,
                        "suma_dias": 0,
                    }
                
                tat_by_tipo[tipo_id]["total_cerradas"] += 1
                tat_by_tipo[tipo_id]["suma_dias"] += s["dias_transcurridos"]
            
            # Calcular promedios
            result = []
            for stats in tat_by_tipo.values():
                promedio_dias = stats["suma_dias"] / stats["total_cerradas"]
                result.append({
                    "tipo_tramite_id": stats["tipo_tramite_id"],
                    "tipo_tramite_nombre": stats["tipo_tramite_nombre"],
                    "total_cerradas": stats["total_cerradas"],
                    "tat_promedio_horas": round(promedio_dias * 24, 2),
                    "tat_promedio_dias": round(promedio_dias, 2),
                })
            
            # Ordenar de mayor a menor TAT
            result.sort(key=lambda x: x["tat_promedio_dias"], reverse=True)
            
            return {"data": result}
        
        params = {
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
        }
        return await self.get("/tat-stats", params=params)
    
    @cached(namespace="solicitudes", key_prefix="bottleneck")
    async def get_bottleneck_stats(
        self,
        dias_atras: int = 30,
    ) -> Dict[str, Any]:
        """
        Obtiene tiempo promedio por etapa del flujo (HU4).
        """
        if settings.USE_MOCK_DATA:
            # Datos mock de cuellos de botella
            return {
                "data": [
                    {"etapa": "inicio", "etapa_orden": 1, "promedio_horas": 12.0, "promedio_dias": 0.5, "total_solicitudes": 45},
                    {"etapa": "validacion", "etapa_orden": 2, "promedio_horas": 48.0, "promedio_dias": 2.0, "total_solicitudes": 42},
                    {"etapa": "revision", "etapa_orden": 3, "promedio_horas": 96.0, "promedio_dias": 4.0, "total_solicitudes": 38},
                    {"etapa": "aprobacion", "etapa_orden": 4, "promedio_horas": 72.0, "promedio_dias": 3.0, "total_solicitudes": 35},
                    {"etapa": "cierre", "etapa_orden": 5, "promedio_horas": 24.0, "promedio_dias": 1.0, "total_solicitudes": 30},
                ]
            }
        
        return await self.get("/bottleneck-stats", params={"dias_atras": dias_atras})
    
    @cached(namespace="solicitudes", key_prefix="criticas")
    async def get_criticas(
        self,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """
        Obtiene solicitudes más antiguas aún activas (HU7).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Filtrar activas
            activos = ["abierto", "en_proceso", "observado"]
            activas = [s for s in data if s["estado"] in activos]
            
            # Ordenar por antigüedad (mayor primero)
            activas.sort(key=lambda x: x["dias_transcurridos"], reverse=True)
            
            result = []
            for s in activas[:limit]:
                result.append({
                    "id": s["id"],
                    "tipo_tramite_nombre": s["tipo_tramite_nombre"],
                    "alumno_nombre": s["alumno"]["nombre_completo"],
                    "fecha_creacion": s["fecha_creacion"],
                    "dias_antiguedad": s["dias_transcurridos"],
                    "estado": s["estado"],
                    "responsable_nombre": s["responsable"]["nombre"],
                })
            
            return {"data": result}
        
        return await self.get("/criticas", params={"limit": limit})
    
    @cached(namespace="alertas", key_prefix="proximas_vencer")
    async def get_proximas_vencer(
        self,
        horas: int = 24,
    ) -> Dict[str, Any]:
        """
        Obtiene solicitudes con SLA próximo a vencer (HU12).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Filtrar activas próximas a vencer
            activos = ["abierto", "en_proceso", "observado"]
            now = datetime.now()
            limite = now + timedelta(hours=horas)
            
            proximas = []
            for s in data:
                if s["estado"] not in activos:
                    continue
                
                fecha_limite = datetime.fromisoformat(s["fecha_limite_sla"].replace("Z", "+00:00")).replace(tzinfo=None)
                if fecha_limite <= limite:
                    horas_restantes = max(0, (fecha_limite - now).total_seconds() / 3600)
                    proximas.append({
                        "id": s["id"],
                        "tipo_tramite_nombre": s["tipo_tramite_nombre"],
                        "alumno_nombre": s["alumno"]["nombre_completo"],
                        "fecha_limite_sla": s["fecha_limite_sla"],
                        "horas_restantes": round(horas_restantes, 1),
                        "estado": s["estado"],
                        "responsable_nombre": s["responsable"]["nombre"],
                    })
            
            # Ordenar por urgencia
            proximas.sort(key=lambda x: x["horas_restantes"])
            
            return {"data": proximas}
        
        return await self.get("/proximas-vencer", params={"horas": horas})
    
    @cached(namespace="tendencias", key_prefix="tendencia")
    async def get_tendencia(
        self,
        periodo: str = "6m",
        area_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene volumen histórico recibidas vs atendidas (HU8).
        Calcula datos reales desde las solicitudes mock.
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Filtrar por área si se especifica
            if area_id:
                data = [s for s in data if s["area_id"] == area_id]
            
            fecha_actual = datetime(2026, 3, 4)
            
            if periodo == "30d":
                # Últimos 30 días desglosado por semana
                weeks = []
                for w in range(4, 0, -1):
                    week_start = fecha_actual - timedelta(days=w * 7)
                    week_end = week_start + timedelta(days=6)
                    
                    recibidas = sum(
                        1 for s in data
                        if week_start <= datetime.fromisoformat(s["fecha_creacion"].replace("Z", "")) <= week_end
                    )
                    atendidas = sum(
                        1 for s in data
                        if s["fecha_cierre"] and week_start <= datetime.fromisoformat(s["fecha_cierre"].replace("Z", "")) <= week_end
                    )
                    
                    weeks.append({
                        "periodo_label": f"Sem {5-w} {week_start.strftime('%b')}",
                        "recibidas": recibidas,
                        "atendidas": atendidas,
                    })
                
                return {"periodo": periodo, "data": weeks}
            
            else:
                # Últimos 6 meses (o más para "1y", "2y")
                num_meses = 6
                if periodo == "1y":
                    num_meses = 12
                elif periodo == "2y":
                    num_meses = 24
                
                months = []
                meses_nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", 
                                "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
                
                for m in range(num_meses, 0, -1):
                    # Calcular mes
                    target_month = fecha_actual.month - m
                    target_year = fecha_actual.year
                    while target_month <= 0:
                        target_month += 12
                        target_year -= 1
                    
                    mes_label = f"{meses_nombres[target_month-1]} {target_year}"
                    
                    recibidas = sum(
                        1 for s in data
                        if datetime.fromisoformat(s["fecha_creacion"].replace("Z", "")).month == target_month
                        and datetime.fromisoformat(s["fecha_creacion"].replace("Z", "")).year == target_year
                    )
                    atendidas = sum(
                        1 for s in data
                        if s["fecha_cierre"]
                        and datetime.fromisoformat(s["fecha_cierre"].replace("Z", "")).month == target_month
                        and datetime.fromisoformat(s["fecha_cierre"].replace("Z", "")).year == target_year
                    )
                    
                    months.append({
                        "periodo_label": mes_label,
                        "recibidas": recibidas,
                        "atendidas": atendidas,
                    })
                
                return {"periodo": periodo, "data": months}
        
        params = {"periodo": periodo, "area_id": area_id}
        return await self.get("/tendencia", params=params)
    
    @cached(namespace="solicitudes", key_prefix="rendimiento")
    async def get_rendimiento_personal(
        self,
        area_id: Optional[int] = None,
        fecha_inicio: Optional[str] = None,
        fecha_fin: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Obtiene métricas por responsable (HU9).
        """
        if settings.USE_MOCK_DATA:
            data = self._get_mock_solicitudes()
            
            # Agrupar por responsable
            rendimiento = {}
            for s in data:
                resp_id = s["responsable"]["id"]
                resp_nombre = s["responsable"]["nombre"]
                
                if resp_id not in rendimiento:
                    rendimiento[resp_id] = {
                        "responsable_id": resp_id,
                        "responsable_nombre": resp_nombre,
                        "asignadas": 0,
                        "cerradas": 0,
                        "suma_dias": 0,
                    }
                
                rendimiento[resp_id]["asignadas"] += 1
                
                if s["estado"] == "completado":
                    rendimiento[resp_id]["cerradas"] += 1
                    rendimiento[resp_id]["suma_dias"] += s["dias_transcurridos"]
            
            result = []
            for r in rendimiento.values():
                promedio = r["suma_dias"] / r["cerradas"] if r["cerradas"] > 0 else 0
                result.append({
                    "responsable_id": r["responsable_id"],
                    "responsable_nombre": r["responsable_nombre"],
                    "asignadas": r["asignadas"],
                    "cerradas": r["cerradas"],
                    "promedio_dias_cierre": round(promedio, 1),
                })
            
            # Ordenar por cerradas desc
            result.sort(key=lambda x: x["cerradas"], reverse=True)
            
            return {"data": result}
        
        params = {
            "area_id": area_id,
            "fecha_inicio": fecha_inicio,
            "fecha_fin": fecha_fin,
        }
        return await self.get("/rendimiento-personal", params=params)


# Instancia global (singleton)
g3_client = G3SolicitudesClient()
