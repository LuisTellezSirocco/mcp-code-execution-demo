"""
Servidor MCP minimalista que expone datos de ventas como herramientas.
Simula un sistema de gestión de ventas con múltiples trimestres.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Sales MCP Server")

DATA_DIR = Path(__file__).parent / "data"

# Definición de herramientas MCP
TOOLS = [
    {
        "name": "list_quarters",
        "description": "Lista todos los trimestres disponibles con datos de ventas",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_sales_data",
        "description": "Obtiene los datos de ventas de un trimestre específico (q1, q2, q3)",
        "inputSchema": {
            "type": "object",
            "properties": {
                "quarter": {
                    "type": "string",
                    "description": "El trimestre a consultar: q1, q2 o q3",
                    "enum": ["q1", "q2", "q3"],
                }
            },
            "required": ["quarter"],
        },
    },
    {
        "name": "get_all_sales",
        "description": "Obtiene todos los datos de ventas de todos los trimestres combinados",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
]


def list_quarters() -> List[str]:
    """Lista los trimestres disponibles"""
    return ["q1", "q2", "q3"]


def get_sales_data(quarter: str) -> List[Dict[str, Any]]:
    """Lee datos de ventas de un trimestre específico"""
    file_path = DATA_DIR / f"ventas_{quarter}.json"
    if not file_path.exists():
        raise ValueError(f"No hay datos para el trimestre {quarter}")

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_all_sales() -> Dict[str, List[Dict[str, Any]]]:
    """Obtiene todos los datos de ventas"""
    all_data = {}
    for quarter in ["q1", "q2", "q3"]:
        all_data[quarter] = get_sales_data(quarter)
    return all_data


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """Endpoint principal MCP compatible con streamable-http"""
    body = await request.json()
    method = body.get("method")

    # Descubrimiento de herramientas
    if method == "tools/list":
        return JSONResponse({"tools": TOOLS})

    # Ejecución de herramientas
    elif method == "tools/call":
        tool_name = body.get("params", {}).get("name")
        arguments = body.get("params", {}).get("arguments", {})

        try:
            if tool_name == "list_quarters":
                result = list_quarters()
            elif tool_name == "get_sales_data":
                quarter = arguments.get("quarter")
                result = get_sales_data(quarter)
            elif tool_name == "get_all_sales":
                result = get_all_sales()
            else:
                return JSONResponse(
                    {"error": f"Herramienta desconocida: {tool_name}"}, status_code=400
                )

            return JSONResponse(
                {
                    "content": [
                        {"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}
                    ]
                }
            )

        except Exception as e:
            return JSONResponse({"error": str(e)}, status_code=500)

    return JSONResponse({"error": "Método no soportado"}, status_code=400)


@app.post("/tools/list_quarters")
async def tool_list_quarters():
    """Endpoint REST para list_quarters"""
    result = list_quarters()
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]}


@app.post("/tools/get_sales_data")
async def tool_get_sales_data(request: Request):
    """Endpoint REST para get_sales_data"""
    body = await request.json()
    quarter = body.get("quarter")
    result = get_sales_data(quarter)
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]}


@app.post("/tools/get_all_sales")
async def tool_get_all_sales():
    """Endpoint REST para get_all_sales"""
    result = get_all_sales()
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "tools": len(TOOLS)}


if __name__ == "__main__":
    # Crear directorio de datos si no existe
    DATA_DIR.mkdir(exist_ok=True)

    port = int(os.getenv("MCP_SERVER_PORT", 8080))
    print(f"\n🚀 Sales MCP Server iniciado en http://localhost:{port}")
    print(f"📊 Herramientas disponibles: {len(TOOLS)}")
    print(f"📁 Datos en: {DATA_DIR}\n")

    uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
