"""
MCP Generator - CLI para convertir proyectos en modulos MCP
"""
import click
from pathlib import Path
from typing import Optional
import sys

sys.path.insert(0, str(Path(__file__).parent))

from detector import ToolDetector
from generator import MCPGenerator
from validator import ModuleValidator


@click.group()
def cli():
    """Generador de modulos MCP - Expone proyectos Python como herramientas MCP"""
    pass


@cli.command()
@click.argument('project_path', type=click.Path(exists=True))
@click.option('--name', '-n', default=None, help='Nombre del modulo')
@click.option('--output', '-o', default=None, help='Directorio de salida')
@click.option('--include-private/--exclude-private', default=False, help='Incluir funciones privadas')
def convert(project_path: str, name: Optional[str], output: Optional[str], include_private: bool):
    """Convierte un proyecto Python en un modulo MCP compatible con FastMCP"""
    click.echo(f"[CONVERT] Convirtiendo {project_path} a modulo MCP...")

    project_path_obj = Path(project_path)
    detector = ToolDetector(str(project_path_obj))

    tools = detector.detect_tools(include_private=include_private)

    if not tools:
        click.echo("[WARN] No se detectaron herramientas.")
        return

    click.echo(f"[OK] Detectadas {len(tools)} herramientas")

    module_name = name or project_path_obj.name
    output_path = Path(output) if output else Path("./mcp_module")

    generator = MCPGenerator(module_name, str(project_path_obj), str(output_path))

    try:
        generator.generate(tools)
        click.echo(f"[OK] Modulo MCP generado en: {output_path}")

        validator = ModuleValidator(str(output_path))
        is_valid, errors = validator.validate()

        if is_valid:
            click.echo("[OK] Modulo MCP validado correctamente")
        else:
            click.echo("[ERROR] Errores en la validacion:")
            for error in errors:
                click.echo(f"   - {error}")

    except Exception as e:
        click.echo(f"[ERROR] Error durante la generacion: {e}", err=True)


@cli.command()
@click.argument('project_path', type=click.Path(exists=True))
@click.option('--include-private/--exclude-private', default=False, help='Incluir funciones privadas')
@click.option('--output', '-o', default=None, help='Guardar resultado en archivo JSON')
def detect(project_path: str, include_private: bool, output: Optional[str]):
    """Detecta herramientas (funciones y metodos) en un proyecto Python"""
    click.echo(f"[DETECT] Detectando herramientas en {project_path}...")

    project_path_obj = Path(project_path)
    detector = ToolDetector(str(project_path_obj))
    tools = detector.detect_tools(include_private=include_private)

    if not tools:
        click.echo("[INFO] No se detectaron herramientas")
        return

    click.echo(f"\n[INFO] Total de herramientas detectadas: {len(tools)}")
    click.echo("-" * 50)

    for i, tool in enumerate(tools, 1):
        click.echo(f"\n{i}. Funcion: {tool['name']}")
        click.echo(f"   Modulo: {tool['module']}")
        doc = tool['docstring'] or '(sin documentacion)'
        click.echo(f"   Documentacion: {doc}")
        click.echo(f"   Parametros: {len(tool['parameters'])}")
        for param_name, param_info in tool['parameters'].items():
            ptype = param_info.get('type', 'any')
            click.echo(f"      - {param_name}: {ptype}")

    if output:
        import json
        output_path = Path(output)
        with output_path.open('w', encoding='utf-8') as f:
            json.dump(tools, f, indent=2, ensure_ascii=False)
        click.echo(f"\n[OK] Resultados guardados en: {output}")


@cli.command()
@click.argument('module_path', type=click.Path(exists=True))
def validate(module_path: str):
    """Valida un modulo MCP generado"""
    click.echo(f"[VALIDATE] Validando modulo MCP: {module_path}...")

    validator = ModuleValidator(module_path)
    is_valid, errors = validator.validate()

    if is_valid:
        click.echo("[OK] Modulo MCP validado correctamente")
        click.echo("[INFO] El modulo es compatible con FastMCP y listo para usar")
    else:
        click.echo("[ERROR] Errores encontrados:")
        for error in errors:
            click.echo(f"   - {error}")
        raise click.Exit(1)


if __name__ == '__main__':
    cli()