"""
Algoritmos heurísticos para encontrar coordenadas sem valores conhecidos.
"""

import struct
import time
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from utils.unified_logging import get_logger
from .regions import MemoryRegion
from .patterns import CoordinatePattern

logger = get_logger(__name__)


class CoordinateRange:
    """Define ranges válidos para coordenadas."""
    
    # Ranges típicos para jogos MMO/Tibia
    X_MIN, X_MAX = 0, 65535
    Y_MIN, Y_MAX = 0, 65535
    Z_MIN, Z_MAX = 0, 20  # Andares típicos
    
    # Ranges mais restritivos para área inicial
    INITIAL_X_MIN, INITIAL_X_MAX = 0, 10000
    INITIAL_Y_MIN, INITIAL_Y_MAX = 0, 10000


class HeuristicCoordinateFinder:
    """
    Usa algoritmos heurísticos para encontrar coordenadas sem valores conhecidos.
    """
    
    def __init__(self):
        self.coordinate_ranges = CoordinateRange()
        self.found_candidates: List[CoordinatePattern] = []
    
    def find_coordinate_groups(self, regions: List[MemoryRegion]) -> List[CoordinatePattern]:
        """
        Busca heurística por coordenadas agrupando valores próximos.
        
        Args:
            regions: Lista de regiões de memória para analisar
            
        Returns:
            Lista de padrões candidatos encontrados
        """
        candidates = []
        coord_groups = defaultdict(list)
        
        logger.info("Executando busca heurística por coordenadas...")
        
        # Fase 1: Coletar todos os valores que parecem coordenadas
        for region in regions:
            if not region.data:
                continue
            
            self._collect_coordinate_candidates(region, coord_groups)
        
        logger.info(f"Coletados {len(coord_groups['xy'])} candidatos XY e {len(coord_groups['z'])} candidatos Z")
        
        # Fase 2: Procurar por grupos de 3 valores próximos
        candidates = self._find_grouped_coordinates(coord_groups)
        
        logger.info(f"Encontrados {len(candidates)} candidatos heurísticos")
        self.found_candidates.extend(candidates)
        return candidates
    
    def _collect_coordinate_candidates(self, region: MemoryRegion, coord_groups: Dict):
        """Coleta valores que podem ser coordenadas de uma região."""
        for i in range(0, len(region.data) - 4, 4):
            try:
                value = struct.unpack('<i', region.data[i:i+4])[0]
                address = region.base_address + i
                
                # Classificar por tipo de coordenada baseado no range
                if self._is_xy_candidate(value):
                    coord_groups['xy'].append((address, value))
                elif self._is_z_candidate(value):
                    coord_groups['z'].append((address, value))
                    
            except (struct.error, ValueError):
                continue
    
    def _is_xy_candidate(self, value: int) -> bool:
        """Verifica se um valor pode ser uma coordenada X ou Y."""
        return (self.coordinate_ranges.INITIAL_X_MIN <= value <= self.coordinate_ranges.INITIAL_X_MAX)
    
    def _is_z_candidate(self, value: int) -> bool:
        """Verifica se um valor pode ser uma coordenada Z."""
        return (self.coordinate_ranges.Z_MIN <= value <= self.coordinate_ranges.Z_MAX)
    
    def _find_grouped_coordinates(self, coord_groups: Dict) -> List[CoordinatePattern]:
        """Encontra grupos de coordenadas próximas na memória."""
        candidates = []
        
        # Procurar por grupos de 3 valores próximos
        for xy1_addr, xy1_val in coord_groups['xy']:
            for xy2_addr, xy2_val in coord_groups['xy']:
                if xy1_addr < xy2_addr <= xy1_addr + 8:  # XY próximos (4-8 bytes)
                    for z_addr, z_val in coord_groups['z']:
                        if xy2_addr < z_addr <= xy2_addr + 8:  # Z próximo ao Y
                            # Validar se faz sentido como coordenadas
                            if self._validate_coordinate_triple(xy1_val, xy2_val, z_val):
                                pattern = CoordinatePattern(
                                    x_addr=xy1_addr,
                                    y_addr=xy2_addr,
                                    z_addr=z_addr,
                                    pattern_type='heuristic'
                                )
                                candidates.append(pattern)
        
        return candidates
    
    def _validate_coordinate_triple(self, x: int, y: int, z: int) -> bool:
        """
        Valida se uma tripla de valores faz sentido como coordenadas.
        
        Args:
            x, y, z: Valores das coordenadas
            
        Returns:
            True se os valores são válidos como coordenadas
        """
        # Verificar ranges amplos
        if not (self.coordinate_ranges.X_MIN <= x <= self.coordinate_ranges.X_MAX):
            return False
        if not (self.coordinate_ranges.Y_MIN <= y <= self.coordinate_ranges.Y_MAX):
            return False
        if not (self.coordinate_ranges.Z_MIN <= z <= self.coordinate_ranges.Z_MAX):
            return False
        
        # Heurísticas adicionais
        # 1. Coordenadas X e Y não devem ser idênticas muito frequentemente
        if x == y and x != 0:  # Permitir (0,0) como válido
            return False
        
        # 2. Não aceitar valores muito específicos que parecem flags/IDs
        suspicious_values = [0xFFFFFFFF, 0xDEADBEEF, 0xCCCCCCCC]
        if x in suspicious_values or y in suspicious_values or z in suspicious_values:
            return False
        
        return True
    
    def find_changing_coordinates(self, regions: List[MemoryRegion], handle: int, 
                                monitor_time: float = 5.0) -> List[CoordinatePattern]:
        """
        Encontra coordenadas monitorando mudanças na memória.
        
        Args:
            regions: Regiões de memória para monitorar
            handle: Handle do processo
            monitor_time: Tempo em segundos para monitorar
            
        Returns:
            Lista de padrões que mudaram durante o monitoramento
        """
        logger.info(f"Monitorando mudanças na memória por {monitor_time} segundos...")
        
        # Snapshot inicial
        initial_snapshot = self._take_memory_snapshot(regions)
        
        # Aguardar um tempo
        time.sleep(monitor_time)
        
        # Snapshot final
        final_snapshot = self._take_memory_snapshot(regions)
        
        # Encontrar diferenças
        changing_addresses = self._find_changing_addresses(initial_snapshot, final_snapshot)
        
        # Filtrar apenas endereços que podem ser coordenadas
        coordinate_candidates = self._filter_coordinate_changes(changing_addresses)
        
        logger.info(f"Encontrados {len(coordinate_candidates)} endereços com mudanças de coordenadas")
        return coordinate_candidates
    
    def _take_memory_snapshot(self, regions: List[MemoryRegion]) -> Dict[int, int]:
        """Tira um snapshot dos valores na memória."""
        snapshot = {}
        
        for region in regions:
            if not region.data:
                continue
                
            for i in range(0, len(region.data) - 4, 4):
                try:
                    value = struct.unpack('<i', region.data[i:i+4])[0]
                    address = region.base_address + i
                    
                    # Só armazenar valores que podem ser coordenadas
                    if self._is_potential_coordinate(value):
                        snapshot[address] = value
                        
                except (struct.error, ValueError):
                    continue
        
        return snapshot
    
    def _is_potential_coordinate(self, value: int) -> bool:
        """Verifica se um valor pode ser uma coordenada."""
        return (self.coordinate_ranges.X_MIN <= value <= self.coordinate_ranges.X_MAX or
                self.coordinate_ranges.Z_MIN <= value <= self.coordinate_ranges.Z_MAX)
    
    def _find_changing_addresses(self, initial: Dict[int, int], final: Dict[int, int]) -> List[Tuple[int, int, int]]:
        """Encontra endereços que mudaram entre dois snapshots."""
        changes = []
        
        for address in initial:
            if address in final and initial[address] != final[address]:
                changes.append((address, initial[address], final[address]))
        
        return changes
    
    def _filter_coordinate_changes(self, changes: List[Tuple[int, int, int]]) -> List[CoordinatePattern]:
        """Filtra mudanças que parecem ser de coordenadas."""
        patterns = []
        
        # Agrupar mudanças por proximidade de endereço
        grouped_changes = defaultdict(list)
        
        for address, old_val, new_val in changes:
            # Agrupar por região de 64 bytes
            group_key = address // 64
            grouped_changes[group_key].append((address, old_val, new_val))
        
        # Procurar grupos com 3 mudanças próximas (X, Y, Z)
        for group in grouped_changes.values():
            if len(group) >= 3:
                # Ordenar por endereço
                group.sort(key=lambda x: x[0])
                
                # Verificar se as primeiras 3 podem ser X, Y, Z
                if self._are_sequential_coordinates(group[:3]):
                    addr1, addr2, addr3 = group[0][0], group[1][0], group[2][0]
                    pattern = CoordinatePattern(
                        x_addr=addr1,
                        y_addr=addr2,
                        z_addr=addr3,
                        pattern_type='changing'
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _are_sequential_coordinates(self, changes: List[Tuple[int, int, int]]) -> bool:
        """Verifica se mudanças sequenciais podem ser coordenadas X, Y, Z."""
        if len(changes) < 3:
            return False
        
        # Verificar se endereços estão próximos (dentro de 12 bytes)
        addr1, addr2, addr3 = changes[0][0], changes[1][0], changes[2][0]
        if addr3 - addr1 > 12:
            return False
        
        # Verificar se os novos valores fazem sentido como coordenadas
        _, _, new_x = changes[0]
        _, _, new_y = changes[1]
        _, _, new_z = changes[2]
        
        return self._validate_coordinate_triple(new_x, new_y, new_z)
    
    def analyze_coordinate_patterns(self) -> Dict:
        """Analisa padrões das coordenadas encontradas."""
        if not self.found_candidates:
            return {}
        
        analysis = {
            'total_candidates': len(self.found_candidates),
            'pattern_types': defaultdict(int),
            'address_clusters': [],
            'value_ranges': {
                'x': {'min': float('inf'), 'max': float('-inf')},
                'y': {'min': float('inf'), 'max': float('-inf')},
                'z': {'min': float('inf'), 'max': float('-inf')}
            }
        }
        
        for pattern in self.found_candidates:
            analysis['pattern_types'][pattern.pattern_type] += 1
            
            # Analisar clusters de endereços
            base_addr = min(pattern.x_addr, pattern.y_addr, pattern.z_addr)
            analysis['address_clusters'].append(base_addr)
        
        return dict(analysis)
    
    def clear_candidates(self):
        """Limpa candidatos encontrados."""
        self.found_candidates.clear()