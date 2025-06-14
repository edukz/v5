# ⚡ Configuração de Thresholds de Heal

Guia completo para configurar os limites (thresholds) que determinam quando o sistema de heal deve ser ativado.

## 📋 Índice

- [Conceitos Básicos](#conceitos-básicos)
- [Tipos de Thresholds](#tipos-de-thresholds)
- [Configuração](#configuração)
- [Estratégias Avançadas](#estratégias-avançadas)
- [Perfis de Heal](#perfis-de-heal)
- [Otimização](#otimização)

---

## 🎯 Conceitos Básicos

### O que são Thresholds?

Thresholds são valores limite que determinam quando uma ação de heal deve ser executada:

- **HP Threshold**: Porcentagem mínima de vida antes de curar
- **Mana Threshold**: Porcentagem mínima de mana antes de recuperar
- **Critical Threshold**: Limite para ações de emergência

### Como Funcionam

```python
# Exemplo básico
if hp_percent < hp_threshold:
    execute_heal()

if mana_percent < mana_threshold:
    execute_mana_potion()
```

---

## 🔧 Tipos de Thresholds

### 1. Thresholds Simples

```json
{
    "thresholds": {
        "hp_percent": 50,
        "mana_percent": 30
    }
}
```

### 2. Thresholds por Contexto

```json
{
    "contextual_thresholds": {
        "battle": {
            "hp_percent": 70,
            "mana_percent": 50
        },
        "walking": {
            "hp_percent": 40,
            "mana_percent": 20
        },
        "safe_zone": {
            "hp_percent": 30,
            "mana_percent": 10
        }
    }
}
```

### 3. Thresholds Dinâmicos

```python
def calculate_dynamic_threshold(player_level, monster_difficulty):
    """Calcula threshold baseado em condições."""
    base_threshold = 50
    
    # Ajusta por level
    if player_level < 50:
        base_threshold += 20
    elif player_level < 100:
        base_threshold += 10
        
    # Ajusta por dificuldade
    if monster_difficulty == "hard":
        base_threshold += 15
        
    return min(base_threshold, 90)  # Máximo 90%
```

---

## ⚙️ Configuração

### Via Interface do Bot

```
Menu → Sistema de Heal → Configurar Thresholds
├─ [1] HP Threshold: 50%
├─ [2] Mana Threshold: 30%
├─ [3] Critical HP: 20%
├─ [4] Perfil: Normal
└─ [5] Modo: Contextual
```

### Via Arquivo de Configuração

```json
// config/heal_config.json
{
    "thresholds": {
        "hp": {
            "normal": 50,
            "critical": 20,
            "emergency": 10
        },
        "mana": {
            "normal": 30,
            "critical": 10
        },
        "cooldowns": {
            "hp_potion": 1.0,
            "mana_potion": 0.5,
            "emergency_heal": 0.1
        }
    }
}
```

### Via Código

```python
from heal.heal_system import HealSystem

heal = HealSystem()

# Configuração básica
heal.set_hp_threshold(60)
heal.set_mana_threshold(40)

# Configuração avançada
heal.configure_thresholds({
    'hp_normal': 60,
    'hp_critical': 25,
    'hp_emergency': 10,
    'mana_normal': 40,
    'mana_critical': 15
})
```

---

## 🎮 Estratégias Avançadas

### 1. Thresholds Escalonados

```python
class SteppedHealStrategy:
    """Estratégia com múltiplos níveis."""
    
    def __init__(self):
        self.thresholds = [
            (90, 'preventive'),   # Heal preventivo
            (70, 'normal'),       # Heal normal
            (40, 'urgent'),       # Heal urgente
            (20, 'critical'),     # Heal crítico
            (10, 'emergency')     # Emergência
        ]
    
    def get_heal_type(self, hp_percent):
        for threshold, heal_type in self.thresholds:
            if hp_percent <= threshold:
                return heal_type
        return None
```

### 2. Thresholds Adaptativos

```python
class AdaptiveThresholds:
    """Ajusta thresholds baseado em histórico."""
    
    def __init__(self):
        self.death_history = []
        self.base_threshold = 50
        
    def adjust_threshold(self):
        # Se morreu muito, aumenta threshold
        recent_deaths = len([d for d in self.death_history 
                           if d > time.time() - 3600])
        
        if recent_deaths > 3:
            self.base_threshold = min(80, self.base_threshold + 10)
        elif recent_deaths == 0:
            self.base_threshold = max(40, self.base_threshold - 5)
            
        return self.base_threshold
```

### 3. Thresholds por Classe/Vocação

```json
{
    "vocation_thresholds": {
        "knight": {
            "hp": 40,
            "mana": 20
        },
        "paladin": {
            "hp": 60,
            "mana": 40
        },
        "mage": {
            "hp": 80,
            "mana": 60
        }
    }
}
```

---

## 👤 Perfis de Heal

### Perfil Conservador
```python
CONSERVATIVE_PROFILE = {
    'name': 'Conservative',
    'hp_threshold': 80,
    'mana_threshold': 60,
    'use_expensive_potions': True,
    'priority': 'safety'
}
```

### Perfil Balanceado
```python
BALANCED_PROFILE = {
    'name': 'Balanced',
    'hp_threshold': 60,
    'mana_threshold': 40,
    'use_expensive_potions': False,
    'priority': 'efficiency'
}
```

### Perfil Agressivo
```python
AGGRESSIVE_PROFILE = {
    'name': 'Aggressive',
    'hp_threshold': 40,
    'mana_threshold': 20,
    'use_expensive_potions': False,
    'priority': 'damage'
}
```

### Seleção Automática de Perfil

```python
def auto_select_profile(player_stats, area_info):
    """Seleciona perfil baseado em condições."""
    
    # Área perigosa = perfil conservador
    if area_info.danger_level > 7:
        return CONSERVATIVE_PROFILE
        
    # Level baixo = perfil conservador
    if player_stats.level < 50:
        return CONSERVATIVE_PROFILE
        
    # Muitos supplies = pode ser agressivo
    if player_stats.potion_count > 100:
        return AGGRESSIVE_PROFILE
        
    return BALANCED_PROFILE
```

---

## 📊 Otimização

### 1. Análise de Eficiência

```python
class ThresholdAnalyzer:
    """Analisa eficiência dos thresholds."""
    
    def analyze_session(self, session_data):
        return {
            'potions_used': session_data.potions_used,
            'deaths': session_data.death_count,
            'close_calls': session_data.hp_below_20_count,
            'waste_ratio': self.calculate_waste(session_data),
            'safety_score': self.calculate_safety(session_data)
        }
    
    def suggest_adjustments(self, analysis):
        suggestions = []
        
        if analysis['deaths'] > 0:
            suggestions.append("Aumentar HP threshold em 10%")
            
        if analysis['waste_ratio'] > 0.3:
            suggestions.append("Diminuir threshold em 5%")
            
        return suggestions
```

### 2. Machine Learning (Avançado)

```python
class MLThresholdOptimizer:
    """Usa ML para otimizar thresholds."""
    
    def __init__(self):
        self.model = self.load_model()
        self.feature_history = []
        
    def predict_optimal_threshold(self, current_state):
        features = [
            current_state.player_level,
            current_state.area_difficulty,
            current_state.time_of_day,
            current_state.potion_price,
            current_state.death_penalty
        ]
        
        return self.model.predict([features])[0]
```

### 3. Monitoramento em Tempo Real

```python
class ThresholdMonitor:
    """Monitora eficácia dos thresholds."""
    
    def __init__(self):
        self.metrics = {
            'heals_triggered': 0,
            'heals_successful': 0,
            'overheals': 0,
            'underheals': 0
        }
    
    def log_heal(self, hp_before, hp_after, threshold):
        self.metrics['heals_triggered'] += 1
        
        if hp_after > 95:
            self.metrics['overheals'] += 1
        elif hp_after < threshold + 10:
            self.metrics['underheals'] += 1
        else:
            self.metrics['heals_successful'] += 1
```

---

## 🎯 Melhores Práticas

### 1. Teste Gradual
```python
# Comece conservador
initial_threshold = 70

# Diminua gradualmente
for session in range(5):
    run_bot_session(threshold=initial_threshold)
    if no_deaths():
        initial_threshold -= 5
```

### 2. Considere Latência
```python
# Adicione margem para latência
network_latency = measure_latency()
heal_cast_time = 0.5

adjusted_threshold = base_threshold + (network_latency * 10)
```

### 3. Backups de Emergência
```python
# Sempre tenha um plano B
if hp_percent < emergency_threshold:
    use_instant_heal()  # Sem delay
    logout_if_needed()  # Último recurso
```

---

## 🔗 Recursos Relacionados

- [Sistema de Heal](HEAL_SYSTEM.md)
- [Configuração OCR](OCR_SETUP.md)
- [Perfis de Configuração](PROFILES_GUIDE.md)
- [Analytics](ANALYTICS_SYSTEM.md)

---

💡 **Dica Final**: O threshold ideal é aquele que mantém você vivo sem desperdiçar supplies. Comece conservador e ajuste baseado em resultados!