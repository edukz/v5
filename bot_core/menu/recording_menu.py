"""
Menu de gravação de caminhos.
"""
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.recording_controller import RecordingController


class RecordingMenu(BaseMenu):
    """Menu para gravação de novos caminhos."""
    
    def __init__(self):
        super().__init__("GRAVAÇÃO DE CAMINHOS")
        self.controller = RecordingController()
    
    def _setup_options(self):
        """Configura as opções do menu de gravação."""
        self.add_option('1', '🔴 Iniciar Gravação', self._start_recording)
        self.add_option('2', '📝 Gravar com Nome Personalizado', self._record_with_name)
        self.add_option('3', '❓ Como Gravar (Tutorial)', self._show_tutorial)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _start_recording(self):
        """Inicia gravação com nome automático."""
        print("\n🔴 INICIANDO GRAVAÇÃO")
        print("-" * 40)
        
        # Sugerir nome
        suggested_name = self.controller.suggest_path_name()
        print(f"\n📌 Nome sugerido: {suggested_name}")
        
        if self.confirm_action("Usar nome sugerido?"):
            path_name = suggested_name
        else:
            path_name = None
        
        print("\n⏳ Preparando gravação...")
        print("\n🎮 Mudando para o jogo em 3 segundos...")
        import time
        time.sleep(3)
        
        # Iniciar gravação
        success = self.controller.start_recording(path_name)
        
        if success:
            print("\n✅ Gravação concluída com sucesso!")
            if path_name:
                print(f"   Arquivo salvo: {path_name}.json")
        # Else: não mostrar nada, as mensagens já foram exibidas pelo recorder
    
    def _record_with_name(self):
        """Gravação com nome personalizado."""
        print("\n📝 GRAVAÇÃO COM NOME PERSONALIZADO")
        print("-" * 40)
        
        while True:
            try:
                name = input("\nDigite o nome para o caminho (sem extensão): ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\n❌ Operação cancelada.")
                return
            
            if not name:
                if not self.confirm_action("Cancelar gravação?"):
                    continue
                return
            
            # Validar nome
            valid, error = self.controller.validate_path_name(name)
            
            if valid:
                break
            else:
                print(f"\n❌ Nome inválido: {error}")
                if not self.confirm_action("Tentar outro nome?"):
                    return
        
        print(f"\n✅ Nome aceito: {name}")
        print("\n⏳ Preparando gravação...")
        
        print("\n🎮 Mudando para o jogo em 3 segundos...")
        import time
        time.sleep(3)
        
        # Iniciar gravação
        success = self.controller.start_recording(name)
        
        if success:
            print(f"\n✅ Caminho '{name}' gravado com sucesso!")
        # Else: não mostrar nada, as mensagens já foram exibidas pelo recorder
    
    def _show_tutorial(self):
        """Mostra tutorial de gravação."""
        print("\n❓ TUTORIAL DE GRAVAÇÃO")
        print("=" * 50)
        
        print("\n📚 Como gravar um caminho:\n")
        
        print("1️⃣ PREPARAÇÃO:")
        print("   • Certifique-se que o jogo está aberto")
        print("   • Posicione seu personagem no ponto inicial")
        print("   • Limpe o caminho de obstáculos se possível")
        
        print("\n2️⃣ DURANTE A GRAVAÇÃO:")
        print("   • Use as SETAS do teclado para mover")
        print("   • O bot registra cada passo automaticamente")
        print("   • Pressione 'M' para marcar waypoints importantes")
        print("   • Evite movimentos muito rápidos")
        
        print("\n3️⃣ FINALIZAÇÃO:")
        print("   • Pressione 'Q' quando chegar ao destino")
        print("   • O caminho será salvo automaticamente")
        print("   • Você pode editá-lo depois se necessário")
        
        print("\n💡 DICAS EXTRAS:")
        print("   • Grave caminhos em horários com menos lag")
        print("   • Teste o caminho após gravar")
        print("   • Caminhos mais curtos são mais confiáveis")
        print("   • Evite áreas com muitos obstáculos móveis")
        
        print("\n🎯 MELHORES PRÁTICAS:")
        print("   • Use nomes descritivos (ex: 'cp_para_banco')")
        print("   • Grave variações para diferentes situações")
        print("   • Mantenha backups dos caminhos importantes")