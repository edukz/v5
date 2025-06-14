# 📚 DOCUMENTAÇÃO COMPLETA - SISTEMA DE BACKGROUND INPUT

> **⚠️ IMPORTANTE:** Esta documentação foi criada antes da remoção do sistema de background input. Use-a como referência para reimplementação futura.

---

## 🏗️ ARQUITETURA DO SISTEMA

### **Conceito Principal**
O sistema de background input permite que o bot envie comandos para o jogo mesmo quando a janela não está em foco, usando APIs nativas do Windows (Win32) para comunicação direta com o processo do jogo.

### **Vantagens**
- ✅ Funciona com janela minimizada
- ✅ Não interfere com outras aplicações
- ✅ Permite multitasking durante farming
- ✅ Reduz detecção por sistemas anti-bot

### **Limitações**
- ❌ Windows exclusivo (APIs Win32)
- ❌ Alguns jogos podem bloquear
- ❌ Ligeiramente mais lento que input direto
- ❌ Complexidade adicional no código

---

## 📁 ESTRUTURA DE ARQUIVOS

### **Arquivos Principais**

#### `/movement/input/background_controller.py` (342 linhas)
```python
class BackgroundInputController(IInputController):
    """
    Controlador principal de input em background
    Usa APIs Win32 para enviar comandos sem foco
    """
```

#### `/movement/core/interfaces.py` (Interface)
```python
class IInputController(ABC):
    """Interface base para todos os controladores de input"""
    def press_keys(self, keys: List[str], duration: float = 0.02) -> None
    def release_keys(self, keys: List[str]) -> None
```

#### `/movement/core/factory.py` (Integração)
```python
def create_default_movement_engine(
    memory_manager,
    config,
    use_background_input=False,  # ← Flag principal
    window_title=None
):
```

### **Arquivos de Configuração**

#### `/config/config.json`
```json
{
  "background_input": {
    "enabled": false,
    "window_title": "PokeAlliance", 
    "method": "post",
    "auto_enable_on_start": false,
    "precision_mode": true
  }
}
```

### **Arquivos de Interface**

#### `/bot_core/menu/main_menu.py`
```python
def _toggle_background_mode(self):
    """Menu option [9] 🎮 Modo Background"""
    # Toggle configuration
    # Show status
    # Provide instructions
```

### **Documentação**

#### `/docs/BACKGROUND_MODE_GUIDE.md` (142 linhas)
- Configuração completa
- Solução de problemas  
- Limitações e FAQ

---

## 🔌 INTEGRAÇÃO NO SISTEMA

### **1. Factory Pattern**

#### `movement/core/factory.py`
```python
# Linha 58: Importação condicional
try:
    from ..input.background_controller import BackgroundInputController
    BACKGROUND_AVAILABLE = True
except ImportError:
    BACKGROUND_AVAILABLE = False

# Linha 180-193: Criação do Controller
if use_background_input and BACKGROUND_AVAILABLE:
    input_controller = BackgroundInputController(
        window_title=window_title or "PokeAlliance",
        method=bg_config.get("method", "post"),
        smooth_diagonal_delay=movement_config.get("smooth_diagonal_delay", 0.005)
    )
else:
    # Fallback para input normal
    input_controller = KeyboardInputController(
        smooth_diagonal_delay=movement_config.get("smooth_diagonal_delay", 0.005)
    )
```

### **2. PathPlayer Integration**

#### `utils/direct_player.py`
```python
# Linha 110-146: Detecção automática
if config.get("background_input", {}).get("enabled", False):
    use_background_input = True
    window_title = config.get("background_input", {}).get("window_title", "PokeAlliance")

# Linha 133: Armazenamento da referência
self.background_controller = self.movement.input_controller

# Linha 727-730: Uso para cliques de mouse
if self.background_controller and hasattr(self.background_controller, 'send_mouse_click'):
    self.background_controller.send_mouse_click(screen_x, screen_y, button)
else:
    # Fallback para pyautogui
    import pyautogui
    pyautogui.click(screen_x, screen_y, button=button)
```

### **3. Main Menu Integration**

#### `bot_core/menu/main_menu.py`
```python
# Linha 35: Status no header
bg_status = "🎮 ON" if bg_enabled else "🎮 OFF"

# Linha 52-63: Menu option
print(f"  [9] 🎮 Modo Background ({bg_status})")

# Linha 142-199: Toggle function
def _toggle_background_mode(self):
    current_enabled = self.config.get("background_input", {}).get("enabled", False)
    
    # Toggle state
    new_enabled = not current_enabled
    
    # Update config
    if "background_input" not in self.config:
        self.config["background_input"] = {}
    
    self.config["background_input"]["enabled"] = new_enabled
    
    # Save and provide feedback
    self.config.save_config()
```

---

## ⚙️ CONFIGURAÇÃO DETALHADA

### **Estrutura Completa no config.json**
```json
{
  "background_input": {
    "enabled": false,                 // Liga/desliga sistema
    "window_title": "PokeAlliance",   // Título da janela do jogo
    "method": "post",                 // post|send|char|focus|auto
    "auto_enable_on_start": false,    // Auto-ativar no startup
    "precision_mode": true            // Modo precisão habilitado
  },
  "movement": {
    "smooth_diagonal_delay": 0.005,   // Usado no BackgroundInputController
    "movement_wait_time": 0.15,       // Timing para input background
    "post_move_delay": 0.03           // Delay após movimento
  }
}
```

### **Métodos de Input Disponíveis**

#### **"post" (Padrão - Mais Rápido)**
```python
# PostMessage - Envio assíncrono
user32.PostMessageW(self.hwnd, WM_KEYDOWN, vk_code, 0)
user32.PostMessageW(self.hwnd, WM_KEYUP, vk_code, 0)
```

#### **"send" (Mais Confiável)**
```python
# SendMessage - Envio síncrono
user32.SendMessageW(self.hwnd, WM_KEYDOWN, vk_code, 0)
user32.SendMessageW(self.hwnd, WM_KEYUP, vk_code, 0)
```

#### **"char" (Para Caracteres Especiais)**
```python
# WM_CHAR - Entrada de caracteres
user32.PostMessageW(self.hwnd, WM_CHAR, ord(key), 0)
```

#### **"focus" (Fallback Tradicional)**
```python
# Foca janela e usa input normal
user32.SetForegroundWindow(self.hwnd)
keyboard.press(key)
```

---

## 🎮 IMPLEMENTAÇÃO TÉCNICA

### **Detecção de Janela**

#### `_find_window()` Method
```python
def _find_window(self):
    """Encontra janela do jogo por título parcial"""
    windows = []
    
    def enum_windows_proc(hwnd, lParam):
        if user32.IsWindowVisible(hwnd):
            title_length = user32.GetWindowTextLengthW(hwnd)
            if title_length > 0:
                title = create_unicode_buffer(title_length + 1)
                user32.GetWindowTextW(hwnd, title, title_length + 1)
                windows.append((hwnd, title.value))
        return True
    
    # Enumerar todas as janelas visíveis
    EnumWindowsProc = WINFUNCTYPE(BOOL, HWND, LPARAM)
    user32.EnumWindows(EnumWindowsProc(enum_windows_proc), 0)
    
    # Buscar por título parcial (case-insensitive)
    for hwnd, title in windows:
        if self.window_title.lower() in title.lower():
            self.hwnd = hwnd
            self.logger.info(f"✅ Janela encontrada: '{title}' (HWND: {hex(hwnd)})")
            return
```

### **Mapeamento de Teclas**

#### `VK_MAP` Constants
```python
VK_MAP = {
    # Movimento básico
    'w': 0x57, 'W': 0x57,  # VK_W
    'a': 0x41, 'A': 0x41,  # VK_A  
    's': 0x53, 'S': 0x53,  # VK_S
    'd': 0x44, 'D': 0x44,  # VK_D
    
    # Setas direcionais
    'up': 0x26,     # VK_UP
    'down': 0x28,   # VK_DOWN
    'left': 0x25,   # VK_LEFT
    'right': 0x27,  # VK_RIGHT
    
    # Teclas especiais
    'space': 0x20,  # VK_SPACE
    'enter': 0x0D,  # VK_RETURN
    'esc': 0x1B,    # VK_ESCAPE
    
    # Teclas de função
    'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73,
    'f5': 0x74, 'f6': 0x75, 'f7': 0x76, 'f8': 0x77,
    'f9': 0x78, 'f10': 0x79, 'f11': 0x7A, 'f12': 0x7B
}
```

### **Sistema de Mouse**

#### `send_mouse_click()` Method
```python
def send_mouse_click(self, x: int, y: int, button: str = "left"):
    """Envia clique de mouse em coordenadas específicas"""
    if not self.is_available():
        return False
    
    # Converter coordenadas para lParam
    lParam = (y << 16) | (x & 0xFFFF)
    
    if button.lower() == "left":
        # Left button down/up
        self.user32.PostMessageW(self.hwnd, WM_LBUTTONDOWN, 0x0001, lParam)
        time.sleep(0.01)
        self.user32.PostMessageW(self.hwnd, WM_LBUTTONUP, 0x0000, lParam)
    elif button.lower() == "right":
        # Right button down/up  
        self.user32.PostMessageW(self.hwnd, WM_RBUTTONDOWN, 0x0002, lParam)
        time.sleep(0.01)
        self.user32.PostMessageW(self.hwnd, WM_RBUTTONUP, 0x0000, lParam)
    
    return True
```

---

## 🛡️ SISTEMA DE FALLBACK

### **Fallback Automático**
```python
def _create_fallback(self):
    """Cria fallback para input normal quando background falha"""
    try:
        from ..core.adapters import KeyboardInputController
        self._fallback_controller = KeyboardInputController(self.smooth_diagonal_delay)
        self.logger.info("📋 Fallback para KeyboardInputController criado")
    except ImportError as e:
        self.logger.error(f"❌ Não foi possível criar fallback controller: {e}")
        self._fallback_controller = None

def press_keys(self, keys: List[str], duration: float = 0.02) -> None:
    """Usa background ou fallback conforme disponibilidade"""
    if not self.is_available() and self._fallback_controller:
        self.logger.debug("🔄 Usando fallback controller")
        self._fallback_controller.press_keys(keys, duration)
        return
    
    # Lógica background normal...
```

### **Quando é Ativado**
- Janela do jogo não encontrada
- HWND perdido/inválido  
- Falha na comunicação com a janela
- Método `is_available()` retorna False

---

## 📊 MONITORAMENTO E STATUS

### **Status Detalhado**
```python
def get_status(self) -> Dict[str, Any]:
    """Retorna status completo do sistema"""
    return {
        "type": "BackgroundInputController",
        "available": self.is_available(),
        "window_title": self.window_title,
        "hwnd": hex(self.hwnd) if self.hwnd else None,
        "method": self.method,
        "has_fallback": self._fallback_controller is not None,
        "window_found": self.hwnd is not None,
        "precision_mode": getattr(self, 'precision_mode', False),
        "last_refresh": getattr(self, '_last_refresh_time', None)
    }
```

### **Refresh System**
```python
def refresh_window(self) -> bool:
    """Tenta re-encontrar janela perdida"""
    old_hwnd = self.hwnd
    self.hwnd = None
    self._find_window()
    
    if self.hwnd:
        if old_hwnd != self.hwnd:
            self.logger.info(f"🔄 Janela reconectada: {hex(self.hwnd)}")
        return True
    else:
        if old_hwnd:
            self.logger.warning("❌ Conexão com janela perdida")
        return False
```

---

## 🧪 TESTING E DEBUGGING

### **Arquivos de Teste Esperados**
```
/tests/
├── test_background_movement_ctypes.py
├── test_background_click.py  
├── test_background_player.py
├── enable_background_mode.py
└── check_process.py
```

### **Mock Testing Support**
```python
# Factory permite criação com mocks
movement_engine = MovementFactory.create_movement_engine(
    memory_manager=mock_memory,
    input_controller=mock_input,  # ← Mock controller
    strategy=mock_strategy
)
```

### **Debug Logging**
```python
# Logs detalhados para debugging
self.logger.debug(f"🔍 Tentando enviar tecla '{key}' (VK: {vk_code})")
self.logger.debug(f"📡 PostMessage result: {result}")
self.logger.debug(f"⏱️ Timing: press={duration:.3f}s, release_delay=0.01s")
```

---

## 🚨 PONTOS DE REMOÇÃO

### **Alto Impacto (Modificação Necessária)**

#### 1. `utils/direct_player.py`
```python
# REMOVER: Linhas 110-146
# Detecção automática de background input

# REMOVER: Linha 133  
# self.background_controller = self.movement.input_controller

# REMOVER: Linhas 726-730
# Uso de background controller para cliques
```

#### 2. `movement/core/factory.py`
```python
# REMOVER: Linhas 55-69
# Importação e verificação de background controller

# REMOVER: Linhas 180-193
# Criação condicional de background input controller
```

#### 3. `bot_core/menu/main_menu.py`
```python
# REMOVER: Linha 35
# Status de background no header

# REMOVER: Linhas 52-63  
# Opção do menu de background

# REMOVER: Linhas 142-199
# Função _toggle_background_mode
```

#### 4. `config/config.json`
```json
// REMOVER: Linhas 73-79
"background_input": {
  "enabled": false,
  "window_title": "PokeAlliance",
  "method": "post", 
  "auto_enable_on_start": false,
  "precision_mode": true
}
```

### **Médio Impacto (Verificação Necessária)**

#### 1. `movement/core/interfaces.py`
- Verificar se `IInputController` é usado apenas para background
- Se sim, pode ser simplificado ou removido

#### 2. `movement/core/adapters.py`
- `KeyboardInputController` deve permanecer como controlador principal
- Remover referências a fallback

### **Baixo Impacto (Limpeza Opcional)**

#### 1. `movement/examples/usage_example.py`
- Remover exemplos de background input

#### 2. `docs/BACKGROUND_MODE_GUIDE.md`  
- Arquivo pode ser removido ou arquivado

#### 3. Mensagens de Log
- Remover logs específicos de background input

---

## 🔄 REIMPLEMENTAÇÃO FUTURA

### **Passos para Reativar o Sistema**

#### 1. **Restaurar Arquivos**
```bash
# Restaurar arquivo principal
cp backup/background_controller.py movement/input/

# Restaurar integrações
git checkout HEAD -- movement/core/factory.py
git checkout HEAD -- utils/direct_player.py
git checkout HEAD -- bot_core/menu/main_menu.py
```

#### 2. **Configuração**
```json
{
  "background_input": {
    "enabled": true,
    "window_title": "PokeAlliance",
    "method": "post",
    "auto_enable_on_start": false,
    "precision_mode": true
  }
}
```

#### 3. **Testes**
```bash
# Testar funcionamento básico
python movement/examples/test_background.py

# Testar integração completa  
python utils/direct_player.py --background-mode
```

### **Dependências Necessárias**
```python
# Windows APIs
import ctypes
import ctypes.wintypes
from ctypes import wintypes, WINFUNCTYPE, POINTER
from ctypes.wintypes import BOOL, HWND, LPARAM

# Constants
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_CHAR = 0x0102
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204  
WM_RBUTTONUP = 0x0205
```

---

## 📋 CHECKLIST DE REMOÇÃO

### **Antes da Remoção**
- [x] ✅ Documentação completa criada
- [x] ✅ Todos os pontos de integração identificados
- [x] ✅ Sistema de fallback documentado
- [x] ✅ Configurações mapeadas
- [x] ✅ Passos de reimplementação definidos

### **Durante a Remoção**
- [ ] 🔄 Backup dos arquivos originais
- [ ] 🔄 Remoção do arquivo principal
- [ ] 🔄 Modificação das integrações
- [ ] 🔄 Limpeza das configurações
- [ ] 🔄 Atualização da documentação

### **Após a Remoção**
- [ ] ⏳ Testes de funcionamento
- [ ] ⏳ Verificação de compatibilidade
- [ ] ⏳ Validação de fallback
- [ ] ⏳ Documentação da nova estrutura

---

## 🎯 CONCLUSÃO

O sistema de background input é uma funcionalidade avançada e bem implementada que permite operação sem foco da janela. A remoção simplificará o código e reduzirá complexidade, mas esta documentação garante que a funcionalidade pode ser reimplementada facilmente no futuro se necessário.

**Complexidade Total:** Alta  
**Acoplamento:** Médio  
**Facilidade de Remoção:** Alta (com esta documentação)  
**Facilidade de Reimplementação:** Alta (com esta documentação)

---

*Documentação criada em: Dezembro 2024*  
*Versão do Sistema: v4.0*  
*Plataforma: Windows 10/11*