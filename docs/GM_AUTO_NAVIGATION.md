# 🧭 Sistema de Navegação Automática GM

Sistema avançado de clique automático e navegação em itens/elementos detectados pelo sistema de GM Detection.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Detecção de Elementos](#detecção-de-elementos)
- [Clique Automático](#clique-automático)
- [Navegação Inteligente](#navegação-inteligente)
- [Configuração](#configuração)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

### Funcionalidades

- **Detecção automática** de setas e itens GM
- **Clique preciso** no centro dos elementos
- **Navegação sequencial** entre múltiplos itens
- **Validação de ações** após cliques
- **Fallback automático** em caso de falhas

### Como Funciona

```python
# Fluxo básico de navegação
1. Detectar elementos GM na tela
2. Calcular centro dos elementos
3. Executar clique automático
4. Validar ação realizada
5. Repetir se necessário
```

---

## 🔍 Detecção de Elementos

### Templates de Navegação

```python
# Estrutura de templates GM
GM_TEMPLATES = {
    "verification_arrow": {
        "path": "gm_detection_v2/templates/verification/gm_summon_arrow.png",
        "type": "navigation",
        "priority": "high",
        "click_offset": (0, 0)  # Centro
    },
    "verification_item": {
        "path": "gm_detection_v2/templates/verification/verification_item.png", 
        "type": "item",
        "priority": "critical",
        "click_offset": (0, 0)
    }
}
```

### Detector de Navegação

```python
class NavigationDetector:
    def __init__(self):
        self.template_service = TemplateMatchingService()
        self.templates = self.load_navigation_templates()
        
    def detect_clickable_elements(self, screenshot):
        """Detecta elementos clicáveis na tela."""
        elements = []
        
        for template_name, template_data in self.templates.items():
            matches = self.template_service.match_template(
                screenshot, 
                template_data['path'],
                threshold=0.8
            )
            
            for match in matches:
                element = {
                    'name': template_name,
                    'type': template_data['type'],
                    'priority': template_data['priority'],
                    'bbox': match['bbox'],
                    'center': self.calculate_center(match['bbox']),
                    'confidence': match['confidence']
                }
                elements.append(element)
                
        return self.sort_by_priority(elements)
    
    def calculate_center(self, bbox):
        """Calcula centro preciso do elemento."""
        x, y, w, h = bbox
        center_x = x + w // 2
        center_y = y + h // 2
        return (center_x, center_y)
```

---

## 🖱️ Clique Automático

### Sistema de Clique Preciso

```python
class AutoClicker:
    def __init__(self):
        self.screen_capture = ScreenCaptureService()
        self.click_validation = ClickValidator()
        
    def click_element(self, element, validation=True):
        """Executa clique automático em elemento."""
        center_x, center_y = element['center']
        
        # Log da ação
        self.logger.info(f"Clicando em {element['name']} em ({center_x}, {center_y})")
        
        # Capturar estado antes do clique
        screenshot_before = None
        if validation:
            screenshot_before = self.screen_capture.capture()
            
        # Executar clique
        success = self.perform_click(center_x, center_y)
        
        if not success:
            return False
            
        # Validar se clique foi efetivo
        if validation:
            return self.validate_click_effect(screenshot_before, element)
            
        return True
    
    def perform_click(self, x, y):
        """Executa o clique físico."""
        try:
            # Usar input em background se disponível
            if self.background_mode_enabled():
                return self.click_background(x, y)
            else:
                return self.click_foreground(x, y)
        except Exception as e:
            self.logger.error(f"Erro ao clicar: {e}")
            return False
    
    def click_background(self, x, y):
        """Clique em background usando Windows API."""
        hwnd = self.get_game_window()
        lParam = win32api.MAKELONG(x, y)
        
        # Mouse down
        win32api.PostMessage(hwnd, win32con.WM_LBUTTONDOWN, 
                           win32con.MK_LBUTTON, lParam)
        time.sleep(0.05)
        
        # Mouse up
        win32api.PostMessage(hwnd, win32con.WM_LBUTTONUP, 0, lParam)
        time.sleep(0.1)
        
        return True
```

### Validação de Clique

```python
class ClickValidator:
    def __init__(self):
        self.validation_timeout = 3.0
        
    def validate_click_effect(self, screenshot_before, element):
        """Valida se o clique teve efeito esperado."""
        validation_methods = [
            self.validate_by_disappearance,
            self.validate_by_state_change,
            self.validate_by_new_elements
        ]
        
        for method in validation_methods:
            if method(screenshot_before, element):
                return True
                
        return False
    
    def validate_by_disappearance(self, screenshot_before, element):
        """Valida se elemento desapareceu após clique."""
        time.sleep(0.5)  # Aguardar efeito
        
        screenshot_after = self.screen_capture.capture()
        
        # Verificar se elemento ainda existe na mesma posição
        bbox = element['bbox']
        region_after = screenshot_after[bbox[1]:bbox[1]+bbox[3], 
                                      bbox[0]:bbox[0]+bbox[2]]
        
        # Comparar com template original
        matches = self.template_service.match_template(
            region_after, element['template_path'], threshold=0.8
        )
        
        # Se não encontrou matches, elemento desapareceu
        return len(matches) == 0
```

---

## 🧭 Navegação Inteligente

### Sequenciamento de Cliques

```python
class SmartNavigation:
    def __init__(self):
        self.navigation_history = []
        self.max_attempts = 3
        
    def navigate_all_elements(self, screenshot):
        """Navega por todos os elementos detectados."""
        elements = self.detect_clickable_elements(screenshot)
        
        if not elements:
            return False
            
        # Ordenar por prioridade
        sorted_elements = self.sort_by_priority(elements)
        
        navigation_success = True
        for element in sorted_elements:
            success = self.navigate_element_with_retry(element)
            if not success:
                navigation_success = False
                self.logger.warning(f"Falha ao navegar {element['name']}")
                
        return navigation_success
    
    def navigate_element_with_retry(self, element):
        """Navega elemento com tentativas múltiplas."""
        for attempt in range(self.max_attempts):
            try:
                success = self.click_element(element)
                if success:
                    self.record_navigation(element, True)
                    return True
                    
            except Exception as e:
                self.logger.warning(f"Tentativa {attempt+1} falhou: {e}")
                
            time.sleep(0.5)  # Pausa entre tentativas
            
        self.record_navigation(element, False)
        return False
    
    def sort_by_priority(self, elements):
        """Ordena elementos por prioridade e posição."""
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        
        return sorted(elements, key=lambda x: (
            priority_order.get(x['priority'], 999),
            x['center'][1],  # Y position (top first)
            x['center'][0]   # X position (left first)
        ))
```

### Navegação Contextual

```python
class ContextualNavigation:
    def __init__(self):
        self.context_rules = self.load_context_rules()
        
    def navigate_by_context(self, detection_context):
        """Navega baseado no contexto da detecção."""
        if detection_context.type == 'gm_verification':
            return self.handle_verification_navigation(detection_context)
        elif detection_context.type == 'gm_summon':
            return self.handle_summon_navigation(detection_context)
        elif detection_context.type == 'gm_item_check':
            return self.handle_item_navigation(detection_context)
            
    def handle_verification_navigation(self, context):
        """Lida com navegação de verificação GM."""
        # Prioridade: Items > Arrows > Other
        priority_order = ['verification_item', 'verification_arrow']
        
        for item_type in priority_order:
            elements = context.get_elements_by_type(item_type)
            if elements:
                return self.navigate_elements_sequence(elements)
                
        return False
```

---

## ⚙️ Configuração

### Configuração de Navegação

```json
{
    "auto_navigation": {
        "enabled": true,
        "click_validation": true,
        "max_attempts_per_element": 3,
        "delay_between_clicks": 0.5,
        "navigation_timeout": 10.0
    },
    "click_settings": {
        "background_mode": true,
        "click_duration": 0.05,
        "double_click_interval": 0.2,
        "click_offset_randomization": 2
    },
    "element_priorities": {
        "verification_item": "critical",
        "verification_arrow": "high", 
        "gm_summon_arrow": "high",
        "generic_clickable": "medium"
    }
}
```

### Templates de Verificação

```python
# Configuração de templates
VERIFICATION_TEMPLATES = {
    "gm_summon_arrow": {
        "file": "gm_summon_arrow.png",
        "metadata": {
            "click_behavior": "single_click",
            "expected_result": "menu_appears",
            "validation_method": "new_ui_elements"
        }
    },
    "verification_item": {
        "file": "verification_item.png", 
        "metadata": {
            "click_behavior": "single_click",
            "expected_result": "item_selection",
            "validation_method": "inventory_change"
        }
    }
}
```

---

## 🔄 Integração com GM Detection

### Workflow Integrado

```python
class IntegratedGMNavigation:
    def __init__(self):
        self.gm_detector = GMDetectionEngine()
        self.navigator = SmartNavigation()
        self.response_system = ResponseService()
        
    def handle_gm_detection(self, detection_result):
        """Lida com detecção GM incluindo navegação."""
        if not detection_result.requires_navigation:
            return self.response_system.send_standard_response()
            
        # Executar navegação automática
        navigation_success = self.navigator.navigate_all_elements(
            detection_result.screenshot
        )
        
        if navigation_success:
            self.logger.info("Navegação GM executada com sucesso")
            return self.response_system.send_post_navigation_response()
        else:
            self.logger.warning("Falha na navegação GM")
            return self.response_system.send_navigation_failed_response()
```

---

## 🐛 Troubleshooting

### Cliques não funcionam

```python
def debug_click_issues():
    """Debug de problemas de clique."""
    # Verificar coordenadas
    test_coords = (500, 300)
    
    # Testar clique direto
    try:
        pyautogui.click(test_coords[0], test_coords[1])
        print("✅ Clique direto funcionou")
    except:
        print("❌ Clique direto falhou")
        
    # Testar clique background
    try:
        click_background(test_coords[0], test_coords[1])
        print("✅ Clique background funcionou")
    except:
        print("❌ Clique background falhou")
```

### Elementos não detectados

```python
def debug_detection_issues():
    """Debug de problemas de detecção."""
    screenshot = capture_screen()
    
    # Testar cada template individualmente
    for template_name, template_path in TEMPLATES.items():
        matches = match_template(screenshot, template_path, threshold=0.7)
        print(f"{template_name}: {len(matches)} matches")
        
        # Salvar debug image se encontrou matches
        if matches:
            debug_image = draw_matches(screenshot, matches)
            save_debug_image(debug_image, f"debug_{template_name}.png")
```

### Validação falhando

```python
def debug_validation():
    """Debug do sistema de validação."""
    # Capturar antes e depois do clique
    before = capture_screen()
    
    # Simular clique
    click_element(test_element)
    
    time.sleep(1)
    after = capture_screen()
    
    # Comparar diferenças
    diff = cv2.absdiff(before, after)
    cv2.imwrite("validation_diff.png", diff)
    
    # Calcular porcentagem de mudança
    change_percent = np.mean(diff) / 255.0 * 100
    print(f"Mudança detectada: {change_percent:.2f}%")
```

---

## 💡 Dicas e Melhores Práticas

### Precisão de Clique

1. **Calibração de offset**: Teste e ajuste offsets para cada template
2. **Randomização mínima**: Use randomização de 1-2 pixels para parecer humano
3. **Validação sempre ativa**: Sempre valide efeito dos cliques

### Performance

```python
# Cache de posições para evitar recálculos
class PositionCache:
    def __init__(self, ttl=5.0):
        self.cache = {}
        self.ttl = ttl
        
    def get_cached_position(self, element_id):
        if element_id in self.cache:
            pos, timestamp = self.cache[element_id]
            if time.time() - timestamp < self.ttl:
                return pos
        return None
```

### Segurança

```python
# Evitar cliques em áreas perigosas
FORBIDDEN_ZONES = [
    (0, 0, 100, 100),      # Canto superior esquerdo
    (900, 0, 100, 100),    # Canto superior direito
    (0, 500, 100, 100),    # Canto inferior esquerdo
]

def is_safe_to_click(x, y):
    """Verifica se coordenada é segura para clique."""
    for zone in FORBIDDEN_ZONES:
        if zone[0] <= x <= zone[0] + zone[2] and zone[1] <= y <= zone[1] + zone[3]:
            return False
    return True
```

---

## 🔗 Recursos Relacionados

- [Sistema de Detecção GM](GM_DETECTION_SYSTEM.md)
- [Sistema de Respostas](GM_RESPONSE_SYSTEM.md)
- [Configuração de Templates](TEMPLATE_CAPTURE_GUIDE.md)
- [Modo Background](BACKGROUND_MODE_GUIDE.md)

---

🧭 **Importante**: A navegação automática deve ser usada com cuidado. Sempre teste em ambiente seguro primeiro!