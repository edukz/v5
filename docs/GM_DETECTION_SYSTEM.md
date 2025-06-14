# 🛡️ Sistema de Detecção de Game Masters v2.0

## Visão Geral

O Sistema de Detecção de GM v2.0 é uma completa reformulação da funcionalidade de segurança, implementado com arquitetura moderna e funcionalidades avançadas para identificar a presença de Game Masters (GMs) com alta precisão e resposta automática.

## 🆕 Novidades da v2.0

### 🏗️ Arquitetura Moderna
- **Domain-Driven Design**: Separação clara entre entidades, casos de uso e infraestrutura
- **Interface Limpa**: Abstrações bem definidas para todos os serviços
- **Dependency Injection**: Sistema de fábrica para gerenciamento de dependências
- **Event-Driven**: Sistema de eventos para comunicação entre componentes

### 🎯 Seletor Visual de Áreas
- **Interface Tkinter**: Drag-and-drop visual para delimitação de áreas
- **7 Tipos de Área**: Chat, Visual, Lista de Jogadores, Inventário, Área do Jogo, Minimap, Barra de Status
- **Detecção Inteligente**: Usa APENAS as áreas configuradas (não mais 1920x1080 completo)
- **Múltiplos Monitores**: Suporte para configurações multi-monitor
- **Persistência**: Áreas salvas em JSON para reutilização

### 🔍 Detectores Aprimorados
- **4 Detectores Especializados**: Visual, Chat, Comportamental e Itens
- **Templates Avançados**: Sistema de matching com múltiplas escalas
- **Color Analysis**: Análise HSV com tolerância configurável
- **Comportamento IA**: Detecção de padrões de movimento suspeitos
- **Navegação Automática**: Clique automático preciso em itens GM

## Métodos de Detecção

### 1. 👁️ Detecção Visual Avançada
- **Template Matching**: OpenCV com matching multi-escala
- **Análise de Cores HSV**: Detecção de cores GM com tolerância ajustável
- **Regiões Específicas**: Análise apenas em áreas delimitadas visualmente
- **Cache Inteligente**: Sistema de cache para melhor performance
- **Configuração de Cores**:
  - Vermelho GM: #FF0000
  - Laranja GM: #FFA500  
  - Amarelo GM: #FFFF00
  - Dourado Especial: #FFD700
  - Tolerância: 20 pixels (configurável)

### 2. 💬 Detecção por Chat com Keywords
- **Sistema Completo de Keywords**: 200+ funcionalidades implementadas
- **Gerenciamento Avançado**:
  - Adicionar/Editar/Remover keywords
  - Ativar/Desativar por categoria
  - Busca e filtros inteligentes
  - Estatísticas de uso
- **Import/Export**: Sistema de backup e restauração
- **Categorias**:
  - Keywords GM: "game master", "gm", "staff", "admin", "moderator"
  - Comandos Suspeitos: "/goto", "/teleport", "/kick", "/ban"
  - Mensagens Privadas e Globais

### 3. 🏃 Detecção Comportamental Inteligente
- **Análise de Padrões**:
  - Detecção de teleporte (aparição instantânea)
  - Análise de velocidade (threshold: 10 tiles/s)
  - Detecção de wall-walking
  - Seguimento persistente (threshold: 30s)
- **Configurações Avançadas**:
  - Distância suspeita: 100 pixels
  - Tempo invisível: 5 segundos
  - Mudanças rápidas de posição: 3 em sequência
- **Perfis de Comportamento**: Conservador, Balanceado, Agressivo

### 4. 🎯 Detecção de Itens de Verificação
- **Templates Configuráveis**:
  - Setas vermelhas de verificação
  - Itens especiais summonados
  - Marcadores de localização
  - Efeitos especiais
- **Navegação Automática**:
  - Detecção precisa com OpenCV
  - Clique no centro exato do item
  - Integração com sistema de movimento
  - Pausa automática de batalhas
- **Sensibilidade Ajustável**:
  - Threshold de detecção: 0.6-0.9
  - Filtros de tamanho
  - Análise de cores
  - Perfis de sensibilidade

## Sistema de Áreas Visuais

### Configuração de Áreas
```
Menu GM Detection → [3] Configurar Áreas → [3] Delimitar Visualmente
```

### Tipos de Área Disponíveis
1. **Chat** 🟥 - Área de chat principal
2. **Visual** 🟦 - Área de detecção visual geral  
3. **Lista de Jogadores** 🟨 - Painel lateral de jogadores
4. **Inventário** 🟩 - Área do inventário
5. **Área do Jogo** 🟪 - Viewport principal do jogo
6. **Minimap** 🟧 - Área do minimapa
7. **Barra de Status** 🟤 - Barra de HP/MP/XP

### Processo de Configuração
1. Interface captura screenshot da tela
2. Usuário seleciona tipo de área
3. Drag-and-drop para delimitar região
4. Sistema salva coordenadas precisas
5. Detectores usam APENAS essas áreas

## Ações de Resposta

### Respostas Automáticas
1. **⏸️ Pausa Imediata**: Para todas as operações do bot
2. **📸 Screenshot**: Captura evidência da detecção
3. **🔔 Alerta Sonoro**: Notifica o usuário
4. **💬 Popup**: Mostra informações da detecção
5. **📝 Log Detalhado**: Salva todos os detalhes

### 🥷 Modo Stealth Avançado
Sistema inteligente que simula comportamento humano:
- **Pausas Aleatórias**: 1-5 segundos variáveis
- **Checagem de Inventário**: Simula organização
- **Respostas no Chat**: Mensagens pré-configuradas
- **Movimentos Micro**: Pequenos ajustes de posição
- **Verificação de Skills**: Abre/fecha abas
- **Lista de Amigos**: Checagem periódica

## Configuração Detalhada

### Acessar Sistema
```
Menu Principal → [8] Sistema de Detecção de GM v2
```

### Menu de Configuração

#### 1. Configurar Detectores
```
[1] Gerenciar Keywords GM
├── Adicionar keywords personalizadas
├── Editar keywords existentes  
├── Ativar/Desativar por categoria
├── Buscar e filtrar keywords
├── Ver estatísticas de uso
├── Import/Export configurações
└── Reset para padrões

[2] Configurar Cores GM
├── Adicionar novas cores GM
├── Remover cores desnecessárias
├── Ajustar tolerância (HSV)
├── Testar detecção em tempo real
└── Importar perfis de cores

[3] Configurar Comportamento  
├── Thresholds de velocidade
├── Configurar seguimento
├── Distância suspeita
├── Tempo invisível
├── Mudanças rápidas
├── Perfis (Conservador/Balanceado/Agressivo)
└── Definir padrões personalizados

[4] Configurar Templates de Itens
├── Templates de verificação
├── Marcadores GM
├── Ícones de aviso
├── Efeitos especiais
├── Capturar da tela
├── Ajustar sensibilidade
└── Testar detecção
```

#### 2. Configurar Áreas
```
[1] Selecionar Área (Terminal)
[2] Editar Áreas Existentes
[3] Delimitar Áreas Visualmente ⭐ NOVO!
├── Interface drag-and-drop
├── 7 tipos de área
├── Visualização em tempo real
├── Suporte multi-monitor
└── Persistência automática
```

#### 3. Configurar Respostas
```
├── Auto-pausar bot
├── Capturar screenshot  
├── Tocar alerta sonoro
├── Mostrar popup
├── Ativar modo stealth
└── Configurar ações stealth
```

### Arquivos de Configuração

#### Configuração Principal
```json
// config/gm_detection.json
{
    "visual": {
        "color_tolerance": 20,
        "gm_colors": ["#FF0000", "#FFA500", "#FFFF00"]
    },
    "behavior": {
        "speed_threshold": 10,
        "following_threshold": 30,
        "suspicious_distance": 100
    },
    "item_detection": {
        "detection_threshold": 0.6,
        "template_threshold": 0.6
    }
}
```

#### Áreas Customizadas  
```json
// config/custom_areas.json
{
    "custom_areas": {
        "visual_área_do_jogo": {
            "name": "Área do Jogo",
            "area_type": "game_area", 
            "bounds": {
                "x": 200, "y": 26,
                "width": 1520, "height": 798
            },
            "enabled": true
        }
    }
}
```

## Como Usar

### Configuração Inicial (5 minutos)
```
1. Menu GM Detection → [3] Configurar Áreas
2. Selecionar [3] Delimitar Visualmente
3. Definir áreas: Chat, Jogo, Lista de Jogadores
4. Menu → [2] Configurar Detectores
5. Ajustar sensibilidades conforme necessário
6. Menu → [4] Configurar Respostas
7. Menu → [1] Iniciar Sistema
```

### Teste Completo do Sistema
```
1. Menu → [5] Testar Sistema
├── [1] Teste Rápido (all detectors)
├── [2] Teste Visual Específico
├── [3] Teste de Keywords
├── [4] Teste Comportamental
└── [5] Teste de Templates
```

### Capturar Templates
```
1. Menu → [6] Capturar Templates
2. Posicionar cursor sobre item GM
3. Arrastar para selecionar área
4. Salvar com nome descritivo
5. Configurar threshold
```

### Verificar Histórico
```
1. Menu → [7] Ver Histórico
├── Últimas 50 detecções
├── Timestamp e tipo
├── Nível de confiança
├── Ações executadas
└── Screenshots capturadas
```

## Níveis de Confiança

- **95-100%**: Detecção confirmada (template match + keyword)
- **85-94%**: Alta confiança (comportamento + visual)
- **70-84%**: Confiança moderada (single detector)
- **50-69%**: Baixa confiança (requer atenção)
- **<50%**: Possível falso positivo

## Performance e Otimização

### Uso de Recursos
- **CPU**: ~5-10% (detecção ativa)
- **RAM**: ~50-100MB adicional
- **Disk**: Screenshots (~1-5MB cada)

### Otimizações Implementadas
- **Cache Inteligente**: Evita reprocessamento
- **Áreas Específicas**: Não processa tela toda
- **Threading**: Detecção não bloqueia bot
- **Batch Processing**: Múltiplas detecções paralelas

### Configurações de Performance
```json
{
    "detection_interval": 1.0,     // Intervalo entre scans
    "cache_ttl": 30,              // TTL do cache (segundos)  
    "max_concurrent_detectors": 4, // Detectores simultâneos
    "screenshot_quality": 85       // Qualidade screenshots
}
```

## Arquivos e Logs

### Estrutura de Diretórios
```
gm_detection_v2/
├── templates/           # Templates de verificação
│   └── verification/    # Setas e itens GM
├── logs/               # Logs de detecção
├── screenshots/        # Screenshots automáticas  
└── cache/             # Cache de detecções
```

### Screenshots Automáticas
- **Local**: `logs/visual/gm_detection/`
- **Formato**: `gm_detection_YYYYMMDD_HHMMSS.png`
- **Metadados**: JSON com detalhes da detecção

### Logs Estruturados
```json
{
    "timestamp": "2024-01-15T10:30:45",
    "detector_type": "visual",
    "confidence": 0.87,
    "evidence": {
        "template_match": 0.85,
        "color_analysis": 0.89,
        "area": "game_area"
    },
    "actions_taken": ["pause_bot", "screenshot", "alert"]
}
```

## Troubleshooting

### Sistema não detecta GMs conhecidos
1. **Verificar áreas**: Certifique-se que áreas estão bem delimitadas
2. **Reduzir threshold**: Diminua de 0.8 para 0.6
3. **Adicionar templates**: Capture templates específicos do servidor
4. **Verificar keywords**: Adicione termos específicos

### Muitos falsos positivos
1. **Aumentar threshold**: Suba para 0.85+
2. **Refinar áreas**: Delimite áreas mais precisas
3. **Ajustar cores**: Configure tolerância de cores
4. **Filtrar keywords**: Remova termos genéricos

### Performance ruim
1. **Aumentar intervalo**: detection_interval = 2.0+
2. **Reduzir detectores**: Desative detectores desnecessários
3. **Limitar áreas**: Use áreas menores e mais específicas
4. **Limpar cache**: Limpe cache periodicamente

### Navegação não funciona
1. **Verificar templates**: Templates de setas devem estar em `gm_detection_v2/templates/verification/`
2. **Ajustar threshold**: template_threshold deve estar entre 0.5-0.8
3. **Verificar clique**: Teste o sistema de clique manualmente
4. **Calibrar centro**: Verificar se clica no centro do template

## Integração com Outros Sistemas

### Sistema de Batalha
- Pausa automática de batalhas durante verificação
- Retoma batalha após conclusão
- Prioridade: GM > Batalha > Movimento

### Sistema de Movimento  
- Para cavebot imediatamente
- Navega para item GM
- Retoma rota original após verificação

### Sistema de Heal
- Interrompe heal durante verificação GM
- Prioridade: GM > Heal > Outras ações

### Analytics
- Métricas de detecção
- Estatísticas de falsos positivos
- Performance dos detectores
- Relatórios de eficiência

## Melhores Práticas

### Para Máxima Segurança
1. **Todas as detecções ativas**: Ative os 4 detectores
2. **Threshold conservador**: 70% ou menos
3. **Áreas bem delimitadas**: Configure áreas precisas
4. **Templates atualizados**: Mantenha templates do servidor
5. **Modo stealth completo**: Ative todas as ações stealth

### Para Reduzir Falsos Positivos
1. **Threshold alto**: 85%+ para detecções
2. **Keywords específicas**: Apenas termos GM confirmados
3. **Áreas limitadas**: Delimite apenas áreas necessárias
4. **Teste regularmente**: Valide configurações periodicamente

### Para Melhor Performance
1. **Intervalo otimizado**: 1-2 segundos entre detecções
2. **Cache ativo**: Mantenha cache habilitado
3. **Áreas mínimas**: Use áreas pequenas e específicas
4. **Cleanup automático**: Configure limpeza de logs

## Limitações Conhecidas

1. **OCR Dependency**: Qualidade depende da fonte do jogo
2. **Template Variance**: Templates podem variar entre servidores
3. **Color Variance**: Cores podem mudar com shaders/filtros
4. **Performance Impact**: Usar recursos de CPU/RAM constantemente
5. **False Positives**: Configuração inadequada pode gerar falsos positivos

## Roadmap v2.1

### Funcionalidades Planejadas
- **Machine Learning**: IA para reduzir falsos positivos
- **Cloud Templates**: Templates compartilhados da comunidade
- **Advanced OCR**: Tesseract + EasyOCR híbrido
- **Mobile Notifications**: Alertas via Telegram/Discord
- **Web Dashboard**: Interface web para monitoramento
- **Auto-Learning**: Sistema que aprende com detecções

## ⚠️ Importante

**Este sistema é uma camada adicional de segurança, mas não garante 100% de proteção contra detecção por GMs.**

**Sempre use o bot com responsabilidade e esteja atento ao jogo.**

**Se um GM for detectado, responda naturalmente e evite comportamentos suspeitos.**

---

## 📞 Suporte

Para dúvidas específicas sobre o GM Detection v2.0:
1. Consulte os logs em `logs/application/gm_detection/`
2. Verifique configurações em `config/gm_detection.json`
3. Teste o sistema com `Menu → [5] Testar Sistema`
4. Consulte a documentação técnica em `docs/guides/`

**Versão**: v2.0.0  
**Última Atualização**: Janeiro 2024  
**Compatibilidade**: PokeTibia Bot v3.0+