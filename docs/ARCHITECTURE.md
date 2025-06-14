# 🏗️ Arquitetura do PokeTibia Bot v3.0

## 📖 Visão Geral

O PokeTibia Bot v3.0 foi completamente refatorado seguindo os princípios de **arquitetura MVC (Model-View-Controller)** e **design modular**. Esta arquitetura permite manutenção facilitada, extensibilidade e testabilidade superior.

## 🎯 Princípios de Design

1. **Separação de Responsabilidades**: Cada componente tem uma função única e bem definida
2. **Baixo Acoplamento**: Módulos independentes que se comunicam via interfaces
3. **Alta Coesão**: Código relacionado agrupado logicamente
4. **DRY (Don't Repeat Yourself)**: Reutilização máxima de código
5. **SOLID**: Aplicação dos princípios de orientação a objetos

## 📊 Arquitetura MVC

```
┌─────────────────────────────────────────────────────────┐
│                    INTERFACE (VIEW)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  MainMenu   │  │ BattleMenu  │  │  HealMenu   │    │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘    │
│         │                 │                 │           │
├─────────┼─────────────────┼─────────────────┼───────────┤
│         ▼                 ▼                 ▼           │
│                  CONTROLLERS (LOGIC)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Path      │  │   Battle    │  │  Analytics  │    │
│  │ Controller  │  │ Controller  │  │ Controller  │    │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘    │
│         │                 │                 │           │
├─────────┼─────────────────┼─────────────────┼───────────┤
│         ▼                 ▼                 ▼           │
│                    MODELS (DATA)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  Movement   │  │   Battle    │  │  Analytics  │    │
│  │   Engine    │  │   System    │  │   Manager   │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Componentes Principais

### 1. **bot_core/** - Núcleo MVC

#### Controllers (Lógica de Negócio)
```python
bot_core/controllers/
├── battle_controller.py      # Gerencia sistema de batalha
├── path_controller.py        # Gerencia caminhos e rotas
├── playback_controller.py    # Controla reprodução
├── recording_controller.py   # Controla gravação
├── analytics_controller.py   # Gerencia estatísticas
├── favorites_controller.py   # Sistema de favoritos
└── config_controller.py      # Configurações globais
```

**Responsabilidades dos Controllers:**
- Processamento de lógica de negócio
- Validação de dados
- Coordenação entre sistemas
- Gerenciamento de estado
- Integração com serviços

#### Menus (Interface/View)
```python
bot_core/menu/
├── base_menu.py             # Classe base para todos os menus
├── main_menu.py             # Menu principal
├── battle_menu.py           # Interface de batalha
├── heal_menu.py             # Interface de heal
├── recording_menu.py        # Interface de gravação
├── playback_menu.py         # Interface de reprodução
├── analytics_menu.py        # Dashboard de estatísticas
├── config_menu.py           # Configurações
├── gm_detection_menu.py     # Detecção de GM
└── editor_menu.py           # Editor de caminhos
```

**Características dos Menus:**
- Herança de `BaseMenu` para consistência
- Validação de entrada com `safe_input`
- Feedback visual com emojis
- Navegação intuitiva
- Tratamento de erros

### 2. **battle/** - Sistema de Batalha

```python
battle/
├── battle_system.py         # Coordenador central (State Machine)
├── battle_detector.py       # Detecção visual com OpenCV
├── template_capture.py      # Captura drag-and-slide
├── hotkey_system.py         # Execução de hotkeys
└── templates/               # Armazenamento de templates
```

**Fluxo de Dados:**
1. `template_capture` → Captura templates de Pokémon
2. `battle_detector` → Detecta usando templates
3. `battle_system` → Coordena estado e ações
4. `hotkey_system` → Executa sequências de ataque

### 3. **movement/** - Sistema de Movimento

```python
movement/
├── core/
│   ├── movement_engine.py    # Motor principal
│   ├── interfaces.py         # Contratos/interfaces
│   └── factory.py            # Factory pattern
├── pathfinding/
│   ├── astar.py              # Algoritmo A*
│   └── cache.py              # Cache de rotas
├── navigation/
│   └── direction.py          # Lógica de direção
└── input/
    └── background_controller.py # Input sem foco
```

**Características:**
- Pathfinding inteligente com A*
- Cache de performance
- Detecção de obstáculos
- Input em background

### 4. **heal/** - Sistema de Heal

```python
heal/
├── heal_system.py           # Sistema principal
├── ocr_reader.py            # Leitura OCR de HP/Mana
├── hp_region_selector.py    # Seletor visual de região
├── window_capture.py        # Captura de tela otimizada
└── heal_tester.py           # Sistema de testes
```

### 5. **gm_detection/** - Detecção de GM

```python
gm_detection/
├── gm_detector.py           # Detector principal
├── visual_detector.py       # Detecção visual
├── chat_detector.py         # Monitor de chat
├── behavior_detector.py     # Análise comportamental
├── response_system.py       # Sistema de resposta
└── area_selector.py         # Seletor de áreas
```

### 6. **analytics/** - Sistema de Analytics

```python
analytics/
├── analytics_manager.py     # Gerenciador principal
├── metrics.py               # Cálculo de métricas
├── storage.py               # Persistência de dados
└── integration.py           # Hooks de integração
```

## 🔄 Fluxo de Dados

### Exemplo: Sistema de Batalha

```mermaid
sequenceDiagram
    participant User
    participant BattleMenu
    participant BattleController
    participant BattleSystem
    participant Detector
    participant HotkeySystem
    
    User->>BattleMenu: Ativa Sistema
    BattleMenu->>BattleController: enable_battle_system()
    BattleController->>BattleSystem: enable()
    BattleSystem->>Detector: start_detection()
    
    loop Detection Loop
        Detector->>Detector: capture_screen()
        Detector->>Detector: detect_pokemon()
        Detector->>BattleSystem: notify(count)
        
        alt Pokemon >= Threshold
            BattleSystem->>HotkeySystem: start_attacks()
            HotkeySystem->>HotkeySystem: execute_sequence()
        end
    end
```

## 🏛️ Padrões de Design Utilizados

### 1. **Singleton Pattern**
```python
class BattleController:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```
**Usado em:** Controllers para garantir instância única

### 2. **Observer Pattern**
```python
class BattleSystem:
    def add_state_change_callback(self, callback):
        self.state_change_callbacks.append(callback)
    
    def _change_state(self, new_state):
        for callback in self.state_change_callbacks:
            callback(old_state, new_state)
```
**Usado em:** Sistema de eventos e notificações

### 3. **State Machine Pattern**
```python
class BattleState(Enum):
    IDLE = auto()
    DETECTING = auto()
    BATTLING = auto()
    ERROR = auto()
```
**Usado em:** Coordenação de estados complexos

### 4. **Factory Pattern**
```python
class MovementFactory:
    @staticmethod
    def create_movement_engine(config):
        if config.type == "simple":
            return SimpleMovementEngine()
        elif config.type == "advanced":
            return AdvancedMovementEngine()
```
**Usado em:** Criação de objetos complexos

### 5. **Strategy Pattern**
```python
class DetectionStrategy:
    def detect(self, image): pass

class TemplateMatchingStrategy(DetectionStrategy):
    def detect(self, image):
        # Template matching implementation
        
class MemoryDetectionStrategy(DetectionStrategy):
    def detect(self, image):
        # Memory reading implementation
```
**Usado em:** Algoritmos intercambiáveis

## 📦 Gerenciamento de Dependências

### Core Dependencies
```
opencv-python    # Processamento de imagem
numpy           # Operações numéricas
psutil          # Informações do sistema
keyboard/mouse  # Controle de input
pyautogui       # Automação GUI
mss             # Captura de tela rápida
```

### Optional Dependencies
```
pytesseract     # OCR para heal system
win32api        # Windows-specific features
```

## 🧪 Testabilidade

### Estrutura de Testes
```
tests/
├── test_battle_system.py    # Testes do sistema de batalha
├── test_controllers.py      # Testes dos controllers
├── test_movement.py         # Testes de movimento
├── test_integration.py      # Testes de integração
└── conftest.py              # Fixtures compartilhadas
```

### Exemplo de Teste
```python
def test_battle_detection():
    detector = VisualBattleDetector()
    detector.load_template("pikachu.png")
    
    mock_screen = load_test_image("battle_scene.png")
    result = detector.detect_pokemon(mock_screen)
    
    assert result.pokemon_count == 5
    assert result.confidence_avg > 0.8
```

## 🔐 Segurança e Boas Práticas

1. **Validação de Entrada**: Todo input do usuário é validado
2. **Tratamento de Erros**: Try-except em operações críticas
3. **Logging Estruturado**: Logs organizados por módulo
4. **Configuração Segura**: Senhas/tokens em arquivos separados
5. **Rate Limiting**: Prevenção de spam de comandos

## 🚀 Performance

### Otimizações Implementadas

1. **Cache de Templates**: Evita recarregar imagens
2. **Threading**: Detecção em thread separada
3. **Lazy Loading**: Módulos carregados sob demanda
4. **Object Pooling**: Reutilização de objetos pesados
5. **Batch Processing**: Operações em lote quando possível

### Métricas de Performance

- **Startup Time**: < 2 segundos
- **Detecção FPS**: 30+ frames/segundo
- **Memory Usage**: ~150-200MB
- **CPU Usage**: < 10% em idle

## 🔮 Extensibilidade

### Adicionando Novo Sistema

1. **Criar Model** em seu próprio diretório
2. **Criar Controller** em `bot_core/controllers/`
3. **Criar Menu** em `bot_core/menu/`
4. **Integrar** no menu principal
5. **Adicionar Testes** em `tests/`

### Exemplo: Sistema de Pesca
```python
# fishing/fishing_system.py
class FishingSystem:
    def start_fishing(self): pass
    
# bot_core/controllers/fishing_controller.py
class FishingController:
    def __init__(self):
        self.fishing_system = FishingSystem()
        
# bot_core/menu/fishing_menu.py
class FishingMenu(BaseMenu):
    def __init__(self):
        super().__init__("🎣 Sistema de Pesca")
```

## 📈 Evolução da Arquitetura

### v1.0 → v2.0
- Monolítico → Modular
- Procedural → Orientado a Objetos
- Acoplado → Desacoplado

### v2.0 → v3.0
- Adição de MVC pattern
- Sistema de batalha completo
- Melhor separação de responsabilidades
- Controllers singleton
- Redução de 95% no arquivo principal

---

<div align="center">

**[↩️ Voltar ao Índice de Documentação](README.md)**

</div>