"""
Validador de módulos MCP generados
"""
import os
from pathlib import Path
from typing import List, Tuple, Dict, Any
import yaml


class ModuleValidator:
    """Valida la estructura y contenido de un módulo MCP"""

    def __init__(self, module_path: str):
        self.module_path = Path(module_path)
        self.errors: List[str] = []

    def validate(self) -> Tuple[bool, List[str]]:
        """Valida el módulo MCP y devuelve (is_valid, errors)"""
        self.errors = []

        self._validate_structure()
        self._validate_required_files()
        self._validate_server_py()
        self._validate_module_yaml()

        return (len(self.errors) == 0, self.errors)

    def _validate_structure(self) -> None:
        """Valida la estructura de directorios"""
        if not self.module_path.exists():
            self.errors.append(f"El path del módulo no existe: {self.module_path}")
            return

        if not self.module_path.is_dir():
            self.errors.append(f"El path del módulo no es un directorio: {self.module_path}")

    def _validate_required_files(self) -> None:
        """Valida la existencia de archivos necesarios"""
        required_files = ['server.py', 'module.yaml']

        for filename in required_files:
            file_path = self.module_path / filename
            if not file_path.exists():
                self.errors.append(f"Archivo requerido faltante: {filename}")

    def _validate_server_py(self) -> None:
        """Valida el contenido de server.py"""
        server_file = self.module_path / 'server.py'

        if not server_file.exists():
            return

        try:
            with open(server_file, 'r', encoding='utf-8') as f:
                content = f.read()

            if 'from fastmcp import FastMCP' not in content and 'import fastmcp' not in content:
                self.errors.append("server.py debe importar FastMCP")

            if 'FastMCP(' not in content:
                self.errors.append("server.py debe crear una instancia de FastMCP")

        except Exception as e:
            self.errors.append(f"Error al leer server.py: {e}")

    def _validate_module_yaml(self) -> None:
        """Valida el contenido de module.yaml"""
        yaml_file = self.module_path / 'module.yaml'

        if not yaml_file.exists():
            return

        try:
            with open(yaml_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)

            if config is None:
                self.errors.append("module.yaml está vacío o no es un YAML válido")
                return

            required_fields = ['nombre', 'version']
            for field in required_fields:
                if field not in config:
                    self.errors.append(f"Campo requerido faltante en module.yaml: {field}")

            if 'nombre' in config and not config['nombre']:
                self.errors.append("module.yaml: el campo 'nombre' no puede estar vacío")

        except Exception as e:
            self.errors.append(f"Error al leer module.yaml: {e}")


if __name__ == "__main__":
    import sys
    validator = ModuleValidator(sys.argv[1] if len(sys.argv) > 1 else ".")
    is_valid, errors = validator.validate()
    if is_valid:
        print("✅ Módulo válido")
    else:
        print("❌ Errores:")
        for e in errors:
            print(f"  - {e}")