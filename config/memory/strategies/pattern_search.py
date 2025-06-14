"""
Estratégia de busca por padrões conhecidos de coordenadas.
"""

from typing import List, Dict, Optional
from utils.logging_utils import get_logger
from ..regions import MemoryRegion
from ..patterns import PatternMatcher, CoordinatePattern
from ..validators import CoordinateValidator, AddressValidator

logger = get_logger(__name__)


class PatternSearchStrategy:
    """
    Estratégia que busca por padrões conhecidos de coordenadas na memória.
    Usa valores conhecidos de X, Y, Z para encontrar os endereços.
    """
    
    def __init__(self):
        self.pattern_matcher = PatternMatcher()
        self.address_validator = None  # Será configurado quando tiver handle
        
    def search(self, regions: List[MemoryRegion], known_x: int, known_y: int, known_z: int,
               handle: Optional[int] = None) -> List[CoordinatePattern]:
        """
        Executa busca por padrões conhecidos.
        
        Args:
            regions: Lista de regiões de memória para buscar
            known_x, known_y, known_z: Valores conhecidos das coordenadas
            handle: Handle do processo (para validação)
            
        Returns:
            Lista de padrões encontrados e validados
        """
        logger.info(f"Iniciando busca por padrão: X={known_x}, Y={known_y}, Z={known_z}")
        
        # Configurar validador se temos handle
        if handle:
            import ctypes
            self.address_validator = AddressValidator(ctypes.windll.kernel32)
            self.address_validator.kernel32._handle = handle
        
        all_patterns = []
        
        # 1. Buscar padrões consecutivos (mais confiáveis)
        consecutive_patterns = self.pattern_matcher.find_consecutive_pattern(
            regions, known_x, known_y, known_z
        )
        all_patterns.extend(consecutive_patterns)
        
        # 2. Buscar padrões espalhados (se consecutivos não encontrados)
        if not consecutive_patterns:
            scattered_patterns = self.pattern_matcher.find_scattered_pattern(
                regions, known_x, known_y, known_z
            )
            all_patterns.extend(scattered_patterns)
        
        logger.info(f"Encontrados {len(all_patterns)} padrões candidatos")
        
        # 3. Validar padrões encontrados
        validated_patterns = self._validate_patterns(all_patterns)
        
        logger.info(f"Validados {len(validated_patterns)} padrões")
        return validated_patterns
    
    def _validate_patterns(self, patterns: List[CoordinatePattern]) -> List[CoordinatePattern]:
        """
        Valida os padrões encontrados.
        
        Args:
            patterns: Lista de padrões para validar
            
        Returns:
            Lista de padrões validados
        """
        validated = []
        
        for pattern in patterns:
            # Validação básica do padrão
            pattern_dict = pattern.to_dict()
            if not self._validate_pattern_structure(pattern_dict):
                logger.debug(f"Padrão com estrutura inválida: {pattern}")
                continue
            
            # Validação por monitoramento (se temos validador)
            if self.address_validator:
                try:
                    if self.address_validator.verify_addresses_by_monitoring(
                        pattern.x_addr, pattern.y_addr, pattern.z_addr, duration=2.0
                    ):
                        validated.append(pattern)
                        logger.info(f"✅ Padrão validado: {pattern}")
                    else:
                        logger.debug(f"Padrão falhou na validação: {pattern}")
                except Exception as e:
                    logger.debug(f"Erro na validação de {pattern}: {e}")
            else:
                # Se não temos validador, aceitar padrões com estrutura válida
                validated.append(pattern)
        
        return validated
    
    def _validate_pattern_structure(self, pattern_dict: Dict) -> bool:
        """Valida a estrutura básica do padrão."""
        # Verificar se tem todas as chaves necessárias
        required_keys = ['x_addr', 'y_addr', 'z_addr']
        if not all(key in pattern_dict for key in required_keys):
            return False
        
        # Verificar se endereços são válidos
        x_addr = pattern_dict['x_addr']
        y_addr = pattern_dict['y_addr']
        z_addr = pattern_dict['z_addr']
        
        if x_addr <= 0 or y_addr <= 0 or z_addr <= 0:
            return False
        
        # Verificar alinhamento de 4 bytes
        if x_addr % 4 != 0 or y_addr % 4 != 0 or z_addr % 4 != 0:
            return False
        
        return True
    
    def get_best_result(self, patterns: List[CoordinatePattern]) -> Optional[Dict[str, int]]:
        """
        Retorna o melhor resultado encontrado.
        
        Args:
            patterns: Lista de padrões encontrados
            
        Returns:
            Dicionário com endereços X, Y, Z do melhor padrão
        """
        if not patterns:
            return None
        
        # Priorizar padrões consecutivos
        consecutive = [p for p in patterns if p.pattern_type == 'consecutive']
        if consecutive:
            best = consecutive[0]
        else:
            best = patterns[0]
        
        return {
            'x': best.x_addr,
            'y': best.y_addr,
            'z': best.z_addr
        }
    
    def search_coordinate_patterns(self, regions, process_handle) -> Optional[Dict[str, int]]:
        """
        Método principal para busca de padrões de coordenadas.
        Integração com o auto_config_integration.py
        
        Args:
            regions: Lista de regiões de memória
            process_handle: Handle do processo
            
        Returns:
            Dicionário com endereços X, Y, Z ou None se não encontrou
        """
        try:
            from utils.ui_logger import ui_info, ui_success, ui_error
            
            ui_info("🔍 Iniciando busca por padrões de coordenadas...")
            
            # Para busca por padrões, precisamos de valores conhecidos de coordenadas
            # Vamos tentar alguns valores comuns ou solicitar ao usuário
            ui_info("💡 Para busca por padrões, precisamos de suas coordenadas atuais.")
            ui_info("   Por favor, vá para uma posição conhecida no jogo.")
            
            try:
                x_str = input("Digite sua coordenada X atual: ").strip()
                y_str = input("Digite sua coordenada Y atual: ").strip()
                z_str = input("Digite sua coordenada Z atual: ").strip()
                
                known_x = int(x_str)
                known_y = int(y_str)
                known_z = int(z_str)
                
            except (ValueError, KeyboardInterrupt, EOFError):
                ui_error("❌ Coordenadas inválidas ou operação cancelada")
                return None
            
            ui_info(f"🎯 Buscando padrão para: X={known_x}, Y={known_y}, Z={known_z}")
            
            # Executar busca por padrões
            patterns = self.search(regions, known_x, known_y, known_z, process_handle)
            
            if patterns:
                ui_success(f"✅ Encontrados {len(patterns)} padrões!")
                
                # Pegar o melhor resultado
                best_result = self.get_best_result(patterns)
                
                if best_result:
                    ui_success("🎉 Padrão de coordenadas encontrado!")
                    ui_info(f"  X: 0x{best_result['x']:X} ({best_result['x']})")
                    ui_info(f"  Y: 0x{best_result['y']:X} ({best_result['y']})")  
                    ui_info(f"  Z: 0x{best_result['z']:X} ({best_result['z']})")
                    return best_result
                else:
                    ui_error("❌ Nenhum padrão válido encontrado")
                    return None
            else:
                ui_error("❌ Nenhum padrão encontrado")
                ui_info("💡 Tente usar o Double Scan para maior precisão")
                return None
                
        except Exception as e:
            ui_error(f"❌ Erro durante busca por padrões: {e}")
            logger.error(f"Pattern search error: {e}")
            return None

    def cleanup(self):
        """Limpa recursos utilizados."""
        self.pattern_matcher.clear_patterns()
        self.address_validator = None