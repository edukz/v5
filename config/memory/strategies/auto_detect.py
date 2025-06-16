"""
Estratégia de auto-detecção automática usando heurísticas.
"""

import time
from typing import List, Dict, Optional
from utils.unified_logging import get_logger
from ..regions import MemoryRegion
from ..heuristics import HeuristicCoordinateFinder
from ..validators import CoordinateValidator, AddressValidator
from ..patterns import CoordinatePattern

logger = get_logger(__name__)


class AutoDetectStrategy:
    """
    Estratégia que tenta detectar coordenadas automaticamente sem interação do usuário.
    Usa algoritmos heurísticos e monitoramento de mudanças.
    """
    
    def __init__(self):
        self.heuristic_finder = HeuristicCoordinateFinder()
        self.address_validator = None
        
    def auto_detect(self, regions: List[MemoryRegion], handle: Optional[int] = None) -> Optional[Dict[str, int]]:
        """
        Executa detecção automática completa.
        
        Args:
            regions: Lista de regiões de memória
            handle: Handle do processo (para validação)
            
        Returns:
            Dicionário com endereços encontrados ou None
        """
        logger.info("Iniciando auto-detecção automática...")
        
        # Configurar validador se temos handle
        if handle:
            import ctypes
            self.address_validator = AddressValidator(ctypes.windll.kernel32)
            self.address_validator.kernel32._handle = handle
        
        # Estratégia 1: Busca heurística por grupos
        logger.info("Tentando busca heurística por grupos...")
        group_candidates = self.heuristic_finder.find_coordinate_groups(regions)
        
        if group_candidates:
            best_result = self._validate_and_select_best(group_candidates)
            if best_result:
                logger.info("✅ Endereços encontrados via busca heurística")
                return best_result
        
        # Estratégia 2: Monitoramento de mudanças (se temos handle)
        if handle:
            logger.info("Tentando detecção por monitoramento de mudanças...")
            change_candidates = self.heuristic_finder.find_changing_coordinates(
                regions, handle, monitor_time=3.0
            )
            
            if change_candidates:
                best_result = self._validate_and_select_best(change_candidates)
                if best_result:
                    logger.info("✅ Endereços encontrados via monitoramento")
                    return best_result
        
        logger.warning("❌ Auto-detecção falhou - nenhum endereço confiável encontrado")
        return None
    
    def guided_detection(self, regions: List[MemoryRegion], handle: int) -> Optional[Dict[str, int]]:
        """
        Detecção guiada com mínima interação do usuário.
        
        Args:
            regions: Lista de regiões de memória
            handle: Handle do processo
            
        Returns:
            Dicionário com endereços encontrados ou None
        """
        logger.info("Iniciando detecção guiada...")
        
        # Configurar validador
        import ctypes
        self.address_validator = AddressValidator(ctypes.windll.kernel32)
        self.address_validator.kernel32._handle = handle
        
        print("\n🎯 DETECÇÃO AUTOMÁTICA GUIADA")
        print("=" * 50)
        print("Vamos encontrar os endereços automaticamente!")
        print("Siga as instruções simples.\n")
        
        input("1. Fique PARADO em uma posição por 3 segundos.\n   Pressione ENTER quando estiver pronto...")
        
        # Capturar valores estáticos
        print("\n⏳ Analisando valores estáticos...")
        static_snapshot = self._take_static_snapshot(regions)
        print(f"✅ Encontrados {len(static_snapshot)} valores estáticos")
        
        input("\n2. Agora mova EXATAMENTE 1 SQM para LESTE (direita).\n   Pressione ENTER após mover...")
        
        # Detectar mudanças
        print("\n⏳ Procurando mudanças...")
        candidates = self._find_movement_candidates(regions, static_snapshot, expected_dx=1)
        
        if candidates:
            print(f"\n✅ Encontrados {len(candidates)} candidatos!")
            
            # Validar candidatos
            for candidate in candidates:
                pattern = CoordinatePattern(
                    x_addr=candidate['x_addr'],
                    y_addr=candidate['y_addr'],
                    z_addr=candidate['z_addr'],
                    pattern_type='guided_auto'
                )
                
                if self._validate_candidate_pattern(pattern):
                    return {
                        'x': candidate['x_addr'],
                        'y': candidate['y_addr'],
                        'z': candidate['z_addr']
                    }
        
        print("\n❌ Não foi possível encontrar endereços confiáveis.")
        return None
    
    def _take_static_snapshot(self, regions: List[MemoryRegion]) -> Dict[int, int]:
        """
        Tira um snapshot de valores que permanecem estáticos.
        
        Args:
            regions: Lista de regiões de memória
            
        Returns:
            Dicionário endereço -> valor de valores estáticos
        """
        import struct
        
        # Primeira leitura
        first_reading = {}
        for region in regions:
            if not region.data:
                continue
                
            for i in range(0, len(region.data) - 4, 4):
                try:
                    value = struct.unpack('<i', region.data[i:i+4])[0]
                    if CoordinateValidator.is_potential_coordinate(value):
                        addr = region.base_address + i
                        first_reading[addr] = value
                except:
                    continue
        
        # Aguardar e verificar novamente
        time.sleep(1.5)
        
        # Segunda leitura - manter apenas valores que não mudaram
        static_values = {}
        for addr, old_value in first_reading.items():
            try:
                if self.address_validator:
                    new_value = self.address_validator._read_int32(addr)
                    if new_value == old_value:
                        static_values[addr] = old_value
            except:
                continue
        
        logger.info(f"Valores estáticos detectados: {len(static_values)}")
        return static_values
    
    def _find_movement_candidates(self, regions: List[MemoryRegion], 
                                static_snapshot: Dict[int, int],
                                expected_dx: int) -> List[Dict]:
        """
        Encontra candidatos baseado em movimento esperado.
        
        Args:
            regions: Lista de regiões de memória
            static_snapshot: Snapshot de valores estáticos
            expected_dx: Mudança esperada em X
            
        Returns:
            Lista de candidatos encontrados
        """
        candidates = []
        
        # Procurar valores que mudaram conforme esperado
        for x_addr, x_old in static_snapshot.items():
            try:
                if not self.address_validator:
                    continue
                    
                x_new = self.address_validator._read_int32(x_addr)
                
                # X deve ter mudado conforme esperado
                if x_new == x_old + expected_dx:
                    # Procurar Y e Z próximos que não mudaram
                    for offset in range(-32, 33, 4):
                        y_addr = x_addr + offset
                        z_addr = y_addr + 4  # Z tipicamente 4 bytes após Y
                        
                        if y_addr in static_snapshot and z_addr in static_snapshot:
                            try:
                                y_value = self.address_validator._read_int32(y_addr)
                                z_value = self.address_validator._read_int32(z_addr)
                                
                                # Y e Z não devem ter mudado
                                if (y_value == static_snapshot[y_addr] and 
                                    z_value == static_snapshot[z_addr] and
                                    CoordinateValidator.validate_coordinate_values(x_new, y_value, z_value)):
                                    
                                    candidates.append({
                                        'x_addr': x_addr,
                                        'y_addr': y_addr,
                                        'z_addr': z_addr
                                    })
                                    
                            except:
                                continue
            except:
                continue
        
        return candidates
    
    def _validate_and_select_best(self, candidates: List[CoordinatePattern]) -> Optional[Dict[str, int]]:
        """
        Valida candidatos e seleciona o melhor.
        
        Args:
            candidates: Lista de padrões candidatos
            
        Returns:
            Dicionário com melhor resultado ou None
        """
        validated = []
        
        for candidate in candidates[:10]:  # Testar apenas os 10 primeiros
            if self._validate_candidate_pattern(candidate):
                validated.append(candidate)
        
        if validated:
            # Retornar o primeiro validado
            best = validated[0]
            return {
                'x': best.x_addr,
                'y': best.y_addr,
                'z': best.z_addr
            }
        
        return None
    
    def _validate_candidate_pattern(self, pattern: CoordinatePattern) -> bool:
        """
        Valida um padrão candidato.
        
        Args:
            pattern: Padrão para validar
            
        Returns:
            True se válido
        """
        # Validação básica de estrutura
        if pattern.x_addr <= 0 or pattern.y_addr <= 0 or pattern.z_addr <= 0:
            return False
        
        # Validação com monitoramento (se possível)
        if self.address_validator:
            try:
                return self.address_validator.verify_addresses_by_monitoring(
                    pattern.x_addr, pattern.y_addr, pattern.z_addr, duration=2.0
                )
            except:
                return False
        
        # Se não podemos validar, assumir como válido
        return True
    
    def cleanup(self):
        """Limpa recursos utilizados."""
        self.heuristic_finder.clear_candidates()
        self.address_validator = None