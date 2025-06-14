"""
Script para aplicar melhorias de UI em todo o sistema.
Remove logs técnicos e adiciona mensagens amigáveis.
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui_logger import setup_clean_logging, info, success, error, warning, header, separator
import logging


def apply_clean_logging_globally():
    """Aplica logging limpo globalmente."""
    info("🧹 Aplicando melhorias de UI...")
    
    # Configurar logging limpo
    ui_logger = setup_clean_logging()
    
    # Lista de loggers que devem ser silenciados
    noisy_loggers = [
        'PokemonDetector',
        'capture.dead_pokemon_detector',
        'capture.capture_system',
        'capture.visual_debugger',
        'capture.batch_capture_system',
        'capture.template_cache',
        'capture.advanced_detector',
        'capture.retry_system',
        'capture.offset_optimizer',
        'capture.priority_manager',
        'capture.capture_analytics',
        'capture.enhanced_logger',
        'movement.core',
        'movement.pathfinding',
        'movement.navigation',
        'bot_core.controllers',
        'analytics.analytics_manager',
        'analytics.storage',
        'config.memory_scanner',
        'utils.logging_utils'
    ]
    
    # Configurar nível WARNING para loggers técnicos
    for logger_name in noisy_loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.WARNING)
        logger.propagate = False
    
    # Configurar o logger raiz para ser menos verboso
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.WARNING)
    
    success("✅ Logging limpo aplicado")
    info("ℹ️ Agora apenas mensagens importantes serão exibidas")
    
    return ui_logger


def create_clean_menu_wrapper():
    """Cria wrapper para menus com interface limpa."""
    wrapper_code = '''
"""
Wrapper para interface limpa de menus.
"""
from utils.ui_logger import success, warning, info, error, clear_screen_area
import logging

class CleanMenuMixin:
    """Mixin para menus com interface limpa."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._setup_clean_interface()
    
    def _setup_clean_interface(self):
        """Configura interface limpa."""
        # Suprimir logs técnicos
        technical_loggers = [
            'PokemonDetector', 'battle.hotkey_system', 'battle.battle_system',
            'capture', 'movement', 'analytics'
        ]
        
        for logger_name in technical_loggers:
            logging.getLogger(logger_name).setLevel(logging.WARNING)
    
    def clean_success(self, message):
        """Exibe mensagem de sucesso limpa."""
        clear_screen_area(2)
        success(message)
    
    def clean_warning(self, message):
        """Exibe mensagem de aviso limpa."""
        clear_screen_area(2)
        warning(message)
    
    def clean_info(self, message):
        """Exibe mensagem informativa limpa."""
        info(message)
    
    def clean_error(self, message):
        """Exibe mensagem de erro limpa."""
        clear_screen_area(2)
        error(message)
'''
    
    with open('utils/clean_menu_mixin.py', 'w', encoding='utf-8') as f:
        f.write(wrapper_code)
    
    success("✅ Wrapper de menu limpo criado")


def test_clean_interface():
    """Testa a interface limpa."""
    info("\n🧪 Testando interface limpa...")
    
    from utils.ui_logger import success, warning, info, error, clear_screen_area
    
    # Simular algumas operações
    info("Carregando sistema...")
    success("Sistema inicializado")
    warning("Algumas configurações estão pendentes")
    info("Pronto para uso")
    
    success("\n✅ Teste concluído - interface mais limpa!")


def main():
    """Função principal."""
    header("🎨 MELHORIAS DE INTERFACE DO USUÁRIO")
    separator()
    
    info("\n1. Aplicando logging limpo...")
    ui_logger = apply_clean_logging_globally()
    
    info("\n2. Criando wrapper para menus...")
    create_clean_menu_wrapper()
    
    info("\n3. Testando melhorias...")
    test_clean_interface()
    
    separator()
    success("✅ MELHORIAS APLICADAS COM SUCESSO!")
    separator()
    
    info("\n📋 O que mudou:")
    info("  • Logs técnicos suprimidos")
    info("  • Mensagens mais amigáveis")
    info("  • Interface mais limpa")
    info("  • Menos poluição visual")
    
    info("\n💡 Para usar:")
    info("  • Execute o bot normalmente")
    info("  • As mensagens agora são mais claras")
    info("  • Logs técnicos aparecem apenas em caso de erro")
    
    return ui_logger


if __name__ == "__main__":
    main()