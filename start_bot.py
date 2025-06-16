#!/usr/bin/env python3
"""
PokeTibia Bot - Menu Principal
Sistema com Arquitetura Modular MVC
"""
import os
from utils.unified_logging import get_logger

# Garantir que o diretório atual é o diretório do script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Configurar logging (unified logging já configura automaticamente)
logger = get_logger(__name__)

# Aplicar melhorias de UI para interface mais limpa
try:
    from utils.unified_logging import get_ui_logger
except ImportError:
    pass  # Se não existir, continua com logging normal
logger.info("="*60)
logger.info("PokeTibia Bot iniciado - Arquitetura Modular")
logger.info("="*60)

# O sistema agora usa menus modulares
# Importação do menu principal será feita dentro da função main()


def main():
    """Função principal do bot."""
    # Usar o sistema de menus modular
    from bot_core.menu.main_menu import MainMenu
    
    try:
        main_menu = MainMenu()
        main_menu.run()
    except (KeyboardInterrupt, EOFError):
        print("\n\n👋 Encerrando o bot...")
        logger.info("Bot encerrado por interrupção do usuário")
    except Exception as e:
        logger.error(f"Erro não tratado: {e}")
        print(f"\n❌ Erro inesperado: {e}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        logger.info("Bot finalizado pelo usuário")
        print("\n\n👋 Até logo!")
    except Exception as e:
        logger.critical(f"Erro crítico: {e}")
        print(f"\n❌ ERRO CRÍTICO: {e}")
        print("\nO bot será encerrado.")
        try:
            input("Pressione Enter para sair...")
        except (KeyboardInterrupt, EOFError):
            pass