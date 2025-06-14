#!/usr/bin/env python3
"""
Teste para verificar os emojis do menu
"""
import sys
from pathlib import Path
from utils.ui_logger import info, success, error, warning, header, separator

# Adicionar path do projeto
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Importar e listar as opções do menu principal
from bot_core.menu.main_menu import MainMenu

header("VERIFICAÇÃO DOS EMOJIS DO MENU PRINCIPAL")
separator()

# Criar instância do menu
menu = MainMenu()

# Mostrar opções
info("Opções do Menu Principal:")
for key, option in menu.options.items():
    info(f"  {key}. {option['description']}")

separator()

# Verificar se todos têm emoji
emoji_count = 0
for key, option in menu.options.items():
    desc = option['description']
    # Verificar se tem emoji (caracteres unicode especiais)
    if any(ord(char) > 127 for char in desc):
        emoji_count += 1

info("Estatísticas:")
info(f"   Total de opções: {len(menu.options)}")
info(f"   Opções com emoji: {emoji_count}")

# Verificar opção de voltar
info("Verificando opção 'Voltar':")
if '0' in menu.options:
    info(f"   {menu.options['0']['description']}")
else:
    error("   Opção '0' não encontrada!")

success("Teste de emojis concluído!")