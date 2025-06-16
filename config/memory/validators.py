"""
Validadores para coordenadas e endereços de memória.
"""

import struct
import time
from typing import List, Dict, Tuple, Optional
from utils.unified_logging import get_logger

logger = get_logger(__name__)


class CoordinateValidator:
    """Valida se valores fazem sentido como coordenadas de jogo."""
    
    # Ranges válidos para coordenadas
    X_MIN, X_MAX = 0, 65535
    Y_MIN, Y_MAX = 0, 65535
    Z_MIN, Z_MAX = 0, 20  # Andares típicos do Tibia
    
    @classmethod
    def validate_coordinate_values(cls, x: int, y: int, z: int) -> bool:
        """
        Valida se uma tripla de valores faz sentido como coordenadas.
        
        Args:
            x, y, z: Valores das coordenadas
            
        Returns:
            True se os valores são válidos como coordenadas
        """
        # Verificar ranges básicos
        if not (cls.X_MIN <= x <= cls.X_MAX):
            return False
        if not (cls.Y_MIN <= y <= cls.Y_MAX):
            return False
        if not (cls.Z_MIN <= z <= cls.Z_MAX):
            return False
        
        # Heurísticas adicionais
        # 1. Coordenadas X e Y não devem ser idênticas muito frequentemente
        if x == y and x != 0:  # Permitir (0,0) como válido
            return False
        
        # 2. Não aceitar valores muito específicos que parecem flags/IDs
        suspicious_values = [0xFFFFFFFF, 0xDEADBEEF, 0xCCCCCCCC, 0x12345678]
        if x in suspicious_values or y in suspicious_values or z in suspicious_values:
            return False
        
        # 3. Evitar valores negativos (em int32, mas representam coordenadas inválidas)
        if x < 0 or y < 0 or z < 0:
            return False
        
        return True
    
    @classmethod
    def is_potential_coordinate(cls, value: int) -> bool:
        """
        Verifica se um valor pode ser uma coordenada (X, Y ou Z).
        
        Args:
            value: Valor a ser verificado
            
        Returns:
            True se o valor pode ser uma coordenada
        """
        return (cls.X_MIN <= value <= cls.X_MAX or 
                cls.Z_MIN <= value <= cls.Z_MAX)
    
    @classmethod
    def is_xy_candidate(cls, value: int) -> bool:
        """Verifica se um valor pode ser uma coordenada X ou Y."""
        return cls.X_MIN <= value <= cls.X_MAX
    
    @classmethod
    def is_z_candidate(cls, value: int) -> bool:
        """Verifica se um valor pode ser uma coordenada Z."""
        return cls.Z_MIN <= value <= cls.Z_MAX


class AddressValidator:
    """Valida endereços de memória e padrões de acesso."""
    
    def __init__(self, kernel32=None):
        self.kernel32 = kernel32
    
    def verify_addresses_by_monitoring(self, x_addr: int, y_addr: int, z_addr: int, 
                                     duration: float = 3.0) -> bool:
        """
        Verifica se os endereços são válidos monitorando mudanças por um período.
        
        Args:
            x_addr, y_addr, z_addr: Endereços das coordenadas
            duration: Tempo em segundos para monitorar
            
        Returns:
            True se os endereços são válidos
        """
        if not self.kernel32:
            logger.error("kernel32 não disponível para verificação")
            return False
            
        logger.info(f"Verificando endereços por {duration}s: X=0x{x_addr:X}, Y=0x{y_addr:X}, Z=0x{z_addr:X}")
        
        readings = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            try:
                x = self._read_int32(x_addr)
                y = self._read_int32(y_addr)
                z = self._read_int32(z_addr)
                
                # Validar se valores fazem sentido como coordenadas
                if not CoordinateValidator.validate_coordinate_values(x, y, z):
                    logger.debug(f"Valores inválidos detectados: {x}, {y}, {z}")
                    return False
                
                readings.append((x, y, z, time.time()))
                time.sleep(0.1)
                
            except Exception as e:
                logger.debug(f"Erro ao ler endereços: {e}")
                return False
        
        if len(readings) < 2:
            logger.warning("Poucas leituras obtidas")
            return False
        
        # Analisar coerência das mudanças
        return self._analyze_coordinate_changes(readings)
    
    def _analyze_coordinate_changes(self, readings: List[Tuple[int, int, int, float]]) -> bool:
        """
        Analisa se as mudanças nas coordenadas são coerentes com movimento de jogador.
        
        Args:
            readings: Lista de tuplas (x, y, z, timestamp)
            
        Returns:
            True se as mudanças são coerentes
        """
        positions = [(r[0], r[1], r[2]) for r in readings]
        unique_positions = set(positions)
        
        # Se não houve mudanças, assumir que é válido (jogador parado)
        if len(unique_positions) == 1:
            logger.info("Sem mudanças detectadas - válido para jogador parado")
            return True
        
        # Verificar se mudanças são de movimento natural (1-2 SQMs por vez)
        for i in range(1, len(readings)):
            prev_x, prev_y, prev_z, _ = readings[i-1]
            curr_x, curr_y, curr_z, _ = readings[i]
            
            dx = abs(curr_x - prev_x)
            dy = abs(curr_y - prev_y)
            dz = abs(curr_z - prev_z)
            
            # Mudanças devem ser pequenas para movimento natural
            if dx > 2 or dy > 2 or dz > 1:
                logger.debug(f"Mudança muito grande detectada: Δx={dx}, Δy={dy}, Δz={dz}")
                return False
        
        logger.info("✅ Padrão de movimento válido detectado")
        return True
    
    def _read_int32(self, address: int) -> int:
        """
        Lê um int32 de um endereço específico.
        
        Args:
            address: Endereço de memória
            
        Returns:
            Valor lido como int32
            
        Raises:
            Exception: Se falhar ao ler o endereço
        """
        if not self.kernel32:
            raise Exception("kernel32 não disponível")
            
        import ctypes
        buffer = ctypes.c_int32()
        bytes_read = ctypes.c_size_t()
        
        success = self.kernel32.ReadProcessMemory(
            self.kernel32._handle,  # Assumindo que handle está disponível
            ctypes.c_void_p(address),
            ctypes.byref(buffer),
            4,
            ctypes.byref(bytes_read)
        )
        
        if success and bytes_read.value == 4:
            return buffer.value
        raise Exception(f"Falha ao ler endereço 0x{address:X}")
    
    def verify_addresses_simple(self, x_addr: int, y_addr: int, z_addr: int) -> bool:
        """
        Verificação simples de endereços (apenas tenta ler os valores).
        
        Args:
            x_addr, y_addr, z_addr: Endereços das coordenadas
            
        Returns:
            True se conseguiu ler valores válidos
        """
        try:
            x = self._read_int32(x_addr)
            y = self._read_int32(y_addr)
            z = self._read_int32(z_addr)
            
            return CoordinateValidator.validate_coordinate_values(x, y, z)
            
        except Exception as e:
            logger.debug(f"Erro na verificação simples: {e}")
            return False


class MovementValidator:
    """Valida padrões de movimento para confirmar endereços de coordenadas."""
    
    @staticmethod
    def validate_movement_change(old_coords: Tuple[int, int, int], 
                               new_coords: Tuple[int, int, int],
                               expected_change: Dict[str, int]) -> bool:
        """
        Valida se uma mudança de coordenadas corresponde ao movimento esperado.
        
        Args:
            old_coords: Coordenadas antigas (x, y, z)
            new_coords: Coordenadas novas (x, y, z)
            expected_change: Mudança esperada {'x': dx, 'y': dy, 'z': dz}
            
        Returns:
            True se a mudança corresponde ao esperado
        """
        old_x, old_y, old_z = old_coords
        new_x, new_y, new_z = new_coords
        
        actual_dx = new_x - old_x
        actual_dy = new_y - old_y
        actual_dz = new_z - old_z
        
        return (actual_dx == expected_change.get('x', 0) and
                actual_dy == expected_change.get('y', 0) and
                actual_dz == expected_change.get('z', 0))
    
    @staticmethod
    def is_reasonable_movement(dx: int, dy: int, dz: int) -> bool:
        """
        Verifica se um movimento é razoável para um jogador.
        
        Args:
            dx, dy, dz: Diferenças nas coordenadas
            
        Returns:
            True se o movimento é razoável
        """
        # Movimentos razoáveis: máximo 3 SQMs em X/Y e 1 andar em Z
        return abs(dx) <= 3 and abs(dy) <= 3 and abs(dz) <= 1
    
    @staticmethod
    def detect_teleport(dx: int, dy: int, dz: int) -> bool:
        """
        Detecta se um movimento é um teleporte (mudança muito grande).
        
        Args:
            dx, dy, dz: Diferenças nas coordenadas
            
        Returns:
            True se parece ser um teleporte
        """
        # Teleporte: mudança maior que 10 SQMs em qualquer direção
        return abs(dx) > 10 or abs(dy) > 10 or abs(dz) > 3


class PatternValidator:
    """Valida padrões de coordenadas encontrados."""
    
    @staticmethod
    def validate_coordinate_pattern(pattern_dict: Dict) -> bool:
        """
        Valida se um padrão de coordenadas é válido.
        
        Args:
            pattern_dict: Dicionário com x_addr, y_addr, z_addr
            
        Returns:
            True se o padrão é válido
        """
        required_keys = ['x_addr', 'y_addr', 'z_addr']
        
        # Verificar se tem todas as chaves necessárias
        if not all(key in pattern_dict for key in required_keys):
            return False
        
        x_addr = pattern_dict['x_addr']
        y_addr = pattern_dict['y_addr']
        z_addr = pattern_dict['z_addr']
        
        # Verificar se endereços são válidos (não nulos, alinhados)
        if x_addr <= 0 or y_addr <= 0 or z_addr <= 0:
            return False
        
        # Verificar alinhamento de 4 bytes
        if x_addr % 4 != 0 or y_addr % 4 != 0 or z_addr % 4 != 0:
            return False
        
        # Verificar se endereços estão em range razoável (não muito próximos, não muito distantes)
        max_distance = abs(max(x_addr, y_addr, z_addr) - min(x_addr, y_addr, z_addr))
        if max_distance > 1024:  # Máximo 1KB de distância
            return False
        
        return True
    
    @staticmethod
    def rank_patterns(patterns: List[Dict]) -> List[Dict]:
        """
        Classifica padrões por qualidade/probabilidade de serem corretos.
        
        Args:
            patterns: Lista de padrões para classificar
            
        Returns:
            Lista de padrões ordenados por qualidade (melhor primeiro)
        """
        scored_patterns = []
        
        for pattern in patterns:
            score = PatternValidator._calculate_pattern_score(pattern)
            scored_patterns.append((score, pattern))
        
        # Ordenar por score decrescente
        scored_patterns.sort(key=lambda x: x[0], reverse=True)
        
        return [pattern for score, pattern in scored_patterns]
    
    @staticmethod
    def _calculate_pattern_score(pattern: Dict) -> float:
        """Calcula score de qualidade para um padrão."""
        score = 0.0
        
        # Bonus para padrões consecutivos
        if pattern.get('pattern') == 'consecutive':
            score += 10.0
        elif pattern.get('pattern') == 'scattered':
            score += 5.0
        elif pattern.get('pattern') == 'heuristic':
            score += 3.0
        
        # Bonus para endereços próximos (mais provável serem coordenadas)
        x_addr = pattern.get('x_addr', 0)
        y_addr = pattern.get('y_addr', 0)
        z_addr = pattern.get('z_addr', 0)
        
        if x_addr and y_addr and z_addr:
            # Proximidade entre endereços
            xy_distance = abs(y_addr - x_addr)
            xz_distance = abs(z_addr - x_addr)
            
            # Bonus para distâncias típicas (4, 8, 12 bytes)
            if xy_distance in [4, 8]:
                score += 5.0
            if xz_distance in [8, 12]:
                score += 5.0
            
            # Penalizar distâncias muito grandes
            if xy_distance > 64 or xz_distance > 64:
                score -= 2.0
        
        return score