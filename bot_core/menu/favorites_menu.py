"""
Menu de favoritos.
Migrado do start_bot.py e integrado com FavoritesController.
"""
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.favorites_controller import FavoritesController
from bot_core.ui.display import print_table
from utils.ui_logger import (
    menu_title, status_line, separator, header,
    info, success, warning, error, loading
)


class FavoritesMenu(BaseMenu):
    """Menu de caminhos favoritos."""
    
    def __init__(self):
        super().__init__("FAVORITOS")
        self.controller = FavoritesController()
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '⭐ Ver Favoritos', self._list_favorites)
        self.add_option('2', '➕ Adicionar Favorito', self._add_favorite)
        self.add_option('3', '✏️ Editar Favorito', self._edit_favorite)
        self.add_option('4', '➖ Remover Favorito', self._remove_favorite)
        self.add_option('5', '▶️ Executar Favorito', self._execute_favorite)
        self.add_option('6', '🔥 Execução Rápida por Hotkey', self._quick_execute)
        self.add_option('7', '📊 Estatísticas de Uso', self._show_statistics)
        self.add_option('8', '📤 Exportar Favoritos', self._export_favorites)
        self.add_option('9', '📥 Importar Favoritos', self._import_favorites)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def display_header(self):
        """Exibe cabeçalho customizado com estatísticas básicas."""
        super().display_header()
        
        # Mostrar estatísticas básicas
        stats = self.controller.get_usage_statistics()
        if 'error' not in stats:
            total = stats['total_favorites']
            missing = stats['missing_files']
            
            stats_text = f"Total: {total} favoritos"
            if missing > 0:
                stats_text += f" (⚠️  {missing} com arquivos ausentes)"
            
            status_line("Status", stats_text, "📊")
    
    def _list_favorites(self):
        """Lista todos os favoritos com informações detalhadas."""
        menu_title("LISTA DE FAVORITOS", "⭐")
        
        favorites = self.controller.list_favorites()
        
        if not favorites:
            error("Nenhum favorito encontrado.")
            info("Use a opção [2] para adicionar favoritos.")
            return
        
        # Preparar dados para tabela
        headers = ["#", "Nome", "Arquivo", "Hotkey", "Usos", "Status"]
        rows = []
        
        for i, fav in enumerate(favorites, 1):
            name = fav.get('name', fav['path'])
            path = fav['path']
            hotkey = fav.get('hotkey', '-')
            usage = fav['usage_count']
            status = "✅" if fav['file_exists'] else "❌"
            
            rows.append([
                str(i),
                name[:20] + "..." if len(name) > 20 else name,
                path[:25] + "..." if len(path) > 25 else path,
                hotkey,
                str(usage),
                status
            ])
        
        print_table(headers, rows)
        
        info(f"\n📊 Total: {len(favorites)} favoritos")
        
        # Mostrar legenda
        info("\n💡 Legenda:")
        info("   ✅ - Arquivo existe")
        info("   ❌ - Arquivo não encontrado")
        info("   Hotkey: tecla para execução rápida")
    
    def _add_favorite(self):
        """Adiciona um novo favorito."""
        menu_title("ADICIONAR FAVORITO", "➕")
        separator("-", 40)
        
        # Listar caminhos disponíveis
        available_paths = self.controller.get_available_paths()
        
        if not available_paths:
            error("Todos os caminhos já estão nos favoritos.")
            return
        
        info("\nCaminhos disponíveis:")
        for i, path in enumerate(available_paths, 1):
            info(f"  [{i}] {path}")
        
        # Selecionar caminho
        while True:
            try:
                try:
                    choice = input(f"\n➤ Escolha o número (1-{len(available_paths)}, 0 para cancelar): ").strip()
                except (KeyboardInterrupt, EOFError):
                    error("Operação cancelada.")
                    return
                
                if choice == '0':
                    info("Operação cancelada.")
                    return
                
                index = int(choice) - 1
                if 0 <= index < len(available_paths):
                    selected_path = available_paths[index]
                    break
                else:
                    error("Número inválido!")
                    
            except ValueError:
                error("Digite apenas números!")
            except (KeyboardInterrupt, EOFError):
                error("Operação cancelada.")
                return
        
        # Obter nome personalizado
        default_name = selected_path.replace('.json', '').replace('_', ' ').title()
        info(f"\nNome sugerido: {default_name}")
        
        try:
            custom_name = input("Nome personalizado (ENTER para usar sugerido): ").strip()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        if not custom_name:
            custom_name = default_name
        
        # Obter hotkey opcional
        try:
            hotkey = input("Hotkey opcional (ex: F1, A, 1) ou ENTER para pular: ").strip().upper()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        if not hotkey:
            hotkey = None
        
        # Adicionar favorito
        success, message = self.controller.add_favorite(selected_path, custom_name, hotkey)
        
        if success:
            success(message)
            if hotkey:
                info(f"   💡 Use [{hotkey}] na execução rápida para executar este favorito")
        else:
            error(message)
    
    def _edit_favorite(self):
        """Edita um favorito existente."""
        fav = self._select_favorite("Editar qual favorito?")
        if not fav:
            return
        
        menu_title(f"EDITAR: {fav.get('name', fav['path'])}", "✏️")
        
        current_name = fav.get('name', '')
        current_hotkey = fav.get('hotkey', '')
        
        info(f"Nome atual: {current_name}")
        info(f"Hotkey atual: {current_hotkey or '(nenhuma)'}")
        
        # Novo nome
        try:
            new_name = input(f"\nNovo nome (ENTER para manter '{current_name}'): ").strip()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        if not new_name:
            new_name = None
        
        # Nova hotkey
        try:
            new_hotkey = input(f"Nova hotkey (ENTER para manter '{current_hotkey or 'nenhuma'}'): ").strip().upper()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        if not new_hotkey:
            new_hotkey = None
        
        # Aplicar mudanças
        success, message = self.controller.edit_favorite(fav['path'], new_name, new_hotkey)
        
        if success:
            success(message)
        else:
            error(message)
    
    def _remove_favorite(self):
        """Remove um favorito."""
        fav = self._select_favorite("Remover qual favorito?")
        if not fav:
            return
        
        menu_title(f"REMOVER: {fav.get('name', fav['path'])}", "➖")
        
        if not self.confirm_action(f"Tem certeza que deseja remover '{fav.get('name', fav['path'])}' dos favoritos?"):
            info("Operação cancelada.")
            return
        
        success, message = self.controller.remove_favorite(fav['path'])
        
        if success:
            success(message)
        else:
            error(message)
    
    def _execute_favorite(self):
        """Executa um favorito selecionado."""
        fav = self._select_favorite("Executar qual favorito?")
        if not fav:
            return
        
        if not fav['file_exists']:
            error(f"Arquivo '{fav['path']}' não encontrado!")
            info("   O caminho pode ter sido movido ou excluído.")
            return
        
        menu_title(f"EXECUTANDO: {fav.get('name', fav['path'])}", "▶️")
        
        info("\n⏳ Iniciando execução em 3 segundos...")
        import time
        time.sleep(3)
        
        success, message = self.controller.execute_favorite(fav['path'])
        
        if success:
            success(message)
        else:
            error(message)
    
    def _quick_execute(self):
        """Execução rápida por hotkey."""
        menu_title("EXECUÇÃO RÁPIDA", "🔥")
        
        # Mostrar favoritos com hotkeys
        favorites = self.controller.list_favorites()
        with_hotkeys = [fav for fav in favorites if fav.get('hotkey')]
        
        if not with_hotkeys:
            error("Nenhum favorito possui hotkey configurada.")
            info("   Use a opção [3] para editar favoritos e adicionar hotkeys.")
            return
        
        info("\nFavoritos com hotkeys:")
        for fav in with_hotkeys:
            name = fav.get('name', fav['path'])
            hotkey = fav['hotkey']
            status = "✅" if fav['file_exists'] else "❌"
            info(f"  [{hotkey}] {name} {status}")
        
        # Solicitar hotkey
        try:
            hotkey = input(f"\n🔥 Digite a hotkey para executar (ou ENTER para cancelar): ").strip().upper()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        
        if not hotkey:
            info("Operação cancelada.")
            return
        
        # Executar
        success, message = self.controller.execute_favorite(hotkey)
        
        if success:
            success(message)
        else:
            error(message)
    
    def _show_statistics(self):
        """Mostra estatísticas de uso dos favoritos."""
        menu_title("ESTATÍSTICAS DE USO", "📊")
        separator("=", 50)
        
        stats = self.controller.get_usage_statistics()
        
        if 'error' in stats:
            error(f"Erro ao calcular estatísticas: {stats['error']}")
            return
        
        if stats['total_favorites'] == 0:
            error("Nenhum favorito encontrado.")
            return
        
        info(f"\n📁 Total de favoritos: {stats['total_favorites']}")
        info(f"🎯 Total de execuções: {stats['total_executions']}")
        info(f"⚡ Favoritos com hotkeys: {stats['with_hotkeys']}")
        info(f"❌ Arquivos ausentes: {stats['missing_files']}")
        
        if stats['total_favorites'] > 0:
            info(f"📊 Média de uso por favorito: {stats['avg_usage']:.1f}")
        
        if stats['most_used']:
            most = stats['most_used']
            info(f"\n🏆 Mais usado: {most.get('name', most['path'])} ({most['usage_count']} execuções)")
        
        if stats['least_used']:
            least = stats['least_used']
            info(f"😴 Menos usado: {least.get('name', least['path'])} ({least['usage_count']} execuções)")
    
    def _export_favorites(self):
        """Exporta favoritos para arquivo."""
        menu_title("EXPORTAR FAVORITOS", "📤")
        
        favorites = self.controller.list_favorites()
        if not favorites:
            error("Nenhum favorito para exportar.")
            return
        
        # Sugerir nome do arquivo
        from datetime import datetime
        default_name = f"favoritos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        info(f"Nome sugerido: {default_name}")
        try:
            filename = input("Nome do arquivo (ENTER para usar sugerido): ").strip()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        
        if not filename:
            filename = default_name
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        # Caminho completo
        import os
        export_path = os.path.join(os.path.expanduser("~"), "Desktop", filename)
        
        success, message = self.controller.export_favorites(export_path)
        
        if success:
            success(message)
        else:
            error(message)
    
    def _import_favorites(self):
        """Importa favoritos de arquivo."""
        menu_title("IMPORTAR FAVORITOS", "📥")
        
        try:
            file_path = input("\nDigite o caminho completo do arquivo: ").strip()
        except (KeyboardInterrupt, EOFError):
            error("Operação cancelada.")
            return
        
        if not file_path:
            info("Operação cancelada.")
            return
        
        success, message = self.controller.import_favorites(file_path)
        
        if success:
            success(message)
        else:
            error(message)
    
    def _select_favorite(self, prompt: str = "Escolha um favorito:") -> dict:
        """
        Permite ao usuário selecionar um favorito.
        
        Args:
            prompt: Mensagem para o usuário
            
        Returns:
            Dicionário do favorito selecionado ou None se cancelado
        """
        favorites = self.controller.list_favorites()
        
        if not favorites:
            error("Nenhum favorito encontrado.")
            return None
        
        info(f"\n{prompt}")
        separator("-", 40)
        
        for i, fav in enumerate(favorites, 1):
            name = fav.get('name', fav['path'])
            hotkey = f" [{fav['hotkey']}]" if fav.get('hotkey') else ""
            status = "✅" if fav['file_exists'] else "❌"
            info(f"  [{i}] {name}{hotkey} {status}")
        
        while True:
            try:
                try:
                    choice = input(f"\n➤ Escolha o número (1-{len(favorites)}, 0 para cancelar): ").strip()
                except (KeyboardInterrupt, EOFError):
                    return None
                
                if choice == '0':
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(favorites):
                    return favorites[index]
                else:
                    error("Número inválido!")
                    
            except ValueError:
                error("Digite apenas números!")
            except (KeyboardInterrupt, EOFError):
                return None