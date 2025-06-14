# 🏥 Sistema de Heal Automático - Documentação Completa

O Sistema de Heal é responsável por monitorar e gerenciar automaticamente a vida (HP) e mana do personagem, executando ações de cura quando necessário.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Componentes](#componentes)
- [Configuração](#configuração)
- [Uso](#uso)
- [Integração](#integração)
- [Customização](#customização)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

### Funcionalidades Principais

- **Monitoramento em Tempo Real**: Leitura contínua de HP/Mana via OCR
- **Healing Automático**: Execução de hotkeys quando thresholds são atingidos
- **Multi-Threading**: Opera em thread separada sem bloquear o jogo
- **Integração Completa**: Funciona com sistemas de movimento e batalha
- **Debug Visual**: Sistema completo de debug com screenshots

### Como Funciona

```mermaid
graph TD
    A[Monitor HP/Mana] --> B{Abaixo do Threshold?}
    B -->|Sim| C[Pausar Outras Ações]
    C --> D[Executar Healing]
    D --> E[Verificar Sucesso]
    E --> F[Retomar Ações]
    B -->|Não| A
```

---

## 🏗️ Arquitetura

### Estrutura de Arquivos

```
heal/
├── __init__.py
├── heal_system.py         # Sistema principal
├── ocr_reader.py          # Leitura OCR
├── hp_region_selector.py  # Seletor visual de região
├── tesseract_setup.py     # Configuração Tesseract
└── tests/                 # Testes unitários
```

### Classes Principais

#### HealSystem
```python
class HealSystem:
    """Sistema principal de heal automático."""
    
    def __init__(self):
        self.ocr_reader = OCRReader()
        self.hp_threshold = 50
        self.mana_threshold = 30
        self.monitoring = False
        self._monitor_thread = None
```

#### OCRReader
```python
class OCRReader:
    """Leitor OCR para HP/Mana."""
    
    def __init__(self):
        self.tesseract_cmd = self._find_tesseract()
        self.configs = self._load_ocr_configs()
```

---

## 🔧 Componentes

### 1. Sistema de Monitoramento

O monitoramento funciona em loop contínuo:

```python
def _monitor_loop(self):
    """Loop principal de monitoramento."""
    while self.monitoring:
        try:
            # Captura screenshot da região
            screenshot = self._capture_hp_region()
            
            # Lê valores via OCR
            hp_current, hp_max = self.ocr_reader.read_hp(screenshot)
            
            # Calcula porcentagem
            hp_percent = (hp_current / hp_max) * 100
            
            # Verifica threshold
            if hp_percent < self.hp_threshold:
                self._execute_heal()
                
        except Exception as e:
            self.logger.error(f"Erro no monitoramento: {e}")
            
        time.sleep(self.scan_interval)
```

### 2. OCR Multi-Config

Sistema usa múltiplas configurações para melhor precisão:

```python
OCR_CONFIGS = [
    # Config 0: Básica
    "--psm 7 -c tessedit_char_whitelist=0123456789/",
    
    # Config 1: Com preprocessing
    "--psm 8 --oem 3",
    
    # Config 2: Para números pequenos
    "--psm 13 --oem 1",
    
    # Config 3: Alta precisão
    "--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789/"
]
```

### 3. Processamento de Imagem

Aplica filtros para melhorar leitura:

```python
def preprocess_image(image):
    """Aplica processamento para melhorar OCR."""
    # Converter para escala de cinza
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Aplicar threshold
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Remover ruído
    denoised = cv2.medianBlur(thresh, 3)
    
    # Aumentar contraste
    enhanced = cv2.convertScaleAbs(denoised, alpha=2.0, beta=0)
    
    return enhanced
```

---

## ⚙️ Configuração

### 1. Instalação do Tesseract

```bash
# Windows - Download e instale:
https://github.com/UB-Mannheim/tesseract/wiki

# Adicionar ao PATH ou configurar caminho:
C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 2. Configuração Inicial

```python
# config/heal_config.json
{
    "hp_region": {
        "x": 100,
        "y": 50,
        "width": 80,
        "height": 20
    },
    "mana_region": {
        "x": 100,
        "y": 75,
        "width": 80,
        "height": 20
    },
    "thresholds": {
        "hp_percent": 50,
        "mana_percent": 30
    },
    "hotkeys": {
        "heal_hp": "F1",
        "heal_mana": "F2"
    },
    "timings": {
        "scan_interval": 0.5,
        "heal_delay": 0.2,
        "post_heal_delay": 1.0
    }
}
```

### 3. Seleção Visual de Região

```python
def select_hp_region():
    """Interface visual para selecionar região do HP."""
    selector = HPRegionSelector()
    region = selector.select_region()
    
    # Salva configuração
    config['hp_region'] = {
        'x': region[0],
        'y': region[1],
        'width': region[2],
        'height': region[3]
    }
```

---

## 🎮 Uso

### Inicialização Básica

```python
from heal.heal_system import HealSystem

# Criar instância
heal = HealSystem()

# Configurar thresholds
heal.set_hp_threshold(60)  # Heal quando HP < 60%
heal.set_mana_threshold(40)  # Heal quando Mana < 40%

# Configurar hotkeys
heal.set_heal_key('hp', 'F1')
heal.set_heal_key('mana', 'F2')

# Iniciar monitoramento
heal.start_monitoring()
```

### Via Menu do Bot

```
Menu Principal → [7] Sistema de Heal
├─ [1] Configurar Região HP/Mana
├─ [2] Testar Leitura OCR
├─ [3] Configurar Thresholds
├─ [4] Configurar Teclas
├─ [5] Testar Sistema Completo
└─ [6] Ativar Monitoramento
```

---

## 🔄 Integração

### Com Sistema de Movimento

```python
class PlaybackController:
    def __init__(self):
        self.heal_system = HealSystem()
        
    def execute_path(self, path):
        # Inicia heal monitoring
        if self.heal_enabled:
            self.heal_system.start_monitoring()
            
        # Executa caminho
        for waypoint in path:
            # Heal system pausa movimento se necessário
            if self.heal_system.is_healing:
                self.wait_for_heal()
                
            self.move_to(waypoint)
```

### Com Sistema de Batalha

```python
class BattleSystem:
    def __init__(self):
        self.heal_system = HealSystem()
        
    def handle_battle(self):
        # Prioridade para heal durante batalha
        self.heal_system.set_priority('high')
        
        # Sistema de heal tem precedência
        if self.heal_system.needs_healing():
            return  # Deixa heal agir primeiro
```

### Eventos e Callbacks

```python
# Registrar callbacks
heal.on_heal_start = lambda: print("Iniciando heal...")
heal.on_heal_complete = lambda: print("Heal completo!")
heal.on_critical_hp = lambda hp: alert(f"HP CRÍTICO: {hp}!")

# Eventos disponíveis
- on_heal_start
- on_heal_complete  
- on_critical_hp
- on_ocr_error
- on_threshold_change
```

---

## 🎨 Customização

### OCR Customizado

```python
def custom_ocr_processor(image):
    """Processador customizado para OCR."""
    # Seu processamento aqui
    processed = your_custom_processing(image)
    
    # Use com o sistema
    heal.ocr_reader.add_processor(custom_ocr_processor)
```

### Estratégias de Heal

```python
class SmartHealStrategy:
    """Estratégia inteligente de heal."""
    
    def should_heal(self, hp_percent, mana_percent, context):
        # Lógica customizada
        if context.in_battle and hp_percent < 70:
            return True
        if context.in_safe_zone and hp_percent < 40:
            return True
        return False

# Aplicar estratégia
heal.set_strategy(SmartHealStrategy())
```

### Múltiplos Tipos de Heal

```python
# Configurar diferentes tipos
heal.add_heal_type('potion', {
    'key': 'F1',
    'cooldown': 1.0,
    'hp_gain': 100
})

heal.add_heal_type('spell', {
    'key': 'F3', 
    'mana_cost': 50,
    'cooldown': 2.0,
    'hp_gain': 200
})
```

---

## 🔍 Debugging

### Modo Debug

```python
# Ativar modo debug
heal.set_debug(True)

# Salva screenshots de cada leitura
heal.enable_screenshot_debug('heal/debug/')

# Log detalhado
heal.set_log_level('DEBUG')
```

### Análise de Falhas

```python
# Analisar última falha
failure = heal.get_last_failure()
print(f"Tipo: {failure.type}")
print(f"Imagem: {failure.screenshot_path}")
print(f"OCR Output: {failure.ocr_output}")
```

### Teste Manual

```python
# Testar leitura única
hp, mana = heal.read_current_stats()
print(f"HP: {hp}, Mana: {mana}")

# Testar heal manual
heal.execute_heal_action('hp')
```

---

## ❗ Troubleshooting

### OCR não lê corretamente

1. **Verificar Região**:
   ```python
   # Mostrar região atual
   heal.show_current_region()
   
   # Reconfigurar
   heal.reconfigure_region()
   ```

2. **Testar Configurações OCR**:
   ```python
   # Testar todas as configs
   results = heal.test_all_ocr_configs()
   best_config = results.get_best()
   heal.set_ocr_config(best_config)
   ```

3. **Ajustar Preprocessamento**:
   ```python
   # Desabilitar/modificar
   heal.ocr_reader.disable_preprocessing()
   # ou
   heal.ocr_reader.set_threshold(200)
   ```

### Heal não ativa

1. **Verificar Permissões**:
   - Execute como Administrador
   - Verifique se hotkeys não conflitam

2. **Testar Manualmente**:
   ```python
   # Forçar heal
   heal.force_heal('hp')
   ```

3. **Verificar Delays**:
   ```python
   # Aumentar delays
   heal.set_timing('heal_delay', 0.5)
   heal.set_timing('post_heal_delay', 2.0)
   ```

### Performance

1. **Reduzir Frequência**:
   ```python
   heal.set_scan_interval(1.0)  # 1 segundo
   ```

2. **Otimizar Região**:
   - Região menor = processamento mais rápido
   - Evite incluir elementos desnecessários

3. **Cache de Leituras**:
   ```python
   heal.enable_reading_cache(size=10)
   ```

---

## 📊 Métricas e Analytics

O sistema coleta métricas automáticas:

```python
stats = heal.get_statistics()
print(f"Total Heals: {stats.total_heals}")
print(f"HP Heals: {stats.hp_heals}")
print(f"Mana Heals: {stats.mana_heals}")
print(f"Tempo Ativo: {stats.uptime}")
print(f"Taxa de Sucesso: {stats.success_rate}%")
```

---

## 🔗 Recursos Relacionados

- [Configuração de OCR](OCR_SETUP.md)
- [Configuração de Thresholds](HEAL_THRESHOLDS.md)
- [Integração com Batalha](BATTLE_MOVEMENT_INTEGRATION.md)
- [Troubleshooting Geral](TROUBLESHOOTING.md)

---

💡 **Dica**: Para melhor performance, configure a região do HP o mais precisa possível, incluindo apenas os números!