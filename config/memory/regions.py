"""
Gerenciamento de regiões de memória para scanning.
"""

import platform
import ctypes
from typing import List, Optional
from utils.unified_logging import get_logger

logger = get_logger(__name__)

# Verificar se estamos no Windows
IS_WINDOWS = platform.system() == "Windows"

# Constantes Windows
if IS_WINDOWS:
    MEM_COMMIT = 0x1000
    PAGE_READWRITE = 0x04


class MemoryRegion:
    """Representa uma região de memória."""
    
    def __init__(self, base_address: int, size: int, protection: int):
        self.base_address = base_address
        self.size = size
        self.protection = protection
        self.data = None
        
    def read_data(self, handle: int) -> bool:
        """
        Lê os dados da região de memória.
        
        Args:
            handle: Handle do processo
            
        Returns:
            True se leitura foi bem-sucedida, False caso contrário
        """
        if not IS_WINDOWS:
            logger.error("Memory scanning só funciona no Windows")
            return False
            
        kernel32 = ctypes.windll.kernel32
        buffer = ctypes.create_string_buffer(self.size)
        bytes_read = ctypes.c_size_t()
        
        success = kernel32.ReadProcessMemory(
            handle,
            ctypes.c_void_p(self.base_address),
            buffer,
            self.size,
            ctypes.byref(bytes_read)
        )
        
        if success:
            self.data = buffer.raw
            return True
        return False
    
    def __repr__(self):
        return f"MemoryRegion(base=0x{self.base_address:X}, size={self.size}, protection=0x{self.protection:X})"


class MemoryRegionManager:
    """Gerencia o scanning e filtro de regiões de memória."""
    
    def __init__(self):
        self.regions: List[MemoryRegion] = []
    
    def scan_regions(self, handle: int) -> List[MemoryRegion]:
        """
        Escaneia todas as regiões de memória acessíveis do processo.
        
        Args:
            handle: Handle do processo
            
        Returns:
            Lista de regiões de memória válidas
        """
        if not IS_WINDOWS:
            logger.error("Memory scanning só funciona no Windows")
            return []
            
        self.regions = []
        
        # Estrutura MEMORY_BASIC_INFORMATION
        class MEMORY_BASIC_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("BaseAddress", ctypes.c_void_p),
                ("AllocationBase", ctypes.c_void_p),
                ("AllocationProtect", ctypes.c_ulong),
                ("RegionSize", ctypes.c_size_t),
                ("State", ctypes.c_ulong),
                ("Protect", ctypes.c_ulong),
                ("Type", ctypes.c_ulong),
            ]
        
        kernel32 = ctypes.windll.kernel32
        mbi = MEMORY_BASIC_INFORMATION()
        address = 0
        
        while address < 0x7FFFFFFF:  # Espaço de endereço do usuário
            length = kernel32.VirtualQueryEx(
                handle,
                ctypes.c_void_p(address),
                ctypes.byref(mbi),
                ctypes.sizeof(mbi)
            )
            
            if length == 0:
                break
            
            # Filtrar apenas regiões committadas e legíveis
            if (mbi.State == MEM_COMMIT and 
                mbi.Protect & PAGE_READWRITE and 
                mbi.RegionSize > 0):
                
                region = MemoryRegion(
                    base_address=address,
                    size=min(mbi.RegionSize, 0x100000),  # Máximo 1MB por região
                    protection=mbi.Protect
                )
                self.regions.append(region)
            
            address += mbi.RegionSize
        
        logger.info(f"Encontradas {len(self.regions)} regiões de memória válidas")
        return self.regions
    
    def filter_by_size(self, min_size: int = 1024, max_size: int = 0x100000) -> List[MemoryRegion]:
        """Filtra regiões por tamanho."""
        return [r for r in self.regions if min_size <= r.size <= max_size]
    
    def get_readable_regions(self) -> List[MemoryRegion]:
        """Retorna apenas regiões que conseguiram ser lidas."""
        return [r for r in self.regions if r.data is not None]
    
    def clear(self):
        """Limpa todas as regiões carregadas."""
        self.regions.clear()


def scan_memory_regions(process_handle: int) -> List[MemoryRegion]:
    """
    Função de conveniência para escanear regiões de memória.
    
    Args:
        process_handle: Handle do processo
        
    Returns:
        Lista de regiões de memória
    """
    manager = MemoryRegionManager()
    regions = manager.scan_regions(process_handle)
    
    # Ler dados das regiões
    for region in regions:
        try:
            region.read_data(process_handle)
        except Exception as e:
            logger.debug(f"Falha ao ler região 0x{region.base_address:X}: {e}")
    
    return regions