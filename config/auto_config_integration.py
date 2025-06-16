"""
Integração do sistema de auto-detecção de endereços com o bot principal.
Fornece interface unificada para detecção automática de coordenadas.
"""

import os
import sys
import time
import json
import ctypes
import psutil
from typing import Dict, Optional, Any
from utils.unified_logging import get_logger
from utils.ui_logger import ui_info, ui_success, ui_error, ui_warning

logger = get_logger(__name__)


class ConfigurationManager:
    """Gerenciador principal de configuração automática."""
    
    def __init__(self):
        self.process_handle = None
        self.process_id = None
        self.game_process_name = "PokeAlliance_dx.exe"
        
    def find_game_process(self) -> bool:
        """
        Encontra o processo do jogo.
        
        Returns:
            bool: True se processo foi encontrado
        """
        ui_info("🔍 Procurando processo do jogo...")
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                if proc.info['name'] == self.game_process_name:
                    self.process_id = proc.info['pid']
                    ui_success(f"✅ Processo encontrado! PID: {self.process_id}")
                    return True
                    
        except Exception as e:
            logger.error(f"Erro ao procurar processo: {e}")
            
        ui_error(f"❌ Processo '{self.game_process_name}' não encontrado!")
        ui_info("💡 Certifique-se de que o jogo está rodando.")
        return False
    
    def open_process_handle(self) -> bool:
        """
        Abre handle para o processo do jogo.
        
        Returns:
            bool: True se handle foi aberto com sucesso
        """
        if not self.process_id:
            return False
            
        try:
            # Windows-only implementation
            if os.name == 'nt':
                import ctypes
                from ctypes import wintypes
                
                # Constants for memory access
                PROCESS_VM_READ = 0x0010
                PROCESS_QUERY_INFORMATION = 0x0400
                PROCESS_VM_OPERATION = 0x0008
                REQUIRED_ACCESS = PROCESS_VM_READ | PROCESS_QUERY_INFORMATION | PROCESS_VM_OPERATION
                
                kernel32 = ctypes.windll.kernel32
                self.process_handle = kernel32.OpenProcess(
                    REQUIRED_ACCESS, False, self.process_id
                )
                
                if self.process_handle:
                    ui_success("✅ Handle do processo aberto com sucesso!")
                    return True
                else:
                    ui_error("❌ Falha ao abrir handle do processo!")
                    ui_info("💡 Tente executar o bot como administrador.")
                    return False
            else:
                ui_error("❌ Sistema não é Windows - auto-detecção não suportada")
                return False
                
        except Exception as e:
            ui_error(f"❌ Erro ao abrir handle: {e}")
            return False
    
    def run_auto_detection(self) -> Optional[Dict[str, int]]:
        """
        Executa detecção automática de endereços usando Double Scan.
        
        Returns:
            Dict com endereços encontrados ou None
        """
        try:
            # Import estratégias de detecção
            from config.memory.strategies.double_scan import DoubleScanStrategy
            from config.memory.regions import scan_memory_regions
            
            ui_info("🚀 Iniciando detecção automática com DOUBLE SCAN...")
            
            # Escanear regiões de memória
            ui_info("📊 Escaneando regiões de memória...")
            regions = scan_memory_regions(self.process_handle)
            
            if not regions:
                ui_error("❌ Nenhuma região de memória encontrada!")
                return None
                
            ui_success(f"✅ {len(regions)} regiões encontradas")
            
            # Executar Double Scan interativo
            scanner = DoubleScanStrategy()
            
            ui_info("🎯 Iniciando Double Scan interativo...")
            ui_info("💡 Este é o método original onde você fornece 2 conjuntos de coordenadas!")
            
            addresses = scanner.interactive_scan(regions, self.process_handle)
            
            if addresses:
                ui_success("✅ Endereços encontrados via Double Scan!")
                return addresses
            else:
                ui_warning("⚠️ Double Scan falhou, tentando auto-detecção...")
                
                # Fallback para auto-detecção
                try:
                    from config.memory.strategies.auto_detect import AutoDetectStrategy
                    detector = AutoDetectStrategy()
                    
                    ui_info("🔍 Tentando detecção automática...")
                    addresses = detector.auto_detect(regions, self.process_handle)
                    
                    if addresses:
                        ui_success("✅ Endereços encontrados automaticamente!")
                        return addresses
                    else:
                        ui_error("❌ Todas as estratégias de detecção falharam")
                        return None
                        
                except ImportError:
                    ui_error("❌ Sistema de auto-detecção não disponível")
                    return None
                    
        except ImportError as e:
            ui_error("❌ Componentes de auto-detecção não disponíveis")
            ui_info("💡 Sistema de detecção automática ainda não está totalmente implementado")
            logger.error(f"Import error: {e}")
            return None
            
        except Exception as e:
            ui_error(f"❌ Erro durante auto-detecção: {e}")
            logger.error(f"Auto-detection error: {e}")
            return None
    
    def save_addresses_to_config(self, addresses: Dict[str, int]) -> bool:
        """
        Salva endereços encontrados na configuração.
        
        Args:
            addresses: Dicionário com endereços X, Y, Z
            
        Returns:
            bool: True se salvou com sucesso
        """
        try:
            config_file = "config/config.json"
            
            # Carregar config existente
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Atualizar pointer_chains
            config['pointer_chains'] = {
                'x': {'base_offset': addresses['x'], 'offsets': []},
                'y': {'base_offset': addresses['y'], 'offsets': []}, 
                'z': {'base_offset': addresses['z'], 'offsets': []}
            }
            
            # Salvar config atualizada
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            ui_success("✅ Configuração salva com sucesso!")
            
            # Mostrar endereços salvos
            ui_info("📋 Endereços configurados:")
            ui_info(f"  X: 0x{addresses['x']:X} ({addresses['x']})")
            ui_info(f"  Y: 0x{addresses['y']:X} ({addresses['y']})")
            ui_info(f"  Z: 0x{addresses['z']:X} ({addresses['z']})")
            
            return True
            
        except Exception as e:
            ui_error(f"❌ Erro ao salvar configuração: {e}")
            logger.error(f"Save config error: {e}")
            return False
    
    def test_addresses(self, addresses: Dict[str, int]) -> bool:
        """
        Testa se os endereços estão funcionando.
        
        Args:
            addresses: Dicionário com endereços para testar
            
        Returns:
            bool: True se endereços funcionam
        """
        try:
            ui_info("🧪 Testando endereços encontrados...")
            
            if os.name != 'nt':
                ui_warning("⚠️ Teste de endereços disponível apenas no Windows")
                return True  # Assume válido em outros sistemas
            
            # Testar leitura de cada endereço
            kernel32 = ctypes.windll.kernel32
            
            for coord, addr in addresses.items():
                try:
                    buffer = ctypes.c_int32()
                    bytes_read = ctypes.c_size_t()
                    
                    result = kernel32.ReadProcessMemory(
                        self.process_handle,
                        ctypes.c_void_p(addr),
                        ctypes.byref(buffer),
                        ctypes.sizeof(buffer),
                        ctypes.byref(bytes_read)
                    )
                    
                    if result and bytes_read.value == 4:
                        value = buffer.value
                        ui_success(f"  {coord.upper()}: {value}")
                        
                        # Validar se o valor está em range esperado
                        if coord in ['x', 'y'] and not (0 <= value <= 10000):
                            ui_warning(f"⚠️ Valor de {coord.upper()} fora do range esperado: {value}")
                        elif coord == 'z' and not (0 <= value <= 15):
                            ui_warning(f"⚠️ Valor de {coord.upper()} fora do range esperado: {value}")
                    else:
                        ui_error(f"❌ Falha ao ler {coord.upper()}")
                        return False
                        
                except Exception as e:
                    ui_error(f"❌ Erro ao testar {coord.upper()}: {e}")
                    return False
            
            ui_success("✅ Todos os endereços testados com sucesso!")
            return True
            
        except Exception as e:
            ui_error(f"❌ Erro durante teste: {e}")
            logger.error(f"Test addresses error: {e}")
            return False
    
    def cleanup(self):
        """Limpa recursos utilizados."""
        if self.process_handle and os.name == 'nt':
            try:
                ctypes.windll.kernel32.CloseHandle(self.process_handle)
                self.process_handle = None
            except:
                pass


def integrate_with_bot() -> bool:
    """
    Função principal de integração com o bot.
    
    Returns:
        bool: True se detecção e configuração foram bem-sucedidas
    """
    ui_info("🔧 SISTEMA DE AUTO-DETECÇÃO DE ENDEREÇOS")
    ui_info("=" * 50)
    
    manager = ConfigurationManager()
    
    try:
        # Verificar se é Windows
        if os.name != 'nt':
            ui_error("❌ Auto-detecção disponível apenas no Windows")
            ui_info("💡 Use a opção 'Entrada Manual' no menu de configuração")
            return False
        
        # Passo 1: Encontrar processo
        if not manager.find_game_process():
            return False
        
        # Passo 2: Abrir handle
        if not manager.open_process_handle():
            return False
        
        # Passo 3: Executar detecção
        addresses = manager.run_auto_detection()
        
        if not addresses:
            ui_error("❌ Não foi possível detectar endereços automaticamente")
            ui_info("💡 Tente usar a opção 'Entrada Manual' no menu")
            return False
        
        # Passo 4: Testar endereços
        if not manager.test_addresses(addresses):
            ui_error("❌ Endereços detectados não passaram no teste")
            return False
        
        # Passo 5: Salvar configuração
        if not manager.save_addresses_to_config(addresses):
            ui_error("❌ Falha ao salvar configuração")
            return False
        
        ui_success("🎉 AUTO-DETECÇÃO CONCLUÍDA COM SUCESSO!")
        ui_info("✅ Bot configurado e pronto para uso!")
        
        return True
        
    except Exception as e:
        ui_error(f"❌ Erro inesperado: {e}")
        logger.error(f"Integration error: {e}")
        return False
        
    finally:
        manager.cleanup()


def run_double_scan_only() -> bool:
    """
    Executa apenas o Double Scan (método original).
    
    Returns:
        bool: True se endereços foram encontrados
    """
    ui_info("🎯 DOUBLE SCAN - MÉTODO ORIGINAL")
    ui_info("=" * 50)
    ui_info("Este é o método que você usava antes:")
    ui_info("1. Você fornece suas coordenadas atuais (X, Y, Z)")
    ui_info("2. Sistema faz primeiro scan")
    ui_info("3. Você se move no jogo")
    ui_info("4. Você fornece novas coordenadas (X, Y, Z)")
    ui_info("5. Sistema encontra os endereços automaticamente!")
    
    manager = ConfigurationManager()
    
    try:
        # Verificar Windows
        if os.name != 'nt':
            ui_error("❌ Double Scan disponível apenas no Windows")
            return False
        
        # Encontrar processo
        if not manager.find_game_process():
            return False
        
        # Abrir handle
        if not manager.open_process_handle():
            return False
        
        # Import e executar Double Scan
        from config.memory.strategies.double_scan import DoubleScanStrategy
        from config.memory.regions import scan_memory_regions
        
        # Escanear regiões
        ui_info("📊 Escaneando regiões de memória...")
        regions = scan_memory_regions(manager.process_handle)
        
        if not regions:
            ui_error("❌ Nenhuma região de memória encontrada!")
            return False
            
        ui_success(f"✅ {len(regions)} regiões encontradas")
        
        # Executar Double Scan
        scanner = DoubleScanStrategy()
        addresses = scanner.interactive_scan(regions, manager.process_handle)
        
        if addresses:
            # Testar endereços
            if manager.test_addresses(addresses):
                # Salvar configuração
                if manager.save_addresses_to_config(addresses):
                    ui_success("🎉 DOUBLE SCAN CONCLUÍDO COM SUCESSO!")
                    return True
        
        ui_error("❌ Double Scan falhou")
        return False
        
    except Exception as e:
        ui_error(f"❌ Erro durante Double Scan: {e}")
        return False
        
    finally:
        manager.cleanup()


def run_pattern_search() -> bool:
    """
    Executa busca por padrões conhecidos de coordenadas.
    
    Returns:
        bool: True se endereços foram encontrados
    """
    ui_info("🔍 BUSCA POR PADRÕES - MÉTODO RÁPIDO")
    ui_info("=" * 50)
    ui_info("Este método busca padrões conhecidos de coordenadas:")
    ui_info("• Procura por estruturas XYZ típicas na memória")
    ui_info("• Usa heurísticas para encontrar endereços rapidamente")
    ui_info("• Método mais rápido mas menos preciso que Double Scan")
    
    manager = ConfigurationManager()
    
    try:
        if os.name != 'nt':
            ui_error("❌ Busca por padrões disponível apenas no Windows")
            return False
        
        if not manager.find_game_process() or not manager.open_process_handle():
            return False
        
        # Import e executar Pattern Search
        from config.memory.strategies.pattern_search import PatternSearchStrategy
        from config.memory.regions import scan_memory_regions
        
        ui_info("📊 Escaneando regiões de memória...")
        regions = scan_memory_regions(manager.process_handle)
        
        if not regions:
            ui_error("❌ Nenhuma região de memória encontrada!")
            return False
            
        ui_success(f"✅ {len(regions)} regiões encontradas")
        
        # Executar Pattern Search
        searcher = PatternSearchStrategy()
        addresses = searcher.search_coordinate_patterns(regions, manager.process_handle)
        
        if addresses:
            if manager.test_addresses(addresses):
                if manager.save_addresses_to_config(addresses):
                    ui_success("🎉 BUSCA POR PADRÕES CONCLUÍDA COM SUCESSO!")
                    return True
        
        ui_error("❌ Busca por padrões falhou")
        return False
        
    except Exception as e:
        ui_error(f"❌ Erro durante busca por padrões: {e}")
        return False
        
    finally:
        manager.cleanup()


def run_auto_detect_strategy() -> bool:
    """
    Executa auto-detecção com heurísticas avançadas.
    
    Returns:
        bool: True se endereços foram encontrados
    """
    ui_info("🤖 AUTO-DETECÇÃO HEURÍSTICA - MÉTODO INTELIGENTE")
    ui_info("=" * 50)
    ui_info("Este método usa inteligência artificial para encontrar coordenadas:")
    ui_info("• Analisa padrões de mudança na memória")
    ui_info("• Usa algoritmos heurísticos avançados")
    ui_info("• Pode encontrar endereços sem interação do usuário")
    
    manager = ConfigurationManager()
    
    try:
        if os.name != 'nt':
            ui_error("❌ Auto-detecção disponível apenas no Windows")
            return False
        
        if not manager.find_game_process() or not manager.open_process_handle():
            return False
        
        from config.memory.strategies.auto_detect import AutoDetectStrategy
        from config.memory.regions import scan_memory_regions
        
        ui_info("📊 Escaneando regiões de memória...")
        regions = scan_memory_regions(manager.process_handle)
        
        if not regions:
            ui_error("❌ Nenhuma região de memória encontrada!")
            return False
            
        ui_success(f"✅ {len(regions)} regiões encontradas")
        
        # Executar Auto-detecção
        detector = AutoDetectStrategy()
        addresses = detector.auto_detect(regions, manager.process_handle)
        
        if not addresses:
            ui_warning("⚠️ Auto-detecção falhou, tentando detecção guiada...")
            addresses = detector.guided_detection(regions, manager.process_handle)
        
        if addresses:
            if manager.test_addresses(addresses):
                if manager.save_addresses_to_config(addresses):
                    ui_success("🎉 AUTO-DETECÇÃO CONCLUÍDA COM SUCESSO!")
                    return True
        
        ui_error("❌ Auto-detecção falhou")
        return False
        
    except Exception as e:
        ui_error(f"❌ Erro durante auto-detecção: {e}")
        return False
        
    finally:
        manager.cleanup()


def show_auto_config_menu():
    """Mostra menu de configuração automática com todas as estratégias."""
    try:
        ui_info("🔧 MENU DE DETECÇÃO DE ENDEREÇOS")
        ui_info("=" * 60)
        
        ui_info("Estratégias disponíveis:")
        ui_info("1. 🎯 Double Scan (recomendado - método original)")
        ui_info("2. 🔍 Busca por Padrões (rápido - heurísticas)")
        ui_info("3. 🤖 Auto-detecção Inteligente (experimental)")
        ui_info("4. 🔧 Procurar processo do jogo")
        ui_info("5. 🧪 Testar configuração atual")
        ui_info("0. 🔙 Voltar")
        
        ui_info("\n💡 RECOMENDAÇÕES:")
        ui_info("   • Primeira vez: Use Double Scan (mais preciso)")
        ui_info("   • Configuração rápida: Use Busca por Padrões")
        ui_info("   • Método avançado: Use Auto-detecção Inteligente")
        
        choice = input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            run_double_scan_only()
        elif choice == "2":
            run_pattern_search()
        elif choice == "3":
            run_auto_detect_strategy()
        elif choice == "4":
            manager = ConfigurationManager()
            manager.find_game_process()
        elif choice == "5":
            test_current_config()
        elif choice == "0":
            return
        else:
            ui_error("❌ Opção inválida!")
            
        # Perguntar se quer tentar outro método
        if choice in ["1", "2", "3"]:
            try:
                retry = input("\n🔄 Deseja tentar outro método? (s/N): ").strip().lower()
                if retry.startswith('s'):
                    show_auto_config_menu()
            except:
                pass
            
    except KeyboardInterrupt:
        ui_info("\n🔄 Menu interrompido pelo usuário")
    except Exception as e:
        ui_error(f"❌ Erro no menu: {e}")


def test_current_config():
    """Testa a configuração atual."""
    try:
        ui_info("🧪 TESTE DA CONFIGURAÇÃO ATUAL")
        ui_info("=" * 50)
        
        # Carregar configuração
        with open("config/config.json", 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        pointer_chains = config.get('pointer_chains', {})
        
        if not pointer_chains:
            ui_error("❌ Nenhuma configuração de coordenadas encontrada!")
            return
        
        # Extrair endereços
        addresses = {}
        for coord, chain in pointer_chains.items():
            if isinstance(chain, dict) and 'base_offset' in chain:
                addresses[coord] = chain['base_offset']
        
        if not addresses:
            ui_error("❌ Endereços não configurados!")
            return
        
        # Testar endereços
        manager = ConfigurationManager()
        
        if manager.find_game_process() and manager.open_process_handle():
            if manager.test_addresses(addresses):
                ui_success("✅ Configuração atual está funcionando!")
            else:
                ui_error("❌ Configuração atual não está funcionando!")
        else:
            ui_error("❌ Não foi possível conectar ao jogo para teste")
            
        manager.cleanup()
        
    except Exception as e:
        ui_error(f"❌ Erro no teste: {e}")
        logger.error(f"Test config error: {e}")


if __name__ == "__main__":
    integrate_with_bot()