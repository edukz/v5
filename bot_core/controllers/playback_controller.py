"""
Controller para execução de caminhos.
Gerencia a reprodução de caminhos gravados.
"""
import os
import sys
import subprocess
import json
import time
from typing import List, Dict, Optional, Any, Tuple
from utils.unified_logging import get_logger
from config.constants import PATHS_DIR, DEFAULT_CONFIG_FILE
from validators.ui_helpers import UIHelper
from validators.path_validator import PathValidator
from favorites.favorites_manager import FavoritesManager
from analytics.analytics_manager import analytics_manager


class PlaybackController:
    """Gerencia a execução de caminhos gravados."""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.current_process: Optional[subprocess.Popen] = None
        self.ui_helper = UIHelper()
        self.validator = PathValidator()
        self.favorites_manager = FavoritesManager()
    
    def get_available_paths(self) -> List[str]:
        """
        Lista todos os caminhos disponíveis.
        
        Returns:
            Lista de nomes de arquivos de caminho
        """
        try:
            if not os.path.exists(PATHS_DIR):
                return []
            
            paths = [f for f in os.listdir(PATHS_DIR) if f.endswith('.json')]
            return sorted(paths)
            
        except Exception as e:
            self.logger.error(f"Erro ao listar caminhos: {e}")
            return []
    
    def load_path_info(self, path_file: str) -> Optional[Dict[str, Any]]:
        """
        Carrega informações de um arquivo de caminho.
        
        Args:
            path_file: Nome do arquivo
            
        Returns:
            Dicionário com informações do caminho ou None
        """
        try:
            path_full = os.path.join(PATHS_DIR, path_file)
            with open(path_full, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Verificar se é formato antigo (array) ou novo (objeto com metadata)
            if isinstance(data, list):
                # Formato antigo: apenas array de pontos
                info = {
                    'name': path_file,
                    'points': len(data),
                    'created': 'Formato antigo',
                    'total_time': 0,
                    'distance': 0
                }
            else:
                # Formato novo: objeto com path e metadata
                path_data = data.get('path', [])
                metadata = data.get('metadata', {})
                
                info = {
                    'name': path_file,
                    'points': len(path_data),
                    'created': metadata.get('created_at', 'Desconhecido'),
                    'total_time': metadata.get('total_time', 0),
                    'distance': metadata.get('total_distance', 0)
                }
            
            return info
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar info do caminho {path_file}: {e}")
            return None
    
    def play_path(self, path_file: str, config_file: Optional[str] = None) -> bool:
        """
        Executa um caminho gravado.
        
        Args:
            path_file: Nome do arquivo de caminho
            config_file: Arquivo de configuração opcional
            
        Returns:
            True se executado com sucesso
        """
        try:
            self.logger.info(f"Iniciando execução do caminho: {path_file}")
            
            # Usar configuração padrão se não especificada
            if not config_file:
                config_file = DEFAULT_CONFIG_FILE
            
            # Preparar comando - usar o mesmo Python que está executando o bot
            cmd = [
                sys.executable, "utils/direct_player.py",
                path_file,  # argumento posicional
                "--config", config_file
            ]
            
            # Configurar ambiente para UTF-8 e forçar uso de clean output
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['POKEBOT_CLEAN_OUTPUT'] = '1'  # Flag para ativar clean output
            
            # Executar player
            self.logger.debug(f"Executando comando: {' '.join(cmd)}")
            result = subprocess.run(cmd, env=env)
            
            if result.returncode == 0:
                self.logger.info("Execução concluída com sucesso")
                return True
            else:
                self.logger.error(f"Execução falhou com código: {result.returncode}")
                return False
                
        except FileNotFoundError:
            self.logger.error("Arquivo direct_player.py não encontrado")
            print("\n❌ Erro: Arquivo de execução não encontrado!")
            return False
            
        except KeyboardInterrupt:
            self.logger.info("Execução interrompida pelo usuário")
            print("\n⚠️ Execução interrompida!")
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao executar caminho: {e}", exc_info=True)
            print(f"\n❌ Erro ao executar caminho: {e}")
            return False
    
    def validate_path_file(self, path_file: str) -> tuple[bool, str]:
        """
        Valida um arquivo de caminho.
        
        Returns:
            (válido, mensagem de erro se inválido)
        """
        path_full = os.path.join(PATHS_DIR, path_file)
        
        if not os.path.exists(path_full):
            return False, "Arquivo não encontrado"
        
        try:
            with open(path_full, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Suportar ambos os formatos: novo (lista direta) e antigo (dict com 'path')
            if isinstance(data, list):
                # Novo formato: lista direta de ações
                if len(data) == 0:
                    return False, "Caminho vazio"
            elif isinstance(data, dict):
                # Formato antigo: dict com chave 'path'
                if 'path' not in data or not isinstance(data['path'], list):
                    return False, "Formato de arquivo inválido"
                
                if len(data['path']) == 0:
                    return False, "Caminho vazio"
            else:
                return False, "Formato de arquivo inválido"
            
            return True, ""
            
        except json.JSONDecodeError:
            return False, "Arquivo JSON inválido"
        except Exception as e:
            return False, f"Erro ao validar: {str(e)}"
    
    def get_path_statistics(self, path_file: str) -> Optional[Dict[str, Any]]:
        """
        Obtém estatísticas detalhadas de um caminho.
        
        Returns:
            Dicionário com estatísticas ou None
        """
        try:
            info = self.load_path_info(path_file)
            if not info:
                return None
            
            # Adicionar estatísticas calculadas
            if info['total_time'] > 0:
                info['avg_speed'] = info['distance'] / info['total_time']
            else:
                info['avg_speed'] = 0
            
            # Formatar tempo
            total_seconds = int(info['total_time'])
            info['time_formatted'] = f"{total_seconds // 60}m {total_seconds % 60}s"
            
            return info
            
        except Exception as e:
            self.logger.error(f"Erro ao obter estatísticas: {e}")
            return None
    
    def run_playback_menu(self) -> bool:
        """
        Executa o menu interativo de reprodução de caminhos.
        
        Returns:
            True se executou com sucesso
        """
        try:
            self._print_playback_header()
            
            # Mostrar favoritos com hotkeys
            self._display_favorites_hotkeys()
            
            # Listar caminhos disponíveis
            paths = self._list_recorded_paths()
            
            if not paths:
                print("Nenhum caminho gravado encontrado.")
                print("\n🔄 Retornando ao menu principal...")
                time.sleep(1)
                return True
            
            # Exibir caminhos
            print("Selecione um caminho para reproduzir:\n")
            for i, path_file in enumerate(paths, 1):
                print(f"{i}. {os.path.basename(path_file)}")
            
            # Obter seleção do usuário
            selected_path = self._get_user_selection(paths)
            if not selected_path:
                return True
            
            # Validar e executar
            if self._validate_and_confirm(selected_path):
                return self._execute_path(selected_path)
            
            return True
            
        except KeyboardInterrupt:
            print("\nSeleção interrompida pelo usuário.")
            return True
        except Exception as e:
            self.logger.error(f"Erro no menu de reprodução: {e}")
            print(f"\n❌ Erro no menu de reprodução: {e}")
            return False
    
    def _print_playback_header(self):
        """Exibe o cabeçalho da reprodução."""
        # Importação circular evitada
        os.system('cls' if os.name == 'nt' else 'clear')
        print("\n" + "=" * 60)
        print("🎯 REPRODUÇÃO DE CAMINHOS")
        print("=" * 60)
        print()
    
    def _display_favorites_hotkeys(self):
        """Exibe favoritos com hotkeys."""
        try:
            favorites_with_hotkeys = [
                f for f in self.favorites_manager.list_favorites()
                if f.get('hotkey')
            ]
            
            if favorites_with_hotkeys:
                print("⭐ Favoritos rápidos:")
                for fav in sorted(favorites_with_hotkeys, key=lambda x: x['hotkey']):
                    print(f"   [{fav['hotkey']}] {fav.get('name', fav['path'])}")
                print()
        except:
            pass  # Se não conseguir carregar favoritos, continuar
    
    def _list_recorded_paths(self) -> List[str]:
        """Lista os caminhos gravados disponíveis."""
        paths = []
        
        # Verificar na pasta 'paths'
        if os.path.exists(PATHS_DIR) and os.path.isdir(PATHS_DIR):
            for file in os.listdir(PATHS_DIR):
                if file.endswith(".json"):
                    paths.append(os.path.join(PATHS_DIR, file))
        
        # Verificar também no diretório atual para compatibilidade
        for file in os.listdir():
            if file.endswith(".json") and file.startswith("path_"):
                full_path = os.path.abspath(file)
                if full_path not in [os.path.abspath(p) for p in paths]:
                    paths.append(file)
        
        # Ordenar por data de modificação (mais recente primeiro)
        paths.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        return paths
    
    def _get_user_selection(self, paths: List[str]) -> Optional[str]:
        """
        Obtém a seleção do usuário.
        
        Args:
            paths: Lista de caminhos disponíveis
            
        Returns:
            Caminho selecionado ou None
        """
        print("\nDigite o número, nome do caminho, hotkey ou 0 para voltar: ", end="")
        
        try:
            choice_str = input().strip()
            
            # Verificar se é para voltar
            if choice_str == "0":
                return None
            
            # Tentar auto-complete se não for número
            if not choice_str.isdigit():
                # Verificar se é nome parcial
                matched_path = self.ui_helper.fuzzy_match_path(choice_str, paths)
                if matched_path:
                    print(f"\n🔍 Auto-complete: {os.path.basename(matched_path)}")
                    return matched_path
            
            # Verificar se é hotkey de favorito
            if choice_str in '123456789' and len(choice_str) == 1:
                favorite = self.favorites_manager.get_favorite_by_hotkey(choice_str)
                if favorite:
                    selected_path = os.path.join(PATHS_DIR, favorite['path'])
                    self.favorites_manager.increment_usage(favorite['path'])
                    print(f"\n⭐ Executando favorito '{favorite.get('name', favorite['path'])}'...")
                    return selected_path
            
            # Tratar como número
            if choice_str.isdigit():
                choice = int(choice_str)
                if 1 <= choice <= len(paths):
                    return paths[choice - 1]
                else:
                    print("\n❌ Número inválido!")
                    time.sleep(2)
                    return None
            
            # Não encontrou match
            print(f"\n❌ Caminho '{choice_str}' não encontrado!")
            
            # Sugerir caminhos similares
            suggestions = self.ui_helper.suggest_paths(choice_str, paths, 3)
            if suggestions:
                print("\n💡 Você quis dizer:")
                for i, sugg in enumerate(suggestions, 1):
                    print(f"  {i}. {os.path.basename(sugg)}")
            
            time.sleep(3)
            return None
            
        except ValueError:
            print("\n❌ Entrada inválida!")
            time.sleep(2)
            return None
    
    def _validate_and_confirm(self, path: str) -> bool:
        """
        Valida o caminho e confirma execução.
        
        Args:
            path: Caminho a validar
            
        Returns:
            True se deve continuar com a execução
        """
        print("\n🔍 Validando caminho...")
        is_valid, report = self.validator.validate_path_file(path)
        
        if is_valid:
            print("\n✅ Caminho válido!")
            
            if not self.ui_helper.confirm_action("Deseja iniciar reprodução?", default=True):
                print("\n🔄 Voltando ao menu...")
                time.sleep(1)
                return False
        else:
            print("\n⚠️ Caminho com problemas!")
            print("\nProblemas encontrados:")
            for issue in report['issues']:
                print(f"• {issue}")
            
            if not self.ui_helper.confirm_action("\nDeseja executar mesmo assim?", default=False):
                print("\n🔄 Voltando ao menu...")
                time.sleep(1)
                return False
        
        return True
    
    def _execute_path(self, path: str) -> bool:
        """
        Executa o caminho selecionado.
        
        Args:
            path: Caminho completo do arquivo
            
        Returns:
            True se executou com sucesso
        """
        print("\n🎯 Iniciando reprodução...")
        
        try:
            # Atualizar analytics
            analytics_manager.track_event(
                event_type="path_played",
                data={"path": os.path.basename(path)}
            )
        except:
            pass  # Se analytics falhar, continuar
        
        python_exe = sys.executable
        cmd = [python_exe, "utils/direct_player.py", path]
        
        try:
            # Configurar ambiente
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['POKEBOT_CLEAN_OUTPUT'] = '1'
            
            # Executar mostrando a saída em tempo real
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1,
                env=env
            )
            
            # Mostrar saída de ambos stdout e stderr
            import threading
            import queue
            
            def read_output(pipe, q, name):
                try:
                    for line in iter(pipe.readline, ''):
                        q.put((name, line))
                    pipe.close()
                except:
                    pass
            
            output_queue = queue.Queue()
            
            # Criar threads para ler stdout e stderr
            stdout_thread = threading.Thread(target=read_output, args=(process.stdout, output_queue, 'stdout'))
            stderr_thread = threading.Thread(target=read_output, args=(process.stderr, output_queue, 'stderr'))
            
            stdout_thread.daemon = True
            stderr_thread.daemon = True
            stdout_thread.start()
            stderr_thread.start()
            
            # Mostrar saída em tempo real
            while process.poll() is None or not output_queue.empty():
                try:
                    source, line = output_queue.get(timeout=0.1)
                    print(line, end='')
                except queue.Empty:
                    continue
            
            process.wait()
            print("\n🔄 Reprodução finalizada, retornando ao menu...")
            time.sleep(1)
            return True
            
        except KeyboardInterrupt:
            print("\n🛑 Reprodução interrompida pelo usuário.")
            print("🔄 Retornando ao menu...")
            time.sleep(1)
            return True
        except Exception as e:
            error_msg = self.ui_helper.format_error(e)
            print(error_msg)
            time.sleep(3)
            return False