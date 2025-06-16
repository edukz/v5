"""
Controller para configurações de coordenadas e perfis.
"""
import os
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from utils.unified_logging import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors
from utils.validation import Validator, ValidationError, ErrorHandler


class ConfigController(StandardErrorHandler):
    """Controller para gerenciar configurações de coordenadas e perfis."""
    
    def __init__(self):
        """Inicializa o controller de configurações."""
        self.logger = get_module_logger(__name__, self.__class__.__name__)
    
    @log_errors("deteccao_automatica", reraise=False)
    def run_auto_detection(self) -> bool:
        """
        Executa detecção automática de coordenadas.
        
        Returns:
            bool: True se detecção foi bem-sucedida
        """
        from config.auto_config_integration import integrate_with_bot
        
        # Usar UI logger para output visual
        from utils.ui_logger import ui_info
        ui_info("🔍 DETECÇÃO AUTOMÁTICA - DUPLO SCAN")
        ui_info("=" * 50)
        ui_info("Iniciando detecção automática de endereços...")
        
        result = integrate_with_bot()
        
        if result:
            self.handle_success(
                "deteccao_automatica",
                "Detecção automática concluída com sucesso"
            )
        else:
            self.handle_error(
                "deteccao_automatica", 
                Exception("Detecção automática falhou"), 
                {"result": result}
            )
        
        return result
    
    def configure_manual_addresses(self) -> bool:
        """
        Permite entrada manual de endereços de coordenadas.
        
        Returns:
            bool: True se configuração foi bem-sucedida
        """
        try:
            from config.config_utils import load_config, save_config
            
            from utils.safe_input import SafeInput
            
            print("\n⌨️ ENTRADA MANUAL DE ENDEREÇOS")
            print("=" * 50)
            print("Configure os endereços de memória para as coordenadas")
            print("Formatos aceitos: 0x1A2B3C (hex) ou 12345678 (decimal)\n")
            
            # Coleta endereços com validação integrada
            x_addr = SafeInput.get_memory_address("Endereço X")
            if x_addr is None:
                return False
                
            y_addr = SafeInput.get_memory_address("Endereço Y")
            if y_addr is None:
                return False
                
            z_addr = SafeInput.get_memory_address("Endereço Z")
            if z_addr is None:
                return False
            
            # Confirmação visual
            print("\n📋 Resumo dos endereços:")
            print(f"  X: 0x{x_addr:X} ({x_addr})")
            print(f"  Y: 0x{y_addr:X} ({y_addr})")
            print(f"  Z: 0x{z_addr:X} ({z_addr})")
            
            if not SafeInput.confirm("\nConfirmar configuração"):
                print("❌ Configuração cancelada")
                return False
            
            # Atualiza configuração
            config = load_config()
            if 'pointer_chains' not in config:
                config['pointer_chains'] = {}
                
            config['pointer_chains']['x'] = {'base_offset': x_addr, 'offsets': []}
            config['pointer_chains']['y'] = {'base_offset': y_addr, 'offsets': []}
            config['pointer_chains']['z'] = {'base_offset': z_addr, 'offsets': []}
            save_config(config)
            
            # Salvar também no arquivo de perfis se existir
            self._save_to_profiles(x_addr, y_addr, z_addr)
            
            print("\n✅ Endereços salvos com sucesso!")
            return True
            
        except ValidationError as e:
            result, message = ErrorHandler.handle_validation_error(e, self.logger)
            print(message)
            return result
        except Exception as e:
            result, message = ErrorHandler.handle_unexpected_error(e, "configuração manual", self.logger)
            print(message)
            return result
    
    def _save_to_profiles(self, x_addr: int, y_addr: int, z_addr: int):
        """Salva endereços no arquivo de perfis."""
        try:
            # Primeiro tenta usar AddressManager se disponível
            try:
                from config.memory_scanner import AddressManager
                manager = AddressManager()
                manager.save_profile()
                return
            except ImportError:
                # AddressManager não existe, usar fallback
                pass
            
            # Fallback: salvar diretamente no arquivo
            profiles_file = "config/address_profiles.json"
            profiles = {}
            
            # Carrega perfis existentes se houver
            if os.path.exists(profiles_file):
                try:
                    profiles = Validator.validate_json_file(profiles_file)
                except ValidationError:
                    # Se arquivo existir mas estiver corrompido, inicia novo
                    self.logger.warning("Arquivo de perfis corrompido, criando novo")
                    profiles = {}
            
            # Adiciona novo perfil
            from config.constants import GAME_PROCESS_NAME
            profile_name = GAME_PROCESS_NAME or "PokeAlliance_dx.exe"
            
            profiles[profile_name] = {
                "x": x_addr,
                "y": y_addr,
                "z": z_addr,
                "timestamp": datetime.now().isoformat()
            }
            
            # Salva perfis
            os.makedirs(os.path.dirname(profiles_file), exist_ok=True)
            with open(profiles_file, 'w') as f:
                json.dump(profiles, f, indent=4)
                
        except Exception as e:
            # Não falha a operação principal se erro ao salvar perfil
            self.logger.warning(f"Erro ao salvar perfil: {e}")
    
    def manage_profiles(self) -> bool:
        """
        Gerencia perfis salvos de coordenadas.
        
        Returns:
            bool: True se operação foi bem-sucedida
        """
        try:
            from config.auto_config_integration import show_auto_config_menu
            
            show_auto_config_menu()
            return True
            
        except Exception as e:
            self.logger.error(f"Erro no gerenciamento de perfis: {e}")
            print(f"\n❌ Erro no gerenciamento de perfis: {e}")
            return False
    
    def get_current_configuration(self) -> Optional[Dict[str, Any]]:
        """
        Obtém a configuração atual.
        
        Returns:
            Dict com configuração atual ou None se erro
        """
        try:
            from config.config_utils import load_config
            
            config = load_config()
            return config
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar configuração: {e}")
            return None
    
    def get_saved_profiles(self) -> Optional[Dict[str, Any]]:
        """
        Obtém perfis salvos.
        
        Returns:
            Dict com perfis salvos ou None se erro
        """
        try:
            # Verificar se existe arquivo de perfis
            profiles_file = "config/profiles.json"
            
            if os.path.exists(profiles_file):
                with open(profiles_file, 'r', encoding='utf-8') as f:
                    profiles = json.load(f)
                return profiles if profiles else {}
            else:
                # Criar arquivo vazio se não existir
                os.makedirs(os.path.dirname(profiles_file), exist_ok=True)
                with open(profiles_file, 'w', encoding='utf-8') as f:
                    json.dump({}, f, indent=2)
                return {}
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar perfis: {e}")
            return {}
    
    def save_profile(self, profile_name: str, profile_data: Dict[str, Any]) -> bool:
        """
        Salva um perfil de configuração.
        
        Args:
            profile_name: Nome do perfil
            profile_data: Dados do perfil
            
        Returns:
            bool: True se salvou com sucesso
        """
        try:
            profiles = self.get_saved_profiles()
            
            # Adicionar timestamp
            profile_data['created_at'] = datetime.now().isoformat()
            profile_data['name'] = profile_name
            
            profiles[profile_name] = profile_data
            
            # Salvar arquivo
            profiles_file = "config/profiles.json"
            os.makedirs(os.path.dirname(profiles_file), exist_ok=True)
            
            with open(profiles_file, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Perfil '{profile_name}' salvo com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar perfil: {e}")
            return False
    
    def display_current_config(self) -> None:
        """Exibe a configuração atual."""
        try:
            config = self.get_current_configuration()
            if not config:
                print("\n❌ Erro ao carregar configuração atual.")
                return
            
            print("\n⚙️ CONFIGURAÇÃO ATUAL")
            print("=" * 50)
            
            # Mostra coordenadas
            pointer_chains = config.get('pointer_chains', {})
            if pointer_chains:
                print("📍 Coordenadas configuradas:")
                for coord, data in pointer_chains.items():
                    if isinstance(data, dict) and 'base_offset' in data:
                        addr = data['base_offset']
                        print(f"  {coord.upper()}: 0x{addr:X} ({addr})")
            else:
                print("❌ Nenhuma coordenada configurada.")
            
            # Mostra outras configurações importantes
            recording = config.get('recording', {})
            if recording:
                print(f"\n🎥 Gravação:")
                print(f"  Intervalo: {recording.get('interval', 'N/A')}ms")
                print(f"  Max eventos: {recording.get('max_events', 'N/A')}")
            
            playback = config.get('playback', {})
            if playback:
                print(f"\n▶️ Reprodução:")
                print(f"  Delay: {playback.get('delay', 'N/A')}ms")
                print(f"  Precisão: {playback.get('precision', 'N/A')}")
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir configuração: {e}")
            print(f"\n❌ Erro ao exibir configuração: {e}")
    
    def display_saved_profiles(self) -> None:
        """Exibe perfis salvos."""
        try:
            profiles = self.get_saved_profiles()
            if not profiles:
                print("\n📋 Nenhum perfil salvo encontrado.")
                return
            
            print("\n📋 PERFIS SALVOS")
            print("=" * 50)
            
            for process_name, addresses in profiles.items():
                print(f"\n🎮 {process_name}")
                if isinstance(addresses, dict):
                    for coord, addr in addresses.items():
                        if isinstance(addr, (int, float)):
                            print(f"  {coord.upper()}: 0x{int(addr):X} ({int(addr)})")
                        else:
                            print(f"  {coord.upper()}: {addr}")
                else:
                    print(f"  Dados: {addresses}")
            
        except Exception as e:
            self.logger.error(f"Erro ao exibir perfis: {e}")
            print(f"\n❌ Erro ao exibir perfis: {e}")
    
    def run_coordinate_config_menu(self) -> bool:
        """
        Executa o menu de configuração de coordenadas.
        
        Returns:
            bool: True se usuário escolheu voltar normalmente
        """
        try:
            while True:
                print("\n⚙️ CONFIGURAÇÃO DE COORDENADAS")
                print("=" * 60)
                print("\n1. Detecção automática - Duplo Scan (recomendado)")
                print("2. Entrada manual de endereços conhecidos")
                print("3. Gerenciar perfis salvos")
                print("4. Ver configuração atual")
                print("5. Ver perfis salvos")
                print("0. Voltar")
                
                choice = input("\nDigite sua escolha: ").strip()
                
                try:
                    # Valida escolha do menu
                    choice = Validator.validate_choice(choice, "Opção do menu", ['0', '1', '2', '3', '4', '5'])
                    
                    if choice == '0':
                        return True
                    elif choice == '1':
                        self.run_auto_detection()
                        input("\nPressione ENTER para continuar...")
                    elif choice == '2':
                        self.configure_manual_addresses()
                        input("\nPressione ENTER para continuar...")
                    elif choice == '3':
                        self.manage_profiles()
                    elif choice == '4':
                        self.display_current_config()
                        input("\nPressione ENTER para continuar...")
                    elif choice == '5':
                        self.display_saved_profiles()
                        input("\nPressione ENTER para continuar...")
                        
                except ValidationError as e:
                    result, message = ErrorHandler.handle_validation_error(e, self.logger)
                    print(message)
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            print("\n\n🔄 Configuração interrompida pelo usuário.")
            return True
        except Exception as e:
            result, message = ErrorHandler.handle_unexpected_error(e, "menu de configuração", self.logger)
            print(message)
            time.sleep(2)
            return result