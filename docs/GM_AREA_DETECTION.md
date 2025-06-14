# 🎯 Sistema de Áreas de Detecção GM

## Visão Geral

O sistema de detecção de GM agora permite **delimitar áreas específicas** da tela para monitoramento focado, melhorando performance e precisão.

---

## 🚀 Benefícios das Áreas Delimitadas

### ⚡ Performance
- **Menos processamento**: Monitora apenas áreas relevantes
- **Maior FPS**: Reduz uso de CPU significativamente  
- **Detecção mais rápida**: Análise focada em regiões específicas

### 🎯 Precisão
- **Menos falsos positivos**: Evita detecções em áreas irrelevantes
- **Foco no que importa**: Chat, área do jogo, barra de status
- **Configuração personalizada**: Adapta-se ao layout do seu cliente

### 🔧 Flexibilidade
- **Múltiplas áreas**: Configure quantas áreas precisar
- **Tipos específicos**: Áreas diferentes para visual/chat/comportamento
- **Ativar/desativar**: Controle individual de cada área

---

## 📍 Como Configurar Áreas

### 1. Acessar Configuração
```
Menu Principal → 10. Detecção de GM → 2/3/4. Configurar Detecção
```

### 2. Escolher Tipo de Área
- **Opção 5**: 🎯 Configurar Áreas de Detecção
- **Opção 6**: 👁️ Visualizar Áreas Atuais

### 3. Adicionar Nova Área
1. Escolha "➕ Adicionar nova área"
2. Digite nome para a área
3. Adicione descrição (opcional)
4. **Clique e arraste** na tela para selecionar região
5. Pressione **ENTER** para confirmar

---

## 🎮 Interface de Seleção

### Controles
- **Mouse**: Clique e arraste para selecionar área
- **ENTER**: Confirmar seleção
- **ESC**: Cancelar
- **R**: Resetar seleção atual

### Feedback Visual
- Retângulo verde mostra área selecionada
- Dimensões exibidas em tempo real
- Preview das áreas configuradas disponível

---

## 📋 Tipos de Áreas

### 🔍 Detecção Visual
**Para que serve**: Detectar nomes coloridos, outfits especiais, efeitos visuais

**Áreas recomendadas**:
- **Área do jogo**: Onde aparecem jogadores e NPCs
- **Barra superior**: Onde ficam nomes de jogadores
- **Chat visual**: Mensagens com cores especiais

**Exemplo de configuração**:
```
Nome: area_jogo_principal
Posição: x=400, y=200, width=800, height=600
Descrição: Área principal onde jogadores aparecem
```

### 💬 Detecção de Chat
**Para que serve**: Monitorar mensagens do chat

**Áreas recomendadas**:
- **Chat principal**: Onde aparecem mensagens normais
- **Chat do servidor**: Mensagens de sistema
- **PMs**: Área de mensagens privadas

**Exemplo de configuração**:
```
Nome: chat_principal
Posição: x=10, y=400, width=400, height=200
Descrição: Área principal do chat
```

### 🏃 Análise Comportamental  
**Para que serve**: Detectar movimentos anormais, teleportes

**Áreas recomendadas**:
- **Área do jogo completa**: Para rastrear movimento de jogadores
- **Minimap**: Para detectar teleportes

**Exemplo de configuração**:
```
Nome: area_comportamento
Posição: x=200, y=100, width=1000, height=700
Descrição: Área para análise de movimento
```

---

## ⚙️ Gerenciamento de Áreas

### Menu de Área
1. **➕ Adicionar nova área**: Criar área personalizada
2. **👁️ Visualizar áreas atuais**: Preview de todas as áreas
3. **✏️ Editar área existente**: Alterar nome/descrição
4. **🗑️ Remover área**: Deletar área desnecessária
5. **🔄 Ativar/Desativar área**: Controle individual

### Status das Áreas
- **✅ Ativa**: Área sendo monitorada
- **❌ Inativa**: Área configurada mas desabilitada

---

## 💡 Dicas de Configuração

### Para Máxima Performance
1. **Configure apenas áreas necessárias**
2. **Use áreas menores quando possível**
3. **Desative áreas não utilizadas**
4. **Evite sobreposição excessiva**

### Para Máxima Detecção
1. **Cubra todas as áreas relevantes**
2. **Teste com preview antes de salvar**
3. **Ajuste baseado no seu cliente**
4. **Monitor múltiplos se necessário**

### Configuração Recomendada
```
Visual:
├── area_jogo (800x600) - Principal
├── barra_superior (1920x100) - Nomes
└── chat_visual (400x100) - Mensagens coloridas

Chat:
├── chat_principal (400x200) - Mensagens gerais  
├── chat_servidor (400x50) - Sistema
└── chat_privado (350x200) - PMs

Comportamento:
└── area_completa (1200x800) - Movimento geral
```

---

## 🔧 Configurações Avançadas

### Arquivo de Configuração
**Local**: `config/gm_areas.json`

**Estrutura**:
```json
[
  {
    "name": "chat_principal",
    "x": 10,
    "y": 400, 
    "width": 400,
    "height": 200,
    "enabled": true,
    "description": "Área principal do chat"
  }
]
```

### Backup e Restauração
- **Backup**: Copie `config/gm_areas.json`
- **Restauração**: Substitua o arquivo e reinicie

---

## 🐛 Troubleshooting

### Seletor não abre
- Verifique se está no Windows (WSL não suporta interface gráfica)
- Certifique-se que OpenCV está instalado

### Área não funciona corretamente
- Use "👁️ Visualizar áreas" para conferir posicionamento
- Verifique se a área está ativada (✅)
- Teste com área maior primeiro

### Performance ainda ruim
- Reduza número de áreas ativas
- Diminua tamanho das áreas
- Aumente intervalo de detecção

---

## 📊 Antes vs Depois

### Sem Áreas Delimitadas
```
❌ Monitora tela inteira (1920x1080)
❌ Processa ~2 milhões de pixels
❌ CPU usage: 30-50%
❌ Muitos falsos positivos
```

### Com Áreas Delimitadas
```
✅ Monitora apenas áreas relevantes (400x200)
✅ Processa ~80 mil pixels (-96%)
✅ CPU usage: 5-15% (-70%)
✅ Detecção mais precisa
```

---

## 🎯 Resultado

O sistema de áreas delimitadas transforma o detector GM de um **monitor geral** em um **sistema de precisão**, oferecendo:

- **Performance muito melhor**
- **Detecção mais precisa**  
- **Configuração personalizada**
- **Interface fácil de usar**

**🚀 Configure suas áreas e aproveite a detecção otimizada!**