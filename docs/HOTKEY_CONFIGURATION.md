# ⌨️ Configuração de Hotkeys

Guia completo para configuração de teclas de atalho, sequências de ataques e automação de input.

## 📋 Índice

- [Conceitos Básicos](#conceitos-básicos)
- [Configuração de Hotkeys](#configuração-de-hotkeys)
- [Sequências de Batalha](#sequências-de-batalha)
- [Input em Background](#input-em-background)
- [Hotkeys Avançadas](#hotkeys-avançadas)
- [Troubleshooting](#troubleshooting)

---

## ⌨️ Conceitos Básicos

### Tipos de Hotkeys

1. **Hotkeys Simples**: Uma tecla única (F1, Space, etc.)
2. **Combinações**: Ctrl+1, Alt+F1, etc.
3. **Sequências**: F1 → Space → F2
4. **Condicionais**: Teclas que mudam baseado em contexto

### Como Funcionam

```python
# Sistema de hotkeys do bot
class HotkeySystem:
    def __init__(self):
        self.hotkeys = {}
        self.sequences = {}
        self.background_mode = True
        
    def register_hotkey(self, key, action):
        self.hotkeys[key] = action
        
    def send_key(self, key, delay=0.1):
        if self.background_mode:
            self.send_background_input(key)
        else:
            keyboard.send(key)
        time.sleep(delay)
```

---

## ⚙️ Configuração de Hotkeys

### Via Menu do Bot

```
Menu → Sistema de Batalha → [3] Configurar Hotkeys
├─ [1] Ataque 1: F1
├─ [2] Ataque 2: F2  
├─ [3] Ataque 3: F3
├─ [4] Target: Space
├─ [5] Heal HP: F4
├─ [6] Heal Mana: F5
└─ [7] Modo Background: ✅
```

### Configuração por Arquivo

```json
{
    "hotkeys": {
        "battle": {
            "attack_1": "F1",
            "attack_2": "F2", 
            "attack_3": "F3",
            "target": "space",
            "defend": "F4"
        },
        "heal": {
            "hp_potion": "F5",
            "mana_potion": "F6",
            "ultimate_heal": "F7"
        },
        "utility": {
            "logout": "ctrl+q",
            "screenshot": "F12"
        }
    },
    "timings": {
        "key_delay": 0.1,
        "sequence_delay": 0.2,
        "post_action_delay": 0.5
    }
}
```

### Configuração via Código

```python
from battle.hotkey_system import HotkeySystem

hotkeys = HotkeySystem()

# Hotkeys simples
hotkeys.set_key('attack_1', 'F1')
hotkeys.set_key('attack_2', 'F2')
hotkeys.set_key('target', 'space')

# Combinações
hotkeys.set_key('emergency_logout', 'ctrl+alt+q')

# Com delays customizados
hotkeys.set_key('heal', 'F4', delay=0.2)
```

---

## ⚔️ Sequências de Batalha

### Sequência Básica

```python
# Sequência simples: Target → Attack → Heal se necessário
basic_sequence = [
    {'key': 'space', 'delay': 0.1},      # Target
    {'key': 'F1', 'delay': 0.5},         # Attack
    {'condition': 'hp_low', 'key': 'F4', 'delay': 0.3}  # Heal condicional
]
```

### Sequências Avançadas

```python
class BattleSequence:
    def __init__(self, name):
        self.name = name
        self.steps = []
        self.conditions = {}
        
    def add_step(self, key, delay=0.1, condition=None):
        self.steps.append({
            'key': key,
            'delay': delay, 
            'condition': condition
        })
        
    def execute(self, battle_context):
        for step in self.steps:
            # Verificar condição se existir
            if step.get('condition'):
                if not self.check_condition(step['condition'], battle_context):
                    continue
                    
            # Executar tecla
            self.send_key(step['key'])
            time.sleep(step['delay'])

# Exemplo de uso
dragon_sequence = BattleSequence("dragon_hunt")
dragon_sequence.add_step('space')  # Target
dragon_sequence.add_step('F1')     # Flame strike
dragon_sequence.add_step('F2', condition='enemy_hp_high')  # Strong attack
dragon_sequence.add_step('F4', condition='player_hp_low')  # Heal
```

### Sequências por Tipo de Pokémon

```json
{
    "pokemon_sequences": {
        "ponyta": [
            {"key": "space", "delay": 0.1},
            {"key": "F1", "delay": 0.3},
            {"key": "F2", "delay": 0.2}
        ],
        "xatu": [
            {"key": "space", "delay": 0.1},
            {"key": "F3", "delay": 0.4},
            {"key": "F1", "delay": 0.3},
            {"key": "F4", "condition": "hp_below_50"}
        ]
    }
}
```

---

## 🖥️ Input em Background

### Configuração do Background Mode

```python
import win32api
import win32con
import win32gui

class BackgroundInput:
    def __init__(self, window_title="PokeAlliance"):
        self.hwnd = win32gui.FindWindow(None, window_title)
        if not self.hwnd:
            raise Exception("Janela do jogo não encontrada")
            
    def send_key_background(self, key_code):
        """Envia tecla mesmo com jogo minimizado."""
        # Key down
        win32api.PostMessage(self.hwnd, win32con.WM_KEYDOWN, key_code, 0)
        time.sleep(0.05)
        # Key up
        win32api.PostMessage(self.hwnd, win32con.WM_KEYUP, key_code, 0)
        
    def send_click_background(self, x, y):
        """Clique em coordenadas mesmo em background."""
        lParam = win32api.MAKELONG(x, y)
        win32api.PostMessage(self.hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON, lParam)
        time.sleep(0.05)
        win32api.PostMessage(self.hwnd, win32con.WM_LBUTTONUP, 0, lParam)
```

### Mapeamento de Teclas

```python
# Códigos de teclas Windows
KEY_CODES = {
    'space': 0x20,
    'F1': 0x70, 'F2': 0x71, 'F3': 0x72, 'F4': 0x73,
    'F5': 0x74, 'F6': 0x75, 'F7': 0x76, 'F8': 0x77,
    '1': 0x31, '2': 0x32, '3': 0x33,
    'ctrl': 0x11, 'alt': 0x12, 'shift': 0x10
}

def get_key_code(key_string):
    """Converte string de tecla para código Windows."""
    key_lower = key_string.lower()
    return KEY_CODES.get(key_lower, ord(key_string.upper()))
```

---

## 🎮 Hotkeys Avançadas

### Hotkeys Contextuais

```python
class ContextualHotkeys:
    def __init__(self):
        self.contexts = {
            'battle': self.load_battle_hotkeys(),
            'walking': self.load_walking_hotkeys(),
            'town': self.load_town_hotkeys()
        }
        self.current_context = 'walking'
        
    def switch_context(self, new_context):
        """Muda contexto e hotkeys ativas."""
        if new_context in self.contexts:
            self.current_context = new_context
            self.update_active_hotkeys()
            
    def get_current_hotkey(self, action):
        """Retorna hotkey para ação no contexto atual."""
        return self.contexts[self.current_context].get(action)
```

### Macros Complexos

```python
class Macro:
    def __init__(self, name):
        self.name = name
        self.steps = []
        self.loops = 1
        self.conditions = []
        
    def add_keypress(self, key, delay=0.1):
        self.steps.append(('key', key, delay))
        
    def add_wait(self, duration):
        self.steps.append(('wait', None, duration))
        
    def add_condition_check(self, condition):
        self.steps.append(('condition', condition, 0))
        
    def execute(self):
        for _ in range(self.loops):
            for step_type, value, delay in self.steps:
                if step_type == 'key':
                    self.send_key(value)
                elif step_type == 'wait':
                    time.sleep(delay)
                elif step_type == 'condition':
                    if not self.check_condition(value):
                        break
                time.sleep(delay)

# Exemplo: Macro de farm
farm_macro = Macro("dragon_farm")
farm_macro.add_keypress('space')      # Target
farm_macro.add_keypress('F1')         # Attack 1
farm_macro.add_wait(0.5)              # Espera spell
farm_macro.add_condition_check('enemy_alive')
farm_macro.add_keypress('F2')         # Attack 2
farm_macro.loops = 3                  # Repetir 3x
```

### Hotkeys Dinâmicas

```python
class DynamicHotkeys:
    def __init__(self):
        self.base_hotkeys = {}
        self.modifiers = {}
        
    def calculate_hotkey(self, action, player_state):
        """Calcula hotkey baseado no estado do player."""
        base_key = self.base_hotkeys[action]
        
        # Modificar baseado em HP
        if player_state.hp_percent < 30:
            return self.modifiers.get(f"{action}_emergency", base_key)
        elif player_state.hp_percent < 60:
            return self.modifiers.get(f"{action}_careful", base_key)
            
        return base_key
```

---

## 🔧 Configurações de Timing

### Delays Otimizados

```json
{
    "timing_profiles": {
        "fast": {
            "key_delay": 0.05,
            "sequence_delay": 0.1,
            "spell_cooldown": 0.3
        },
        "normal": {
            "key_delay": 0.1,
            "sequence_delay": 0.2,
            "spell_cooldown": 0.5
        },
        "safe": {
            "key_delay": 0.2,
            "sequence_delay": 0.3,
            "spell_cooldown": 0.8
        }
    }
}
```

### Adaptação Automática

```python
class AdaptiveTiming:
    def __init__(self):
        self.base_delay = 0.1
        self.network_latency = 0
        self.game_lag = 0
        
    def measure_performance(self):
        """Mede latência e lag do jogo."""
        # Medição de latência
        start = time.time()
        self.send_test_key()
        response_time = self.wait_for_response()
        self.network_latency = response_time - (time.time() - start)
        
    def calculate_optimal_delay(self, action_type):
        """Calcula delay ótimo baseado em condições."""
        base = self.base_delay
        
        # Ajustar por latência
        base += self.network_latency
        
        # Ajustar por tipo de ação
        if action_type == 'spell':
            base += 0.2  # Spells precisam mais tempo
        elif action_type == 'target':
            base += 0.05  # Target é rápido
            
        return max(0.05, base)  # Mínimo 50ms
```

---

## 🐛 Troubleshooting

### Hotkeys não funcionam

1. **Verificar permissões**:
   ```python
   # Sempre executar como Admin
   import ctypes
   if not ctypes.windll.shell32.IsUserAnAdmin():
       print("❌ Execute como Administrador!")
   ```

2. **Testar envio de teclas**:
   ```python
   # Teste manual
   def test_hotkey(key):
       print(f"Testando tecla: {key}")
       keyboard.send(key)
       print("Tecla enviada!")
   ```

3. **Verificar conflitos**:
   ```python
   # Verificar se jogo está capturando teclas
   def check_key_conflicts():
       problematic_keys = ['F1', 'F2', 'F3', 'F4']
       for key in problematic_keys:
           if game_uses_key(key):
               print(f"⚠️ Conflito detectado: {key}")
   ```

### Input em background falha

1. **Verificar handle da janela**:
   ```python
   import win32gui
   
   def find_game_window():
       def enum_handler(hwnd, windows):
           if win32gui.IsWindowVisible(hwnd):
               window_text = win32gui.GetWindowText(hwnd)
               windows.append((hwnd, window_text))
           return True
           
       windows = []
       win32gui.EnumWindows(enum_handler, windows)
       
       for hwnd, title in windows:
           if "pokemon" in title.lower():
               return hwnd
       return None
   ```

2. **Usar SendInput como fallback**:
   ```python
   def send_key_fallback(key):
       """Método alternativo de envio."""
       try:
           # Tentar background primeiro
           send_background_key(key)
       except:
           # Fallback para método normal
           keyboard.send(key)
   ```

---

## 💡 Dicas e Melhores Práticas

### Escolha de Teclas

1. **Evite teclas do sistema**: F1 (Help), Alt+F4, etc.
2. **Use teclas livres**: F5-F8 são geralmente seguros
3. **Considere ergonomia**: Teclas próximas são mais fáceis
4. **Teste compatibilidade**: Alguns jogos bloqueiam certas teclas

### Performance

```python
# Cache de códigos de tecla
KEY_CODE_CACHE = {}

def get_cached_key_code(key):
    if key not in KEY_CODE_CACHE:
        KEY_CODE_CACHE[key] = calculate_key_code(key)
    return KEY_CODE_CACHE[key]

# Batch de comandos
def send_key_batch(keys):
    """Envia múltiplas teclas em sequência otimizada."""
    for key, delay in keys:
        send_key(key)
        if delay > 0:
            time.sleep(delay)
```

### Backup de Configurações

```python
def backup_hotkey_config():
    """Backup das configurações de hotkey."""
    config = {
        'hotkeys': get_current_hotkeys(),
        'sequences': get_current_sequences(),
        'timings': get_current_timings(),
        'timestamp': datetime.now().isoformat()
    }
    
    with open(f"hotkey_backup_{timestamp()}.json", 'w') as f:
        json.dump(config, f, indent=2)
```

---

## 🔗 Recursos Relacionados

- [Sistema de Batalha](BATTLE_SYSTEM.md)
- [Captura de Templates](TEMPLATE_CAPTURE_GUIDE.md)
- [Modo Background](BACKGROUND_MODE_GUIDE.md)
- [Integração com Movimento](BATTLE_MOVEMENT_INTEGRATION.md)

---

⌨️ **Lembre-se**: Hotkeys bem configuradas são essenciais para automação eficiente. Teste sempre antes de usar em situações importantes!