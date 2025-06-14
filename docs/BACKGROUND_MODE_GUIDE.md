# 🖥️ Guia do Modo Background

O Modo Background permite que o bot funcione mesmo quando o jogo não está na janela ativa, possibilitando multitarefas.

## 📋 Índice

- [Como Funciona](#como-funciona)
- [Configuração](#configuração)
- [Limitações](#limitações)
- [Otimização](#otimização)
- [Troubleshooting](#troubleshooting)
- [Alternativas](#alternativas)

---

## 🔧 Como Funciona

### Tecnologias Utilizadas

1. **Windows API**: Para envio de input sem foco
2. **Screen Capture**: Captura de tela independente de foco
3. **Memory Reading**: Leitura direta da memória do jogo

```python
# Arquitetura do modo background
class BackgroundMode:
    def __init__(self):
        self.window_handle = self.find_game_window()
        self.input_system = BackgroundInput(self.window_handle)
        self.screen_capture = BackgroundCapture(self.window_handle)
        self.memory_reader = MemoryReader()
```

### Fluxo de Funcionamento

```mermaid
graph TD
    A[Captura Screenshot Background] --> B[Processa Imagem]
    B --> C[Detecta Elementos]
    C --> D[Toma Decisão]
    D --> E[Envia Input Background]
    E --> F[Verifica Resultado]
    F --> A
```

---

## ⚙️ Configuração

### Ativação Básica

```
Menu → Configurações → [8] Modo Background
├─ [1] Ativar/Desativar: ✅
├─ [2] Método de Input: Windows API
├─ [3] Método de Captura: BitBlt
├─ [4] Testar Funcionalidade
└─ [5] Configurações Avançadas
```

### Configuração por Arquivo

```json
{
    "background_mode": {
        "enabled": true,
        "input_method": "windows_api",
        "capture_method": "bitblt",
        "fallback_methods": ["gdi32", "directx"],
        "window_detection": {
            "by_title": "PokeAlliance",
            "by_class": null,
            "by_process": "client.exe"
        },
        "performance": {
            "capture_interval": 0.1,
            "input_delay": 0.05,
            "memory_priority": "normal"
        }
    }
}
```

### Configuração Programática

```python
from utils.background_mode import BackgroundManager

bg = BackgroundManager()

# Configurar automaticamente
if bg.setup_automatic():
    print("✅ Modo background configurado!")
    
# Configuração manual
bg.set_window_handle(hwnd)
bg.set_input_method('windows_api')
bg.enable()
```

---

## 🖱️ Sistema de Input Background

### Envio de Teclas

```python
import win32api
import win32con
import win32gui

class BackgroundInput:
    def __init__(self, window_handle):
        self.hwnd = window_handle
        
    def send_key(self, key_code, duration=0.05):
        """Envia tecla em background."""
        # Key down
        win32api.PostMessage(self.hwnd, win32con.WM_KEYDOWN, key_code, 0)
        time.sleep(duration)
        # Key up  
        win32api.PostMessage(self.hwnd, win32con.WM_KEYUP, key_code, 0)
        
    def send_text(self, text):
        """Envia texto em background."""
        for char in text:
            char_code = ord(char)
            win32api.PostMessage(self.hwnd, win32con.WM_CHAR, char_code, 0)
            time.sleep(0.01)
```

### Envio de Cliques

```python
def send_click(self, x, y, button='left'):
    """Envia clique em coordenadas específicas."""
    lParam = win32api.MAKELONG(x, y)
    
    if button == 'left':
        down_msg = win32con.WM_LBUTTONDOWN
        up_msg = win32con.WM_LBUTTONUP
        w_param = win32con.MK_LBUTTON
    elif button == 'right':
        down_msg = win32con.WM_RBUTTONDOWN
        up_msg = win32con.WM_RBUTTONUP
        w_param = win32con.MK_RBUTTON
        
    # Enviar clique
    win32api.PostMessage(self.hwnd, down_msg, w_param, lParam)
    time.sleep(0.05)
    win32api.PostMessage(self.hwnd, up_msg, 0, lParam)
```

---

## 📸 Captura de Tela Background

### Método BitBlt (Padrão)

```python
import win32gui
import win32ui
import win32con

class BackgroundCapture:
    def __init__(self, window_handle):
        self.hwnd = window_handle
        
    def capture_window(self):
        """Captura janela mesmo em background."""
        # Obter dimensões da janela
        left, top, right, bottom = win32gui.GetClientRect(self.hwnd)
        width = right - left
        height = bottom - top
        
        # Criar contextos de device
        hwndDC = win32gui.GetWindowDC(self.hwnd)
        mfcDC = win32ui.CreateDCFromHandle(hwndDC)
        saveDC = mfcDC.CreateCompatibleDC()
        
        # Criar bitmap
        saveBitMap = win32ui.CreateBitmap()
        saveBitMap.CreateCompatibleBitmap(mfcDC, width, height)
        saveDC.SelectObject(saveBitMap)
        
        # Copiar pixels
        saveDC.BitBlt((0, 0), (width, height), mfcDC, (0, 0), win32con.SRCCOPY)
        
        # Converter para numpy array
        bmpstr = saveBitMap.GetBitmapBits(True)
        img = np.frombuffer(bmpstr, dtype='uint8')
        img.shape = (height, width, 4)
        img = img[:, :, :3]  # Remove canal alpha
        
        # Cleanup
        win32gui.DeleteObject(saveBitMap.GetHandle())
        saveDC.DeleteDC()
        mfcDC.DeleteDC()
        win32gui.ReleaseDC(self.hwnd, hwndDC)
        
        return img
```

### Método DirectX (Avançado)

```python
import d3dshot

class DirectXCapture:
    def __init__(self):
        self.d = d3dshot.create(capture_output="numpy")
        
    def capture_region(self, region):
        """Captura região específica usando DirectX."""
        screenshot = self.d.screenshot(region=region)
        return cv2.cvtColor(screenshot, cv2.COLOR_RGBA2BGR)
```

---

## 🎯 Detecção de Janela

### Busca Automática

```python
def find_game_window():
    """Encontra janela do jogo automaticamente."""
    target_titles = [
        "PokeAlliance",
        "Pokemon Alliance", 
        "PokeTibia",
        "Tibia"
    ]
    
    target_processes = [
        "client.exe",
        "game.exe", 
        "tibia.exe"
    ]
    
    # Buscar por título
    for title in target_titles:
        hwnd = win32gui.FindWindow(None, title)
        if hwnd:
            return hwnd
            
    # Buscar por processo
    for process_name in target_processes:
        hwnd = find_window_by_process(process_name)
        if hwnd:
            return hwnd
            
    return None

def find_window_by_process(process_name):
    """Encontra janela pelo nome do processo."""
    import psutil
    
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'].lower() == process_name.lower():
            pid = proc.info['pid']
            
            def enum_handler(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    _, found_pid = win32process.GetWindowThreadProcessId(hwnd)
                    if found_pid == pid:
                        windows.append(hwnd)
                return True
                
            windows = []
            win32gui.EnumWindows(enum_handler, windows)
            
            if windows:
                return windows[0]
    return None
```

---

## ⚠️ Limitações

### Limitações Técnicas

1. **Jogos com AntiCheat**: Podem bloquear input sintético
2. **Jogos DirectX**: Podem não funcionar com captura BitBlt
3. **Jogos Fullscreen**: Captura pode falhar
4. **UAC/Permissões**: Requer execução como Admin

### Limitações de Performance

```python
# Comparação de performance
PERFORMANCE_METRICS = {
    "foreground_mode": {
        "cpu_usage": "5-10%",
        "response_time": "10-20ms",
        "accuracy": "99%"
    },
    "background_mode": {
        "cpu_usage": "15-25%", 
        "response_time": "50-100ms",
        "accuracy": "95%"
    }
}
```

### Contornos

```python
class BackgroundOptimizer:
    def __init__(self):
        self.capture_cache = {}
        self.last_capture_time = 0
        
    def optimized_capture(self):
        """Captura otimizada com cache."""
        now = time.time()
        
        # Usar cache se captura foi muito recente
        if now - self.last_capture_time < 0.1:
            return self.capture_cache.get('last_screenshot')
            
        # Nova captura
        screenshot = self.capture_window()
        self.capture_cache['last_screenshot'] = screenshot
        self.last_capture_time = now
        
        return screenshot
```

---

## 🚀 Otimização

### Captura Seletiva

```python
def capture_only_needed_regions():
    """Captura apenas regiões necessárias."""
    regions = {
        'hp_area': (100, 50, 150, 30),
        'battle_area': (200, 100, 400, 300),
        'chat_area': (10, 400, 300, 100)
    }
    
    screenshots = {}
    for name, region in regions.items():
        screenshots[name] = capture_region(region)
        
    return screenshots
```

### Threading Otimizado

```python
import threading
from queue import Queue

class BackgroundWorker:
    def __init__(self):
        self.capture_queue = Queue(maxsize=5)
        self.input_queue = Queue(maxsize=10)
        self.running = True
        
    def start_workers(self):
        # Worker de captura
        capture_thread = threading.Thread(target=self.capture_worker)
        capture_thread.daemon = True
        capture_thread.start()
        
        # Worker de input
        input_thread = threading.Thread(target=self.input_worker)
        input_thread.daemon = True
        input_thread.start()
        
    def capture_worker(self):
        """Worker dedicado para capturas."""
        while self.running:
            try:
                screenshot = self.capture_window()
                if not self.capture_queue.full():
                    self.capture_queue.put(screenshot)
            except:
                pass
            time.sleep(0.1)
            
    def input_worker(self):
        """Worker dedicado para input."""
        while self.running:
            try:
                if not self.input_queue.empty():
                    action = self.input_queue.get()
                    self.execute_action(action)
            except:
                pass
            time.sleep(0.01)
```

---

## 🐛 Troubleshooting

### Captura não funciona

1. **Verificar handle da janela**:
   ```python
   hwnd = find_game_window()
   if not hwnd:
       print("❌ Janela do jogo não encontrada")
   else:
       print(f"✅ Janela encontrada: {hwnd}")
   ```

2. **Testar diferentes métodos**:
   ```python
   methods = ['bitblt', 'gdi32', 'directx']
   for method in methods:
       try:
           screenshot = capture_with_method(method)
           print(f"✅ {method} funcionou!")
           break
       except:
           print(f"❌ {method} falhou")
   ```

### Input não funciona

1. **Verificar permissões**:
   ```python
   import ctypes
   if ctypes.windll.shell32.IsUserAnAdmin():
       print("✅ Executando como Admin")
   else:
       print("❌ Precisa executar como Admin")
   ```

2. **Testar envio direto**:
   ```python
   # Teste básico
   win32api.PostMessage(hwnd, win32con.WM_CHAR, ord('a'), 0)
   ```

### Performance ruim

1. **Reduzir frequência de captura**:
   ```python
   CAPTURE_INTERVAL = 0.2  # Era 0.1
   ```

2. **Usar captura regional**:
   ```python
   # Ao invés de captura completa
   hp_region = capture_region((100, 50, 150, 30))
   ```

---

## 🔄 Alternativas

### Modo Híbrido

```python
class HybridMode:
    def __init__(self):
        self.background_available = test_background_mode()
        self.foreground_fallback = True
        
    def execute_action(self, action):
        if self.background_available:
            try:
                return self.execute_background(action)
            except:
                if self.foreground_fallback:
                    return self.execute_foreground(action)
        else:
            return self.execute_foreground(action)
```

### Memory Reading como Alternativa

```python
# Para jogos onde background não funciona bem
class MemoryAlternative:
    def __init__(self):
        self.memory_reader = MemoryReader()
        
    def get_game_state(self):
        """Lê estado diretamente da memória."""
        return {
            'hp': self.memory_reader.read_hp(),
            'mana': self.memory_reader.read_mana(), 
            'position': self.memory_reader.read_position(),
            'target': self.memory_reader.read_target()
        }
```

---

## 💡 Dicas e Melhores Práticas

### Configuração Ideal

1. **Jogo em modo janela**: Nunca fullscreen
2. **Posição fixa**: Não mover a janela
3. **Configurações gráficas estáveis**: Evite mudanças
4. **Execução como Admin**: Sempre necessário

### Monitoramento

```python
def monitor_background_performance():
    """Monitora performance do modo background."""
    metrics = {
        'capture_success_rate': 0,
        'input_success_rate': 0,
        'average_response_time': 0,
        'errors_per_minute': 0
    }
    
    # Coleta métricas...
    return metrics
```

### Fallback Automático

```python
class SmartBackgroundMode:
    def __init__(self):
        self.failure_count = 0
        self.max_failures = 5
        
    def execute_with_fallback(self, action):
        try:
            result = self.execute_background(action)
            self.failure_count = 0  # Reset on success
            return result
        except Exception as e:
            self.failure_count += 1
            
            if self.failure_count >= self.max_failures:
                print("⚠️ Muitas falhas, alternando para foreground")
                self.switch_to_foreground()
                
            raise e
```

---

## 🔗 Recursos Relacionados

- [Configuração de Hotkeys](HOTKEY_CONFIGURATION.md)
- [Sistema de Batalha](BATTLE_SYSTEM.md)
- [Troubleshooting Geral](TROUBLESHOOTING.md)
- [Configurações de Performance](PERFORMANCE_TUNING.md)

---

🖥️ **Nota Importante**: O modo background é uma funcionalidade avançada. Teste sempre em ambiente seguro antes de usar em situações importantes!