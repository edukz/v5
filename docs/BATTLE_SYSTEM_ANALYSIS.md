# ANÁLISE COMPLETA DO SISTEMA DE BATALHA

## 1. ARQUITETURA GERAL

### 1.1 Visão Geral
O sistema de batalha do bot é composto por múltiplos módulos que trabalham em conjunto para detectar, gerenciar e executar batalhas automáticas no jogo. A arquitetura é modular e extensível, permitindo diferentes métodos de detecção e integração com outros sistemas do bot.

### 1.2 Fluxo de Dados
```
┌─────────────────────────┐
│   Captura de Tela/      │
│   Memória do Jogo       │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Detecção de Pokémon   │
│   (Visual/Memória)      │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Battle System         │
│   (Lógica Central)      │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Hotkey Manager        │
│   (Execução de Ações)   │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Battle Integration    │
│   (Integração Player)   │
└─────────────────────────┘
```

### 1.3 Dependências Principais
- **MSS**: Captura de tela eficiente
- **OpenCV**: Processamento de imagem e template matching
- **Keyboard**: Simulação de teclas
- **Threading**: Execução paralela e não-bloqueante
- **Memory Manager**: Leitura de memória do processo
- **Logging Utils**: Sistema de logs centralizado

## 2. COMPONENTES PRINCIPAIS

### 2.1 battle_detector.py
**Função**: Detector visual de Pokémon usando template matching

**Características**:
- Usa MSS para captura de tela otimizada
- Implementa template matching com OpenCV
- Suporta máscaras para melhor precisão
- Inclui detecção de HP através do Memory Manager
- Cache de templates para performance
- Non-Maximum Suppression para evitar detecções duplicadas

**Classes Principais**:
- `BattleConfig`: Configurações do detector
  - `detection_region`: Área da tela para monitorar
  - `min_pokemon_for_battle`: Threshold para iniciar batalha
  - `detection_threshold`: Sensibilidade do template matching
  - `capture_interval`: Intervalo entre capturas
  - `enable_hp_monitoring`: Habilita monitoramento de HP
  - `min_hp_percentage`: HP mínimo para batalhar

- `PokemonDetector`: Detector principal
  - `capture_screen_region()`: Captura região específica
  - `detect_pokemon_in_image()`: Detecta Pokémon via templates
  - `check_hp_status()`: Verifica HP atual
  - `should_start_battle_with_hp_check()`: Decisão inteligente de batalha

### 2.2 battle_system.py
**Função**: Sistema principal que coordena detecção e ações

**Características**:
- Integra detector com sistema de hotkeys
- Gerencia estado da batalha
- Callbacks para eventos importantes
- Suporte a captura automática pós-batalha
- Sistema de estatísticas
- Persistência de configuração

**Classes Principais**:
- `BattleSystemConfig`: Configuração completa
  - Parâmetros de detecção
  - Configuração de hotkeys
  - Timings e delays
  - Comportamento automático

- `BattleSystem`: Coordenador principal
  - `start_monitoring()`: Inicia monitoramento em thread
  - `start_battle()`: Ativa sistema de hotkeys
  - `stop_battle()`: Para batalha e executa pós-ações
  - `configure_hotkeys()`: Reconfigura teclas dinamicamente
  - `get_status()`: Status completo do sistema

### 2.3 hotkey_system.py
**Função**: Gerencia e executa sequências de teclas automáticas

**Características**:
- Execução em thread separada
- Configuração flexível de teclas
- Timings customizáveis
- Suporte a teclas de ataque e suporte
- Contador de ciclos executados

**Classes Principais**:
- `HotkeyConfig`: Configuração individual de tecla
- `HotkeySequence`: Sequência completa de teclas
- `HotkeyExecutor`: Executor em thread
  - `_execute_loop()`: Loop principal de execução
  - `_press_key()`: Pressiona tecla individual

- `HotkeyManager`: Gerenciador de alto nível
  - `configure_attack_hotkeys()`: Define teclas de ataque
  - `configure_support_hotkeys()`: Define teclas de suporte
  - `build_sequence()`: Constrói sequência completa
  - `start_battle()`: Inicia execução

### 2.4 memory_battle_detector.py
**Função**: Detector alternativo baseado em leitura de memória

**Características**:
- Não depende de captura de tela
- Busca nomes de Pokémon diretamente na memória
- Lê HP, level e status do Pokémon
- Cache para performance
- Suporta listas de captura/fuga

**Classes Principais**:
- `MemoryBattleDetector`: Detector via memória
  - `detect_battle()`: Busca Pokémon na memória
  - `_read_pokemon_data()`: Extrai dados do Pokémon
  - `should_catch_pokemon()`: Decisão de captura
  - `should_run_from_battle()`: Decisão de fuga

### 2.5 simple_memory_detector.py
**Função**: Versão simplificada do detector de memória

**Características**:
- Apenas detecta presença de Pokémon
- Lista completa de Pokémon Gen 1 e 2
- Mais rápido que versão completa
- Ideal para detecção básica

**Classes Principais**:
- `SimpleMemoryDetector`: Detector simplificado
  - `detect_battle()`: Detecção rápida
  - `is_in_battle()`: Verificação booleana
  - `should_catch()`: Verifica lista de captura
  - `should_run()`: Verifica lista de fuga

### 2.6 windows_capture_tool.py / windows_native_capture.py
**Função**: Ferramentas para captura visual de templates no Windows

**Características**:
- Interface gráfica com Tkinter
- Seleção visual de região
- Captura de templates de Pokémon
- Integração com Windows nativo (WSL)

**Classes Principais**:
- `ScreenRegionSelector`: Seletor visual de região
- `TemplateCapture`: Captura de templates
- `WindowsNativeCapture`: Interface principal

### 2.7 battle_integration.py
**Função**: Integra sistema de batalha com reprodução de caminhos

**Características**:
- Monitora batalhas durante waypoints
- Pausa/retoma movimento automaticamente
- Callbacks para sincronização
- Estado de integração

**Classes Principais**:
- `BattleIntegration`: Integrador principal
  - `initialize()`: Configura callbacks
  - `start_monitoring()`: Ativa durante waypoint
  - `_on_battle_start()`: Pausa movimento
  - `_on_battle_stop()`: Retoma movimento

## 3. FLUXO DE EXECUÇÃO

### 3.1 Detecção de Batalha
```python
1. Sistema captura região da tela (MSS)
2. Processa imagem com OpenCV
3. Executa template matching para cada Pokémon conhecido
4. Aplica Non-Maximum Suppression
5. Conta Pokémon detectados
6. Verifica HP se habilitado
7. Decide se deve iniciar batalha
```

### 3.2 Sequência Durante Batalha
```python
1. Threshold atingido (ex: 8 Pokémon)
2. Sistema pausa movimento (se integrado)
3. Ativa HotkeyManager
4. Loop de hotkeys:
   - Pressiona teclas de ataque (F1, F2, F3...)
   - Pressiona teclas de suporte (Space)
   - Aguarda delay configurado
   - Repete ciclo
5. Monitora contagem de Pokémon
6. Para quando abaixo do threshold
```

### 3.3 Término de Batalha
```python
1. Contagem de Pokémon < threshold
2. Para HotkeyManager
3. Executa callback de parada
4. Se configurado, inicia captura automática
5. Retoma movimento após delay
6. Volta ao monitoramento
```

## 4. CONFIGURAÇÕES

### 4.1 Arquivo Principal (config.json)
```json
{
  "battle": {
    "detection_region": [1727, 375, 175, 380],
    "min_pokemon_for_battle": 8,
    "detection_threshold": 0.75,
    "capture_interval": 0.5,
    "templates_path": "battle/templates",
    "scale_factor": 1.0,
    "enabled": false
  }
}
```

### 4.2 Parâmetros Principais
- **detection_region**: [x, y, largura, altura] - Área onde Pokémon aparecem
- **min_pokemon_for_battle**: Número mínimo para iniciar batalha
- **detection_threshold**: 0.0-1.0 - Sensibilidade da detecção
- **capture_interval**: Segundos entre verificações
- **templates_path**: Pasta com imagens dos Pokémon
- **enabled**: Liga/desliga o sistema

### 4.3 Hotkeys Configuradas
Padrão do sistema:
- **Teclas de Ataque**: F1, F2, F3, F4, F5
- **Teclas de Suporte**: Space
- **Timing entre ataques**: 0.2s
- **Timing após suporte**: 0.5s
- **Delay entre ciclos**: 1.0s

## 5. DEPENDÊNCIAS

### 5.1 Bibliotecas Python
```python
# Captura e processamento
- mss: Captura de tela multiplataforma
- opencv-python (cv2): Template matching
- numpy: Processamento de arrays
- Pillow (PIL): Manipulação de imagens

# Automação
- keyboard: Simulação de teclas
- threading: Execução paralela

# Sistema
- pathlib: Manipulação de caminhos
- json: Configuração
- dataclasses: Estruturas de dados
- typing: Type hints
```

### 5.2 Módulos Internos
```python
- memory.memory_manager: Leitura de memória
- utils.logging_utils: Sistema de logs
- config.config_utils: Carregamento de config
- movement.input.background_controller: Input em background
```

## 6. PONTOS DE INTEGRAÇÃO

### 6.1 Sistema de Movimento
- **Pausa automática**: Durante batalha, movimento é pausado
- **Callbacks**: `pause_callback` e `resume_callback`
- **Thread safety**: Execução em threads separadas
- **Sincronização**: Delays configuráveis entre ações

### 6.2 Sistema de Playback
```python
# Em DirectPlayer
self.battle_integration = BattleIntegration()
self.battle_integration.initialize(
    pause_callback=self.pause,
    resume_callback=self.resume
)
```

### 6.3 Callbacks e Eventos
- **on_battle_start**: Executado ao iniciar batalha
- **on_battle_stop**: Executado ao terminar
- **on_pokemon_count_change**: Mudança na contagem
- **on_capture_complete**: Após captura automática

### 6.4 Sistema de Captura
- Integração com `capture_controller`
- Executa automaticamente após batalha
- Thread separada para não bloquear
- Aguarda Pokémon mortos aparecerem

## 7. MODOS DE OPERAÇÃO

### 7.1 Detecção Visual (Template Matching)
- **Vantagens**: Funciona sem acesso à memória
- **Desvantagens**: Consome mais CPU, depende de templates
- **Uso**: Padrão quando templates disponíveis

### 7.2 Detecção por Memória
- **Vantagens**: Mais eficiente, dados precisos
- **Desvantagens**: Requer configuração de endereços
- **Uso**: Quando processo é acessível

### 7.3 Modo Integrado
- **Vantagens**: Batalha durante waypoints
- **Desvantagens**: Complexidade adicional
- **Uso**: Farming automatizado

## 8. CONSIDERAÇÕES DE PERFORMANCE

### 8.1 Otimizações Implementadas
- Cache de templates na inicialização
- Reuso de objeto MSS
- Non-Maximum Suppression eficiente
- Threads separadas para não bloquear
- Intervalos configuráveis
- Escala opcional de imagens

### 8.2 Consumo de Recursos
- **CPU**: ~5-10% durante monitoramento
- **Memória**: ~50MB com templates carregados
- **Thread Count**: +2 threads (monitor + hotkeys)

## 9. SEGURANÇA E ESTABILIDADE

### 9.1 Tratamento de Erros
- Try/except em todos pontos críticos
- Logging detalhado de erros
- Fallback para modo seguro
- Cleanup automático de recursos

### 9.2 Thread Safety
- Uso de `threading.Event` para sincronização
- Variáveis de estado protegidas
- Joins com timeout
- Threads daemon para cleanup

## 10. EXEMPLOS DE USO

### 10.1 Uso Básico
```python
from battle.battle_system import BattleSystem, BattleSystemConfig

config = BattleSystemConfig(
    min_pokemon_for_battle=5,
    attack_hotkeys=['f1', 'f2', 'f3'],
    auto_start_battle=True
)

battle = BattleSystem(config)
battle.start_monitoring()
```

### 10.2 Uso Integrado
```python
from utils.battle_integration import BattleIntegration

integration = BattleIntegration()
integration.initialize(
    pause_callback=player.pause,
    resume_callback=player.resume
)
integration.start_monitoring()
```

### 10.3 Detecção por Memória
```python
from battle.simple_memory_detector import SimpleMemoryDetector

detector = SimpleMemoryDetector()
if detector.is_in_battle():
    pokemon = detector.get_current_pokemon()
    if detector.should_catch(['Pikachu', 'Dratini']):
        # Executar captura
        pass
```