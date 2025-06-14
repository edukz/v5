# ⚔️ Sistema de Batalha Automático - Documentação Completa

## 📖 Índice
1. [Visão Geral](#visão-geral)
2. [Arquitetura](#arquitetura)
3. [Configuração Inicial](#configuração-inicial)
4. [Captura de Templates](#captura-de-templates)
5. [Configuração de Detecção](#configuração-de-detecção)
6. [Sistema de Hotkeys](#sistema-de-hotkeys)
7. [Estados e Fluxo](#estados-e-fluxo)
8. [Integração com Outros Sistemas](#integração-com-outros-sistemas)
9. [Analytics e Estatísticas](#analytics-e-estatísticas)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

O Sistema de Batalha Automático é um módulo completo que detecta Pokémon na tela e executa sequências de ataques automaticamente. Principais características:

- **Detecção Visual**: Identifica Pokémon usando template matching com OpenCV
- **Captura Drag-and-Slide**: Interface intuitiva para capturar templates
- **Hotkeys Automáticas**: Executa combos configuráveis (F1-F5 + Space)
- **Máquina de Estados**: Coordenação robusta com recovery automático
- **Modo Background**: Funciona mesmo com jogo minimizado

## 🏗️ Arquitetura

### Componentes Principais

```
battle/
├── battle_system.py       # Coordenador central (máquina de estados)
├── battle_detector.py     # Detecção visual com OpenCV
├── template_capture.py    # Sistema drag-and-slide para captura
├── hotkey_system.py       # Execução de sequências de ataques
└── templates/             # Armazenamento de templates de Pokémon
```

### Fluxo de Dados

```mermaid
graph LR
    A[Template Capture] --> B[Battle Detector]
    B --> C[Battle System]
    C --> D[Hotkey System]
    C --> E[Movement Controller]
    C --> F[Analytics]
```

## 🚀 Configuração Inicial

### 1. Acessar o Sistema

```
Menu Principal → [3] ⚔️ Sistema de Batalha
```

### 2. Menu de Opções

```
📋 OPÇÕES DISPONÍVEIS:
[1] 📸 Capturar Templates        - Capture Pokémon com drag-and-slide
[2] 🎯 Configurar Região         - Defina área de detecção
[3] 🎮 Configurar Hotkeys        - Sequências de ataque
[4] ⏱️ Configurar Timings        - Intervalos entre ações
[5] 🔧 Configurações Avançadas   - Opções extras
[6] ▶️ Ativar Sistema            - Iniciar monitoramento
[7] ⏸️ Desativar Sistema         - Parar monitoramento
[8] 📊 Status e Estatísticas     - Ver performance
[9] 🏥 Diagnóstico do Sistema    - Verificar saúde
```

## 📸 Captura de Templates

### Sistema Drag-and-Slide

O sistema revolucionário de captura permite selecionar Pokémon visualmente:

1. **Iniciar Captura**
   ```
   [1] 📸 Capturar Templates → [1] 🆕 Capturar Novo Template
   ```

2. **Interface de Captura**
   - Tela fullscreen com screenshot do jogo
   - Arraste o mouse sobre o Pokémon desejado
   - Solte para criar seleção
   - ENTER para confirmar, ESC para cancelar

3. **Nomear Template**
   ```
   Digite um nome: pikachu
   ✅ Template 'pikachu' salvo com sucesso!
   ```

### Recursos Avançados

- **Smart Cropping**: Remove background automaticamente
- **Multi-Escala**: Gera variações de tamanho (0.8x - 1.2x)
- **Validação de Qualidade**: Verifica contraste e features
- **Metadados**: Armazena informações de qualidade

### Estrutura de Templates

```
battle/templates/
├── pikachu.png           # Template original
├── pikachu.json          # Metadados (qualidade, threshold)
├── pikachu_scale_0.8.png # Variação menor
├── pikachu_scale_0.9.png
├── pikachu_scale_1.1.png
└── pikachu_scale_1.2.png # Variação maior
```

## 🎯 Configuração de Detecção

### Definir Região de Detecção

A região define onde o bot procura por Pokémon:

1. **Configuração Manual**
   ```
   [2] 🎯 Configurar Região → [2] ⌨️ Inserir Coordenadas
   
   📍 X: 1727
   📍 Y: 375
   📏 Largura: 175
   📏 Altura: 380
   ```

2. **Testar Região**
   ```
   [3] 📏 Testar Região Atual
   
   📊 RESULTADO:
   🐉 Pokémon detectados: 12
   ⭐ Confiança média: 0.85
   ⏱️ Tempo: 0.023s
   ```

### Configurar Thresholds

```
[5] 🔧 Configurações Avançadas → [1] 🐉 Configurar Threshold

🐉 Threshold atual: 8 Pokémon
📝 Novo threshold: 10

✅ Quando detectar 10+ Pokémon, a batalha inicia
```

## 🎮 Sistema de Hotkeys

### Configurar Sequências de Ataque

1. **Teclas de Ataque** (dano principal)
   ```
   [3] 🎮 Configurar Hotkeys → [1] ⚔️ Configurar Teclas de Ataque
   
   Teclas atuais: F1, F2, F3, F4, F5
   Digite as novas: F1, F2, F3, Q, E
   ```

2. **Teclas de Suporte** (buffs, heals)
   ```
   [2] 🛡️ Configurar Teclas de Suporte
   
   Teclas atuais: space
   Digite as novas: space, ctrl
   ```

### Configurar Timings

```
[4] ⏱️ Configurar Timings

⚔️ Intervalo entre ataques: 0.8s    → Tempo entre cada F1, F2, etc
🔄 Delay entre ciclos: 1.0s         → Pausa ao completar sequência
⏳ Duração máxima: 300s (5 min)     → Timeout de segurança
```

### Modo Background

Permite hotkeys funcionarem com jogo minimizado:

```
[5] 🔧 Avançadas → [3] 🎮 Modo Background

[1] ✅ Ativar - Funciona sem foco
[2] ❌ Desativar - Requer foco na janela
```

## 🔄 Estados e Fluxo

### Máquina de Estados

```
IDLE → DETECTING → BATTLE_START → BATTLING → BATTLE_END → DETECTING
         ↑                                          ↓
         └──────────────────────────────────────────┘
```

### Estados Detalhados

1. **IDLE**: Sistema desativado
2. **DETECTING**: Monitorando Pokémon na região
3. **BATTLE_START**: Threshold atingido, iniciando batalha
4. **BATTLING**: Executando sequência de hotkeys
5. **BATTLE_END**: Pokémon < threshold, finalizando
6. **ERROR**: Estado de erro com recovery
7. **PAUSED**: Pausado temporariamente

### Fluxo de Batalha

```python
# 1. Detecção contínua (0.5s intervals)
pokemon_count = detector.detect_pokemon()

# 2. Verifica threshold
if pokemon_count >= min_threshold:
    # 3. Pausa movimento
    movement.pause()
    
    # 4. Inicia hotkeys
    hotkey_system.start_sequence()
    
    # 5. Loop até fim da batalha
    while pokemon_count >= min_threshold:
        execute_attacks()
        
    # 6. Retoma movimento
    movement.resume()
```

## 🔗 Integração com Outros Sistemas

### Movimento/Waypoints

- **Pausa Automática**: Movimento para durante batalhas
- **Retomada Suave**: Delay configurável antes de continuar
- **Prioridade**: Batalha tem precedência sobre movimento

### Sistema de Heal

- **Coordenação**: Heal continua ativo durante batalha
- **Prioridades**: Heal crítico interrompe ataques
- **Otimização**: Evita conflitos de hotkeys

### Analytics

- **Métricas Coletadas**:
  - Batalhas iniciadas/completadas
  - Duração média de batalha
  - Pokémon detectados por sessão
  - Hotkeys enviadas
  - Taxa de sucesso

## 📊 Analytics e Estatísticas

### Status em Tempo Real

```
[8] 📊 Status e Estatísticas

🔄 ESTADO ATUAL:
   Estado: BATTLING
   Tempo no estado: 45.2s
   
⚔️ ESTATÍSTICAS DE BATALHA:
   Batalhas iniciadas: 127
   Batalhas completadas: 124
   Taxa de sucesso: 97.6%
   Duração média: 52.3s
   
👁️ DETECÇÃO ATUAL:
   Pokémon detectados: 14
   Confiança média: 0.89
   Templates carregados: 8
```

### Sessões Recentes

```
📝 ÚLTIMAS 10 SESSÕES:
 1. ✅ battle_1234567 | 48.2s | Pokémon: 12→0
 2. ✅ battle_1234568 | 55.7s | Pokémon: 15→1
 3. ❌ battle_1234569 | 12.3s | Erro: Timeout
```

## 🔧 Troubleshooting

### Problemas Comuns

**1. Nenhum Pokémon Detectado**
- ✅ Verifique se há templates capturados
- ✅ Teste a região de detecção
- ✅ Ajuste o threshold de confiança (padrão: 0.75)

**2. Hotkeys Não Funcionam**
- ✅ Verifique se o jogo está em foco (ou ative modo background)
- ✅ Confirme as teclas configuradas
- ✅ Teste manualmente as hotkeys no jogo

**3. Sistema Para Durante Batalha**
- ✅ Verifique timeout máximo (padrão: 5 min)
- ✅ Monitore logs para erros
- ✅ Use diagnóstico: [9] 🏥 Diagnóstico

### Diagnóstico do Sistema

```
[9] 🏥 Diagnóstico do Sistema

🏥 Saúde Geral: ✅ OK

🔧 COMPONENTES:
   ✅ Templates: 8 disponíveis
   ✅ Configuração: Carregada
   ✅ Sistema de Batalha: Ativo
   ✅ Integrações: movement, analytics

💡 RECOMENDAÇÕES:
   • Capture mais templates para melhor detecção
   • Ajuste região se detecção estiver imprecisa
```

## 🎯 Dicas de Otimização

1. **Templates de Qualidade**
   - Capture com boa iluminação
   - Evite backgrounds complexos
   - Use zoom consistente no jogo

2. **Região Eficiente**
   - Menor região = detecção mais rápida
   - Cubra área onde Pokémon aparecem
   - Evite elementos de UI

3. **Timings Balanceados**
   - Muito rápido: servidor pode detectar
   - Muito lento: batalhas demoradas
   - Teste e ajuste para seu servidor

4. **Monitoramento**
   - Acompanhe estatísticas regularmente
   - Ajuste baseado em performance
   - Use logs para debugging

---

<div align="center">

**[↩️ Voltar ao Índice de Documentação](README.md)**

</div>