"""
Sistema de Health Check e Validação
===================================
Verifica integridade do bot na inicialização e durante execução.
"""

import time
import json
import os
from typing import Dict, Tuple, Optional
from datetime import datetime

# Importar módulos necessários
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from memory.memory_manager import SimpleMemoryManager
from utils.unified_logging import get_logger
from config.constants import GAME_PROCESS_NAME
import psutil

logger = get_logger(__name__)


class HealthCheck:
    """
    Sistema de verificação de saúde do bot.
    Valida configurações e monitora estado.
    """
    
    def __init__(self):
        self.memory_manager = None
        self.last_check = None
        self.last_position = None
        self.stuck_counter = 0
        self.config = self.load_config()
        
    def load_config(self) -> Dict:
        """Carrega configuração atual."""
        try:
            with open("config/config.json", 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Erro ao carregar config: {e}")
            return {}
    
    def check_game_running(self) -> bool:
        """Verifica se o jogo está rodando."""
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == GAME_PROCESS_NAME:
                return True
        return False
    
    def validate_memory_addresses(self) -> Tuple[bool, str]:
        """
        Valida se os endereços de memória estão corretos.
        Retorna (sucesso, mensagem).
        """
        try:
            if not self.memory_manager:
                # Passar module_name do config
                module_name = self.config.get("module_name", GAME_PROCESS_NAME)
                # Temporariamente desabilitar logs do memory manager
                import logging
                mem_logger = logging.getLogger('memory.memory_manager')
                original_level = mem_logger.level
                mem_logger.setLevel(logging.WARNING)
                try:
                    self.memory_manager = SimpleMemoryManager(module_name)
                finally:
                    mem_logger.setLevel(original_level)
            
            # Verificar se consegue ler coordenadas
            # Usar a função do movement_utils
            from movement.movement_utils_simple import get_coordinates_from_memory
            coords = get_coordinates_from_memory(self.memory_manager)
            
            if coords["x"] is None or coords["y"] is None or coords["z"] is None:
                return False, "Não foi possível ler coordenadas"
            
            # Validar ranges
            x, y, z = coords["x"], coords["y"], coords["z"]
            
            if not (0 <= x <= 10000):
                return False, f"Coordenada X fora do range: {x}"
                
            if not (0 <= y <= 10000):
                return False, f"Coordenada Y fora do range: {y}"
                
            if not (0 <= z <= 15):
                return False, f"Coordenada Z fora do range: {z}"
            
            return True, f"Coordenadas válidas: X={x}, Y={y}, Z={z}"
            
        except Exception as e:
            # Mensagens mais amigáveis para diferentes tipos de erro
            error_str = str(e)
            if "Error 299" in error_str or "ReadProcessMemory" in error_str:
                return False, "🎮 Aguardando PokeTibia iniciar..."
            elif "WinDLL" in error_str or "ctypes" in error_str:
                return False, "💻 Sistema não compatível (requer Windows)"
            elif "Process" in error_str and "not found" in error_str:
                return False, "🎮 PokeTibia não está rodando"
            elif "Access" in error_str and "denied" in error_str:
                return False, "🔒 Acesso negado (execute como administrador)"
            else:
                return False, f"⚠️ Erro de conexão com o jogo"
    
    def detect_stuck(self, current_pos: Dict[str, int]) -> bool:
        """
        Detecta se o personagem está preso.
        Retorna True se stuck.
        """
        if self.last_position is None:
            self.last_position = current_pos
            return False
        
        # Se posição não mudou
        if (current_pos["x"] == self.last_position["x"] and 
            current_pos["y"] == self.last_position["y"]):
            self.stuck_counter += 1
        else:
            self.stuck_counter = 0
            self.last_position = current_pos
        
        # Considerado stuck após 3 tentativas sem movimento
        return self.stuck_counter >= 3
    
    def full_system_check(self) -> Tuple[bool, Dict[str, any]]:
        """
        Verificação completa do sistema.
        Retorna (tudo_ok, detalhes).
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "checks": {}
        }
        
        all_ok = True
        
        # 1. Verificar se jogo está rodando
        game_running = self.check_game_running()
        results["checks"]["game_running"] = {
            "status": game_running,
            "message": "Jogo rodando" if game_running else f"{GAME_PROCESS_NAME} não encontrado"
        }
        all_ok &= game_running
        
        # 2. Validar endereços de memória
        if game_running:
            addr_valid, addr_msg = self.validate_memory_addresses()
            results["checks"]["memory_addresses"] = {
                "status": addr_valid,
                "message": addr_msg
            }
            all_ok &= addr_valid
        
        # 3. Verificar arquivos necessários
        required_files = [
            "config/config.json",
            "paths/",
            "saved_states/"
        ]
        
        for file_path in required_files:
            exists = os.path.exists(file_path)
            results["checks"][f"file_{file_path}"] = {
                "status": exists,
                "message": f"{'Existe' if exists else 'Não encontrado'}: {file_path}"
            }
            all_ok &= exists
        
        # 4. Verificar configuração
        config_valid = bool(self.config.get("pointer_chains"))
        results["checks"]["configuration"] = {
            "status": config_valid,
            "message": "Configuração válida" if config_valid else "Configuração incompleta"
        }
        all_ok &= config_valid
        
        results["overall_status"] = all_ok
        self.last_check = results
        
        return all_ok, results
    
    def print_status_report(self):
        """Imprime relatório visual do status."""
        ok, results = self.full_system_check()
        
        print("\n" + "="*60)
        print("           HEALTH CHECK - POKETIBIA BOT")
        print("="*60)
        print(f"Timestamp: {results['timestamp']}")
        print("="*60)
        
        for check_name, check_data in results["checks"].items():
            status_icon = "✅" if check_data["status"] else "❌"
            check_label = check_name.replace("_", " ").title()
            print(f"{status_icon} {check_label}: {check_data['message']}")
        
        print("="*60)
        overall_icon = "✅" if ok else "❌"
        overall_msg = "SISTEMA OK" if ok else "PROBLEMAS DETECTADOS"
        print(f"\n{overall_icon} STATUS GERAL: {overall_msg}\n")
        
        if not ok:
            print("⚠️  Resolva os problemas antes de continuar!")
            print("💡 Dica: Use a opção 4 no menu para reconfigurar\n")
    
    def auto_recovery_attempt(self) -> bool:
        """
        Tenta recuperação automática de problemas comuns.
        Retorna True se recuperação bem-sucedida.
        """
        logger.info("🔄 Configurando sistema automaticamente...")
        
        # Criar diretórios faltantes
        for directory in ["paths", "saved_states", "logs"]:
            if not os.path.exists(directory):
                try:
                    os.makedirs(directory)
                    logger.info(f"Diretório criado: {directory}")
                except Exception as e:
                    logger.error(f"Erro ao criar {directory}: {e}")
        
        # Recarregar configuração
        self.config = self.load_config()
        
        # Reinicializar memory manager
        try:
            module_name = self.config.get("module_name", GAME_PROCESS_NAME)
            # Temporariamente desabilitar logs do memory manager
            import logging
            mem_logger = logging.getLogger('memory.memory_manager')
            original_level = mem_logger.level
            mem_logger.setLevel(logging.WARNING)
            try:
                self.memory_manager = SimpleMemoryManager(module_name)
            finally:
                mem_logger.setLevel(original_level)
        except:
            pass
        
        # Verificar novamente
        ok, _ = self.full_system_check()
        return ok


def run_startup_checks(verbose=True) -> bool:
    """
    Executa verificações na inicialização.
    Retorna True se tudo OK.
    """
    health = HealthCheck()
    
    if verbose:
        health.print_status_report()
    
    ok, _ = health.full_system_check()
    
    if not ok:
        if verbose:
            print("\n🔄 Configurando sistema...")
        if health.auto_recovery_attempt():
            if verbose:
                print("✅ Recuperação bem-sucedida!")
            return True
        else:
            if verbose:
                print("❌ Recuperação falhou. Intervenção manual necessária.")
            return False
    
    return True


if __name__ == "__main__":
    # Teste do health check
    if run_startup_checks():
        print("\n✅ Bot pronto para executar!")
    else:
        print("\n❌ Corrija os problemas antes de continuar.")