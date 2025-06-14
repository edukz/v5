# ⚔️ Sistema de Batalha Automático

Sistema modular de detecção e batalha automática para PokeTibia Bot v3.0.

## 🎯 Funcionalidades Principais

### 📸 Captura de Templates (Drag-and-Slide)
- Interface visual intuitiva para capturar Pokémon
- Arraste sobre o Pokémon para criar template automaticamente
- Preview em tempo real com validação de qualidade
- Suporte a múltiplas escalas e variações

### 👁️ Detecção Visual Avançada
- Template matching com OpenCV otimizado
- Região de detecção configurável
- Cache de templates para performance
- Detecção multi-escala automática
- Threshold de confiança ajustável

### 🎮 Sistema de Hotkeys Inteligente
- Sequências de ataques configuráveis (F1-F5)
- Hotkeys de suporte (Space, etc)
- Timings personalizáveis entre ataques
- Combos complexos e rotações
- Fail-safe para emergências

### 🔄 Coordenação com Movimento
- Pausa automática do sistema de waypoints
- Retoma movimento após batalha
- Integração com sistema de heal
- Analytics de performance

## 🏗️ Arquitetura

```
battle/
├── battle_detector.py      → Detecção visual (OpenCV)
├── template_capture.py     → Sistema drag-and-slide
├── hotkey_system.py        → Execução de ataques
├── battle_system.py        → Coordenador central
├── battle_controller.py    → Controller MVC
├── battle_menu.py          → Interface do usuário
└── templates/              → Templates de Pokémon
    ├── README.txt
    └── [pokemon_name].png
```

## 🔄 Fluxo de Operação

1. **Configuração Inicial**
   - Capturar templates dos Pokémon (drag-and-slide)
   - Definir região de detecção na tela
   - Configurar sequências de hotkeys
   - Ajustar timings e thresholds

2. **Monitoramento Ativo**
   - Captura região da tela a cada 0.5s
   - Detecta Pokémon usando templates
   - Conta quantidade de Pokémon na tela
   - Verifica se atingiu threshold mínimo

3. **Início da Batalha**
   - Pausa sistema de movimento
   - Ativa modo de batalha
   - Inicia sequência de hotkeys
   - Loop automático de ataques

4. **Durante a Batalha**
   - Executa ataques em sequência
   - Monitora quantidade de Pokémon
   - Ajusta estratégia dinamicamente
   - Coleta métricas de performance

5. **Fim da Batalha**
   - Detecta fim quando Pokémon < threshold
   - Para execução de hotkeys
   - Opcional: captura automática
   - Retoma movimento normal

## ⚙️ Configuração

```json
{
  "battle": {
    "enabled": true,
    "detection": {
      "region": [1727, 375, 175, 380],
      "min_pokemon_threshold": 8,
      "confidence_threshold": 0.75,
      "detection_interval": 0.5
    },
    "combat": {
      "attack_sequence": ["F1", "F2", "F3", "F4", "F5"],
      "support_keys": ["Space"],
      "attack_interval": 0.8,
      "cycle_delay": 1.0
    }
  }
}
```

## 🚀 Como Usar

1. **Acessar Menu de Batalha**
   ```
   Menu Principal → [3] ⚔️ Sistema de Batalha
   ```

2. **Configurar Templates**
   ```
   Sistema de Batalha → [1] 📸 Capturar Templates
   → Arrastar sobre Pokémon na tela
   → Confirmar e nomear template
   ```

3. **Definir Região**
   ```
   Sistema de Batalha → [2] 🎯 Configurar Região
   → Arrastar para selecionar área de detecção
   ```

4. **Configurar Hotkeys**
   ```
   Sistema de Batalha → [3] 🎮 Configurar Hotkeys
   → Definir sequência de ataques
   → Ajustar timings
   ```

5. **Iniciar Sistema**
   ```
   Sistema de Batalha → [4] ▶️ Iniciar Batalha Automática
   ```

## 🧪 Testes e Debug

- Modo debug com logs detalhados
- Preview visual da detecção
- Métricas de performance em tempo real
- Sistema de validação de templates
- Simulação de cenários de teste