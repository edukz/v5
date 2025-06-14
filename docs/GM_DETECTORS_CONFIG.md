# 🔍 Configuração de Detectores GM v2.0

## Visão Geral

O GM Detection v2.0 implementa 4 detectores especializados, cada um com suas próprias configurações avançadas. Este guia detalha como configurar cada detector para máxima eficiência e precisão.

## 🎯 Detectores Disponíveis

### 1. 💬 Detector de Chat (Keywords)
**Responsabilidade**: Análise de mensagens do chat para identificar termos GM  
**Configuração**: Menu → [2] → [1] Gerenciar Keywords GM

### 2. 👁️ Detector Visual (Cores)
**Responsabilidade**: Análise visual de cores específicas de GM  
**Configuração**: Menu → [2] → [2] Configurar Cores GM  

### 3. 🏃 Detector Comportamental  
**Responsabilidade**: Análise de padrões de movimento suspeitos  
**Configuração**: Menu → [2] → [3] Configurar Comportamento

### 4. 🎯 Detector de Itens  
**Responsabilidade**: Detecção de setas e itens de verificação GM  
**Configuração**: Menu → [2] → [4] Configurar Templates de Itens

---

## 💬 Detector de Chat - Sistema de Keywords

### Funcionalidades Implementadas (200+)

#### 🔧 Gerenciamento Básico
```
[1] Adicionar Keyword
├── Nome da keyword
├── Categoria (gm_names, commands, suspicious_chat)
├── Nível de prioridade (1-10)
├── Ativar/Desativar
└── Descrição opcional

[2] Editar Keyword Existente  
├── Buscar por nome
├── Modificar categoria
├── Ajustar prioridade
├── Ativar/Desativar
└── Atualizar descrição

[3] Remover Keyword
├── Seleção por nome
├── Confirmação de segurança
├── Backup automático
└── Log da remoção
```

#### 📊 Funcionalidades Avançadas
```
[4] Ativar/Desativar por Categoria
├── gm_names: GM, ADM, STAFF, MOD, TUTOR
├── commands: /goto, /teleport, /kick, /ban
├── suspicious_chat: bot, macro, automation
└── Ativação em lote

[5] Buscar Keywords
├── Busca por texto parcial
├── Filtro por categoria  
├── Filtro por status (ativo/inativo)
└── Ordenação personalizada

[6] Testar Keywords
├── Inserir texto de teste
├── Análise em tempo real
├── Score de detecção
├── Keywords identificadas
└── Recomendações

[7] Estatísticas de Uso
├── Keywords mais detectadas
├── Frequência por categoria
├── False positives históricos
├── Performance por keyword
└── Relatório detalhado

[8] Import/Export
├── Backup completo em JSON
├── Export seletivo por categoria
├── Import com validação
├── Merge com configurações existentes
└── Histórico de backups

[9] Reset para Padrões
├── Backup automático antes do reset
├── Restaurar keywords padrão
├── Preservar keywords customizadas (opcional)
└── Log detalhado da operação
```

### Configuração de Keywords

#### Keywords Padrão por Categoria
```json
{
  "gm_names": [
    "GM", "ADM", "ADMIN", "MOD", "MODERATOR", 
    "STAFF", "TUTOR", "SUPPORT", "HELPER",
    "GAMEMASTER", "ADMINISTRADOR"
  ],
  "commands": [
    "/goto", "/teleport", "/tp", "/kick", "/ban", 
    "/mute", "/jail", "/freeze", "/summon",
    "/invisible", "/god", "/admin"
  ],
  "suspicious_chat": [
    "bot", "macro", "automation", "script",
    "cheat", "hack", "auto", "cave",
    "pixel", "memory", "injection"
  ]
}
```

#### Configuração de Prioridades
- **Prioridade 10**: Keywords críticas (GM confirmado)
- **Prioridade 7-9**: Keywords altamente suspeitas  
- **Prioridade 4-6**: Keywords moderadamente suspeitas
- **Prioridade 1-3**: Keywords de baixa prioridade

#### Exemplo de Configuração
```
💬 Configurando Keywords GM:

Nome: "game master"
Categoria: gm_names
Prioridade: 10
Status: Ativo
Descrição: "Termo clássico de identificação GM"

✅ Keyword adicionada com sucesso!
📊 Total de keywords ativas: 47
🎯 Categoria gm_names: 15 keywords
```

---

## 👁️ Detector Visual - Sistema de Cores

### Configurações de Cores GM

#### 🎨 Cores Padrão Detectadas
```json
{
  "gm_colors": [
    "#FF0000",  // Vermelho clássico GM
    "#FFA500",  // Laranja GM
    "#FFFF00",  // Amarelo GM  
    "#FFD700",  // Dourado especial
    "#FF6600",  // Laranja escuro
    "#FF1493",  // Rosa GM
    "#8A2BE2"   // Roxo GM
  ]
}
```

#### 🔧 Configuração de Tolerância
```
Tolerância de Cor (HSV): 20 pixels
├── Mínimo: 5 (detecção muito precisa)
├── Padrão: 20 (balanceado)
├── Máximo: 50 (detecção mais flexível)
└── Recomendado: 15-25 para servidores padrão
```

### Menu de Configuração Visual

#### Gerenciamento de Cores
```
[1] Adicionar Nova Cor GM
├── Selector de cor visual (#FF0000)
├── Nome descritivo
├── Teste em tempo real
└── Validação automática

[2] Remover Cor Desnecessária
├── Lista de cores existentes
├── Preview visual
├── Estatísticas de uso
└── Confirmação de remoção

[3] Ajustar Tolerância Global
├── Slider visual (5-50)
├── Teste em tempo real
├── Preview de detecção
└── Salvar configuração

[4] Testar Detecção de Cores
├── Captura de tela automática
├── Análise HSV em tempo real
├── Highlight de cores detectadas
├── Relatório de confiança
└── Salvar resultado
```

#### Perfis de Cores
```
Perfis Pré-Configurados:

🟥 Conservador: Apenas cores clássicas GM
├── Vermelho: #FF0000
├── Laranja: #FFA500  
├── Dourado: #FFD700
└── Tolerância: 15

🟨 Balanceado: Cores GM comuns
├── 7 cores principais
├── Tolerância: 20
└── Melhor custo-benefício

🟩 Agressivo: Máxima detecção
├── 12+ cores GM
├── Tolerância: 30
└── Pode gerar falsos positivos
```

### Exemplo de Configuração
```
👁️ Configurando Detector Visual:

🎨 Adicionando nova cor GM:
Cor: #FF4500 (Vermelho-Laranja)
Nome: "GM Especial Servidor X"
Tolerância: 18 pixels

🧪 Testando detecção...
✅ 3 regiões detectadas na tela
🎯 Confiança média: 87%
💾 Configuração salva!
```

---

## 🏃 Detector Comportamental

### Análise de Padrões de Movimento

#### 🚀 Configurações de Velocidade
```json
{
  "speed_threshold": 10,        // tiles/segundo
  "measurement_window": 5,      // segundos para cálculo
  "min_distance": 3,           // tiles mínimos para análise
  "speed_spike_factor": 2.5    // multiplicador para picos suspeitos
}
```

#### 👥 Configurações de Seguimento
```json
{
  "following_threshold": 30,    // segundos de seguimento
  "min_following_distance": 2,  // tiles mínimos
  "max_following_distance": 8,  // tiles máximos
  "direction_change_tolerance": 3 // mudanças de direção suspeitas
}
```

#### 📏 Configurações de Distância
```json
{
  "suspicious_distance": 100,   // pixels para teletransporte
  "invisible_time_threshold": 5,// segundos invisível
  "rapid_position_changes": 3,  // mudanças rápidas em sequência
  "position_history_size": 20   // histórico de posições
}
```

### Menu de Configuração Comportamental

#### Configuração de Thresholds
```
[1] Configurar Threshold de Velocidade
├── Velocidade máxima (tiles/s): 10
├── Janela de medição (s): 5
├── Fator de pico suspeito: 2.5
├── Teste em tempo real
└── Calibração automática

[2] Configurar Seguimento
├── Tempo de seguimento (s): 30
├── Distância mínima (tiles): 2
├── Distância máxima (tiles): 8
├── Tolerância de direção: 3
└── Teste de seguimento

[3] Configurar Distância Suspeita
├── Distância de teleporte (px): 100
├── Tempo invisível (s): 5
├── Mudanças rápidas: 3
├── Tamanho do histórico: 20
└── Validação de configuração
```

#### Perfis Comportamentais
```
🔴 Conservador (Servidor Hardcore):
├── Speed: 8 tiles/s
├── Following: 20s
├── Distance: 80px
├── Invisible: 3s
└── Menos falsos positivos

🟡 Balanceado (Padrão):
├── Speed: 10 tiles/s  
├── Following: 30s
├── Distance: 100px
├── Invisible: 5s
└── Melhor equilíbrio

🟢 Agressivo (Máxima Detecção):
├── Speed: 12 tiles/s
├── Following: 45s
├── Distance: 150px
├── Invisible: 8s
└── Pode gerar mais alertas
```

### Padrões Detectados

#### 🎯 Teleporte
- Mudança instantânea de posição (>100px)
- Sem movimento intermediário detectado
- Ignora obstáculos no caminho
- Timing suspeito (<0.5s)

#### 🏃 Velocidade Anormal
- Movimento > 10 tiles/segundo
- Picos de velocidade 2.5x acima do normal
- Movimento através de terrenos difíceis
- Velocidade constante em longa distância

#### 👤 Seguimento Persistente
- Mesmo jogador seguindo por >30 segundos
- Distância mantida 2-8 tiles
- Mudanças de direção sincronizadas
- Paradas simultâneas

---

## 🎯 Detector de Itens

### Sistema de Templates

#### 📂 Categorias de Templates
```
1. 🏹 Itens de Verificação
├── Setas vermelhas GM
├── Itens especiais summonados
├── Marcadores de localização
└── Objetos de teste

2. 🔴 Marcadores GM
├── Círculos vermelhos
├── Círculos laranja
├── Marcas de posição
└── Indicadores visuais

3. ⚠️ Ícones de Aviso
├── Avisos vermelhos
├── Alertas amarelos
├── Notificações especiais
└── Ícones de atenção

4. ✨ Efeitos Especiais
├── Auras douradas
├── Brilhos mágicos
├── Partículas de luz
└── Efeitos visuais únicos
```

### Configuração de Templates

#### 🎯 Captura de Templates
```
[1] Capturar Template da Tela
├── Posicionar cursor sobre item
├── Arrastar para selecionar área
├── Definir categoria
├── Configurar threshold (0.5-0.9)
├── Testar detecção
└── Salvar template

[2] Gerenciar Templates Existentes
├── Visualizar biblioteca
├── Editar configurações
├── Testar individualmente
├── Remover templates
└── Organizar por categoria
```

#### ⚙️ Configuração de Sensibilidade
```
[1] Threshold de Detecção: 0.6
├── Conservador: 0.8-0.9
├── Balanceado: 0.6-0.7
├── Agressivo: 0.4-0.5
└── Teste recomendado: 0.6

[2] Filtros de Tamanho
├── Largura mínima: 10px
├── Largura máxima: 100px
├── Altura mínima: 10px
├── Altura máxima: 100px
└── Filtro de aspect ratio

[3] Sensibilidade de Cor: 30
├── Baixa: 10-20 (preciso)
├── Média: 20-40 (padrão)
├── Alta: 40-60 (flexível)
└── Detecção HSV
```

### Navegação Automática

#### 🖱️ Sistema de Clique Preciso
```
Configurações de Clique:
├── Posição: Centro do template
├── Precisão: ±2 pixels
├── Delay pré-clique: 100ms
├── Delay pós-clique: 500ms
├── Verificação de sucesso: 2s
└── Retry automático: 3x
```

#### 🔄 Integração com Sistemas
```
Fluxo de Navegação GM:
1. Item detectado → Pausa batalha
2. Para movimento atual
3. Navega para posição do item
4. Clica no centro preciso
5. Aguarda liberação (3s)
6. Retoma operações normais
```

### Configuração Avançada

#### 📊 Perfis de Sensibilidade
```json
{
  "conservative": {
    "detection_threshold": 0.8,
    "template_threshold": 0.85,
    "color_sensitivity": 20,
    "size_tolerance": 0.1
  },
  "balanced": {
    "detection_threshold": 0.6,
    "template_threshold": 0.7,
    "color_sensitivity": 30,
    "size_tolerance": 0.2
  },
  "aggressive": {
    "detection_threshold": 0.4,
    "template_threshold": 0.5,
    "color_sensitivity": 40,
    "size_tolerance": 0.3
  }
}
```

#### 🎮 Teste de Detecção em Tempo Real
```
[1] Teste de Templates
├── Detecção automática em loop
├── Highlight visual dos matches
├── Score de confiança em tempo real
├── Estatísticas de performance
└── Log detalhado de detecções

[2] Teste de Cores
├── Análise HSV da tela
├── Mapa de calor de cores
├── Identificação de regiões GM
├── Overlap com áreas configuradas
└── Otimização automática

[3] Teste de Navegação
├── Simular clique em item detectado
├── Verificar precisão do clique
├── Testar integração com movimento
├── Validar timing de operações
└── Report completo de teste
```

---

## 🔧 Configuração Global

### Arquivo de Configuração Principal

#### config/gm_detection.json
```json
{
  "enabled": true,
  "detection_interval": 1.0,
  "confidence_threshold": 0.7,
  
  "visual": {
    "enabled": true,
    "color_tolerance": 20,
    "gm_colors": [
      "#FF0000", "#FFA500", "#FFFF00", "#FFD700"
    ]
  },
  
  "chat": {
    "enabled": true,
    "keywords": {
      "gm_names": ["GM", "ADM", "STAFF"],
      "commands": ["/goto", "/teleport"],
      "suspicious": ["bot", "macro"]
    }
  },
  
  "behavior": {
    "enabled": true,
    "speed_threshold": 10,
    "following_threshold": 30,
    "suspicious_distance": 100,
    "invisible_time_threshold": 5
  },
  
  "item_detection": {
    "enabled": true,
    "detection_threshold": 0.6,
    "template_threshold": 0.6,
    "auto_navigate": true,
    "item_templates": {
      "verification_items": [...],
      "gm_markers": [...],
      "warning_icons": [...],
      "special_effects": [...]
    }
  }
}
```

### Integração entre Detectores

#### 🔗 Sistema de Pesos
```python
detector_weights = {
    "chat": 0.3,      # 30% do score final
    "visual": 0.25,   # 25% do score final
    "behavior": 0.25, # 25% do score final
    "item": 0.2       # 20% do score final
}

# Score final = Σ(detector_score × peso)
final_score = (
    chat_score * 0.3 +
    visual_score * 0.25 +
    behavior_score * 0.25 +
    item_score * 0.2
)
```

#### 🎯 Níveis de Alerta
- **Score 90-100%**: Alerta crítico (GM confirmado)
- **Score 70-89%**: Alerta alto (muito suspeito)
- **Score 50-69%**: Alerta médio (investigar)
- **Score 30-49%**: Alerta baixo (monitorar)
- **Score <30%**: Sem alerta (comportamento normal)

---

## 📊 Monitoramento e Logs

### Logs por Detector

#### 📝 Chat Detector
```
[2024-01-15 10:30:45] CHAT_DETECTION
├── Message: "GM teste123 aqui"
├── Keywords found: ["GM"]
├── Category: gm_names
├── Score: 0.95
├── Area: chat_principal
└── Action: ALERT_TRIGGERED
```

#### 👁️ Visual Detector  
```
[2024-01-15 10:30:47] VISUAL_DETECTION
├── Color detected: #FF0000
├── Tolerance: 20px
├── Regions: 2 matches
├── Score: 0.82
├── Area: game_area
└── Action: SCREENSHOT_TAKEN
```

#### 🏃 Behavior Detector
```
[2024-01-15 10:30:50] BEHAVIOR_DETECTION
├── Pattern: TELEPORT
├── Distance: 150px
├── Time: 0.3s
├── Score: 0.88
├── Area: game_area
└── Action: MOVEMENT_ANALYZED
```

#### 🎯 Item Detector
```
[2024-01-15 10:30:52] ITEM_DETECTION
├── Template: arrow_verification.png
├── Match confidence: 0.76
├── Position: (728, 350)
├── Score: 0.76
├── Area: game_area
└── Action: AUTO_NAVIGATE_TRIGGERED
```

### Dashboard de Estatísticas

#### 📈 Métricas por Detector
```
📊 Estatísticas dos Últimos 7 Dias:

💬 Chat Detector:
├── Detecções: 23
├── False positives: 2 (8.7%)
├── Keywords mais detectadas: GM (15x), /goto (8x)
├── Precisão: 91.3%
└── Tempo médio de resposta: 120ms

👁️ Visual Detector:
├── Detecções: 47
├── False positives: 5 (10.6%)
├── Cores mais detectadas: #FF0000 (31x), #FFA500 (16x)
├── Precisão: 89.4%
└── Tempo médio de resposta: 180ms

🏃 Behavior Detector:
├── Detecções: 12
├── False positives: 1 (8.3%)
├── Padrões: Teleporte (8x), Velocidade (4x)
├── Precisão: 91.7%
└── Tempo médio de resposta: 90ms

🎯 Item Detector:
├── Detecções: 6
├── False positives: 0 (0%)
├── Templates: arrow_verification (4x), item_verification (2x)
├── Precisão: 100%
└── Tempo médio de resposta: 250ms
```

---

## 🔧 Troubleshooting por Detector

### 💬 Chat Detector Issues

#### Não detecta mensagens GM conhecidas
```
Soluções:
1. Verificar se área do chat está bem delimitada
2. Adicionar keywords específicas do servidor
3. Reduzir threshold de confiança
4. Verificar encoding de caracteres especiais
5. Testar OCR na área do chat
```

#### Muitos falsos positivos
```
Soluções:
1. Aumentar threshold de confiança
2. Remover keywords genéricas
3. Filtrar por contexto de mensagem
4. Ajustar área do chat para excluir outros textos
5. Configurar blacklist de jogadores normais
```

### 👁️ Visual Detector Issues

#### Não detecta cores GM
```
Soluções:
1. Verificar área de detecção visual
2. Ajustar tolerância de cor (aumentar)
3. Adicionar variações de cores do servidor
4. Verificar qualidade da captura de tela
5. Testar em diferentes condições de lighting
```

#### Muitas detecções falsas
```
Soluções:
1. Reduzir tolerância de cor
2. Refinar áreas de detecção
3. Excluir cores de UI/interface
4. Aumentar threshold de confiança
5. Filtrar por tamanho mínimo de região
```

### 🏃 Behavior Detector Issues

#### Não detecta teleporte/velocidade
```
Soluções:
1. Reduzir threshold de velocidade
2. Ajustar distância suspeita
3. Verificar área de detecção de movimento
4. Calibrar baseado no servidor
5. Testar com movimento conhecido do GM
```

#### Detecta movimento normal como suspeito
```
Soluções:
1. Aumentar thresholds
2. Ajustar janela de medição
3. Filtrar movimentos de PvP/combate
4. Excluir áreas de movimento rápido legítimo
5. Configurar whitelist de padrões normais
```

### 🎯 Item Detector Issues

#### Não detecta setas/itens GM
```
Soluções:
1. Capturar templates específicos do servidor
2. Reduzir threshold de matching
3. Verificar área de detecção de itens
4. Testar diferentes escalas/rotações
5. Validar qualidade dos templates
```

#### Clica em posição errada
```
Soluções:
1. Verificar calibração de centro do template
2. Ajustar offset de clique
3. Testar precisão do sistema de coordenadas
4. Verificar resolução e scaling
5. Calibrar coordenadas manualmente
```

---

## 📞 Suporte Técnico

### Logs Relevantes
- **Chat**: `logs/application/gm_detection/chat_detector_YYYYMMDD.log`
- **Visual**: `logs/application/gm_detection/visual_detector_YYYYMMDD.log`
- **Behavior**: `logs/application/gm_detection/behavior_detector_YYYYMMDD.log`
- **Item**: `logs/application/gm_detection/item_detector_YYYYMMDD.log`

### Arquivos de Configuração
- **Principal**: `config/gm_detection.json`
- **Keywords**: `config/gm_detection_keywords.json`
- **Templates**: `gm_detection_v2/templates/verification/`
- **Áreas**: `config/custom_areas.json`

### Comandos de Debug
```bash
# Testar detector específico
python -m gm_detection_v2.tests.test_chat_detector
python -m gm_detection_v2.tests.test_visual_detector
python -m gm_detection_v2.tests.test_behavior_detector
python -m gm_detection_v2.tests.test_item_detector

# Validar configuração
python -c "from gm_detection_v2.infrastructure.factory import validate_configuration; validate_configuration()"
```

---

**Versão**: v2.0.0  
**Última Atualização**: Janeiro 2024  
**Compatibilidade**: GM Detection v2.0+