# 🎮 Configurações de Timing do Bot

Este documento lista todas as configurações de timing e onde encontrá-las nos arquivos.

## 📍 Localização Principal

**Arquivo:** `movement/movement_utils_simple.py`

### Configurações Básicas (linhas 393-400)

```python
# Linha 393-395: Timings básicos de movimento
self.key_press_duration = 0.02      # Tempo que a tecla fica pressionada (20ms)
self.movement_wait_time = 0.12      # Tempo para esperar o movimento (120ms) - REDUZIDO de 150ms
self.post_move_delay = 0.03        # Delay mínimo após movimento (30ms) - REDUZIDO de 50ms

# Linha 398-400: Configurações de movimento suave
self.smooth_diagonal_delay = 0.02   # Delay extra para diagonais - REDUZIDO de 30ms
self.obstacle_reaction_time = 0.05  # Tempo de reação ao encontrar obstáculo (50ms) - REDUZIDO de 200ms
self.path_recalc_cooldown = 0.2    # Cooldown entre recálculos de rota (200ms) - REDUZIDO de 500ms
```

### Variação Aleatória (linha 405)

```python
self.variation_factor = 0.10  # 10% de variação nos timings - REDUZIDO de 15%
```

### Configurações de Retry (linha 423)

```python
self.max_retry_attempts = 2  # Número de tentativas antes de marcar como obstáculo permanente
```

### Detecção de Stuck (linha 544)

```python
if self.obstacle_tracker.stuck_counter > 2:  # Detectar stuck mais rápido (era 3)
```

## ⚡ Modo Turbo

**Método:** `set_turbo_mode()` (linhas 847-863)

### Quando ATIVADO (F7):
```python
self.movement_wait_time = 0.1       # 100ms (ainda mais rápido)
self.post_move_delay = 0.02        # 20ms
self.obstacle_reaction_time = 0.03  # 30ms (reação quase instantânea)
self.variation_factor = 0.05        # 5% (menos variação para consistência)
```

### Quando DESATIVADO:
```python
self.movement_wait_time = 0.12      # 120ms (valores normais)
self.post_move_delay = 0.03        # 30ms
self.obstacle_reaction_time = 0.05  # 50ms
self.variation_factor = 0.10        # 10%
```

## 🔧 Como Ajustar

### Para movimento AINDA MAIS RÁPIDO:

1. Abra `movement/movement_utils_simple.py`
2. Procure a linha 393 (ou use Ctrl+F para buscar "Ajustar timeouts")
3. Modifique os valores:

```python
# Ultra rápido (cuidado com estabilidade)
self.key_press_duration = 0.015     # 15ms
self.movement_wait_time = 0.08      # 80ms
self.post_move_delay = 0.02         # 20ms
self.smooth_diagonal_delay = 0.015  # 15ms
self.obstacle_reaction_time = 0.02  # 20ms (quase instantâneo)
```

### Para movimento mais SUAVE/LENTO:

```python
# Mais natural/humano
self.key_press_duration = 0.025     # 25ms
self.movement_wait_time = 0.18      # 180ms
self.post_move_delay = 0.06         # 60ms
self.smooth_diagonal_delay = 0.04   # 40ms
self.obstacle_reaction_time = 0.15  # 150ms
```

## 📊 Outras Configurações Relevantes

### Verificação de Movimento (linha 436)
```python
def _check_movement_success(self, expected_pos: Dict[str, int], timeout: float = 0.3)
    check_interval = 0.02  # Verifica a cada 20ms se o movimento foi concluído
```

### Delays em Desvios (linha 658)
```python
# Delay mínimo entre movimentos do desvio
time.sleep(0.02)  # 20ms fixo
```

### Auto-limpeza de Obstáculos (linha 432)
```python
self.auto_clear_interval = 30.0  # Limpar obstáculos dinâmicos a cada 30s
```

## 🎯 Recomendações por Cenário

### Para PvP/Áreas com muitos obstáculos:
- Use **Modo Turbo** (F7)
- Considere reduzir ainda mais os valores

### Para farming/caminhos longos:
- Use configurações padrão
- Aumente `variation_factor` para parecer mais humano

### Para conexões com lag:
- Aumente `movement_wait_time` para 0.15-0.20
- Aumente `obstacle_reaction_time` para 0.1

## 🔄 Hotkeys de Controle

- **F7**: Ativa/desativa Modo Turbo
- **F9**: Pausa/retoma execução
- **ESC**: Para o bot

## 💡 Dica

Após modificar os valores, você precisa reiniciar o bot para as mudanças terem efeito.
Para testar rapidamente diferentes configurações, use o Modo Turbo (F7) que alterna entre dois conjuntos de valores pré-definidos.