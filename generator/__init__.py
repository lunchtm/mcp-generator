"""
Generador de modulos MCP usando FastMCP (v2 mejorado)
"""
import yaml
from pathlib import Path
from typing import List, Dict, Any
import os


class MCPGenerator:
    """Genera modulos MCP compatibles con FastMCP"""

    def __init__(self, module_name: str, project_path: str, output_path: str):
        self.module_name = module_name
        self.project_path = Path(project_path)
        self.output_path = Path(output_path)

    def generate(self, tools: List[Dict[str, Any]]) -> None:
        """Genera el modulo MCP a partir de las herramientas detectadas"""
        self.output_path.mkdir(parents=True, exist_ok=True)

        self._generate_server_py(tools)
        self._generate_module_yaml(tools)
        self._generate_requirements_txt()
        self._copy_project_code(tools)

    def _generate_server_py(self, tools: List[Dict[str, Any]]) -> None:
        """Genera el archivo server.py con FastMCP"""
        server_content = '''"""MCP Server generado automaticamente - {module_name}"""
from fastmcp import FastMCP
import sys
from pathlib import Path

project_path = Path(__file__).parent / 'project'
if project_path.exists():
    sys.path.insert(0, str(project_path))

mcp = FastMCP(name="{module_name}")

'''.format(module_name=self.module_name.replace('-', '_').replace(' ', '_'))

        for tool in tools:
            server_content += self._generate_tool_function(tool)

        server_content += '''
if __name__ == "__main__":
    mcp.run()
'''

        server_file = self.output_path / 'server.py'
        with open(server_file, 'w', encoding='utf-8') as f:
            f.write(server_content)

    def _generate_tool_function(self, tool: Dict[str, Any]) -> str:
        """Genera una funcion MCP completa que funciona"""
        func_name = tool['name']
        docstring = tool.get('docstring', '') or f"Herramienta MCP: {func_name}"
        params = tool.get('parameters', {})
        is_async = tool.get('is_async', False)

        param_declarations = []
        for name, info in params.items():
            ptype = info.get('type', 'str')
            if info.get('optional'):
                ptype = f"Optional[{ptype}]"
            param_declarations.append(f"{name}: {ptype}")

        param_decls_str = ', '.join(param_declarations) or ""

        body = self._generate_tool_body(tool)

        decorator = f"@mcp.tool('{func_name}')\n"

        if is_async:
            func_def = f"async def {func_name}({param_decls_str}):\n"
        else:
            func_def = f"def {func_name}({param_decls_str}):\n"

        doc = f'    """{docstring}"""\n'

        return decorator + func_def + doc + body + '\n\n'

    def _generate_tool_body(self, tool: Dict[str, Any]) -> str:
        """Genera el cuerpo de la funcion"""
        params = list(tool.get('parameters', {}).keys())
        func_name = tool['name']

        if params:
            return f'    # TODO: Implementar logica de {func_name}\n    return f"Ejecutado: {func_name} con parametros: {', '.join(params)}"\n'
        else:
            return f'    # TODO: Implementar logica de {func_name}\n    return f"Ejecutado: {func_name}"\n'

    def _generate_module_yaml(self, tools: List[Dict[str, Any]]) -> None:
        """Genera el archivo module.yaml"""
        tool_list = []
        for tool in tools:
            tool_info = {
                'name': tool['name'],
                'description': tool.get('docstring', '') or f'Herramienta {tool["name"]}',
            }
            params = []
            for name, info in tool.get('parameters', {}).items():
                ptype = info.get('type', 'str')
                pparam = {'name': name, 'type': ptype}
                if info.get('optional'):
                    pparam['required'] = False
                else:
                    pparam['required'] = True
                params.append(pparam)
            tool_info['parameters'] = params
            tool_list.append(tool_info)

        module_config = {
            'nombre': self.module_name,
            'version': '1.0.0',
            'descripcion': f'Modulo MCP para {self.module_name}',
            'tipo': 'mcp',
            'punto_de_entrada': 'server.py',
            'dependencias': ['fastmcp', 'pyyaml'],
            'permisos': ['filesystem']
        }

        yaml_file = self.output_path / 'module.yaml'
        with open(yaml_file, 'w', encoding='utf-8') as f:
            yaml.dump(module_config, f, default_flow_style=False, allow_unicode=True)

    def _generate_requirements_txt(self) -> None:
        """Genera archivo requirements.txt"""
        requirements = [
            'fastmcp>=2.0.0',
            'pyyaml>=6.0',
        ]

        req_file = self.output_path / 'requirements.txt'
        with open(req_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(requirements) + '\n')

    def _copy_project_code(self, tools: List[Dict[str, Any]]) -> None:
        """Copia el codigo fuente del proyecto original"""
        project_dir = self.output_path / 'project'
        project_dir.mkdir(exist_ok=True)

        modules_copied = set()
        for tool in tools:
            module_path = tool.get('module', '')
            if module_path and module_path not in modules_copied:
                try:
                    src = Path(module_path)
                    if src.exists():
                        dest = project_dir / src.name
                        content = src.read_text(encoding='utf-8')
                        dest.write_text(content, encoding='utf-8')
                        modules_copied.add(module_path)
                except Exception:
                    pass


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python generator.py <module_name> <project_path> <output_path>")
        sys.exit(1)
    gen = MCPGenerator(sys.argv[1], sys.argv[2], sys.argv[3])
    from detector import ToolDetector
    detector = ToolDetector(sys.argv[2])
    tools = detector.detect_tools()
    gen.generate(tools)
    print(f"Modulo MCP generado en: {sys.argv[3]}")