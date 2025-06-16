"""
Estratégia de double scan (similar ao Cheat Engine).
"""

import struct
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from utils.unified_logging import get_logger
from ..regions import MemoryRegion
from ..patterns import CoordinatePattern
from ..validators import CoordinateValidator, MovementValidator

logger = get_logger(__name__)


class DoubleScanStrategy:
    """
    Implementa a estratégia de double scan do Cheat Engine.
    1. Primeiro scan: encontra todos os valores conhecidos
    2. Usuário se move no jogo
    3. Segundo scan: filtra apenas valores que mudaram corretamente
    """
    
    def __init__(self):
        self.first_scan_results = {'x': [], 'y': [], 'z': []}
        self.handle = None
    
    def perform_first_scan(self, regions: List[MemoryRegion], x: int, y: int, z: int) -> Dict[str, List[int]]:
        """
        Executa o primeiro scan buscando todos os valores específicos.
        
        Args:
            regions: Lista de regiões de memória
            x, y, z: Valores das coordenadas para buscar
            
        Returns:
            Dicionário com listas de endereços para cada coordenada
        """
        logger.info(f"Primeiro scan: X={x}, Y={y}, Z={z}")
        
        results = {'x': [], 'y': [], 'z': []}
        total_regions = len(regions)
        
        for i, region in enumerate(regions):
            if i % 100 == 0:  # Progresso a cada 100 regiões
                logger.info(f"Progresso: {i}/{total_regions} regiões ({i/total_regions*100:.1f}%)")
            
            if not region.data:
                continue
            
            # Escanear região por todos os valores
            for j in range(0, len(region.data) - 4, 4):
                try:
                    value = struct.unpack('<i', region.data[j:j+4])[0]
                    addr = region.base_address + j
                    
                    if value == x:
                        results['x'].append(addr)
                    elif value == y:
                        results['y'].append(addr)
                    elif value == z:
                        results['z'].append(addr)
                        
                except (struct.error, ValueError):
                    continue
        
        self.first_scan_results = results
        logger.info(f"Primeiro scan concluído: {len(results['x'])} X, {len(results['y'])} Y, {len(results['z'])} Z")
        return results
    
    def perform_second_scan(self, x2: int, y2: int, z2: int, 
                          handle: int) -> List[CoordinatePattern]:
        """
        Executa o segundo scan filtrando pelos novos valores.
        
        Args:
            x2, y2, z2: Novos valores das coordenadas
            handle: Handle do processo para leitura de memória
            
        Returns:
            Lista de padrões de coordenadas encontrados
        """
        self.handle = handle
        logger.info(f"Segundo scan: X={x2}, Y={y2}, Z={z2}")
        
        # Filtrar endereços que mudaram corretamente
        valid_x = self._filter_addresses_by_value(self.first_scan_results['x'], x2)
        valid_y = self._filter_addresses_by_value(self.first_scan_results['y'], y2)
        valid_z = self._filter_addresses_by_value(self.first_scan_results['z'], z2)
        
        logger.info(f"Segundo scan: {len(valid_x)} X, {len(valid_y)} Y, {len(valid_z)} Z válidos")
        
        # Combinar endereços próximos para formar padrões
        patterns = self._combine_nearby_addresses(valid_x, valid_y, valid_z)
        
        logger.info(f"Encontrados {len(patterns)} padrões candidatos")
        return patterns
    
    def _filter_addresses_by_value(self, addresses: List[int], expected_value: int) -> List[int]:
        """
        Filtra endereços que agora contêm o valor esperado.
        
        Args:
            addresses: Lista de endereços para verificar
            expected_value: Valor esperado
            
        Returns:
            Lista de endereços válidos
        """
        valid_addresses = []
        
        for addr in addresses:
            try:
                data = self._read_memory_safe(addr, 4)
                if data:
                    current_value = struct.unpack('<i', data)[0]
                    if current_value == expected_value:
                        valid_addresses.append(addr)
            except:
                continue
        
        return valid_addresses
    
    def _combine_nearby_addresses(self, x_addrs: List[int], y_addrs: List[int], 
                                z_addrs: List[int]) -> List[CoordinatePattern]:
        """
        Combina endereços próximos para formar padrões de coordenadas.
        
        Args:
            x_addrs, y_addrs, z_addrs: Listas de endereços para cada coordenada
            
        Returns:
            Lista de padrões encontrados
        """
        patterns = []
        
        for x_addr in x_addrs:
            for y_addr in y_addrs:
                for z_addr in z_addrs:
                    # Verificar se estão próximos (dentro de 64 bytes)
                    if (abs(y_addr - x_addr) <= 64 and 
                        abs(z_addr - x_addr) <= 64 and
                        abs(z_addr - y_addr) <= 64):
                        
                        pattern = CoordinatePattern(
                            x_addr=x_addr,
                            y_addr=y_addr,
                            z_addr=z_addr,
                            pattern_type='double_scan'
                        )
                        patterns.append(pattern)
        
        # Ordenar por proximidade (mais próximos são melhores)
        patterns.sort(key=lambda p: self._calculate_proximity_score(p))
        
        return patterns[:10]  # Retornar apenas os 10 melhores
    
    def _calculate_proximity_score(self, pattern: CoordinatePattern) -> int:
        """Calcula score de proximidade entre endereços."""
        xy_dist = abs(pattern.y_addr - pattern.x_addr)
        xz_dist = abs(pattern.z_addr - pattern.x_addr)
        yz_dist = abs(pattern.z_addr - pattern.y_addr)
        
        return xy_dist + xz_dist + yz_dist
    
    def _read_memory_safe(self, address: int, size: int) -> Optional[bytes]:
        """
        Lê memória com tratamento de erros.
        
        Args:
            address: Endereço de memória
            size: Número de bytes para ler
            
        Returns:
            Dados lidos ou None se falhou
        """
        if not self.handle:
            return None
            
        import ctypes
        
        buffer = ctypes.create_string_buffer(size)
        bytes_read = ctypes.c_size_t()
        
        kernel32 = ctypes.windll.kernel32
        success = kernel32.ReadProcessMemory(
            self.handle,
            ctypes.c_void_p(address),
            buffer,
            size,
            ctypes.byref(bytes_read)
        )
        
        if success and bytes_read.value == size:
            return buffer.raw
        return None
    
    def interactive_scan(self, regions: List[MemoryRegion], handle: int) -> Optional[Dict[str, int]]:
        """
        Executa um scan interativo completo com entrada do usuário.
        
        Args:
            regions: Lista de regiões de memória
            handle: Handle do processo
            
        Returns:
            Dicionário com endereços encontrados ou None
        """
        self.handle = handle
        
        print("\n🎯 BUSCA COM DUPLO SCAN")
        print("=" * 50)
        print("Este método usa a técnica do Cheat Engine:")
        print("1. Primeiro scan - encontra todos os valores")
        print("2. Você se move no jogo")
        print("3. Segundo scan - filtra apenas os que mudaram")
        print("4. Resultado: endereços precisos!\n")
        
        # Primeiro scan
        try:
            print("📍 PRIMEIRO SCAN:")
            x1 = int(input("Digite sua coordenada X atual: "))
            y1 = int(input("Digite sua coordenada Y atual: "))  
            z1 = int(input("Digite sua coordenada Z atual: "))
        except ValueError:
            print("❌ Valores inválidos!")
            return None
        
        # Validar coordenadas
        if not CoordinateValidator.validate_coordinate_values(x1, y1, z1):
            print("❌ Coordenadas inválidas!")
            return None
        
        first_results = self.perform_first_scan(regions, x1, y1, z1)
        
        if not any(first_results.values()):
            print("❌ Nenhum valor encontrado no primeiro scan!")
            return None
        
        # Movimento do usuário
        input(f"\n👆 Agora MOVA SEU PERSONAGEM e pressione ENTER...")
        
        # Segundo scan
        try:
            print("\n📍 SEGUNDO SCAN:")
            x2 = int(input("Digite sua nova coordenada X: "))
            y2 = int(input("Digite sua nova coordenada Y: "))  
            z2 = int(input("Digite sua nova coordenada Z: "))
        except ValueError:
            print("❌ Valores inválidos!")
            return None
        
        # Validar coordenadas
        if not CoordinateValidator.validate_coordinate_values(x2, y2, z2):
            print("❌ Coordenadas inválidas!")
            return None
        
        # Validar movimento
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        if not MovementValidator.is_reasonable_movement(dx, dy, dz):
            print(f"⚠️ Movimento muito grande detectado: Δx={dx}, Δy={dy}, Δz={dz}")
            if not input("Continuar mesmo assim? (s/N): ").lower().startswith('s'):
                return None
        
        print(f"\n🎯 Movimento detectado: Δx={dx}, Δy={dy}, Δz={dz}")
        
        patterns = self.perform_second_scan(x2, y2, z2, handle)
        
        if patterns:
            print(f"\n🎉 SUCESSO! Endereços encontrados:")
            best_pattern = patterns[0]
            print(f"   X: 0x{best_pattern.x_addr:08X}")
            print(f"   Y: 0x{best_pattern.y_addr:08X}")
            print(f"   Z: 0x{best_pattern.z_addr:08X}")
            
            return {
                'x': best_pattern.x_addr,
                'y': best_pattern.y_addr,
                'z': best_pattern.z_addr
            }
        
        print("\n❌ Nenhum endereço válido encontrado.")
        return None
    
    def cleanup(self):
        """Limpa dados dos scans."""
        self.first_scan_results = {'x': [], 'y': [], 'z': []}
        self.handle = None