#!/usr/bin/env python3
"""
Mostra como ficará o menu principal com os emojis
"""
from utils.unified_logging import get_ui_logger

separator()
header("             POKETIBIA BOT v2.0 - 🚀 Modular Edition")
header("              Assistente Automatizado para PokeTibia")
separator()
success("\n  Status do Jogo: ✅ Conectado")
separator()
header("\n📊 MENU PRINCIPAL\n")
info("  1. 🔴 Gravar Novo Caminho")
info("  2. ▶️ Executar Caminho")
info("  3. ⚔️ Sistema de Batalha")
info("  4. 📁 Gerenciar Caminhos")
info("  5. ⭐ Favoritos")
info("  6. 📊 Analytics & Estatísticas")
info("  7. ⚙️ Configurações")
info("  8. 🏥 Verificar Saúde do Sistema")
info("  0. 🚪 Sair")
separator()
info("\n➤ Escolha uma opção: ")
success("\n✅ Este é o menu que aparecerá quando você executar start_bot.py!")