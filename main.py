from fastapi import FastAPI
from app.controllers import router

app = FastAPI(
    title="Módulo G8: Reportes y KPIs",
    version="1.0.0"
)

# Registrar endpoints
app.include_router(router)

@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "operational",
        "module": "G8 - Reportes y KPIs",
        "version": "1.0.0",
        "tag": "v1-avance"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)  # ← CAMBIAR AQUÍ