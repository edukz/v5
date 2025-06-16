"""
Sistema de Configuração Assistida para PokeTibia Bot
====================================================
Facilita a configuração inicial com:
1. Detecção de versão do cliente
2. Perfis salvos para reutilização
3. Validação automática
4. Guia passo-a-passo simplificado

Integrado com o novo sistema de auto-detecção de memória.
"""

import json
import os
import hashlib
import time
import ctypes
import psutil
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Importar utilitários
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from memory.memory_manager import SimpleMemoryManager
from utils.unified_logging import get_logger
from config.constants import GAME_PROCESS_NAME

# Importar novo sistema de auto-detecção
try:
    from .auto_config_integration import ConfigurationManager, integrate_with_bot
    USE_NEW_SYSTEM = True
except ImportError:
    USE_NEW_SYSTEM = False

logger = get_logger(__name__)

class ConfigProfile:
    """Perfil de configuração para uma versão específica do cliente."""
    
    def __init__(self, name: str, game_hash: str, addresses: Dict[str, int]):
        self.name = name
        self.game_hash = game_hash
        self.addresses = addresses
        self.created_at = datetime.now().isoformat()
        self.last_used = datetime.now().isoformat()
        self.success_count = 0
        
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "game_hash": self.game_hash,
            "addresses": self.addresses,
            "created_at": self.created_at,
            "last_used": self.last_used,
            "success_count": self.success_count
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'ConfigProfile':
        profile = ConfigProfile(
            data["name"],
            data["game_hash"],
            data["addresses"]
        )
        profile.created_at = data.get("created_at", datetime.now().isoformat())
        profile.last_used = data.get("last_used", datetime.now().isoformat())
        profile.success_count = data.get("success_count", 0)
        return profile


class ConfigWizard:
    """
    Assistente de configuração inteligente.
    Simplifica o processo de configuração inicial.
    """
    
    def __init__(self):
        self.profiles_file = "config/address_profiles.json"
        self.profiles: List[ConfigProfile] = []
        self.memory_manager = None
        self.load_profiles()
        
    def load_profiles(self):
        """Carrega perfis salvos anteriormente."""
        if os.path.exists(self.profiles_file):
            try:
                with open(self.profiles_file, 'r') as f:
                    data = json.load(f)
                    self.profiles = [ConfigProfile.from_dict(p) for p in data.get("profiles", [])]
                    logger.info(f"Carregados {len(self.profiles)} perfis de configuração")
            except Exception as e:
                logger.error(f"Erro ao carregar perfis: {e}")
                self.profiles = []
        
    def save_profiles(self):
        """Salva perfis no arquivo."""
        try:
            os.makedirs(os.path.dirname(self.profiles_file), exist_ok=True)
            data = {
                "profiles": [p.to_dict() for p in self.profiles],
                "last_updated": datetime.now().isoformat()
            }
            with open(self.profiles_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info("Perfis salvos com sucesso")
        except Exception as e:
            logger.error(f"Erro ao salvar perfis: {e}")
    
    def get_game_hash(self) -> Optional[str]:
        """Calcula hash do executável do jogo para identificar versão."""
        try:
            # Encontrar processo do jogo
            game_path = None
            for proc in psutil.process_iter(['name', 'exe']):
                if proc.info['name'] == GAME_PROCESS_NAME:
                    game_path = proc.info['exe']
                    break
            
            if not game_path:
                return None
                
            # Calcular hash do arquivo
            hash_md5 = hashlib.md5()
            with open(game_path, "rb") as f:
                # Ler apenas primeiros 1MB para performance
                chunk = f.read(1024 * 1024)
                hash_md5.update(chunk)
            
            return hash_md5.hexdigest()
        except Exception as e:
            logger.error(f"Erro ao calcular hash do jogo: {e}")
            return None
    
    def find_matching_profile(self, game_hash: str) -> Optional[ConfigProfile]:
        """Procura perfil compatível com a versão atual."""
        for profile in self.profiles:
            if profile.game_hash == game_hash:
                return profile
        return None
    
    def validate_addresses(self, addresses: Dict[str, int]) -> bool:
        """Valida se os endereços estão funcionando."""
        try:
            if not self.memory_manager:
                # Carregar config para pegar module_name
                config = {}
                config_file = "config/config.json"
                if os.path.exists(config_file):
                    with open(config_file, 'r') as f:
                        config = json.load(f)
                module_name = config.get("module_name", GAME_PROCESS_NAME)
                self.memory_manager = SimpleMemoryManager(module_name)
            
            # Tentar ler coordenadas
            x = self.memory_manager.read_memory_direct(addresses["x"])
            y = self.memory_manager.read_memory_direct(addresses["y"]) 
            z = self.memory_manager.read_memory_direct(addresses["z"])
            
            # Validar ranges esperados
            if x is None or y is None or z is None:
                return False
                
            # Coordenadas devem estar em ranges razoáveis
            if not (0 <= x <= 10000 and 0 <= y <= 10000 and 0 <= z <= 15):
                return False
                
            logger.info(f"Endereços validados! Posição atual: X={x}, Y={y}, Z={z}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao validar endereços: {e}")
            return False
    
    def guided_search(self) -> Optional[Dict[str, int]]:
        """
        Busca guiada por coordenadas.
        Pede ao usuário para se mover para posições específicas.
        """
        print("\n" + "="*60)
        print("        BUSCA ASSISTIDA DE ENDEREÇOS")
        print("="*60)
        print("\nVamos encontrar os endereços das coordenadas!")
        print("Siga as instruções cuidadosamente.\n")
        
        try:
            # Passo 1: Posição inicial conhecida
            input("1. Vá para uma posição com coordenadas conhecidas (ex: templo)\n   Pressione ENTER quando estiver pronto...")
            
            print("\nDigite as coordenadas atuais do seu personagem:")
            x1 = int(input("Coordenada X: "))
            y1 = int(input("Coordenada Y: "))
            z1 = int(input("Coordenada Z: "))
            
            # Escanear memória por esses valores
            print("\nEscaneando memória...")
            candidates_x = self.scan_memory_for_value(x1)
            candidates_y = self.scan_memory_for_value(y1)
            candidates_z = self.scan_memory_for_value(z1)
            
            print(f"Encontrados: {len(candidates_x)} candidatos para X, "
                  f"{len(candidates_y)} para Y, {len(candidates_z)} para Z")
            
            # Passo 2: Mover e filtrar
            input("\n2. Agora mova EXATAMENTE 1 SQM para LESTE (direita)\n   Pressione ENTER após mover...")
            
            # Filtrar endereços que mudaram corretamente
            final_x = self.filter_changed_addresses(candidates_x, x1 + 1)
            final_y = self.filter_changed_addresses(candidates_y, y1)  # Y não muda
            final_z = self.filter_changed_addresses(candidates_z, z1)  # Z não muda
            
            if final_x and final_y and final_z:
                addresses = {
                    "x": final_x[0],
                    "y": final_y[0],
                    "z": final_z[0]
                }
                
                if self.validate_addresses(addresses):
                    print("\n✅ Endereços encontrados com sucesso!")
                    return addresses
                    
        except Exception as e:
            logger.error(f"Erro na busca guiada: {e}")
            
        return None
    
    def scan_memory_for_value(self, value: int) -> List[int]:
        """Escaneia memória procurando por um valor específico."""
        # Simplificado - em produção usaria técnicas mais avançadas
        addresses = []
        
        # Por ora, retorna lista vazia (implementação futura)
        # Requer técnicas avançadas de memory scanning
        return addresses
    
    def filter_changed_addresses(self, candidates: List[int], expected_value: int) -> List[int]:
        """Filtra endereços que mudaram para o valor esperado."""
        # Simplificado - em produção verificaria cada candidato
        return []
    
    def quick_setup(self) -> bool:
        """
        Setup rápido usando perfis ou entrada manual.
        Retorna True se configuração foi bem-sucedida.
        """
        print("\n" + "="*60)
        print("     ASSISTENTE DE CONFIGURAÇÃO POKETIBIA BOT")
        print("="*60)
        
        # Verificar se jogo está rodando
        if not any(p.info['name'] == GAME_PROCESS_NAME for p in psutil.process_iter(['name'])):
            print(f"\n❌ ERRO: {GAME_PROCESS_NAME} não está rodando!")
            print("Por favor, inicie o jogo antes de configurar.")
            return False
        
        # Calcular hash da versão
        print("\n🔍 Detectando versão do cliente...")
        game_hash = self.get_game_hash()
        
        if game_hash:
            print(f"Hash do cliente: {game_hash[:8]}...")
            
            # Procurar perfil existente
            profile = self.find_matching_profile(game_hash)
            if profile:
                print(f"\n✅ Perfil encontrado: '{profile.name}'")
                print(f"Criado em: {profile.created_at[:10]}")
                print(f"Sucessos anteriores: {profile.success_count}")
                
                use_profile = input("\nDeseja usar este perfil? (S/n): ").strip().lower()
                if use_profile != 'n':
                    if self.validate_addresses(profile.addresses):
                        # Atualizar config.json
                        self.update_config(profile.addresses)
                        profile.success_count += 1
                        profile.last_used = datetime.now().isoformat()
                        self.save_profiles()
                        print("\n✅ Configuração aplicada com sucesso!")
                        return True
                    else:
                        print("\n❌ Perfil não funciona mais. Vamos reconfigurar.")
        
        # Configuração manual
        print("\n📝 CONFIGURAÇÃO MANUAL")
        print("Você precisará usar o Cheat Engine para encontrar os endereços.")
        print("\nOpções:")
        print("1. Tentar busca assistida (experimental)")
        print("2. Inserir endereços do Cheat Engine")
        print("3. Cancelar")
        
        choice = input("\nEscolha (1-3): ").strip()
        
        if choice == "1":
            addresses = self.guided_search()
            if addresses:
                self.save_new_profile(game_hash, addresses)
                self.update_config(addresses)
                return True
                
        elif choice == "2":
            print("\n📋 Use o Cheat Engine para encontrar os endereços X, Y e Z")
            print("Depois cole aqui no formato do CE (ex: P->010B249C)\n")
            
            try:
                from coordinates.conversor_de_eixos import extract_address, parse_address
                
                x_str = input("Endereço X: ").strip()
                y_str = input("Endereço Y: ").strip()
                z_str = input("Endereço Z: ").strip()
                
                addresses = {
                    "x": parse_address(x_str),
                    "y": parse_address(y_str),
                    "z": parse_address(z_str)
                }
                
                if self.validate_addresses(addresses):
                    self.save_new_profile(game_hash, addresses)
                    self.update_config(addresses)
                    print("\n✅ Configuração salva com sucesso!")
                    return True
                else:
                    print("\n❌ Endereços inválidos. Verifique e tente novamente.")
                    
            except Exception as e:
                print(f"\n❌ Erro ao processar endereços: {e}")
        
        return False
    
    def save_new_profile(self, game_hash: str, addresses: Dict[str, int]):
        """Salva novo perfil de configuração."""
        name = input("\nNome para este perfil (ex: 'PokeTibia v1.0'): ").strip()
        if not name:
            name = f"Perfil {datetime.now().strftime('%Y%m%d')}"
            
        profile = ConfigProfile(name, game_hash or "unknown", addresses)
        profile.success_count = 1
        
        # Remover perfil antigo com mesmo hash se existir
        self.profiles = [p for p in self.profiles if p.game_hash != game_hash]
        self.profiles.append(profile)
        
        self.save_profiles()
        print(f"\n💾 Perfil '{name}' salvo com sucesso!")
    
    def update_config(self, addresses: Dict[str, int]):
        """Atualiza config.json com novos endereços."""
        config_file = "config/config.json"
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                
            config["pointer_chains"] = {
                "x": {"base_offset": addresses["x"], "offsets": []},
                "y": {"base_offset": addresses["y"], "offsets": []},
                "z": {"base_offset": addresses["z"], "offsets": []},
            }
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
                
            logger.info("config.json atualizado com novos endereços")
            
        except Exception as e:
            logger.error(f"Erro ao atualizar config.json: {e}")


def run_config_wizard():
    """Executa o assistente de configuração."""
    # Se o novo sistema estiver disponível, usar ele
    if USE_NEW_SYSTEM:
        print("\n🚀 Usando novo sistema de auto-detecção...")
        time.sleep(1)
        if integrate_with_bot():
            print("\n🎉 Bot configurado e pronto para usar!")
            print("Execute 'python start_bot.py' para começar.")
        else:
            print("\n❌ Auto-detecção falhou. Tentando método tradicional...")
            wizard = ConfigWizard()
            if wizard.quick_setup():
                print("\n🎉 Bot configurado e pronto para usar!")
                print("Execute 'python start_bot.py' para começar.")
            else:
                print("\n❌ Configuração não concluída.")
                print("Tente novamente ou use a opção 8 no menu principal.")
    else:
        # Usar sistema antigo se o novo não estiver disponível
        wizard = ConfigWizard()
        
        if wizard.quick_setup():
            print("\n🎉 Bot configurado e pronto para usar!")
            print("Execute 'python start_bot.py' para começar.")
        else:
            print("\n❌ Configuração não concluída.")
            print("Tente novamente ou use a opção 8 no menu principal.")


if __name__ == "__main__":
    run_config_wizard()