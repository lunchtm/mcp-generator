"""
MCP Generator - Servidor MCP para The Architect
Expone herramientas para convertir proyectos a MCP
"""
from fastmcp import FastMCP
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from detector import ToolDetector
from generator import MCPGenerator
from validator import ModuleValidator

mcp = FastMCP("MCP-Generator")


@mcp.tool()
def mcpgen_detect(project_path: str, include_private: bool = False) -> str:
    """Detecta herramientas en un proyecto Python"""
    try:
        detector = ToolDetector(project_path)
        tools = detector.detect_tools(include_private=include_private)
        
        if not tools:
            return "[INFO] No se detectaron herramientas"
        
        result = f"[OK] Detectadas {len(tools)} herramientas:\n"
        for tool in tools:
            result += f"  - {tool['name']}: {tool.get('docstring', '')}\n"
        
        return result
    except Exception as e:
        return f"[ERROR] {str(e)}"


@mcp.tool()
def mcpgen_convert(project_path: str, module_name: str, output_path: str) -> str:
    """Convierte un proyecto Python a modulo MCP"""
    try:
        detector = ToolDetector(project_path)
        tools = detector.detect_tools()
        
        if not tools:
            return "[ERROR] No se detectaron herramientas"
        
        generator = MCPGenerator(module_name, project_path, output_path)
        generator.generate(tools)
        
        validator = ModuleValidator(output_path)
        is_valid, errors = validator.validate()
        
        if is_valid:
            return f"[OK] Modulo MCP generado en: {output_path}"
        else:
            return f"[WARN] Generado con errores: {errors}"
    except Exception as e:
        return f"[ERROR] {str(e)}"


@mcp.tool()
def mcpgen_validate(module_path: str) -> str:
    """Valida un modulo MCP generado"""
    try:
        validator = ModuleValidator(module_path)
        is_valid, errors = validator.validate()
        
        if is_valid:
            return "[OK] Modulo valido"
        else:
            return f"[ERROR] Errores: {errors}"
    except Exception as e:
        return f"[ERROR] {str(e)}"


if __name__ == "__main__":
    mcp.run()