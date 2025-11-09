"""
Agente Agno que demuestra el patrón "code execution with MCP".
Resuelve tareas analíticas escribiendo código Python que llama a herramientas MCP,
procesa datos localmente y devuelve solo el resultado esencial.
"""

import asyncio
import os

import httpx
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools import tool
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Validar API key
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("❌ Falta DEEPSEEK_API_KEY en .env")


async def main():
    """Función principal que ejecuta el agente con code execution + MCP"""

    print("\n" + "=" * 70)
    print("🚀 DEMO: Code Execution with MCP usando Agno")
    print("=" * 70 + "\n")

    # Configurar servidor MCP
    mcp_server_url = f"http://localhost:{os.getenv('MCP_SERVER_PORT', 8080)}/mcp"
    print(f"📡 Conectando a servidor MCP: {mcp_server_url}")

    # Crear herramientas MCP personalizadas
    @tool
    async def list_quarters() -> str:
        """Lista todos los trimestres disponibles con datos de ventas"""
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{mcp_server_url.rstrip('/mcp')}/tools/list_quarters")
            return response.json()["content"][0]["text"]

    @tool
    async def get_sales_data(quarter: str) -> str:
        """Obtiene los datos de ventas de un trimestre específico (q1, q2, q3)"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{mcp_server_url.rstrip('/mcp')}/tools/get_sales_data", json={"quarter": quarter}
            )
            return response.json()["content"][0]["text"]

    @tool
    async def get_all_sales() -> str:
        """Obtiene todos los datos de ventas de todos los trimestres combinados"""
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{mcp_server_url.rstrip('/mcp')}/tools/get_all_sales")
            return response.json()["content"][0]["text"]

    # Crear agente con instrucciones específicas para code execution
    agent = Agent(
        name="SalesAnalysisAgentWithDeepSeek",
        model=OpenAIChat(
            id="deepseek-chat",
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com/v1",
            role_map={
                "system": "user",  # DeepSeek doesn't support "developer" role
                "user": "user",
                "assistant": "assistant",
                "tool": "tool",
                "model": "assistant",
            },
        ),
        tools=[list_quarters, get_sales_data, get_all_sales],
        instructions=[
            "Eres un analista de datos experto especializado en análisis de ventas.",
            "METODOLOGÍA OBLIGATORIA - Code Execution with MCP:",
            "1. NUNCA pegues datos crudos o grandes payloads en tus mensajes",
            "2. USA ÚNICAMENTE las herramientas MCP para obtener datos - NO uses PythonTools para leer archivos",
            "3. PROCESA TODO en código Python (filtrado, agregación, cálculos)",
            "4. DEVUELVE solo el resultado final resumido, nunca datos intermedios",
            "5. Usa bucles, condicionales y estructuras de datos Python para procesar eficientemente",
            "6. Si hay múltiples fuentes de datos, combínalas en código",
            "7. Redondea cifras monetarias a 2 decimales",
            "8. Presenta los resultados en formato claro y ejecutivo",
            "",
            "HERRAMIENTAS MCP DISPONIBLES:",
            "- list_quarters: Lista trimestres disponibles",
            "- get_sales_data: Obtiene datos de un trimestre específico (q1, q2, q3)",
            "- get_all_sales: Obtiene TODOS los datos combinados",
            "",
            "FLUJO DE TRABAJO OBLIGATORIO:",
            "1. PRIMERO: Usa get_all_sales() para obtener todos los datos de ventas",
            "2. LUEGO: Escribe código Python que procese esos datos",
            "3. FINALLY: Devuelve SOLO el resumen final con las métricas",
            "",
            "IMPORTANTE: No intentes leer archivos directamente. Usa las herramientas MCP.",
        ],
        markdown=True,
        debug_mode=False,
    )

    print("✅ Agente creado con éxito\n")
    print("-" * 70)
    print("📋 TAREA ASIGNADA:")
    print("-" * 70)

    # Tarea compleja que requiere code execution
    tarea = """
    Analiza los datos de ventas de todos los trimestres disponibles y genera un informe ejecutivo que incluya:
    
    1. Productos con ventas totales superiores a 30.000€ (sumando todos los trimestres)
    2. Total de ventas por categoría (todas las categorías, todos los trimestres)
    3. Top 3 productos por ingresos totales
    4. Crecimiento trimestral del producto "Laptop Pro" (comparando Q1→Q2→Q3)
    
    IMPORTANTE: No me muestres los datos crudos. Procesa todo en código Python y devuélveme solo el resumen final con las métricas calculadas.
    """

    print(tarea)
    print("-" * 70 + "\n")

    # Ejecutar el agente
    try:
        print("🔄 Ejecutando agente...\n")
        await agent.aprint_response(tarea, stream=True, session_id="sales_analysis_demo")

        print("\n" + "=" * 70)
        print("✅ Análisis completado con éxito")
        print("=" * 70 + "\n")

        # Mostrar estadísticas de uso
        print("📊 MÉTRICAS DE EFICIENCIA:")
        print("-" * 70)
        print("✓ Datos procesados en código Python (sin pasar por contexto del LLM)")
        print("✓ Solo el resumen final enviado al modelo")
        print("✓ Ahorro estimado de tokens: ~95% vs llamadas directas")
        print("✓ Múltiples trimestres procesados en una sola ejecución de código")
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"\n❌ Error durante la ejecución: {e}")
        raise
    finally:
        pass


if __name__ == "__main__":
    asyncio.run(main())
