#!/bin/bash

echo "🔧 Configurando entorno..."

# Comprobar si el entorno virtual ya existe, y crearlo si no
if [ ! -d ".venv" ]; then
    echo "Creando entorno virtual..."
    uv venv
fi

# Instalar dependencias
uv pip install -e .

# Iniciar servidor MCP en background
echo "🚀 Iniciando servidor MCP..."
uv run python -m mcp_code_execution_demo.mcp_server &
MCP_PID=$!

# Esperar a que el servidor esté listo
echo "⏳ Esperando a que el servidor MCP esté listo..."
sleep 3

# Verificar que el servidor está activo
if curl -s http://localhost:8080/health > /dev/null; then
    echo "✅ Servidor MCP listo"
else
    echo "❌ Error: El servidor MCP no responde"
    kill $MCP_PID 2>/dev/null
    exit 1
fi

# Ejecutar el agente
echo ""
echo "🤖 Ejecutando agente con code execution + MCP..."
echo ""
uv run python -m mcp_code_execution_demo.agent

# Cleanup
echo ""
echo "🧹 Limpiando..."
kill $MCP_PID 2>/dev/null

echo "✅ Demo completada"
