# 🏗️ Bot Core - Arquitetura Modular

Este diretório contém a nova arquitetura modular MVC do PokeTibia Bot.

## 📁 Estrutura

```
bot_core/
├── controllers/           # 🎮 Controllers MVC
│   ├── path_controller.py           # Gerenciamento de caminhos
│   ├── favorites_controller.py      # Sistema de favoritos
│   ├── analytics_controller.py      # Dashboard e analytics
│   ├── config_controller.py         # Configurações
│   ├── recorder_controller.py       # Gravação de caminhos
│   └── playback_controller.py       # Reprodução de caminhos
└── utils/                 # 🛠️ Utilidades
    └── display_utils.py             # Funções de interface
```

## 🎮 Controllers

### PathController
**Responsabilidades:**
- Listar, renomear, deletar caminhos
- Validação de caminhos gravados
- Otimização de rotas
- Menu interativo de gerenciamento

**Uso:**
```python
path_controller = PathController()
path_controller.run_path_management_menu()  # Menu completo
path_controller.run_validation_menu()       # Validação
path_controller.run_optimization_menu()     # Otimização
```

### FavoritesController
**Responsabilidades:**
- Adicionar/remover favoritos
- Execução por hotkeys
- Import/Export de configurações
- Estatísticas de uso

**Uso:**
```python
favorites_controller = FavoritesController()
favorites_controller.run_favorites_menu()   # Menu completo
favorites_controller.execute_favorite('1')  # Execução por hotkey
```

### AnalyticsController
**Responsabilidades:**
- Dashboard interativo
- Estatísticas gerais e por caminho
- Exportação de relatórios
- Histórico de sessões

**Uso:**
```python
analytics_controller = AnalyticsController()
analytics_controller.run_interactive_dashboard()  # Dashboard
analytics_controller.export_analytics_data()      # Exportar
```

### ConfigController
**Responsabilidades:**
- Configuração de coordenadas
- Detecção automática de endereços
- Gerenciamento de perfis
- Configurações manuais

**Uso:**
```python
config_controller = ConfigController()
config_controller.run_coordinate_config_menu()  # Menu de config
config_controller.run_auto_detection()          # Auto-detecção
```

### RecorderController
**Responsabilidades:**
- Iniciar processo de gravação
- Interface de controle
- Validações pré-gravação

**Uso:**
```python
recorder_controller = RecorderController()
success, message = recorder_controller.start_recording()
```

### PlaybackController
**Responsabilidades:**
- Menu de reprodução
- Seleção de caminhos
- Integração com favoritos
- Validação pré-execução

**Uso:**
```python
playback_controller = PlaybackController()
success = playback_controller.run_playback_menu()
playback_controller.play_path('caminho.json')
```

## 🛠️ Utilidades

### display_utils.py
**Funções:**
- `clear_screen()` - Limpa terminal
- `print_header(show_status=False)` - Cabeçalho do bot

**Uso:**
```python
from bot_core.utils.display_utils import print_header, clear_screen

print_header(show_status=True)  # Com informações de status
clear_screen()                  # Limpar tela
```

## 🔄 Padrão MVC

### Model (Dados)
- Localizado em: `favorites/`, `analytics/`, `config/`
- Gerencia dados e lógica de negócio
- Exemplos: `FavoritesManager`, `AnalyticsManager`

### View (Interface)
- Localizado em: `bot_core/utils/`, `validators/ui_helpers.py`
- Responsável pela apresentação
- Funções: formatação, menus, inputs

### Controller (Controle)
- Localizado em: `bot_core/controllers/`
- Coordena Model e View
- Lógica de aplicação e fluxo

## 🧪 Testes

Cada controller possui testes unitários:

```bash
# Testar controller específico
python -m unittest tests.test_path_controller -v

# Testar todos os controllers
python -m unittest discover tests/ -p "test_*_controller.py" -v
```

## 📈 Métricas

**Redução de complexidade:**
- start_bot.py: 1328 → 131 linhas (-90%)
- Funcionalidades separadas em 6 controllers
- 66+ testes cobrindo funcionalidades críticas
- Arquitetura testável e extensível

## 🚀 Adicionando Novos Controllers

1. **Criar arquivo do controller:**
```python
# bot_core/controllers/new_controller.py
class NewController:
    def __init__(self):
        self.logger = get_logger(__name__)
    
    def run_menu(self):
        # Implementar menu interativo
        pass
```

2. **Integrar no start_bot.py:**
```python
from bot_core.controllers.new_controller import NewController
new_controller = NewController()

# No menu principal
elif choice == "10":
    new_controller.run_menu()
```

3. **Criar testes:**
```python
# tests/test_new_controller.py
class TestNewController(unittest.TestCase):
    def test_functionality(self):
        # Implementar testes
        pass
```

## 📚 Documentação

- **ARCHITECTURE.md** - Documentação completa da arquitetura
- **docs/MIGRATION_GUIDE.md** - Guia de migração monolítico → modular
- **Testes** - Documentação viva do comportamento esperado

---

*Esta arquitetura modular torna o PokeTibia Bot mais maintível, testável e extensível, seguindo princípios SOLID e padrões MVC.*