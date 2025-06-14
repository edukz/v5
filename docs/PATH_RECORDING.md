# 🎮 Sistema de Gravação de Caminhos v4.0

Guia completo para gravação, edição e otimização de caminhos no PokeTibia Bot com **proteção anti-loop de escadas**.

## 📋 Índice

- [Conceitos Básicos](#conceitos-básicos)
- [Como Gravar](#como-gravar)
- [🆕 Sistema de Escadas](#-sistema-de-escadas-v40)
- [Técnicas Avançadas](#técnicas-avançadas)
- [Edição de Caminhos](#edição-de-caminhos)
- [Otimização](#otimização)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Conceitos Básicos

### O que é um Caminho?

Um caminho é uma sequência de coordenadas (x, y) que representa o movimento do personagem:

```json
{
    "name": "banco_para_hunt",
    "description": "Do banco até área de hunt",
    "waypoints": [
        {"x": 1000, "y": 1000, "action": "walk"},
        {"x": 1005, "y": 1000, "action": "walk"},
        {"x": 1010, "y": 995, "action": "walk"}
    ],
    "metadata": {
        "created": "2024-06-14",
        "distance": 500,
        "estimated_time": 120
    }
}
```

### Tipos de Ação

- **walk**: Movimento normal
- **run**: Movimento correndo  
- **pause**: Pausa no local
- **wait**: Espera por condição
- **waypoint**: Ponto de referência

---

## 🔴 Como Gravar

### Gravação Básica

1. **Preparar o Ambiente**:
   ```
   - Jogo em modo janela
   - Bot como Administrador
   - Memory scanner configurado
   - Personagem no ponto inicial
   ```

2. **Iniciar Gravação**:
   ```
   Menu → [1] Gravar Novo Caminho
   → Pressione F8 para iniciar
   ```

3. **Durante a Gravação**:
   ```
   - Ande normalmente (não corra)
   - Evite movimentos desnecessários
   - Pare em pontos importantes
   - Use F9 para pausar/resumir
   ```

4. **Finalizar**:
   ```
   - Pressione F8 no destino
   - Dê um nome descritivo
   - Adicione descrição (opcional)
   ```

### Exemplo Prático

```python
# Via código (avançado)
from paths.path_recorder import PathRecorder

recorder = PathRecorder()

# Iniciar gravação
recorder.start_recording("meu_caminho")

# Durante o jogo, coordenadas são capturadas automaticamente
# ao detectar movimento

# Finalizar
path = recorder.stop_recording()
recorder.save_path(path, "caminhos/hunt_dragons.json")
```

---

## 🪜 Sistema de Escadas v4.0

### **Novidade: Proteção Anti-Loop**

O sistema v4.0 inclui proteção automática contra loops infinitos em escadas. Quando você marca uma escada com `Ctrl+6/7/8/9`, duas ações são criadas:

1. **Marcador de escada** (`ACTION_STAIRS`) - apenas indicativo
2. **SQM da escada** (`ACTION_MOVE`) - com proteção anti-loop

### **Como Marcar Escadas**

Durante a gravação, quando estiver próximo a uma escada:

```
Ctrl + 6 = Escada ao NORTE (⬆️)
Ctrl + 7 = Escada ao SUL (⬇️) 
Ctrl + 8 = Escada ao LESTE (➡️)
Ctrl + 9 = Escada ao OESTE (⬅️)
```

### **Proteções Automáticas**

**Cooldown Anti-Loop:**
- ⏳ **1.5s de pausa** após usar escada (configurável)
- 🛡️ **Evita recálculo imediato** de pathfinding
- 📊 **Tempo para estabilização** da mudança de andar

**Validação de Andar:**
- ✅ **Verifica mudança de Z** após usar escada
- ⚠️ **Alerta se escada falhou** (lag, bloqueio)
- 🔄 **Correção automática** de "movimento falso"

### **Configuração**

```json
// config/config.json
"stairs": {
  "cooldown_enabled": true,
  "stair_cooldown_seconds": 1.5,
  "validate_floor_change": true
}
```

### **Formato no Arquivo JSON**

```json
[
  {
    "type": "stairs",
    "direction": "north",
    "expected_floor_change": true,
    "description": "Marcação de escada ao NORTH"
  },
  {
    "type": "move", 
    "x": 100, "y": 99, "z": 5,
    "stairs_direction": "north",
    "stairs_cooldown_required": true,
    "expected_floor_change": true,
    "description": "Escada ao NORTH - COM PROTEÇÃO"
  }
]
```

### **Teste e Debug**

```bash
# Testar em modo simulação
python3 utils/direct_player.py paths/caminho_com_escadas.json --dry-run

# Saída esperada:
# [DRY-RUN] ⬆️ SQM de escada detectado!
# [DRY-RUN] Simulando cooldown anti-loop de 1.5s...
# [DRY-RUN] ✅ Simulando mudança de andar
```

---

## 🎨 Técnicas Avançadas

### 1. Gravação com Waypoints

```python
# Adicionar waypoints durante gravação
recorder.add_waypoint("banco", description="Ponto do banco")
recorder.add_waypoint("loja", description="Loja de supplies")
recorder.add_waypoint("hunt", description="Entrada da hunt")
```

### 2. Gravação Condicional

```python
# Gravar apenas quando necessário
class SmartRecorder:
    def should_record_point(self, current_pos, last_pos):
        distance = calculate_distance(current_pos, last_pos)
        
        # Só grava se moveu significativamente
        if distance < 2:
            return False
            
        # Sempre grava em mudanças de direção
        if self.direction_changed(current_pos, last_pos):
            return True
            
        return distance > 5
```

### 3. Gravação com Metadados

```python
def record_with_metadata():
    recorder = PathRecorder()
    
    # Adicionar informações contextuais
    recorder.set_metadata({
        'area_type': 'hunting',
        'danger_level': 7,
        'recommended_level': 100,
        'supplies_needed': ['hp_potions', 'mana_potions'],
        'estimated_profit': 50000
    })
```

---

## ✏️ Edição de Caminhos

### Interface Visual

```
Menu → [5] Editor de Caminhos
├─ [1] Visualizar Caminho
├─ [2] Adicionar Pontos
├─ [3] Remover Pontos
├─ [4] Modificar Ações
└─ [5] Otimizar Rota
```

### Edição Manual

```python
from paths.path_editor import PathEditor

editor = PathEditor("caminhos/meu_caminho.json")

# Adicionar ponto
editor.add_point(1050, 1050, action="wait", duration=2)

# Remover ponto problemático
editor.remove_point_at(index=15)

# Modificar ação
editor.set_action(index=10, action="pause", duration=1)

# Salvar mudanças
editor.save()
```

### Interpolação de Pontos

```python
def smooth_path(path):
    """Suaviza caminho adicionando pontos intermediários."""
    smooth_path = []
    
    for i in range(len(path) - 1):
        current = path[i]
        next_point = path[i + 1]
        
        # Adiciona ponto atual
        smooth_path.append(current)
        
        # Se distância for grande, interpola
        distance = calculate_distance(current, next_point)
        if distance > 10:
            intermediate = interpolate_points(current, next_point)
            smooth_path.extend(intermediate)
    
    return smooth_path
```

---

## ⚡ Otimização

### 1. Remoção de Redundâncias

```python
class PathOptimizer:
    def remove_redundant_points(self, path):
        """Remove pontos desnecessários."""
        optimized = [path[0]]  # Sempre manter primeiro ponto
        
        for i in range(1, len(path) - 1):
            current = path[i]
            prev_point = optimized[-1]
            next_point = path[i + 1]
            
            # Se os 3 pontos estão em linha reta, remove o do meio
            if not self.is_direction_change(prev_point, current, next_point):
                continue
                
            optimized.append(current)
            
        optimized.append(path[-1])  # Sempre manter último ponto
        return optimized
```

### 2. Algoritmo A* para Otimização

```python
def optimize_with_astar(path, obstacle_map):
    """Otimiza caminho usando A* quando possível."""
    optimized_segments = []
    
    for i in range(len(path) - 1):
        start = path[i]
        end = path[i + 1]
        
        # Tenta encontrar caminho mais eficiente
        astar_path = astar_search(start, end, obstacle_map)
        
        if astar_path and len(astar_path) < direct_distance(start, end):
            optimized_segments.extend(astar_path)
        else:
            optimized_segments.append(start)
    
    return optimized_segments
```

### 3. Otimização por Machine Learning

```python
class MLPathOptimizer:
    def __init__(self):
        self.model = self.load_trained_model()
        
    def suggest_optimizations(self, path, execution_stats):
        """Sugere otimizações baseado em dados históricos."""
        features = self.extract_features(path, execution_stats)
        predictions = self.model.predict(features)
        
        suggestions = []
        if predictions['remove_points_confidence'] > 0.8:
            suggestions.append("Remover pontos redundantes")
        if predictions['add_waypoints_confidence'] > 0.7:
            suggestions.append("Adicionar waypoints de segurança")
            
        return suggestions
```

---

## 🛠️ Configurações Avançadas

### Configuração de Gravação

```json
{
    "recording_settings": {
        "min_distance_threshold": 3,
        "max_points_per_second": 5,
        "auto_pause_on_battle": true,
        "record_during_heal": false,
        "coordinate_precision": 1
    },
    "filters": {
        "ignore_small_movements": true,
        "smooth_direction_changes": true,
        "auto_detect_loops": true
    }
}
```

### Triggers Personalizados

```python
# Gravar apenas em certas condições
recorder.add_trigger('on_level_up', lambda: recorder.add_waypoint('level_up'))
recorder.add_trigger('on_low_hp', lambda: recorder.pause_recording())
recorder.add_trigger('on_battle_start', lambda: recorder.mark_danger_area())
```

---

## 🔍 Análise de Caminhos

### Estatísticas

```python
def analyze_path(path):
    stats = {
        'total_distance': calculate_total_distance(path),
        'estimated_time': estimate_walk_time(path),
        'direction_changes': count_direction_changes(path),
        'danger_areas': identify_danger_areas(path),
        'efficiency_score': calculate_efficiency(path)
    }
    return stats
```

### Comparação de Rotas

```python
def compare_paths(path1, path2):
    return {
        'distance_diff': abs(path1.distance - path2.distance),
        'time_diff': abs(path1.estimated_time - path2.estimated_time),
        'safety_diff': path1.safety_score - path2.safety_score,
        'recommendation': suggest_better_path(path1, path2)
    }
```

---

## 🐛 Troubleshooting

### Problemas Comuns

#### 1. Coordenadas Incorretas
```python
# Verificar se memory scanner está funcionando
if not memory_scanner.is_working():
    print("❌ Memory scanner não está funcionando")
    print("   → Execute como Administrador")
    print("   → Reconfigure o scanner")
```

#### 2. Caminho Muito Longo
```python
# Otimizar automaticamente
if len(path) > 1000:
    optimized = PathOptimizer().optimize(path)
    print(f"Otimizado: {len(path)} → {len(optimized)} pontos")
```

#### 3. Pontos Duplicados
```python
def remove_duplicates(path):
    unique_path = []
    last_point = None
    
    for point in path:
        if point != last_point:
            unique_path.append(point)
            last_point = point
    
    return unique_path
```

---

## 💡 Dicas e Melhores Práticas

### 1. Gravação Eficiente
- **Planeje a rota** antes de gravar
- **Ande devagar** para maior precisão
- **Evite áreas com muitos players**
- **Faça pausas** em pontos estratégicos

### 2. Organização
```python
# Structure recomendada de arquivos
paths/
├── hunts/
│   ├── dragons_100+.json
│   ├── demons_150+.json
│   └── rotworms_50+.json
├── quests/
│   ├── addon_citizen.json
│   └── demon_oak.json
└── utility/
    ├── bank_to_depot.json
    └── supplies_route.json
```

### 3. Backup e Versionamento
```python
# Sempre fazer backup de caminhos importantes
def backup_path(path_name):
    original = f"paths/{path_name}.json"
    backup = f"paths/backups/{path_name}_{timestamp()}.json"
    shutil.copy2(original, backup)
```

---

## 🔗 Recursos Relacionados

- [Editor Visual](VISUAL_EDITOR_GUIDE.md)
- [Otimizador de Rotas](PATH_OPTIMIZER.md)
- [Sistema de Favoritos](FAVORITES_SYSTEM.md)
- [Integração com Batalha](BATTLE_MOVEMENT_INTEGRATION.md)

---

🎯 **Lembre-se**: Um bom caminho é aquele que é confiável, eficiente e seguro. Qualidade > Velocidade!