from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Datos de incidencias (Hardcoded)
INCIDENCIAS = [
    {"id": 1, "timestamp": "2023-11-01 10:00", "categoria": "hardware", "gravedad": 5, "descripcion": "Fallo servidor principal", "estado": "abierta"},
    {"id": 2, "timestamp": "2023-11-02 11:30", "categoria": "software", "gravedad": 3, "descripcion": "Bug en login", "estado": "resuelta"},
    {"id": 3, "timestamp": "2023-11-03 09:15", "categoria": "red", "gravedad": 4, "descripcion": "Corte de fibra", "estado": "resuelta"},
    {"id": 4, "timestamp": "2023-11-04 14:20", "categoria": "hardware", "gravedad": 2, "descripcion": "Teclado roto", "estado": "abierta"},
    {"id": 5, "timestamp": "2023-11-05 16:45", "categoria": "software", "gravedad": 1, "descripcion": "Error tipográfico", "estado": "resuelta"},
    {"id": 6, "timestamp": "2023-11-06 08:30", "categoria": "red", "gravedad": 3, "descripcion": "Latencia alta", "estado": "abierta"},
    {"id": 7, "timestamp": "2023-11-07 10:10", "categoria": "hardware", "gravedad": 4, "descripcion": "Disco duro lleno", "estado": "resuelta"},
    {"id": 8, "timestamp": "2023-11-08 12:00", "categoria": "software", "gravedad": 5, "descripcion": "Caída base de datos", "estado": "abierta"},
]

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "base.html",
        {
            "request": request, # Asegurar que request se pasa tambien aqui por si base.html lo usa
            "contenido": "<p>Ve a <a href='/informe'>/informe</a> para ver el reporte de incidencias.</p>",
            "titulo": "Inicio"
        },
    )

@app.get("/informe", response_class=HTMLResponse)
async def informe(
    request: Request,
    categoria: Optional[str] = Query(None, description="Filtrar por categoría (hardware, software, red)"),
    min_gravedad: int = Query(1, ge=1, le=5, description="Filtrar por gravedad mínima (1-5)")
):
    # Filtrado
    filtradas = []
    for inc in INCIDENCIAS:
        if categoria and inc["categoria"].lower() != categoria.lower():
            continue
        if inc["gravedad"] < min_gravedad:
            continue
        filtradas.append(inc)

    # Resumen
    total = len(filtradas)
    resueltas = sum(1 for i in filtradas if i["estado"] == "resuelta")
    porcentaje = (resueltas / total * 100) if total > 0 else 0

    resumen_data = {
        "total": total,
        "resueltas": resueltas,
        "porcentaje_resueltas": round(porcentaje, 1)
    }

    # Datos para Gráfico 1: Por Categoría (Pie/Doughnut)
    cat_counts = {}
    for i in filtradas:
        c = i["categoria"]
        cat_counts[c] = cat_counts.get(c, 0) + 1
    
    # Datos para Gráfico 2: Por Gravedad (Bar) - MODIFICACIÓN
    sev_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for i in filtradas:
        g = i["gravedad"]
        if g in sev_counts:
            sev_counts[g] += 1

    return templates.TemplateResponse(
        "informe.html",
        {
            "request": request,
            "incidencias": filtradas,
            "resumen": resumen_data,
            "filters": {"categoria": categoria, "min_gravedad": min_gravedad},
            "chart_data": {
                "cat_labels": list(cat_counts.keys()),
                "cat_values": list(cat_counts.values()),
                "sev_labels": list(sev_counts.keys()),
                "sev_values": list(sev_counts.values())
            }
        },
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
