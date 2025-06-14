# 🎯 Guia de Captura de Templates

Sistema avançado de captura drag-and-slide para detecção visual de Pokémon e outros elementos do jogo.

## 📋 Índice

- [Conceitos Básicos](#conceitos-básicos)
- [Sistema Drag-and-Slide](#sistema-drag-and-slide)
- [Tipos de Templates](#tipos-de-templates)
- [Captura Avançada](#captura-avançada)
- [Otimização](#otimização)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Conceitos Básicos

### O que são Templates?

Templates são imagens de referência usadas para detectar elementos específicos na tela:

```python
# Estrutura de um template
{
    "name": "ponyta",
    "image_path": "battle/templates/ponyta.png",
    "scales": [0.8, 0.9, 1.0, 1.1, 1.2],
    "threshold": 0.85,
    "metadata": {
        "pokemon_type": "fire",
        "difficulty": "easy",
        "hp_range": "100-150"
    }
}
```

### Como Funcionam

1. **Captura**: Sistema captura região selecionada
2. **Armazenamento**: Salva template em múltiplas escalas
3. **Detecção**: Compara com screenshot atual usando OpenCV
4. **Match**: Retorna coordenadas se similaridade > threshold

---

## 🖱️ Sistema Drag-and-Slide

### Interface Visual

```python
class TemplateCaptureUI:
    """Interface drag-and-drop para captura."""
    
    def __init__(self):
        self.selecting = False
        self.start_pos = None
        self.current_pos = None
        
    def on_mouse_down(self, event):
        self.selecting = True
        self.start_pos = (event.x, event.y)
        
    def on_mouse_move(self, event):
        if self.selecting:
            self.current_pos = (event.x, event.y)
            self.draw_selection_box()
            
    def on_mouse_up(self, event):
        if self.selecting:
            region = self.calculate_region()
            self.capture_template(region)
            self.selecting = False
```

### Uso via Menu

```
Menu → Sistema de Batalha → [1] Capturar Templates
├─ [1] Novo Template
├─ [2] Template de Pokémon
├─ [3] Template de Item
├─ [4] Template de UI
└─ [5] Visualizar Existentes
```

### Processo Passo-a-Passo

1. **Preparar Tela**:
   ```
   - Encontre o Pokémon/elemento na tela
   - Certifique-se que está bem visível
   - Evite sobreposições
   ```

2. **Iniciar Captura**:
   ```
   - Clique em "Novo Template"
   - Cursor vira cruz de seleção
   ```

3. **Selecionar Região**:
   ```
   - Clique e arraste sobre o elemento
   - Box de seleção aparece em tempo real
   - Ajuste para incluir apenas o necessário
   ```

4. **Finalizar**:
   ```
   - Solte o mouse
   - Dê nome ao template
   - Configure threshold (opcional)
   ```

---

## 🎮 Tipos de Templates

### 1. Templates de Pokémon

```python
# Exemplo: Capturar Ponyta
pokemon_template = {
    "name": "ponyta",
    "type": "pokemon",
    "capture_settings": {
        "include_hp_bar": False,
        "include_name": False,
        "crop_to_sprite": True
    },
    "detection_settings": {
        "threshold": 0.8,
        "scales": [0.8, 0.9, 1.0, 1.1, 1.2],
        "region": "battle_area"
    }
}
```

### 2. Templates de Interface

```python
# Exemplo: Botão de heal
ui_template = {
    "name": "heal_button",
    "type": "ui_element",
    "capture_settings": {
        "include_text": True,
        "preserve_colors": True
    },
    "detection_settings": {
        "threshold": 0.95,  # UI precisa maior precisão
        "scales": [1.0],     # UI não varia tamanho
        "region": "interface"
    }
}
```

### 3. Templates de Itens

```python
# Exemplo: Item de verificação GM
item_template = {
    "name": "gm_verification_item",
    "type": "item",
    "capture_settings": {
        "include_quantity": False,
        "crop_to_icon": True
    },
    "detection_settings": {
        "threshold": 0.9,
        "scales": [0.9, 1.0, 1.1],
        "region": "backpack"
    }
}
```

---

## 🎨 Captura Avançada

### 1. Captura com Preprocessamento

```python
class AdvancedCapture:
    def capture_with_enhancement(self, region):
        # Captura original
        screenshot = capture_region(region)
        
        # Aplicar melhorias
        enhanced = self.enhance_image(screenshot)
        
        # Salvar original e versão melhorada
        self.save_template(screenshot, "original")
        self.save_template(enhanced, "enhanced")
        
    def enhance_image(self, image):
        # Aumentar contraste
        enhanced = cv2.convertScaleAbs(image, alpha=1.5, beta=0)
        
        # Reduzir ruído
        denoised = cv2.fastNlMeansDenoisingColored(enhanced)
        
        # Sharpening
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(denoised, -1, kernel)
        
        return sharpened
```

### 2. Captura Multi-Estado

```python
def capture_pokemon_states(pokemon_name):
    """Captura Pokémon em diferentes estados."""
    states = ['normal', 'attacking', 'defending', 'low_hp']
    templates = {}
    
    for state in states:
        print(f"Posicione {pokemon_name} em estado: {state}")
        input("Pressione Enter quando pronto...")
        
        region = select_region_interactive()
        template = capture_template(region)
        templates[f"{pokemon_name}_{state}"] = template
        
    return templates
```

### 3. Captura com Validação

```python
class ValidatedCapture:
    def capture_and_validate(self, region):
        # Capturar template
        template = self.capture_region(region)
        
        # Validar imediatamente
        validation_result = self.validate_template(template)
        
        if validation_result['score'] < 0.7:
            print("⚠️ Template pode não ser confiável:")
            print(f"   Qualidade: {validation_result['score']:.2f}")
            print(f"   Problemas: {validation_result['issues']}")
            
            if input("Recapturar? (s/n): ").lower() == 's':
                return self.capture_and_validate(region)
        
        return template
    
    def validate_template(self, template):
        issues = []
        score = 1.0
        
        # Verificar tamanho mínimo
        if template.shape[0] < 20 or template.shape[1] < 20:
            issues.append("Template muito pequeno")
            score -= 0.3
            
        # Verificar contraste
        gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
        if cv2.Laplacian(gray, cv2.CV_64F).var() < 100:
            issues.append("Baixo contraste")
            score -= 0.2
            
        # Verificar se não é muito uniforme
        unique_colors = len(np.unique(template.reshape(-1, 3), axis=0))
        if unique_colors < 10:
            issues.append("Poucas variações de cor")
            score -= 0.2
            
        return {'score': score, 'issues': issues}
```

---

## ⚡ Otimização

### 1. Geração de Escalas Automática

```python
def generate_smart_scales(base_template):
    """Gera escalas baseado no conteúdo do template."""
    height, width = base_template.shape[:2]
    
    # Templates pequenos precisam de mais escalas
    if width < 50 or height < 50:
        return [0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3]
    # Templates médios
    elif width < 100 or height < 100:
        return [0.8, 0.9, 1.0, 1.1, 1.2]
    # Templates grandes
    else:
        return [0.9, 1.0, 1.1]
```

### 2. Otimização de Threshold

```python
class ThresholdOptimizer:
    def find_optimal_threshold(self, template, test_screenshots):
        """Encontra threshold ótimo para o template."""
        thresholds = np.arange(0.5, 1.0, 0.05)
        results = []
        
        for threshold in thresholds:
            true_positives = 0
            false_positives = 0
            
            for screenshot, expected_matches in test_screenshots:
                matches = self.detect_template(screenshot, template, threshold)
                
                if len(matches) == expected_matches:
                    true_positives += 1
                else:
                    false_positives += 1
            
            accuracy = true_positives / len(test_screenshots)
            results.append((threshold, accuracy))
        
        # Retorna threshold com melhor precisão
        best_threshold = max(results, key=lambda x: x[1])
        return best_threshold[0]
```

### 3. Cache de Templates

```python
class TemplateCache:
    def __init__(self, max_size=50):
        self.cache = {}
        self.max_size = max_size
        self.usage_count = {}
        
    def get_template(self, template_name):
        if template_name in self.cache:
            self.usage_count[template_name] += 1
            return self.cache[template_name]
        
        # Carregar template
        template = self.load_template_from_disk(template_name)
        
        # Adicionar ao cache
        if len(self.cache) >= self.max_size:
            self.evict_least_used()
            
        self.cache[template_name] = template
        self.usage_count[template_name] = 1
        
        return template
```

---

## 🔧 Configurações Avançadas

### Templates Customizados

```json
{
    "custom_templates": {
        "pokemon_with_effects": {
            "base_template": "ponyta.png",
            "variations": [
                "ponyta_poisoned.png",
                "ponyta_paralyzed.png"
            ],
            "threshold": 0.75,
            "priority": "high"
        }
    }
}
```

### ROI (Region of Interest)

```python
# Definir áreas específicas para busca
DETECTION_REGIONS = {
    "battle_area": (200, 100, 600, 400),
    "inventory": (800, 200, 200, 300),
    "chat_area": (10, 400, 300, 200),
    "minimap": (900, 10, 100, 100)
}

def detect_in_region(template, region_name):
    region = DETECTION_REGIONS[region_name]
    screenshot = capture_region(region)
    return template_match(screenshot, template)
```

---

## 🐛 Troubleshooting

### Template não detecta

1. **Verificar qualidade**:
   ```python
   # Analisar template
   analyzer = TemplateAnalyzer()
   report = analyzer.analyze("ponyta.png")
   print(f"Qualidade: {report.quality_score}")
   print(f"Problemas: {report.issues}")
   ```

2. **Testar thresholds**:
   ```python
   # Testar diferentes thresholds
   for threshold in [0.6, 0.7, 0.8, 0.9]:
       matches = detect_template(screenshot, template, threshold)
       print(f"Threshold {threshold}: {len(matches)} matches")
   ```

3. **Verificar escalas**:
   ```python
   # Testar com escalas específicas
   for scale in [0.8, 1.0, 1.2]:
       scaled_template = resize_template(template, scale)
       matches = detect_template(screenshot, scaled_template)
       print(f"Escala {scale}: {len(matches)} matches")
   ```

### Muitos falsos positivos

1. **Aumentar threshold**:
   ```python
   template_config["threshold"] = 0.9  # Era 0.8
   ```

2. **Refinar template**:
   ```python
   # Recapturar com região mais específica
   refined_template = capture_refined_region(original_region)
   ```

3. **Usar mask**:
   ```python
   # Ignorar partes variáveis do template
   mask = create_mask_for_template(template)
   matches = detect_with_mask(screenshot, template, mask)
   ```

---

## 💡 Dicas e Melhores Práticas

### Captura Eficiente

1. **Iluminação consistente**: Capture sempre na mesma configuração gráfica
2. **Região mínima**: Inclua apenas o essencial
3. **Estados múltiplos**: Capture em diferentes situações se necessário
4. **Validação imediata**: Teste o template logo após capturar

### Organização

```
battle/templates/
├── pokemon/
│   ├── ponyta/
│   │   ├── ponyta.png
│   │   ├── ponyta_scale_0.8.png
│   │   ├── ponyta_scale_1.2.png
│   │   └── metadata.json
│   └── xatu/
├── items/
└── ui/
```

### Backup

```python
def backup_templates():
    """Backup automático de templates."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"templates_backup_{timestamp}"
    shutil.copytree("battle/templates", backup_dir)
```

---

## 🔗 Recursos Relacionados

- [Sistema de Batalha](BATTLE_SYSTEM.md)
- [Configuração de Hotkeys](HOTKEY_CONFIGURATION.md)
- [Integração com Movimento](BATTLE_MOVEMENT_INTEGRATION.md)
- [Debug Avançado](DEBUG_GUIDE.md)

---

🎯 **Dica Final**: Templates de qualidade são a base de um sistema de detecção confiável. Invista tempo na captura correta!