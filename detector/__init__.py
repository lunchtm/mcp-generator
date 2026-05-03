"""
Detector de herramientas en codigo fuente usando AST (v2 mejorado)
"""
import ast
from pathlib import Path
from typing import Dict, List, Any, Optional


class ToolDetector:
    """Detecta funciones que pueden ser herramientas MCP"""

    def __init__(self, project_path: str):
        self.project_path = project_path

    def detect_tools(self, include_private: bool = False, use_prefix_filter: bool = True) -> List[Dict[str, Any]]:
        """Detecta herramientas en el proyecto analizando el AST"""
        tools = []
        project_path_obj = Path(self.project_path)

        python_files = list(project_path_obj.rglob("*.py")) if project_path_obj.is_dir() else [project_path_obj]

        for py_file in python_files:
            if "__pycache__" in str(py_file):
                continue
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    source = f.read()

                tree = ast.parse(source, filename=str(py_file))

                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if self._is_top_level_function(node, tree):
                            tool_info = self._analyze_function(node, py_file, include_private, use_prefix_filter)
                            if tool_info:
                                tools.append(tool_info)

            except (SyntaxError, Exception):
                continue

        return tools

    def _is_top_level_function(self, node: ast.FunctionDef, tree: ast.Module) -> bool:
        """Verifica si una funcion esta a nivel superior, no dentro de una clase"""
        for child in ast.iter_child_nodes(tree):
            if isinstance(child, ast.ClassDef):
                for c in child.body:
                    if c is node:
                        return False
        return True

    def _analyze_function(self, node: ast.FunctionDef, file_path: Path, include_private: bool, use_prefix_filter: bool) -> Optional[Dict[str, Any]]:
        """Analiza una funcion y devuelve informacion para MCP"""
        func_name = node.name

        if node.args.args and node.args.args[0].arg in ('self', 'cls'):
            return None

        if not include_private and func_name.startswith('_'):
            return None

        if use_prefix_filter:
            valid_prefixes = ('do_', 'run_', 'get_', 'fetch_', 'calculate_', 'create_', 'update_', 'delete_', 'list_', 'process_', 'generate_', 'build_')
            if not any(func_name.startswith(prefix) for prefix in valid_prefixes):
                return None

        docstring = ast.get_docstring(node) or ""

        params = {}
        args_to_skip = 1 if node.args.args and node.args.args[0].arg in ('self', 'cls') else 0
        for arg in node.args.args[args_to_skip:]:
            param_info = self._analyze_parameter(arg, node)
            if param_info:
                params[arg.arg] = param_info

        decorators = []
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                decorators.append(decorator.id)
            elif isinstance(decorator, ast.Attribute):
                decorators.append(decorator.attr)

        return {
            'name': func_name,
            'module': str(file_path),
            'docstring': docstring,
            'parameters': params,
            'decorators': decorators,
            'is_async': isinstance(node, ast.AsyncFunctionDef)
        }

    def _analyze_parameter(self, arg: ast.arg, node: ast.FunctionDef) -> Optional[Dict[str, Any]]:
        """Analiza un parametro de funcion"""
        param = {'name': arg.arg}

        if arg.annotation:
            if isinstance(arg.annotation, ast.Name):
                param['type'] = arg.annotation.id
                if param['type'] in ('dict', 'list', 'tuple', 'set', 'Any', 'Optional', 'Callable'):
                    param['type'] = 'str'
            elif isinstance(arg.annotation, ast.Constant):
                param['type'] = str(arg.annotation.value)
            elif isinstance(arg.annotation, ast.Subscript):
                if hasattr(arg.annotation, 'value') and hasattr(arg.annotation.value, 'id'):
                    param['type'] = arg.annotation.value.id
                    if param['type'] in ('dict', 'list', 'tuple', 'set'):
                        param['type'] = 'str'
                else:
                    param['type'] = 'str'
        else:
            param['type'] = 'str'

        arg_index = None
        for i, a in enumerate(node.args.args):
            if a.arg == arg.arg:
                arg_index = i
                break

        if arg_index is not None:
            num_required_args = len(node.args.args) - len(node.args.defaults)
            if arg_index >= num_required_args:
                param['optional'] = True

        return param


if __name__ == "__main__":
    import sys
    detector = ToolDetector(sys.argv[1] if len(sys.argv) > 1 else ".")
    tools = detector.detect_tools()
    print(f"Encontradas {len(tools)} herramientas")
    for tool in tools:
        print(f"  - {tool['name']}")