# tests/test_calculators.py
import pytest
from datetime import datetime
from app.utils.calculators import calculate_tat

def test_calculate_tat_standard_hours():
    # Lunes 9:00 a 11:00 -> 2 horas
    inicio = datetime(2026, 2, 16, 9, 0)
    fin = datetime(2026, 2, 16, 11, 0)
    assert calculate_tat(inicio, fin) == 2.0

def test_calculate_tat_cross_days():
    # Lunes 17:00 a Martes 09:00 -> 1h lunes + 1h martes = 2 horas
    inicio = datetime(2026, 2, 16, 17, 0)
    fin = datetime(2026, 2, 17, 9, 0)
    assert calculate_tat(inicio, fin) == 2.0

def test_calculate_tat_weekend_skip():
    # Viernes 17:00 a Lunes 09:00 -> 1h viernes + 1h lunes = 2 horas
    inicio = datetime(2026, 2, 20, 17, 0)
    fin = datetime(2026, 2, 23, 9, 0)
    assert calculate_tat(inicio, fin) == 2.0

def test_calculate_tat_out_of_hours():
    # Fuera de horario laboral
    inicio = datetime(2026, 2, 16, 18, 0)
    fin = datetime(2026, 2, 16, 20, 0)
    assert calculate_tat(inicio, fin) == 0.0

def test_calculate_tat_invalid_dates():
    # Fecha fin antes de inicio
    inicio = datetime(2026, 2, 16, 10, 0)
    fin = datetime(2026, 2, 16, 9, 0)
    assert calculate_tat(inicio, fin) == 0.0