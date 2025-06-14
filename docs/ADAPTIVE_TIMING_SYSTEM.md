# ⏱️ Sistema de Timing Adaptativo

## 📖 Visão Geral

O Sistema de Timing Adaptativo é uma solução avançada que **ajusta automaticamente os delays de ações** baseado em condições de lag em tempo real. Ele monitora continuamente a rede, sistema e jogo para otimizar a performance de bots, adaptando-se dinamicamente às condições variáveis.

## 🎯 Características Principais

- **🤖 Adaptação Automática**: Ajusta delays baseado em lag real
- **📊 Múltiplas Métricas**: Rede, sistema e jogo
- **🧠 Aprendizado Contínuo**: Melhora com o uso
- **🔧 Integração Transparente**: Wrapper simples para funções existentes
- **📈 Analytics Avançado**: Insights e recomendações automáticas
- **⚡ Performance Otimizada**: Cache inteligente e threads dedicadas

---

## 🏗️ Arquitetura

```
adaptive_timing/
├── core/                    # Motor principal
│   ├── timing_engine.py     # Coordenador central
│   └── interfaces.py        # Contratos e classes de dados
├── detectors/               # Detectores especializados
│   ├── network_detector.py  # Análise de latência de rede
│   ├── system_detector.py   # Performance do sistema
│   └── game_detector.py     # Responsividade do jogo
├── optimizers/              # Motores de otimização
│   └── timing_optimizer.py  # Algoritmos de ajuste
├── analytics/               # Sistema de análise
│   └── timing_analytics.py  # Métricas e insights
├── integration/             # Wrappers de integração
│   └── timing_wrapper.py    # Decorators para integração
└── examples/                # Exemplos de uso
    └── integration_demo.py  # Demo completa
```

---

## 🔧 Componentes Principais

### 1. **Timing Engine** (`timing_engine.py`)

**Motor central** que coordena todos os componentes:

```python
from adaptive_timing.core.timing_engine import AdaptiveTimingEngine

# Inicialização
engine = AdaptiveTimingEngine()
engine.initialize()

# Obter delay otimizado
delay = engine.get_optimal_delay('movement')
time.sleep(delay)
```

**Funcionalidades:**
- Coordenação de detectores e otimizadores
- Cache inteligente com TTL
- Monitoramento contínuo em thread dedicada
- Perfis de timing específicos por ação

### 2. **Detectores de Lag**

#### 🌐 Network Detector
Analisa latência da rede:
- Ping para múltiplos hosts (Google DNS, Cloudflare)
- Análise estatística com mediana para robustez
- Score de qualidade (0.0 - 1.0)
- Suporte multiplataforma

#### 💻 System Detector  
Monitora performance do sistema:
- **CPU**: Uso percentual e load average
- **Memória**: RAM e swap usage
- **Disco**: Tempo de I/O e busy time
- **Rede**: Pacotes e erros
- Score ponderado (CPU: 40%, RAM: 30%, Disco: 20%, Rede: 10%)

#### 🎮 Game Detector
Avalia responsividade do jogo:
- Captura de screenshots da região do jogo
- Análise de mudanças entre frames  
- Detecção de frame rate
- Hash de frames para comparação eficiente

### 3. **Timing Optimizer**

Sistema de otimização com 4 estratégias:

| Estratégia | Velocidade | Segurança | Uso Recomendado |
|------------|------------|-----------|-----------------|
| `conservative` | ⭐⭐ | ⭐⭐⭐⭐⭐ | Produção estável |
| `balanced` | ⭐⭐⭐ | ⭐⭐⭐⭐ | Uso geral |
| `aggressive` | ⭐⭐⭐⭐⭐ | ⭐⭐ | Performance máxima |
| `adaptive` | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Auto-ajuste inteligente |

**Algoritmo de Otimização:**
- **Lag Factor (30%)**: Ajuste baseado no lag atual
- **Learning Factor (25%)**: Histórico de delays ótimos  
- **Success Factor (25%)**: Taxa de sucesso recente
- **Correlation Factor (20%)**: Correlação lag vs. falhas

### 4. **Analytics Engine**

Sistema completo de métricas e insights:

```python
# Obter resumo de performance
summary = engine.get_performance_summary()
print(f"Taxa de sucesso: {summary['overall']['success_rate']:.1%}")

# Insights automáticos
insights = engine.get_timing_insights()
for insight in insights:
    print(f"💡 {insight['message']}")
```

**Métricas Coletadas:**
- Taxa de sucesso global e por ação
- Delays médios (esperado vs. real)
- Eficiência de timing
- Ações por hora
- Distribuição temporal (por hora/dia)

---

## 🚀 Como Usar

### Método 1: Integração com Wrapper (Recomendado)

```python
from adaptive_timing.integration.timing_wrapper import TimingWrapper

wrapper = TimingWrapper()

# Aplicar a uma função
@wrapper.adaptive_timing('movement')
def move_character(x, y):
    # Sua lógica de movimento aqui
    send_key_sequence(['right', 'right', 'up'])
    return check_movement_success()

# Usar normalmente - o timing é automático!
move_character(100, 200)
```

### Método 2: Uso Direto

```python
from adaptive_timing.core.timing_engine import AdaptiveTimingEngine

engine = AdaptiveTimingEngine()
engine.initialize()

# Obter delay otimizado antes da ação
delay = engine.get_optimal_delay('battle_attack')
time.sleep(delay)

# Executar ação
send_attack_key()

# Registrar resultado para aprendizado
engine.record_measurement('battle_attack', delay, success=True)
```

### Método 3: Integração Global

```python
from adaptive_timing.integration import initialize_adaptive_timing

# Inicialização global (fazer uma vez)
timing_engine = initialize_adaptive_timing()

# Usar em qualquer lugar do código
def attack_monster():
    delay = timing_engine.get_optimal_delay('battle_attack')
    time.sleep(delay)
    return send_attack()
```

---

## ⚙️ Configuração

### Arquivo de Configuração (`config/adaptive_timing.json`)

```json
{
  "adaptive_timing": {
    "enabled": true,
    "strategy": "balanced",
    "measurement_interval": 1.0,
    "cache_ttl": 30.0,
    "min_confidence": 0.6,
    
    "detectors": {
      "network": {
        "enabled": true,
        "hosts": ["8.8.8.8", "1.1.1.1", "208.67.222.222"],
        "timeout": 5.0,
        "samples": 3
      },
      "system": {
        "enabled": true,
        "history_size": 10,
        "baseline_samples": 5
      },
      "game": {
        "enabled": true,
        "capture_region": [0, 0, 800, 600],
        "frame_comparison_threshold": 0.95
      }
    },
    
    "optimizer": {
      "strategy": "balanced",
      "learning_rate": 0.2,
      "success_history_size": 20,
      "correlation_history_size": 50
    },
    
    "timing_profiles": {
      "movement": {
        "base_delay": 0.15,
        "min_delay": 0.1,
        "max_delay": 0.3,
        "safety_margin": 1.1,
        "priority": "medium"
      },
      "battle_attack": {
        "base_delay": 0.8,
        "min_delay": 0.3,
        "max_delay": 3.0,
        "safety_margin": 1.2,
        "priority": "high"
      },
      "item_use": {
        "base_delay": 0.5,
        "min_delay": 0.2,
        "max_delay": 2.5,
        "safety_margin": 1.1,
        "priority": "medium"
      }
    }
  }
}
```

### Perfis de Timing Pré-configurados

| Ação | Base Delay | Min | Max | Uso |
|------|------------|-----|-----|-----|
| `movement` | 0.15s | 0.1s | 0.3s | Movimento do personagem |
| `battle_attack` | 0.8s | 0.3s | 3.0s | Ataques em batalha |
| `item_use` | 0.5s | 0.2s | 2.5s | Uso de itens |
| `menu_navigation` | 0.3s | 0.1s | 1.5s | Navegação em menus |
| `skill_cast` | 1.0s | 0.5s | 4.0s | Casting de skills |

---

## 🔬 Analytics e Monitoramento

### Dashboard de Performance

```python
# Obter métricas gerais
summary = engine.get_performance_summary()

print("📊 RESUMO DE PERFORMANCE")
print(f"Taxa de Sucesso Global: {summary['overall']['success_rate']:.1%}")
print(f"Delay Médio: {summary['overall']['avg_delay']:.2f}s")
print(f"Eficiência: {summary['overall']['efficiency']:.1%}")
print(f"Ações/Hora: {summary['overall']['actions_per_hour']:.0f}")

# Por tipo de ação
for action, stats in summary['by_action'].items():
    print(f"\n🎯 {action.upper()}")
    print(f"  Execuções: {stats['total_executions']}")
    print(f"  Sucesso: {stats['success_rate']:.1%}")
    print(f"  Delay médio: {stats['avg_delay']:.2f}s")
```

### Insights Automáticos

```python
insights = engine.get_timing_insights()

for insight in insights:
    print(f"💡 {insight['type'].upper()}: {insight['message']}")
    if insight.get('recommendation'):
        print(f"   👉 {insight['recommendation']}")
```

**Exemplos de Insights:**
- 💡 **PERFORMANCE**: Taxa de sucesso de 98.5% - sistema funcionando otimamente
- 💡 **OPTIMIZATION**: Delay de 'movement' pode ser reduzido em 15%
- 💡 **WARNING**: Alta latência de rede detectada (150ms+)
- 💡 **LEARNING**: Sistema aprendeu novo padrão para horário de pico

### Exportação de Dados

```python
# Exportar para análise externa
data = engine.analytics.export_data('json')
with open('timing_analysis.json', 'w') as f:
    json.dump(data, f, indent=2)

# Dados incluem:
# - Histórico completo de medições
# - Estatísticas por ação e período
# - Correlações lag vs. performance
# - Recomendações de otimização
```

---

## 🔌 Integração com Sistemas Existentes

### Battle System

```python
from adaptive_timing.integration.timing_wrapper import TimingWrapper

wrapper = TimingWrapper()

# Sistema de batalha otimizado
@wrapper.adaptive_timing('battle_attack')
def execute_attack_sequence():
    for skill in ['F1', 'F2', 'F3']:
        send_key(skill)
        # Delay automático entre skills
    return check_battle_success()
```

### Movement System

```python
# Movimento adaptativo
@wrapper.adaptive_timing('movement')
def move_to_position(x, y):
    path = calculate_path_to(x, y)
    for step in path:
        send_movement_command(step)
        # Delay otimizado automaticamente
    return reached_destination(x, y)
```

### Menu Navigation

```python
# Navegação em menus
@wrapper.adaptive_timing('menu_navigation')
def navigate_to_menu(menu_path):
    for menu_item in menu_path:
        click_menu_item(menu_item)
        # Delay adaptado à responsividade do jogo
    return verify_menu_opened()
```

---

## 📊 Estratégias de Otimização

### Conservative (Conservadora)
```python
engine.set_optimization_strategy('conservative')
```
- **Prioridade**: Confiabilidade máxima
- **Velocidade**: Moderada  
- **Uso**: Produção, operações críticas
- **Características**: Margens de segurança altas, aprendizado gradual

### Balanced (Equilibrada)
```python
engine.set_optimization_strategy('balanced')
```
- **Prioridade**: Equilíbrio velocidade/segurança
- **Velocidade**: Boa
- **Uso**: Geral, recomendada para maioria dos casos
- **Características**: Parâmetros equilibrados, adaptação moderada

### Aggressive (Agressiva)
```python
engine.set_optimization_strategy('aggressive')
```
- **Prioridade**: Velocidade máxima
- **Velocidade**: Muito alta
- **Uso**: Performance crítica, testes
- **Características**: Delays mínimos, aprendizado rápido

### Adaptive (Adaptativa)
```python
engine.set_optimization_strategy('adaptive')
```
- **Prioridade**: Inteligência máxima
- **Velocidade**: Otimizada dinamicamente
- **Uso**: Sistemas autônomos de longa duração
- **Características**: Auto-ajuste baseado em performance

---

## 🛠️ Configuração Avançada

### Custom Detectors

```python
from adaptive_timing.core.interfaces import ITimingDetector

class CustomGameDetector(ITimingDetector):
    def measure_lag(self) -> LagContext:
        # Sua lógica personalizada aqui
        game_lag = detect_custom_game_lag()
        return LagContext(
            network_lag=0.0,
            system_lag=0.0, 
            game_lag=game_lag,
            confidence=0.9
        )

# Registrar detector personalizado
engine.register_detector('custom_game', CustomGameDetector())
```

### Custom Timing Profiles

```python
# Criar perfil personalizado
custom_profile = TimingProfile(
    base_delay=1.5,
    min_delay=0.8,
    max_delay=5.0,
    safety_margin=1.3,
    priority='high'
)

engine.register_timing_profile('custom_skill', custom_profile)

# Usar o perfil
delay = engine.get_optimal_delay('custom_skill')
```

### Advanced Configuration

```python
# Configuração avançada do otimizador
engine.optimizer.configure(
    learning_rate=0.25,          # Velocidade de aprendizado
    aggressive_factor=1.1,       # Agressividade na redução de delays
    safety_margin=1.2,           # Margem de segurança
    success_threshold=0.95,      # Threshold para considerar otimização
    correlation_weight=0.3       # Peso da correlação lag-falha
)

# Configuração de cache
engine.configure_cache(
    ttl=45.0,                   # TTL do cache em segundos
    max_entries=1000,           # Máximo de entradas
    cleanup_interval=300        # Limpeza automática
)
```

---

## 🔍 Troubleshooting

### Problemas Comuns

#### ❌ Sistema não detecta lag corretamente
```python
# Verificar status dos detectores
status = engine.get_detector_status()
for name, detector in status.items():
    print(f"{name}: {'✅' if detector['enabled'] else '❌'} - Confiança: {detector['confidence']:.2f}")

# Ajustar sensitivity
engine.detectors['network'].configure(timeout=3.0, samples=5)
engine.detectors['system'].configure(baseline_samples=10)
```

#### ❌ Delays muito conservadores
```python
# Mudar para estratégia mais agressiva
engine.set_optimization_strategy('aggressive')

# Ou ajustar manualmente
engine.optimizer.configure(aggressive_factor=1.3, safety_margin=0.9)
```

#### ❌ Performance degradada
```python
# Verificar cache
cache_stats = engine.get_cache_stats()
print(f"Cache hit rate: {cache_stats['hit_rate']:.1%}")

# Limpar cache se necessário
engine.clear_cache()

# Reduzir frequência de medição
engine.configure(measurement_interval=2.0)
```

#### ❌ System não aprende
```python
# Verificar histórico de aprendizado
learning_stats = engine.get_learning_stats()
print(f"Medições registradas: {learning_stats['total_measurements']}")
print(f"Taxa de sucesso: {learning_stats['success_rate']:.1%}")

# Ajustar learning rate
engine.optimizer.configure(learning_rate=0.3)

# Verificar se está registrando resultados
engine.record_measurement('action_name', delay, success=True)
```

### Debug Mode

```python
# Ativar logging detalhado
import logging
logging.getLogger('adaptive_timing').setLevel(logging.DEBUG)

# Monitor em tempo real
engine.enable_debug_mode()

# Verificar fluxo de dados
debug_info = engine.get_debug_info()
print(f"Última medição: {debug_info['last_measurement']}")
print(f"Cache status: {debug_info['cache_status']}")
print(f"Detectores ativos: {debug_info['active_detectors']}")
```

---

## 📈 Casos de Uso Avançados

### 1. Bot Multi-Sistema

```python
# Diferentes perfis para diferentes sistemas
battle_engine = AdaptiveTimingEngine()
battle_engine.load_config('battle_timing.json')

farming_engine = AdaptiveTimingEngine() 
farming_engine.load_config('farming_timing.json')

# Usar conforme contexto
if in_battle():
    delay = battle_engine.get_optimal_delay('attack')
else:
    delay = farming_engine.get_optimal_delay('movement')
```

### 2. Sistema de Análise de Performance

```python
# Coletar dados de múltiplas sessões
sessions_data = []
for session in get_bot_sessions():
    session_data = engine.get_session_summary(session.id)
    sessions_data.append(session_data)

# Análise agregada
total_actions = sum(s['total_actions'] for s in sessions_data)
avg_success_rate = sum(s['success_rate'] for s in sessions_data) / len(sessions_data)

print(f"Performance geral: {avg_success_rate:.1%} em {total_actions} ações")
```

### 3. Auto-tune do Sistema

```python
# Sistema que se auto-otimiza
class AutoTuner:
    def __init__(self, engine):
        self.engine = engine
        self.baseline_performance = None
    
    def establish_baseline(self):
        # Rodar por período para estabelecer baseline
        time.sleep(300)  # 5 minutos
        self.baseline_performance = engine.get_performance_summary()
    
    def optimize(self):
        strategies = ['conservative', 'balanced', 'aggressive', 'adaptive']
        best_strategy = None
        best_performance = 0
        
        for strategy in strategies:
            engine.set_optimization_strategy(strategy)
            time.sleep(60)  # Teste por 1 minuto
            
            performance = engine.get_performance_summary()
            score = performance['overall']['success_rate'] * performance['overall']['efficiency']
            
            if score > best_performance:
                best_performance = score
                best_strategy = strategy
        
        engine.set_optimization_strategy(best_strategy)
        print(f"Melhor estratégia: {best_strategy} (score: {best_performance:.2f})")

# Usar auto-tuner
tuner = AutoTuner(engine)
tuner.establish_baseline()
tuner.optimize()
```

---

## 🎯 Melhores Práticas

### ✅ **Recomendações**

1. **Inicialização**:
   - Sempre inicialize o engine antes do uso
   - Use configuração baseada em arquivo para consistency
   - Estabeleça baseline executando por alguns minutos

2. **Integração**:
   - Use wrapper decorator quando possível
   - Registre resultados de todas as ações
   - Use perfis específicos para diferentes tipos de ação

3. **Monitoramento**:
   - Verifique métricas regularmente
   - Analise insights automáticos
   - Ajuste estratégia baseado na performance

4. **Performance**:
   - Configure measurement_interval adequadamente
   - Use cache TTL apropriado para seu uso
   - Limpe cache periodicamente se necessário

### ❌ **O que Evitar**

1. Não usar o sistema sem registrar resultados
2. Não ignorar warnings de baixa confiança
3. Não usar estratégia aggressive em produção sem testes
4. Não configurar delays menores que latência real de rede
5. Não desabilitar detectores sem motivo específico

---

## 🔗 Referências

- **Interfaces e Tipos**: `adaptive_timing.core.interfaces`
- **Engine Principal**: `adaptive_timing.core.timing_engine`
- **Detectores**: `adaptive_timing.detectors.*`
- **Otimizador**: `adaptive_timing.optimizers.timing_optimizer`
- **Analytics**: `adaptive_timing.analytics.timing_analytics`
- **Integração**: `adaptive_timing.integration.*`

---

## 📞 Suporte

Para problemas específicos do Sistema de Timing Adaptativo:

1. **Verificar logs**: `logs/application/timing/`
2. **Debug mode**: `engine.enable_debug_mode()`
3. **Verificar configuração**: `engine.validate_config()`
4. **Reset completo**: `engine.reset_all_data()`

---

<div align="center">

**[↩️ Voltar ao Índice de Documentação](README.md)**

Sistema de Timing Adaptativo - PokeTibia Bot v3.0

</div>