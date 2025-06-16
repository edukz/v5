"""
Classe base para todos os menus do sistema.
Fornece funcionalidades comuns e padrão para criação de menus.
"""
import os
from abc import ABC, abstractmethod
from typing import Dict, Callable, Optional, Any
from utils.unified_logging import get_logger


class BaseMenu(ABC):
    """Classe base abstrata para menus."""
    
    def __init__(self, title: str = "Menu"):
        self.title = title
        self.logger = get_logger(self.__class__.__name__)
        self.options: Dict[str, Dict[str, Any]] = {}
        self._running = False
        self._setup_options()
    
    @abstractmethod
    def _setup_options(self):
        """Configura as opções do menu. Deve ser implementado por subclasses."""
        pass
    
    def add_option(self, key: str, description: str, handler: Callable, 
                   enabled: bool = True, requires_game: bool = False):
        """
        Adiciona uma opção ao menu.
        
        Args:
            key: Tecla/número para selecionar a opção
            description: Descrição da opção
            handler: Função a ser executada
            enabled: Se a opção está habilitada
            requires_game: Se requer o jogo estar rodando
        """
        self.options[key] = {
            'description': description,
            'handler': handler,
            'enabled': enabled,
            'requires_game': requires_game
        }
    
    def clear_screen(self):
        """Limpa a tela do terminal."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_header(self):
        """Exibe o cabeçalho do menu."""
        self.clear_screen()
        print("\n" + "=" * 60)
        print(f"{self.title:^60}")
        print("=" * 60)
    
    def display_options(self):
        """Exibe as opções do menu."""
        print("\nOpções disponíveis:\n")
        
        # Ordenar numericamente em vez de alfabeticamente
        option_keys = [k for k in self.options.keys() if k != '0']
        option_keys.sort(key=lambda x: int(x) if x.isdigit() else float('inf'))
        
        for key in option_keys:
            option = self.options[key]
            status = ""
            if not option['enabled']:
                status = " [DESABILITADO]"
            elif option['requires_game'] and not self._check_game_running():
                status = " [REQUER JOGO]"
            
            print(f"  [{key}] {option['description']}{status}")
        
        # Opção de saída sempre presente
        if '0' in self.options:
            print(f"\n  [0] {self.options['0']['description']}")
    
    def _check_game_running(self) -> bool:
        """Verifica se o jogo está rodando."""
        try:
            import psutil
            from config.constants import GAME_PROCESS_NAME
            
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and GAME_PROCESS_NAME.lower() in proc.info['name'].lower():
                    return True
            return False
        except:
            return False
    
    def get_user_choice(self) -> str:
        """Obtém a escolha do usuário."""
        try:
            return input("\n➤ Escolha uma opção: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n⚠️ Operação interrompida.")
            return '0'  # Retorna opção de sair
    
    def handle_choice(self, choice: str) -> bool:
        """
        Processa a escolha do usuário.
        
        Returns:
            True para continuar, False para sair
        """
        if choice not in self.options:
            print("\n❌ Opção inválida! Tente novamente.")
            try:
                input("\nPressione Enter para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
            return True
        
        option = self.options[choice]
        
        # Verificar se está habilitada
        if not option['enabled']:
            print("\n❌ Esta opção está desabilitada no momento.")
            try:
                input("\nPressione Enter para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
            return True
        
        # Verificar se requer jogo
        if option['requires_game'] and not self._check_game_running():
            print("\n❌ Esta opção requer que o jogo esteja rodando!")
            try:
                input("\nPressione Enter para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
            return True
        
        # Executar handler
        try:
            self.logger.info(f"Executando opção: {option['description']}")
            result = option['handler']()
            
            # Se o handler retornar False, sair do menu
            if result is False:
                return False
                
        except KeyboardInterrupt:
            print("\n\n⚠️ Operação cancelada pelo usuário.")
            self.logger.info("Operação cancelada por Ctrl+C")
        except Exception as e:
            print(f"\n❌ Erro ao executar opção: {e}")
            self.logger.error(f"Erro ao executar opção {choice}: {e}", exc_info=True)
        
        if choice != '0':  # Não pausar se for sair
            try:
                input("\nPressione Enter para continuar...")
            except (KeyboardInterrupt, EOFError):
                pass
        
        return True
    
    def run(self):
        """Loop principal do menu."""
        self._running = True
        self.logger.info(f"Menu {self.title} iniciado")
        
        try:
            while self._running:
                self.display_header()
                self.display_options()
                
                choice = self.get_user_choice()
                
                if not self.handle_choice(choice):
                    self._running = False
                    
        except KeyboardInterrupt:
            # Cancelar emergency exit IMEDIATAMENTE para evitar timeout
            if not getattr(self, 'is_main_menu', False):
                from utils.shutdown_manager import cancel_emergency_exit
                cancel_emergency_exit()
                print("\n\n🛑 Saindo do menu...")
                self._running = False
            else:
                print("\n\n🛑 Saindo do bot...")
                self._running = False
                raise  # Permitir saída completa do bot apenas no menu principal
        finally:
            self.logger.info(f"Menu {self.title} finalizado")
    
    def stop(self):
        """Para a execução do menu."""
        self._running = False
    
    def confirm_action(self, message: str) -> bool:
        """
        Solicita confirmação do usuário.
        
        Args:
            message: Mensagem a exibir
            
        Returns:
            True se confirmado, False caso contrário
        """
        try:
            while True:
                response = input(f"\n{message} (S/N): ").strip().upper()
                if response in ['S', 'SIM', 'Y', 'YES']:
                    return True
                elif response in ['N', 'NAO', 'NÃO', 'NO']:
                    return False
                else:
                    print("❌ Resposta inválida. Use S para Sim ou N para Não.")
        except (EOFError, KeyboardInterrupt):
            print("\n\n⚠️ Operação cancelada.")
            return False
    
    def safe_input(self, prompt: str) -> str:
        """
        Obtém input do usuário com tratamento seguro de exceções.
        
        Args:
            prompt: Mensagem de prompt
            
        Returns:
            String do usuário ou string vazia se cancelado
        """
        try:
            return input(prompt).strip()
        except (KeyboardInterrupt, EOFError):
            return ""
    
    def display_success(self, message: str):
        """Exibe mensagem de sucesso padronizada."""
        print(f"✅ {message}")
    
    def display_error(self, message: str):
        """Exibe mensagem de erro padronizada."""
        print(f"❌ {message}")
    
    def display_warning(self, message: str):
        """Exibe mensagem de aviso padronizada."""
        print(f"⚠️ {message}")
    
    def display_info(self, message: str):
        """Exibe mensagem informativa padronizada."""
        print(f"ℹ️ {message}")
    
    def pause_for_user(self, message: str = "Pressione Enter para continuar..."):
        """Pausa e aguarda o usuário pressionar Enter."""
        try:
            input(f"\n{message}")
        except (KeyboardInterrupt, EOFError):
            pass
    
    def display_status_section(self, title: str, data: dict, format_func: Optional[Callable] = None):
        """
        Exibe uma seção de status formatada.
        
        Args:
            title: Título da seção
            data: Dados para exibir
            format_func: Função opcional para formatação customizada
        """
        print(f"\n{title}:")
        print("-" * len(title))
        
        if format_func:
            format_func(data)
        else:
            for key, value in data.items():
                print(f"  {key}: {value}")
    
    def select_from_list(self, items: list, prompt: str = "Escolha um item:", 
                        display_func: Optional[Callable] = None) -> Optional[str]:
        """
        Permite ao usuário selecionar um item de uma lista.
        
        Args:
            items: Lista de itens para selecionar
            prompt: Mensagem de prompt
            display_func: Função para exibir cada item
            
        Returns:
            Item selecionado ou None se cancelado
        """
        if not items:
            self.display_warning("Nenhum item disponível para seleção.")
            return None
        
        print(f"\n{prompt}")
        print("-" * len(prompt))
        
        for i, item in enumerate(items, 1):
            if display_func:
                display_text = display_func(item)
            else:
                display_text = str(item)
            print(f"  [{i}] {display_text}")
        
        print(f"  [0] Cancelar")
        
        while True:
            try:
                choice = input(f"\nEscolha (0-{len(items)}): ").strip()
                
                if choice == '0':
                    return None
                
                if choice.isdigit():
                    index = int(choice) - 1
                    if 0 <= index < len(items):
                        return items[index]
                
                self.display_error("Opção inválida! Tente novamente.")
                
            except (KeyboardInterrupt, EOFError):
                return None
    
    def check_controller_available(self, controller, controller_name: str) -> bool:
        """
        Verifica se um controller está disponível e operacional.
        
        Args:
            controller: Instância do controller
            controller_name: Nome do controller para mensagens
            
        Returns:
            True se disponível, False caso contrário
        """
        if controller is None:
            self.display_error(f"{controller_name} não está disponível!")
            return False
        
        try:
            # Tenta acessar um método básico para verificar se está funcionando
            if hasattr(controller, 'get_status'):
                controller.get_status()
            return True
        except Exception as e:
            self.display_error(f"Erro ao acessar {controller_name}: {e}")
            return False
    
    def display_controller_status(self, title: str, status_data: dict):
        """
        Exibe status de um controller de forma padronizada.
        
        Args:
            title: Título do status
            status_data: Dados de status do controller
        """
        print(f"\n{title}:")
        print("-" * len(title))
        
        if not status_data:
            self.display_warning("Status não disponível")
            return
        
        # Status básico
        if 'is_running' in status_data:
            status_text = "🟢 Ativo" if status_data['is_running'] else "🔴 Inativo"
            print(f"  Status: {status_text}")
        
        if 'last_action' in status_data:
            print(f"  Última ação: {status_data['last_action']}")
        
        if 'error_count' in status_data:
            print(f"  Erros: {status_data['error_count']}")
        
        # Exibe dados adicionais
        for key, value in status_data.items():
            if key not in ['is_running', 'last_action', 'error_count']:
                print(f"  {key}: {value}")
    
    def handle_controller_error(self, controller_name: str, error: Exception, operation: str = "operação"):
        """
        Trata erros de controller de forma padronizada.
        
        Args:
            controller_name: Nome do controller
            error: Exceção ocorrida
            operation: Nome da operação que falhou
        """
        error_msg = f"Erro no {controller_name} durante {operation}: {error}"
        self.display_error(error_msg)
        self.logger.error(error_msg, exc_info=True)
        self.pause_for_user()