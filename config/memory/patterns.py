"""
Pattern matching para coordenadas em memória.
"""

import struct
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from utils.unified_logging import get_logger
from .regions import MemoryRegion

logger = get_logger(__name__)


class CoordinatePattern:
    """Representa um padrão de coordenadas encontrado."""
    
    def __init__(self, x_addr: int, y_addr: int, z_addr: int, pattern_type: str = "unknown"):
        self.x_addr = x_addr
        self.y_addr = y_addr
        self.z_addr = z_addr
        self.pattern_type = pattern_type
        
    def to_dict(self) -> Dict:
        return {
            'x_addr': self.x_addr,
            'y_addr': self.y_addr,
            'z_addr': self.z_addr,
            'pattern': self.pattern_type
        }
    
    def __repr__(self):
        return f"CoordinatePattern(X=0x{self.x_addr:X}, Y=0x{self.y_addr:X}, Z=0x{self.z_addr:X}, type={self.pattern_type})"


class PatternMatcher:
    """
    Responsável por encontrar padrões de coordenadas na memória.
    """
    
    def __init__(self):
        self.found_patterns: List[CoordinatePattern] = []
    
    def find_consecutive_pattern(self, regions: List[MemoryRegion], known_x: int, known_y: int, known_z: int) -> List[CoordinatePattern]:
        """
        Busca por padrão consecutivo XYZ na memória.
        
        Args:
            regions: Lista de regiões de memória para buscar
            known_x, known_y, known_z: Valores conhecidos das coordenadas
            
        Returns:
            Lista de padrões encontrados
        """
        patterns = []
        
        logger.info(f"Procurando padrão consecutivo: X={known_x}, Y={known_y}, Z={known_z}")
        
        for region in regions:
            if not region.data:
                continue
            
            # Procurar por padrão XYZ (12 bytes consecutivos)
            for i in range(0, len(region.data) - 12, 4):  # Alinhamento de 4 bytes
                try:
                    # Ler como 3 inteiros de 32 bits little-endian
                    x = struct.unpack('<i', region.data[i:i+4])[0]
                    y = struct.unpack('<i', region.data[i+4:i+8])[0]
                    z = struct.unpack('<i', region.data[i+8:i+12])[0]
                    
                    # Verificar se corresponde aos valores conhecidos
                    if x == known_x and y == known_y and z == known_z:
                        address = region.base_address + i
                        pattern = CoordinatePattern(
                            x_addr=address,
                            y_addr=address + 4,
                            z_addr=address + 8,
                            pattern_type='consecutive'
                        )
                        patterns.append(pattern)
                        logger.info(f"Padrão consecutivo encontrado em 0x{address:X}")
                
                except (struct.error, ValueError):
                    continue
        
        self.found_patterns.extend(patterns)
        return patterns
    
    def find_scattered_pattern(self, regions: List[MemoryRegion], known_x: int, known_y: int, known_z: int) -> List[CoordinatePattern]:
        """
        Busca por coordenadas espalhadas na memória (não consecutivas).
        
        Args:
            regions: Lista de regiões de memória para buscar
            known_x, known_y, known_z: Valores conhecidos das coordenadas
            
        Returns:
            Lista de padrões encontrados
        """
        patterns = []
        value_locations = defaultdict(list)
        
        logger.info(f"Procurando padrão espalhado: X={known_x}, Y={known_y}, Z={known_z}")
        
        # Fase 1: Encontrar todas as ocorrências de cada valor
        for region in regions:
            if not region.data:
                continue
                
            for i in range(0, len(region.data) - 4, 4):
                try:
                    value = struct.unpack('<i', region.data[i:i+4])[0]
                    address = region.base_address + i
                    
                    if value == known_x:
                        value_locations['x'].append(address)
                    elif value == known_y:
                        value_locations['y'].append(address)
                    elif value == known_z:
                        value_locations['z'].append(address)
                        
                except (struct.error, ValueError):
                    continue
        
        # Fase 2: Combinar endereços próximos
        for x_addr in value_locations['x']:
            for y_addr in value_locations['y']:
                for z_addr in value_locations['z']:
                    # Verificar se estão relativamente próximos (dentro de 256 bytes)
                    if (abs(x_addr - y_addr) <= 256 and 
                        abs(y_addr - z_addr) <= 256 and 
                        abs(x_addr - z_addr) <= 256):
                        
                        pattern = CoordinatePattern(
                            x_addr=x_addr,
                            y_addr=y_addr,
                            z_addr=z_addr,
                            pattern_type='scattered'
                        )
                        patterns.append(pattern)
                        logger.info(f"Padrão espalhado encontrado: X=0x{x_addr:X}, Y=0x{y_addr:X}, Z=0x{z_addr:X}")
        
        self.found_patterns.extend(patterns)
        return patterns
    
    def find_value_occurrences(self, regions: List[MemoryRegion], target_values: List[int]) -> Dict[int, List[int]]:
        """
        Encontra todas as ocorrências de valores específicos na memória.
        
        Args:
            regions: Lista de regiões de memória
            target_values: Lista de valores para procurar
            
        Returns:
            Dicionário com valor -> lista de endereços
        """
        occurrences = defaultdict(list)
        
        for region in regions:
            if not region.data:
                continue
                
            for i in range(0, len(region.data) - 4, 4):
                try:
                    value = struct.unpack('<i', region.data[i:i+4])[0]
                    
                    if value in target_values:
                        address = region.base_address + i
                        occurrences[value].append(address)
                        
                except (struct.error, ValueError):
                    continue
        
        return dict(occurrences)
    
    def analyze_pattern_signatures(self, patterns: List[CoordinatePattern]) -> Dict:
        """
        Analisa assinaturas dos padrões encontrados para melhorar detecção futura.
        
        Args:
            patterns: Lista de padrões para analisar
            
        Returns:
            Dicionário com informações da análise
        """
        if not patterns:
            return {}
        
        analysis = {
            'total_patterns': len(patterns),
            'pattern_types': defaultdict(int),
            'address_ranges': [],
            'common_offsets': defaultdict(int)
        }
        
        for pattern in patterns:
            analysis['pattern_types'][pattern.pattern_type] += 1
            analysis['address_ranges'].append({
                'start': min(pattern.x_addr, pattern.y_addr, pattern.z_addr),
                'end': max(pattern.x_addr, pattern.y_addr, pattern.z_addr)
            })
            
            # Analisar offsets entre coordenadas
            xy_offset = pattern.y_addr - pattern.x_addr
            xz_offset = pattern.z_addr - pattern.x_addr
            yz_offset = pattern.z_addr - pattern.y_addr
            
            analysis['common_offsets'][f'XY:{xy_offset}'] += 1
            analysis['common_offsets'][f'XZ:{xz_offset}'] += 1
            analysis['common_offsets'][f'YZ:{yz_offset}'] += 1
        
        return dict(analysis)
    
    def clear_patterns(self):
        """Limpa padrões encontrados."""
        self.found_patterns.clear()
    
    def get_best_patterns(self, limit: int = 5) -> List[CoordinatePattern]:
        """
        Retorna os melhores padrões encontrados.
        
        Args:
            limit: Número máximo de padrões para retornar
            
        Returns:
            Lista dos melhores padrões
        """
        # Priorizar padrões consecutivos
        consecutive = [p for p in self.found_patterns if p.pattern_type == 'consecutive']
        scattered = [p for p in self.found_patterns if p.pattern_type == 'scattered']
        
        # Retornar consecutivos primeiro, depois espalhados
        best = consecutive[:limit]
        if len(best) < limit:
            best.extend(scattered[:limit - len(best)])
        
        return best