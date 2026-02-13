"""Smoke Test - Verificación básica del sistema"""
import sys
from pathlib import Path

# AGREGAR EL DIRECTORIO RAÍZ AL PATH
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_imports():
    """Test 1: Verificar imports"""
    print("🔍 Test 1: Verificando imports...")
    try:
        from app.schemas import KPISummary, SLAChartData
        from app.services import KPIService
        from app.repositories import DataRepository
        print("✅ Imports exitosos")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_schemas():
    """Test 2: Verificar schemas"""
    print("\n🔍 Test 2: Verificando schemas...")
    try:
        from app.schemas import KPISummary
        kpi = KPISummary(total=100, pendientes=30, en_sla=70)
        assert kpi.total == 100
        print("✅ Schemas funcionando")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_service():
    """Test 3: Verificar servicio"""
    print("\n🔍 Test 3: Verificando servicio...")
    try:
        from app.services import KPIService
        service = KPIService()
        data = service.get_summary()
        assert "total" in data
        print("✅ Servicio funcionando")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_fastapi():
    """Test 4: Verificar FastAPI"""
    print("\n🔍 Test 4: Verificando FastAPI...")
    try:
        from main import app
        assert app.title == "Módulo G8: Reportes y KPIs"
        print("✅ FastAPI configurado")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def run_tests():
    """Ejecutar todos los tests"""
    print("=" * 50)
    print("🧪 SMOKE TESTS - Módulo G8")
    print("=" * 50)
    
    tests = [test_imports, test_schemas, test_service, test_fastapi]
    results = [test() for test in tests]
    
    print("\n" + "=" * 50)
    passed = sum(results)
    print(f"✅ Tests pasados: {passed}/{len(results)}")
    print("=" * 50)
    
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(run_tests())