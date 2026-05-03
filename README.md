# MCP Generator

Generador de módulos MCP que convierte proyectos Python en módulos MCP compatibles con FastMCP.

## Uso

```bash
# Detectar herramientas
python cli.py detect ./mi-proyecto

# Convertir a MCP
python cli.py detect ./mi-proyecto --output modulo_mcp
python cli.py convert ./mi-proyecto --name "Mi-Modulo" --output ./modulo_mcp

# Validar
python cli.py validate ./modulo_mcp
```

## Estructura

- `cli.py` - CLI principal
- `detector/` - Detecta funciones en código Python usando AST
- `generator/` - Genera server.py y module.yaml
- `validador/` - Valida el módulo generado

## Install

```bash
pip install click pyyaml
```

## Ejemplo

```bash
python cli.py detect ./mi-proyecto --include-private
```