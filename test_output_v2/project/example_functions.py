"""
Funciones de ejemplo para demostrar el MCP Generator
"""

def do_process_data(input_data: str, format: str = "json") -> str:
    """Procesa datos y los formatea"""
    return f"Procesado: {input_data} en formato {format}"

def run_analysis(source: str, depth: int = 1) -> dict:
    """Ejecuta analisis de codigo fuente"""
    return {"files": 10, "functions": 50, "classes": 5}

def get_summary(data: str) -> str:
    """Obtiene un resumen de los datos"""
    return f"Resumen: {len(data)} caracteres"

def create_report(name: str, content: str) -> bool:
    """Crea un informe"""
    return True


if __name__ == "__main__":
    print("Funciones de ejemplo cargadas")