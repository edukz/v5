"""
Menu de execução de caminhos.
"""
import os
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.playback_controller import PlaybackController
from bot_core.menu.path_menu import PathMenu
from bot_core.menu.favorites_menu import FavoritesMenu
from bot_core.ui.display import format_file_size, format_duration


class PlaybackMenu(BaseMenu):
    """Menu para execução de caminhos gravados."""
    
    def __init__(self):
        super().__init__("EXECUÇÃO DE CAMINHOS")
        self.controller = PlaybackController()
        
    def display_header(self):
        """Exibe o cabeçalho do menu."""
        super().display_header()
        
        # Mostrar status do sistema de heal
        try:
            import json
            heal_config_path = 'config/heal_config.json'
            if os.path.exists(heal_config_path):
                with open(heal_config_path, 'r', encoding='utf-8') as f:
                    heal_config = json.load(f)
                
                if heal_config.get('hp_region'):
                    threshold = heal_config.get('heal_threshold', 0.3) * 100
                    print(f"\n🩹 Sistema de Heal: ✅ Configurado (HP < {threshold:.0f}%)")
                else:
                    print("\n🩹 Sistema de Heal: ❌ Não configurado")
            else:
                print("\n🩹 Sistema de Heal: ❌ Não configurado")
        except:
            print("\n🩹 Sistema de Heal: ⚠️ Status desconhecido")
        
        # Mostrar status do sistema de batalha
        try:
            from bot_core.controllers.battle_controller import BattleController
            battle_controller = BattleController()
            templates = battle_controller.list_templates()
            
            if templates:
                # Verificar se está ativado no config
                config_path = 'config/config.json'
                battle_enabled = False
                if os.path.exists(config_path):
                    with open(config_path, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                        battle_config = config.get('battle', {})
                        battle_enabled = battle_config.get('enabled', False)
                
                if battle_enabled:
                    print(f"⚔️ Sistema de Batalha: ✅ ATIVO ({len(templates)} templates)")
                else:
                    print(f"⚔️ Sistema de Batalha: 🟡 Disponível ({len(templates)} templates)")
            else:
                print("⚔️ Sistema de Batalha: ❌ Sem templates")
        except:
            print("⚔️ Sistema de Batalha: ⚠️ Status desconhecido")
    
    def _setup_options(self):
        """Configura as opções do menu de execução."""
        self.add_option('1', '▶️ Executar Caminho', self._play_path)
        self.add_option('2', '🔁 Executar em Loop', self._play_loop)
        self.add_option('3', '📋 Listar Caminhos Disponíveis', self._list_paths)
        self.add_option('4', '📊 Ver Estatísticas do Caminho', self._show_path_stats)
        self.add_option('5', '📁 Gerenciar Caminhos', self._open_path_menu)
        self.add_option('6', '⭐ Favoritos', self._open_favorites_menu)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _list_paths(self, show_details: bool = True) -> list:
        """Lista todos os caminhos disponíveis."""
        paths = self.controller.get_available_paths()
        
        if not paths:
            print("\n❌ Nenhum caminho encontrado!")
            print("   Use a opção de gravação para criar caminhos.")
            return []
        
        print(f"\n📁 CAMINHOS DISPONÍVEIS ({len(paths)} encontrados)")
        print("-" * 60)
        
        for i, path_file in enumerate(paths, 1):
            print(f"\n[{i}] {path_file}")
            
            if show_details:
                info = self.controller.load_path_info(path_file)
                if info:
                    print(f"    Pontos: {info['points']}")
                    print(f"    Criado: {info['created']}")
                    if info['total_time'] > 0:
                        print(f"    Duração: {format_duration(info['total_time'])}")
        
        return paths
    
    def _select_path(self) -> str:
        """Permite ao usuário selecionar um caminho."""
        paths = self._list_paths()
        
        if not paths:
            return None
        
        while True:
            try:
                try:
                    choice = input("\n➤ Escolha o número do caminho (0 para cancelar): ").strip()
                except (KeyboardInterrupt, EOFError):
                    return None
                
                if choice == '0':
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(paths):
                    return paths[index]
                else:
                    print("❌ Número inválido!")
                    
            except ValueError:
                print("❌ Digite apenas números!")
    
    def _play_path(self):
        """Executa um caminho uma vez."""
        path_file = self._select_path()
        
        if not path_file:
            return
        
        # Validar caminho
        valid, error = self.controller.validate_path_file(path_file)
        if not valid:
            print(f"\n❌ Caminho inválido: {error}")
            return
        
        print(f"\n▶️ EXECUTANDO: {path_file}")
        print("-" * 40)
        
        print("\n💡 Controles durante execução:")
        print("   - Pressione 'P' para pausar/continuar")
        print("   - Pressione 'Q' para parar")
        print("   - Pressione 'Ctrl+C' para abortar")
        
        # Informar sobre sistema de heal se estiver configurado
        try:
            import json
            heal_config_path = 'config/heal_config.json'
            if os.path.exists(heal_config_path):
                with open(heal_config_path, 'r', encoding='utf-8') as f:
                    heal_config = json.load(f)
                if heal_config.get('hp_region'):
                    print(f"\n🩹 Sistema de Heal ativo durante execução (HP < {heal_config.get('hp_threshold', 70)}%)")
                    print("   Para desabilitar, adicione --no-heal ao comando")
        except:
            pass
        
        print("\n⏳ Iniciando em 3 segundos...")
        import time
        time.sleep(3)
        
        # Executar
        success = self.controller.play_path(path_file)
        
        if success:
            print("\n✅ Execução concluída com sucesso!")
        else:
            print("\n⚠️ Execução interrompida ou falhou.")
    
    def _play_loop(self):
        """Executa um caminho em loop."""
        path_file = self._select_path()
        
        if not path_file:
            return
        
        # Validar caminho
        valid, error = self.controller.validate_path_file(path_file)
        if not valid:
            print(f"\n❌ Caminho inválido: {error}")
            return
        
        # Perguntar número de repetições
        while True:
            try:
                try:
                    loops = input("\n🔁 Quantas vezes repetir? (0 = infinito): ").strip()
                except (KeyboardInterrupt, EOFError):
                    return
                loops = int(loops)
                if loops < 0:
                    print("❌ Digite um número positivo!")
                    continue
                break
            except ValueError:
                print("❌ Digite apenas números!")
        
        print(f"\n🔁 MODO LOOP: {path_file}")
        print(f"📊 Repetições: {'∞' if loops == 0 else loops}")
        
        print("\n⏳ Iniciando em 3...")
        import time
        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)
        
        # Executar loop
        count = 0
        try:
            while loops == 0 or count < loops:
                count += 1
                if loops > 0:
                    print(f"\n🔄 [{count}/{loops}]")
                else:
                    print(f"\n🔄 [{count}/∞]")
                
                # Configurar logs limpos antes de cada execução
                success = self.controller.play_path(path_file)
                
                if not success:
                    print("\n⚠️ Loop interrompido devido a erro.")
                    break
                
                if loops == 0 or count < loops:
                    print("⏸️  Aguardando 5s...")
                    time.sleep(5)
                    
        except KeyboardInterrupt:
            print("\n\n⚠️ Loop interrompido pelo usuário.")
        
        print(f"\n📊 Total de execuções: {count}")
    
    def _show_path_stats(self):
        """Mostra estatísticas detalhadas de um caminho."""
        path_file = self._select_path()
        
        if not path_file:
            return
        
        stats = self.controller.get_path_statistics(path_file)
        
        if not stats:
            print("\n❌ Não foi possível carregar estatísticas.")
            return
        
        print(f"\n📊 ESTATÍSTICAS: {path_file}")
        print("=" * 50)
        
        print(f"\n📍 Pontos no caminho: {stats['points']}")
        print(f"📏 Distância total: {stats['distance']:.1f} tiles")
        print(f"⏱️ Tempo estimado: {stats['time_formatted']}")
        print(f"🏃 Velocidade média: {stats['avg_speed']:.1f} tiles/s")
        print(f"📅 Criado em: {stats['created']}")
        
        # Calcular algumas métricas extras
        if stats['points'] > 0:
            print(f"\n📊 Métricas adicionais:")
            print(f"   • Distância média entre pontos: {stats['distance']/stats['points']:.1f} tiles")
            print(f"   • Tempo médio por ponto: {stats['total_time']/stats['points']:.1f}s")
            
            # Estimar consumo de supplies baseado no tempo
            potions_per_minute = 2  # Estimativa
            total_minutes = stats['total_time'] / 60
            estimated_potions = int(potions_per_minute * total_minutes)
            print(f"   • Poções estimadas: ~{estimated_potions}")
    
    def _open_path_menu(self):
        """Abre o menu de gerenciamento de caminhos."""
        menu = PathMenu()
        menu.run()
    
    def _open_favorites_menu(self):
        """Abre o menu de favoritos."""
        menu = FavoritesMenu()
        menu.run()


def format_duration(seconds: float) -> str:
    """Formata duração em segundos para formato legível."""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"