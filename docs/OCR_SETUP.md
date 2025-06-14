# 🔤 Guia de Configuração OCR - Tesseract

Este guia detalha a configuração completa do sistema OCR (Optical Character Recognition) usado para leitura de HP/Mana e outros textos no jogo.

## 📋 Índice

- [Instalação do Tesseract](#instalação-do-tesseract)
- [Configuração do Sistema](#configuração-do-sistema)
- [Otimização de Leitura](#otimização-de-leitura)
- [Configurações Avançadas](#configurações-avançadas)
- [Troubleshooting OCR](#troubleshooting-ocr)
- [Performance](#performance)

---

## 🛠️ Instalação do Tesseract

### Windows (64-bit)

1. **Download do Instalador**:
   - Acesse: https://github.com/UB-Mannheim/tesseract/wiki
   - Baixe a versão mais recente (tesseract-ocr-w64-setup-v5.3.3.exe)

2. **Instalação**:
   ```
   1. Execute o instalador como Administrador
   2. Escolha idioma: English
   3. Caminho padrão: C:\Program Files\Tesseract-OCR\
   4. Componentes: Marque "Additional language data" se necessário
   5. Conclua a instalação
   ```

3. **Verificar Instalação**:
   ```bash
   # No CMD ou PowerShell
   "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
   
   # Deve mostrar:
   tesseract v5.3.3
   ```

### Configuração de PATH (Opcional)

Para usar tesseract globalmente:

1. **Windows + R** → `sysdm.cpl`
2. **Avançado** → **Variáveis de Ambiente**
3. Em **Path**, adicione: `C:\Program Files\Tesseract-OCR\`
4. **OK** e reinicie o terminal

---

## ⚙️ Configuração do Sistema

### 1. Configuração Automática

O bot tenta detectar automaticamente:

```python
# heal/tesseract_setup.py
def find_tesseract():
    """Busca automática do Tesseract."""
    possible_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\tesseract\tesseract.exe",
        # Adicione outros caminhos se necessário
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            return path
```

### 2. Configuração Manual

Se a detecção falhar:

```python
# config/heal_config.json
{
    "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
    "ocr_settings": {
        "language": "eng",
        "timeout": 2.0
    }
}
```

### 3. Teste de Configuração

```python
# Via menu do bot
Menu → Sistema de Heal → Testar OCR → Verificar Tesseract

# Ou via código
from heal.tesseract_setup import test_tesseract
if test_tesseract():
    print("✅ Tesseract configurado corretamente!")
```

---

## 🎯 Otimização de Leitura

### Configurações OCR por Tipo de Texto

#### Para HP/Mana (Números)
```python
OCR_CONFIG_HP = {
    "config": "--psm 7 -c tessedit_char_whitelist=0123456789/",
    "lang": "eng",
    "timeout": 1.0
}
```

#### Para Chat (Texto Geral)
```python
OCR_CONFIG_CHAT = {
    "config": "--psm 6",
    "lang": "por+eng",  # Português + Inglês
    "timeout": 2.0
}
```

#### Para Nomes (Texto Curto)
```python
OCR_CONFIG_NAMES = {
    "config": "--psm 8 --oem 1",
    "lang": "eng",
    "timeout": 1.5
}
```

### PSM (Page Segmentation Modes)

```
--psm 6  = Bloco uniforme de texto
--psm 7  = Linha única de texto
--psm 8  = Palavra única
--psm 11 = Texto esparso (procura o máximo possível)
--psm 13 = Linha única, tratando como raw
```

### OEM (OCR Engine Modes)

```
--oem 0 = Legacy engine apenas
--oem 1 = Neural nets LSTM apenas
--oem 2 = Legacy + LSTM
--oem 3 = Padrão (automático)
```

---

## 🔧 Configurações Avançadas

### 1. Whitelist de Caracteres

Limitar caracteres melhora precisão:

```python
# Apenas números
"-c tessedit_char_whitelist=0123456789"

# Números com separadores
"-c tessedit_char_whitelist=0123456789/,"

# Letras maiúsculas
"-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ"
```

### 2. Processamento de Imagem

```python
def optimize_for_ocr(image):
    """Otimiza imagem para OCR."""
    # 1. Escala de cinza
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # 2. Redimensionar (OCR funciona melhor com imagens maiores)
    scale_factor = 3
    width = int(gray.shape[1] * scale_factor)
    height = int(gray.shape[0] * scale_factor)
    resized = cv2.resize(gray, (width, height), interpolation=cv2.INTER_CUBIC)
    
    # 3. Binarização (preto e branco)
    _, binary = cv2.threshold(resized, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # 4. Remover ruído
    denoised = cv2.medianBlur(binary, 3)
    
    # 5. Dilatar texto (tornar mais grosso)
    kernel = np.ones((2,2), np.uint8)
    dilated = cv2.dilate(denoised, kernel, iterations=1)
    
    return dilated
```

### 3. Múltiplas Tentativas

```python
class SmartOCR:
    """OCR com múltiplas estratégias."""
    
    def read_with_fallback(self, image):
        strategies = [
            self.direct_read,
            self.read_with_preprocessing,
            self.read_with_inversion,
            self.read_with_multiple_configs
        ]
        
        for strategy in strategies:
            result = strategy(image)
            if self.validate_result(result):
                return result
                
        return None
```

### 4. Configurações por Jogo

```python
# Configurações específicas para diferentes jogos
GAME_CONFIGS = {
    "poketibia_dark": {
        "threshold": 150,
        "invert": True,
        "scale": 3
    },
    "poketibia_light": {
        "threshold": 100,
        "invert": False,
        "scale": 2
    }
}
```

---

## 🔍 Troubleshooting OCR

### Problema: "TesseractNotFoundError"

**Soluções**:
1. Verifique instalação:
   ```bash
   where tesseract
   ```

2. Configure caminho manualmente:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

3. Reinstale Tesseract com permissões de admin

### Problema: Leitura Incorreta/Imprecisa

**Diagnóstico**:
```python
# Salvar imagem para análise
def debug_ocr(image_path):
    img = cv2.imread(image_path)
    
    # Testar diferentes processamentos
    results = {}
    
    # Original
    results['original'] = pytesseract.image_to_string(img)
    
    # Com threshold
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    results['threshold'] = pytesseract.image_to_string(thresh)
    
    # Invertido
    inverted = cv2.bitwise_not(thresh)
    results['inverted'] = pytesseract.image_to_string(inverted)
    
    return results
```

**Soluções**:

1. **Ajustar Região**:
   - Inclua apenas texto, sem bordas
   - Evite sombras e gradientes

2. **Melhorar Contraste**:
   ```python
   # Aumentar contraste
   enhanced = cv2.convertScaleAbs(image, alpha=2.0, beta=50)
   ```

3. **Usar Configuração Específica**:
   ```python
   custom_config = r'--psm 7 --oem 3 -c tessedit_char_blacklist=|l'
   text = pytesseract.image_to_string(image, config=custom_config)
   ```

### Problema: OCR Muito Lento

**Otimizações**:

1. **Reduzir Região**:
   ```python
   # Região menor = processamento mais rápido
   hp_region = (x, y, 60, 20)  # Apenas números do HP
   ```

2. **Cache de Configurações**:
   ```python
   # Evitar recarregar configs
   class OCRCache:
       def __init__(self):
           self._config_cache = {}
           
       def get_config(self, config_name):
           if config_name not in self._config_cache:
               self._config_cache[config_name] = load_config(config_name)
           return self._config_cache[config_name]
   ```

3. **Processamento Assíncrono**:
   ```python
   import asyncio
   
   async def async_ocr(image):
       loop = asyncio.get_event_loop()
       return await loop.run_in_executor(None, pytesseract.image_to_string, image)
   ```

---

## 📊 Performance

### Benchmarks

```python
def benchmark_ocr_configs():
    """Testa performance de diferentes configurações."""
    import time
    
    configs = [
        ("PSM 7", "--psm 7"),
        ("PSM 8", "--psm 8"),
        ("PSM 7 + Whitelist", "--psm 7 -c tessedit_char_whitelist=0123456789"),
        ("OEM 1", "--psm 7 --oem 1"),
    ]
    
    results = []
    test_image = capture_hp_region()
    
    for name, config in configs:
        start = time.time()
        text = pytesseract.image_to_string(test_image, config=config)
        elapsed = time.time() - start
        
        results.append({
            'config': name,
            'time': elapsed,
            'result': text.strip()
        })
    
    return results
```

### Métricas Típicas

| Configuração | Tempo | Precisão |
|--------------|-------|----------|
| PSM 7 Básico | 0.15s | 85% |
| PSM 7 + Whitelist | 0.12s | 95% |
| Com Preprocessing | 0.25s | 98% |
| Multi-Config | 0.40s | 99% |

### Recomendações

1. **Para HP/Mana**: Use whitelist + PSM 7
2. **Para Chat**: PSM 6 sem whitelist
3. **Para Nomes**: PSM 8 com preprocessing
4. **Geral**: Balance entre velocidade e precisão

---

## 🎨 Interface de Teste

### Ferramenta de Debug Visual

```python
class OCRDebugger:
    """Interface para testar configurações OCR."""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("OCR Debugger")
        
    def test_region(self, x, y, width, height):
        # Captura região
        screenshot = capture_region(x, y, width, height)
        
        # Mostra imagem original
        self.show_image(screenshot, "Original")
        
        # Testa processamentos
        processed = self.preprocess(screenshot)
        self.show_image(processed, "Processado")
        
        # Mostra resultado OCR
        text = pytesseract.image_to_string(processed)
        self.show_result(text)
```

---

## 🔗 Recursos Adicionais

- [Documentação Tesseract](https://tesseract-ocr.github.io/tessdoc/)
- [Configuração de Thresholds](HEAL_THRESHOLDS.md)
- [Sistema de Heal](HEAL_SYSTEM.md)
- [Troubleshooting Geral](TROUBLESHOOTING.md)

---

## 💡 Dicas Finais

1. **Sempre teste** diferentes configurações para seu jogo específico
2. **Salve screenshots** de debug para análise
3. **Monitore performance** - OCR não deve atrasar o bot
4. **Considere alternativas** como memory reading para jogos compatíveis
5. **Mantenha regiões pequenas** e focadas apenas no texto necessário

---

✨ Com a configuração correta, o OCR pode alcançar 99% de precisão na leitura de HP/Mana!