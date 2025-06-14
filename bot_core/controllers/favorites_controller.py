"""
Controller para gerenciamento de favoritos.
Migrado do start_bot.py e integrado com FavoritesManager.
"""
import os
import time
from typing import List, Dict, Any, Optional, Tuple
from utils.logging_utils import get_logger
from utils.ui_logger import info, success, error, warning, header, separator
from favorites.favorites_manager import FavoritesManager


class FavoritesController:
    """Gerencia caminhos favoritos."""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.favorites_manager = FavoritesManager()
    
    def list_favorites(self) -> List[Dict[str, Any]]:
        """
        Lista todos os favoritos.
        
        Returns:
            Lista de dicionários com informações dos favoritos
        """
        try:
            favorites = self.favorites_manager.list_favorites()
            
            # Enriquecer com estatísticas de uso
            for fav in favorites:
                path = fav['path']
                usage = self.favorites_manager.usage_stats.get(path, 0)
                fav['usage_count'] = usage
                
                # Verificar se arquivo ainda existe
                from config.constants import PATHS_DIR
                full_path = os.path.join(PATHS_DIR, path)
                fav['file_exists'] = os.path.exists(full_path)
            
            return favorites
            
        except Exception as e:
            self.logger.error(f"Erro ao listar favoritos: {e}")
            return []
    
    def add_favorite(self, path: str, name: Optional[str] = None, 
                    hotkey: Optional[str] = None) -> Tuple[bool, str]:
        """
        Adiciona um caminho aos favoritos com validações robustas.
        
        Args:
            path: Nome do arquivo de caminho
            name: Nome personalizado para o favorito
            hotkey: Tecla de atalho opcional
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            from utils.validation import Validator, ValidationError, ErrorHandler
            
            # Validar entradas
            path = Validator.validate_string(path, "Caminho", min_length=1, max_length=255)
            
            if name is not None:
                name = Validator.validate_string(name, "Nome do favorito", min_length=1, max_length=100)
            
            if hotkey is not None:
                hotkey = Validator.validate_string(hotkey, "Hotkey", min_length=1, max_length=10)
                
                # Validar formato da hotkey
                valid, error = self._validate_hotkey(hotkey)
                if not valid:
                    raise ValidationError(f"Hotkey inválida: {error}")
            
            # Verificar se arquivo existe
            from config.constants import PATHS_DIR
            full_path = os.path.join(PATHS_DIR, path)
            
            if not os.path.exists(full_path):
                raise ValidationError(f"Arquivo '{path}' não encontrado")
            
            # Verificar se já é favorito
            favorites = self.favorites_manager.list_favorites()
            for fav in favorites:
                if fav['path'] == path:
                    raise ValidationError(f"'{path}' já está nos favoritos")
            
            # Verificar se hotkey já está em uso
            if hotkey:
                for fav in favorites:
                    if fav.get('hotkey') == hotkey:
                        raise ValidationError(f"Hotkey '{hotkey}' já está em uso por '{fav['name']}'")
            
            # Adicionar favorito
            success = self.favorites_manager.add_favorite(path, name, hotkey)
            
            if success:
                self.logger.info(f"Favorito adicionado: {path}")
                return True, f"'{name or path}' adicionado aos favoritos"
            else:
                raise ValidationError("Erro ao adicionar favorito")
                
        except ValidationError as e:
            return ErrorHandler.handle_validation_error(e, self.logger)
        except Exception as e:
            self.logger.error(f"Erro interno ao adicionar favorito: {e}")
            return False, f"Erro interno: {str(e)}"
    
    def remove_favorite(self, path: str) -> Tuple[bool, str]:
        """
        Remove um favorito com validações robustas.
        
        Args:
            path: Nome do arquivo ou caminho completo
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            from utils.validation import Validator, ValidationError, ErrorHandler
            
            # Validar entrada
            path = Validator.validate_string(path, "Caminho", min_length=1, max_length=255)
            
            # Encontrar favorito
            favorites = self.favorites_manager.list_favorites()
            fav_to_remove = None
            
            for fav in favorites:
                if fav['path'] == path or fav.get('name') == path:
                    fav_to_remove = fav
                    break
            
            if not fav_to_remove:
                raise ValidationError(f"Favorito '{path}' não encontrado")
            
            # Remover (retorna tupla: success, message)
            success, remove_msg = self.favorites_manager.remove_favorite(fav_to_remove['path'])
            
            if success:
                self.logger.info(f"Favorito removido: {fav_to_remove['path']}")
                return True, f"'{fav_to_remove.get('name', fav_to_remove['path'])}' removido dos favoritos"
            else:
                raise ValidationError("Erro ao remover favorito")
                
        except ValidationError as e:
            return ErrorHandler.handle_validation_error(e, self.logger)
        except Exception as e:
            self.logger.error(f"Erro interno ao remover favorito: {e}")
            return False, f"Erro interno: {str(e)}"
    
    def edit_favorite(self, path: str, new_name: Optional[str] = None, 
                     new_hotkey: Optional[str] = None) -> Tuple[bool, str]:
        """
        Edita um favorito existente.
        
        Args:
            path: Nome do arquivo do favorito
            new_name: Novo nome (opcional)
            new_hotkey: Nova hotkey (opcional)
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            # Encontrar favorito
            favorites = self.favorites_manager.list_favorites()
            fav_index = None
            original_fav = None
            
            for i, fav in enumerate(favorites):
                if fav['path'] == path:
                    fav_index = i
                    original_fav = fav
                    break
            
            if original_fav is None:
                return False, f"Favorito '{path}' não encontrado"
            
            # Validar nova hotkey se fornecida
            if new_hotkey:
                if new_hotkey != original_fav.get('hotkey'):
                    valid, error = self._validate_hotkey(new_hotkey)
                    if not valid:
                        return False, f"Hotkey inválida: {error}"
                    
                    # Verificar se nova hotkey já está em uso
                    for fav in favorites:
                        if fav != original_fav and fav.get('hotkey') == new_hotkey:
                            return False, f"Hotkey '{new_hotkey}' já está em uso por '{fav['name']}'"
            
            # Atualizar favorito
            updated_fav = original_fav.copy()
            if new_name is not None:
                updated_fav['name'] = new_name
            if new_hotkey is not None:
                updated_fav['hotkey'] = new_hotkey
            
            # Remover e adicionar novamente
            self.favorites_manager.remove_favorite(path)
            success = self.favorites_manager.add_favorite(
                updated_fav['path'],
                updated_fav.get('name'),
                updated_fav.get('hotkey')
            )
            
            if success:
                self.logger.info(f"Favorito editado: {path}")
                return True, f"Favorito '{updated_fav.get('name', path)}' atualizado"
            else:
                # Restaurar original se falhou
                self.favorites_manager.add_favorite(
                    original_fav['path'],
                    original_fav.get('name'),
                    original_fav.get('hotkey')
                )
                return False, "Erro ao atualizar favorito"
                
        except Exception as e:
            self.logger.error(f"Erro ao editar favorito: {e}")
            return False, f"Erro interno: {str(e)}"
    
    def execute_favorite(self, path_or_hotkey: str) -> Tuple[bool, str]:
        """
        Executa um favorito por path ou hotkey.
        
        Args:
            path_or_hotkey: Nome do arquivo ou hotkey
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            # Encontrar favorito
            favorites = self.favorites_manager.list_favorites()
            target_fav = None
            
            for fav in favorites:
                if (fav['path'] == path_or_hotkey or 
                    fav.get('name') == path_or_hotkey or
                    fav.get('hotkey') == path_or_hotkey):
                    target_fav = fav
                    break
            
            if not target_fav:
                return False, f"Favorito '{path_or_hotkey}' não encontrado"
            
            # Verificar se arquivo ainda existe
            from config.constants import PATHS_DIR
            full_path = os.path.join(PATHS_DIR, target_fav['path'])
            
            if not os.path.exists(full_path):
                return False, f"Arquivo '{target_fav['path']}' não encontrado"
            
            # Incrementar contador de uso
            self.favorites_manager.increment_usage(target_fav['path'])
            
            # Executar usando PlaybackController
            from bot_core.controllers.playback_controller import PlaybackController
            playback = PlaybackController()
            
            success = playback.play_path(target_fav['path'])
            
            if success:
                self.logger.info(f"Favorito executado: {target_fav['path']}")
                return True, f"Favorito '{target_fav.get('name', target_fav['path'])}' executado"
            else:
                return False, "Erro durante execução"
                
        except Exception as e:
            self.logger.error(f"Erro ao executar favorito: {e}")
            return False, f"Erro interno: {str(e)}"
    
    def get_available_paths(self) -> List[str]:
        """
        Obtém lista de caminhos disponíveis que não são favoritos.
        
        Returns:
            Lista de nomes de arquivos
        """
        try:
            from bot_core.controllers.path_controller import PathController
            path_controller = PathController()
            
            all_paths = path_controller.list_paths()
            favorites = self.favorites_manager.list_favorites()
            favorite_paths = {fav['path'] for fav in favorites}
            
            # Retornar apenas caminhos que não são favoritos
            available = [path for path in all_paths if path not in favorite_paths]
            return available
            
        except Exception as e:
            self.logger.error(f"Erro ao obter caminhos disponíveis: {e}")
            return []
    
    def get_usage_statistics(self) -> Dict[str, Any]:
        """
        Obtém estatísticas de uso dos favoritos.
        
        Returns:
            Dicionário com estatísticas
        """
        try:
            favorites = self.list_favorites()
            usage_stats = self.favorites_manager.usage_stats
            
            if not favorites:
                return {
                    'total_favorites': 0,
                    'total_executions': 0,
                    'most_used': None,
                    'least_used': None,
                    'with_hotkeys': 0,
                    'missing_files': 0
                }
            
            total_executions = sum(usage_stats.values())
            most_used = max(favorites, key=lambda f: f['usage_count']) if favorites else None
            least_used = min(favorites, key=lambda f: f['usage_count']) if favorites else None
            with_hotkeys = sum(1 for fav in favorites if fav.get('hotkey'))
            missing_files = sum(1 for fav in favorites if not fav['file_exists'])
            
            return {
                'total_favorites': len(favorites),
                'total_executions': total_executions,
                'most_used': most_used,
                'least_used': least_used,
                'with_hotkeys': with_hotkeys,
                'missing_files': missing_files,
                'avg_usage': total_executions / len(favorites) if favorites else 0
            }
            
        except Exception as e:
            self.logger.error(f"Erro ao calcular estatísticas: {e}")
            return {'error': str(e)}
    
    def import_favorites(self, file_path: str) -> Tuple[bool, str]:
        """
        Importa favoritos de um arquivo.
        
        Args:
            file_path: Caminho para arquivo de favoritos
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            import json
            
            if not os.path.exists(file_path):
                return False, f"Arquivo '{file_path}' não encontrado"
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validar formato
            if not isinstance(data, dict) or 'favorites' not in data:
                return False, "Formato de arquivo inválido"
            
            imported_count = 0
            for fav_data in data['favorites']:
                if 'path' in fav_data:
                    success, _ = self.add_favorite(
                        fav_data['path'],
                        fav_data.get('name'),
                        fav_data.get('hotkey')
                    )
                    if success:
                        imported_count += 1
            
            self.logger.info(f"Favoritos importados: {imported_count}")
            return True, f"{imported_count} favoritos importados com sucesso"
            
        except Exception as e:
            self.logger.error(f"Erro ao importar favoritos: {e}")
            return False, f"Erro ao importar: {str(e)}"
    
    def export_favorites(self, file_path: str) -> Tuple[bool, str]:
        """
        Exporta favoritos para um arquivo.
        
        Args:
            file_path: Caminho para salvar o arquivo
            
        Returns:
            (sucesso, mensagem)
        """
        try:
            import json
            from datetime import datetime
            
            favorites = self.list_favorites()
            
            data = {
                'exported_at': datetime.now().isoformat(),
                'total_favorites': len(favorites),
                'favorites': favorites
            }
            
            # Criar diretório se não existir
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Favoritos exportados para: {file_path}")
            return True, f"Favoritos exportados para: {file_path}"
            
        except Exception as e:
            self.logger.error(f"Erro ao exportar favoritos: {e}")
            return False, f"Erro ao exportar: {str(e)}"
    
    def _validate_hotkey(self, hotkey: str) -> Tuple[bool, str]:
        """
        Valida uma hotkey.
        
        Returns:
            (válida, mensagem de erro se inválida)
        """
        if not hotkey:
            return False, "Hotkey não pode estar vazia"
        
        if len(hotkey) > 10:
            return False, "Hotkey muito longa (máximo 10 caracteres)"
        
        # Aceitar apenas caracteres alfanuméricos e alguns especiais
        valid_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789F1F2F3F4F5F6F7F8F9F10F11F12')
        
        if not all(c in valid_chars or hotkey.startswith('F') for c in hotkey):
            return False, "Hotkey deve conter apenas letras, números ou teclas F1-F12"
        
        return True, ""
    
    def run_favorites_menu(self):
        """
        Executa o menu interativo de gerenciamento de favoritos.
        """
        while True:
            try:
                # Limpar tela
                os.system('cls' if os.name == 'nt' else 'clear')
                header("\n" + "=" * 60)
                header("⭐ GERENCIAMENTO DE FAVORITOS")
                header("=" * 60)
                info("")
                
                # Listar favoritos
                favorites = self.list_favorites()
                
                if favorites:
                    info("Favoritos atuais:\n")
                    for fav in favorites:
                        hotkey_str = f"[{fav.get('hotkey', '-')}]" if fav.get('hotkey') else "[-]"
                        name = fav.get('name', fav['path'])
                        usage = fav.get('usage_count', 0)
                        exists = "✅" if fav.get('file_exists', True) else "❌"
                        info(f"{hotkey_str} {name} (usado {usage}x) {exists}")
                else:
                    warning("❌ Nenhum favorito cadastrado ainda.")
                
                separator("\n" + "-" * 60)
                info("\nOpções:")
                info("1. Adicionar favorito")
                info("2. Remover favorito")
                info("3. Editar favorito")
                info("4. Executar favorito")
                info("5. Exportar favoritos")
                info("6. Importar favoritos")
                info("7. Ver estatísticas")
                info("0. Voltar ao menu principal")
                
                choice = input("\nEscolha uma opção: ").strip()
                
                if choice == "0":
                    return
                
                elif choice == "1":
                    # Adicionar favorito
                    self._menu_add_favorite()
                    
                elif choice == "2":
                    # Remover favorito
                    self._menu_remove_favorite()
                    
                elif choice == "3":
                    # Editar favorito
                    self._menu_edit_favorite()
                    
                elif choice == "4":
                    # Executar favorito
                    self._menu_execute_favorite()
                    
                elif choice == "5":
                    # Exportar favoritos
                    self._menu_export_favorites()
                    
                elif choice == "6":
                    # Importar favoritos
                    self._menu_import_favorites()
                    
                elif choice == "7":
                    # Ver estatísticas
                    self._menu_show_statistics()
                    
                else:
                    error("\n❌ Opção inválida!")
                    time.sleep(1)
                    
            except KeyboardInterrupt:
                info("\n\n🔄 Voltando ao menu principal...")
                return
            except Exception as e:
                self.logger.error(f"Erro no menu de favoritos: {e}")
                error(f"\n❌ Erro: {e}")
                input("\nPressione Enter para continuar...")
    
    def _menu_add_favorite(self):
        """Submenu para adicionar favorito."""
        # Listar caminhos disponíveis
        available = self.get_available_paths()
        
        if not available:
            warning("\n❌ Não há caminhos disponíveis para adicionar aos favoritos.")
            warning("Todos os caminhos já são favoritos ou não há caminhos gravados.")
            input("\nPressione Enter para continuar...")
            return
        
        info("\nCaminhos disponíveis:")
        for i, path in enumerate(available, 1):
            info(f"{i}. {path}")
        
        try:
            choice = int(input("\nEscolha o número do caminho (0 para cancelar): "))
            if choice == 0:
                return
            
            if 1 <= choice <= len(available):
                path = available[choice - 1]
                name = input(f"\nNome do favorito (vazio para usar '{path}'): ").strip()
                if not name:
                    name = path.replace('.json', '')
                
                hotkey = input("Hotkey (1-9, letras ou F1-F12, vazio para nenhuma): ").strip()
                
                operation_success, msg = self.add_favorite(path, name, hotkey if hotkey else None)
                if operation_success:
                    success(f"\n{msg}")
                else:
                    error(f"\n{msg}")
                input("\nPressione Enter para continuar...")
            else:
                error("\n❌ Número inválido!")
                time.sleep(1)
        except ValueError:
            error("\n❌ Entrada inválida!")
            time.sleep(1)
    
    def _menu_remove_favorite(self):
        """Submenu para remover favorito."""
        favorites = self.list_favorites()
        if not favorites:
            warning("\n❌ Nenhum favorito para remover.")
            input("\nPressione Enter para continuar...")
            return
        
        info("\nFavoritos:")
        for i, fav in enumerate(favorites, 1):
            info(f"{i}. {fav.get('name', fav['path'])}")
        
        try:
            choice = int(input("\nEscolha o número do favorito para remover (0 para cancelar): "))
            if choice == 0:
                return
            
            if 1 <= choice <= len(favorites):
                fav = favorites[choice - 1]
                confirm = input(f"\n⚠️  Remover '{fav.get('name', fav['path'])}'? (s/N): ")
                
                if confirm.lower() == 's':
                    operation_success, msg = self.remove_favorite(fav['path'])
                    if operation_success:
                        success(f"\n{msg}")
                    else:
                        error(f"\n{msg}")
                    input("\nPressione Enter para continuar...")
            else:
                error("\n❌ Número inválido!")
                time.sleep(1)
        except ValueError:
            error("\n❌ Entrada inválida!")
            time.sleep(1)
    
    def _menu_edit_favorite(self):
        """Submenu para editar favorito."""
        favorites = self.list_favorites()
        if not favorites:
            warning("\n❌ Nenhum favorito para editar.")
            input("\nPressione Enter para continuar...")
            return
        
        info("\nFavoritos:")
        for i, fav in enumerate(favorites, 1):
            info(f"{i}. {fav.get('name', fav['path'])} [{fav.get('hotkey', '-')}]")
        
        try:
            choice = int(input("\nEscolha o número do favorito para editar (0 para cancelar): "))
            if choice == 0:
                return
            
            if 1 <= choice <= len(favorites):
                fav = favorites[choice - 1]
                info(f"\nEditando: {fav.get('name', fav['path'])}")
                
                new_name = input(f"Novo nome (vazio para manter '{fav.get('name', fav['path'])}'): ").strip()
                new_hotkey = input(f"Nova hotkey (vazio para manter '{fav.get('hotkey', '-')}'): ").strip()
                
                operation_success, msg = self.edit_favorite(
                    fav['path'],
                    new_name if new_name else None,
                    new_hotkey if new_hotkey else None
                )
                if operation_success:
                    success(f"\n{msg}")
                else:
                    error(f"\n{msg}")
                input("\nPressione Enter para continuar...")
            else:
                error("\n❌ Número inválido!")
                time.sleep(1)
        except ValueError:
            error("\n❌ Entrada inválida!")
            time.sleep(1)
    
    def _menu_execute_favorite(self):
        """Submenu para executar favorito."""
        favorites = self.list_favorites()
        if not favorites:
            warning("\n❌ Nenhum favorito para executar.")
            input("\nPressione Enter para continuar...")
            return
        
        info("\nFavoritos:")
        for i, fav in enumerate(favorites, 1):
            hotkey = f"[{fav.get('hotkey')}]" if fav.get('hotkey') else ""
            info(f"{i}. {fav.get('name', fav['path'])} {hotkey}")
        
        choice = input("\nEscolha o número ou hotkey do favorito (0 para cancelar): ").strip()
        
        if choice == "0":
            return
        
        # Tentar por hotkey primeiro
        for fav in favorites:
            if fav.get('hotkey') == choice:
                operation_success, msg = self.execute_favorite(choice)
                if operation_success:
                    success(f"\n{msg}")
                else:
                    error(f"\n{msg}")
                input("\nPressione Enter para continuar...")
                return
        
        # Tentar por número
        try:
            num = int(choice)
            if 1 <= num <= len(favorites):
                fav = favorites[num - 1]
                operation_success, msg = self.execute_favorite(fav['path'])
                if operation_success:
                    success(f"\n{msg}")
                else:
                    error(f"\n{msg}")
                input("\nPressione Enter para continuar...")
            else:
                error("\n❌ Número inválido!")
                time.sleep(1)
        except ValueError:
            error("\n❌ Entrada inválida!")
            time.sleep(1)
    
    def _menu_export_favorites(self):
        """Submenu para exportar favoritos."""
        export_path = input("\nCaminho para exportar (ex: favoritos_backup.json): ").strip()
        
        if not export_path:
            error("\n❌ Caminho não pode estar vazio!")
            time.sleep(1)
            return
        
        operation_success, msg = self.export_favorites(export_path)
        if operation_success:
            success(f"\n{msg}")
        else:
            error(f"\n{msg}")
        input("\nPressione Enter para continuar...")
    
    def _menu_import_favorites(self):
        """Submenu para importar favoritos."""
        import_path = input("\nCaminho para importar (ex: favoritos_backup.json): ").strip()
        
        if not import_path:
            error("\n❌ Caminho não pode estar vazio!")
            time.sleep(1)
            return
        
        if not os.path.exists(import_path):
            error(f"\n❌ Arquivo '{import_path}' não encontrado!")
            input("\nPressione Enter para continuar...")
            return
        
        operation_success, msg = self.import_favorites(import_path)
        if operation_success:
            success(f"\n{msg}")
        else:
            error(f"\n{msg}")
        input("\nPressione Enter para continuar...")
    
    def _menu_show_statistics(self):
        """Submenu para mostrar estatísticas."""
        stats = self.get_usage_statistics()
        
        header("\n📊 ESTATÍSTICAS DE USO")
        separator("=" * 40)
        info(f"Total de favoritos: {stats['total_favorites']}")
        info(f"Total de execuções: {stats['total_executions']}")
        info(f"Favoritos com hotkeys: {stats['with_hotkeys']}")
        info(f"Arquivos faltando: {stats['missing_files']}")
        
        if stats['most_used']:
            info(f"\nMais usado: {stats['most_used']['name']} ({stats['most_used']['usage']}x)")
        
        if stats['least_used']:
            info(f"Menos usado: {stats['least_used']['name']} ({stats['least_used']['usage']}x)")
        
        if stats['recent_usage']:
            info("\nÚltimos 5 favoritos usados:")
            for usage in stats['recent_usage']:
                info(f"  • {usage['name']} - {usage['last_used']}")
        
        input("\nPressione Enter para continuar...")