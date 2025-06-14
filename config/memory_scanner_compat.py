"""
Camada de compatibilidade para manter a interface original do memory_scanner.py

Este arquivo mantém compatibilidade com código existente que usa a interface antiga,
redirecionando chamadas para o novo sistema modular.
"""

import warnings
from typing import Optional, Dict
from .memory_scanner_refactored import ModularMemoryScanner, run_modular_auto_detection

# Avisar sobre depreciação da interface antiga
warnings.warn(
    "O memory_scanner.py original foi refatorado. Use memory_scanner_refactored.py "
    "para aproveitar a nova arquitetura modular.",
    DeprecationWarning,
    stacklevel=2
)


class MemoryScanner:
    """
    Wrapper de compatibilidade para a classe MemoryScanner original.
    Redireciona chamadas para o ModularMemoryScanner.
    """
    
    def __init__(self, process_name: str = "PokeTibia.exe"):
        self._modular_scanner = ModularMemoryScanner(process_name)
    
    def connect(self) -> bool:
        """Conecta ao processo do jogo."""
        return self._modular_scanner.connect()
    
    def scan_memory_regions(self):
        """Escaneia regiões de memória."""
        return self._modular_scanner.scan_memory_regions()
    
    def find_coordinates_pattern(self, known_x: int, known_y: int, known_z: int) -> list:
        """Busca por padrão de coordenadas usando valores conhecidos."""
        result = self._modular_scanner.find_coordinates_with_known_values(known_x, known_y, known_z)
        if result:
            return [{
                'x_addr': result['x'],
                'y_addr': result['y'], 
                'z_addr': result['z'],
                'pattern': 'consecutive'
            }]
        return []
    
    def auto_detect(self) -> Optional[Dict[str, int]]:
        """Executa auto-detecção."""
        return self._modular_scanner.auto_detect_coordinates()
    
    def manual_coordinate_search(self) -> Optional[Dict[str, int]]:
        """Busca manual com double scan."""
        return self._modular_scanner.interactive_double_scan()
    
    def verify_addresses(self, x_addr: int, y_addr: int, z_addr: int) -> bool:
        """Verifica se endereços são válidos."""
        return self._modular_scanner.verify_addresses(x_addr, y_addr, z_addr)
    
    def cleanup(self):
        """Libera recursos."""
        self._modular_scanner.cleanup()


def run_auto_detection() -> bool:
    """
    Função de compatibilidade para run_auto_detection().
    Redireciona para a nova implementação modular.
    """
    return run_modular_auto_detection()


# Manter compatibilidade com imports diretos
if __name__ == "__main__":
    run_auto_detection()