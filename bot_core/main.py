#!/usr/bin/env python3
"""
PokeTibia Bot v2.0 - Sistema Modular
Ponto de entrada principal do bot.
"""
import sys
import os

# Adicionar diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.unified_logging import setup_file_logging, get_logger
from utils.shutdown_manager import shutdown_manager
# Verificação de versão será feita manualmente
from bot_core.menu.main_menu import MainMenu


def setup_environment():
    """Configura o ambiente de execução."""
    # Garantir que estamos no diretório correto
    bot_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(bot_dir)
    
    # Configurar logging
    setup_file_logging()
    
    # Criar diretórios necessários
    directories = ['logs', 'paths', 'config', 'analytics/data', 'saved_states']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def main():
    """Função principal do bot."""
    # Verificar versão do Python
    if sys.version_info < (3, 8):
        print("\n❌ Versão do Python incompatível!")
        print("   Este bot requer Python 3.8 ou superior.")
        print(f"   Versão atual: {sys.version}")
        sys.exit(1)
    
    # Configurar environment
    setup_environment()
    
    # ShutdownManager já está inicializado e configurado
    # Apenas loggar que está ativo
    logger = get_logger("BotCore")
    logger.info("=" * 60)
    logger.info("PokeTibia Bot v2.0 - Iniciando sistema modular")
    logger.info("=" * 60)
    logger.info(f"ShutdownManager ativo: {shutdown_manager.get_status()}")
    
    try:
        # Criar e executar menu principal
        menu = MainMenu()
        menu.run()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Bot interrompido pelo usuário (Ctrl+C)")
        logger.info("Bot interrompido por Ctrl+C")
        
    except Exception as e:
        print(f"\n❌ Erro crítico: {e}")
        logger.error("Erro crítico no bot", exc_info=True)
        print("\n📋 Verifique o arquivo de log para mais detalhes.")
        sys.exit(1)
        
    finally:
        # ShutdownManager fará o cleanup automaticamente
        logger.info("Bot finalizado")
        print("\n👋 Bot finalizado. Threads limpos automaticamente.\n")


if __name__ == "__main__":
    main()