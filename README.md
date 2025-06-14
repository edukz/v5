# 🎮 PokeTibia Bot v4.0 - Proteção Anti-Loop e Reprodução Inteligente

<div align="center">
  
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)
[![Size](https://img.shields.io/badge/Size-~157MB-orange.svg)](docs/installation/WINDOWS_SETUP.md)

Bot automatizado para PokeTibia com **arquitetura modular MVC**, sistema avançado de gravação/reprodução de caminhos, **sistema de batalha automático com captura drag-and-slide**, pathfinding inteligente A*, sistema de heal com OCR, detecção de GM e interface intuitiva. Desenvolvido em Python com foco em precisão, segurança e facilidade de uso.

[Instalação](#-instalação-rápida) • [Funcionalidades](#-funcionalidades-principais) • [Como Usar](#-como-usar) • [Documentação](docs/README.md) • [Contribuir](#-contribuindo)

</div>

---

## 🆕 **Novidades v4.0**

### 🪜 **Sistema de Proteção Anti-Loop de Escadas**
- **Cooldown Inteligente**: Pausa configurável (1.5s padrão) após usar escadas
- **Validação de Andar**: Verificação automática de mudança de Z
- **Compatibilidade Retroativa**: Funciona com caminhos antigos e novos
- **Detecção de Falhas**: Identifica escadas que não funcionaram
- **Configuração Flexível**: Pode ser ajustado ou desabilitado via config

### ⚡ **Reprodução Melhorada**
- **Modo Dry-Run**: Simulação completa sem comandos reais (`--dry-run`)
- **Detecção Inteligente**: Considera mudança de Z como sucesso de escada
- **Logs Detalhados**: Sistema de waypoint logging para debug
- **Hotkeys Adaptativas**: Desabilitadas automaticamente em ambientes sem permissão

## 📖 **Funcionalidades Principais v3.0**

### ⚔️ **Sistema de Batalha Completo**
- **Captura Drag-and-Slide**: Interface visual intuitiva para capturar templates de Pokémon
- **Detecção Visual Avançada**: Template matching multi-escala com OpenCV otimizado
- **Múltiplos Templates**: Suporte para vários Pokémon (Ponyta, Xatu) com escalas automáticas
- **Hotkeys Inteligentes**: Sequências configuráveis com input em background
- **Máquina de Estados**: Coordenação robusta com recovery automático
- **Analytics de Batalha**: Estatísticas detalhadas de performance

### 🏗️ **Arquitetura MVC Refatorada**
- **8 Controllers Especializados**: Separação completa de lógica e interface
- **Menus Modulares**: Interface baseada em classes com herança
- **66+ Testes Unitários**: Cobertura completa de funcionalidades
- **Sistema de Logging Padronizado**: UI Logger centralizado com 500+ prints migrados
- **Redução de Código**: `start_bot.py` de 1328 → 71 linhas (**95% menor!**)

### 🚀 **Otimizações de Performance**
- **Tamanho Ultra-Leve**: Apenas ~157 MB instalado completo
- **PathCache Inteligente**: Cache de caminhos com algoritmo A*
- **Sistema de Cache Unificado**: Cache system avançado com políticas de expiração
- **Detecção Assíncrona**: Threads separadas para não bloquear execução
- **Sistema de Logs Rotativo**: Gerenciamento automático de espaço

### 🛡️ **GM Detection v2.0 (Nova Arquitetura)**
- **Detecção Multi-Modal**: Visual, chat, comportamental e itens
- **Arquitetura Limpa**: Domain-driven design com interfaces bem definidas
- **Seletor Visual Avançado**: Interface drag-and-drop para delimitação de áreas
- **Sistema de Templates**: Detecção baseada em templates visuais com verificação automática
- **Gerenciamento de Keywords**: Sistema completo de palavras-chave GM
- **Configuração Visual de Cores**: Detector de cores GM com tolerância ajustável
- **Detector Comportamental**: Análise de padrões de movimento e teleporte
- **Detector de Itens**: Templates configuráveis para setas e itens de verificação
- **Navegação Automática**: Clique automático preciso em itens GM detectados
- **Resposta Inteligente**: Sistema automatizado de respostas com modo stealth

### 💻 **Sistemas Auxiliares Modernizados**
- **Adaptive Timing**: Sistema inteligente de temporização adaptativa
- **Memory Scanner Compatibility**: Compatibilidade aprimorada com scanners de memória
- **Analytics Avançado**: Sistema completo de métricas e relatórios
- **Waypoints System**: Gerenciamento avançado de pontos de referência

---

## ✨ **Funcionalidades Principais**

### 🎯 **Core - Movimento e Navegação**
- **Gravação de Caminhos**: Grave rotas complexas com precisão de coordenadas
- **Reprodução Inteligente**: Sistema de waypoints com detecção de obstáculos
- **Pathfinding A***: Navegação automática entre pontos com desvio de obstáculos
- **Sistema de Favoritos**: Salve e organize suas rotas mais usadas
- **Editor Visual**: Visualize e edite caminhos com interface ASCII

### ⚔️ **Sistema de Batalha Automático**
- **Detecção Visual de Pokémon**: Identifica quantidade de Pokémon na tela
- **Templates Customizáveis**: Capture seus próprios Pokémon com drag-and-slide
- **Hotkeys Automáticas**: Execute sequências de ataques configuráveis
- **Integração com Movimento**: Pausa automática durante batalhas
- **Modo Background**: Funciona mesmo com jogo minimizado

### 🩹 **Sistema de Heal Inteligente**
- **OCR Avançado**: Múltiplas configurações de OCR com Tesseract otimizado
- **Debug Visual**: Sistema completo de debug com imagens salvas
- **Heal Automático**: Sistema de heal integrado com cavebot
- **Multi-Threading**: Monitoramento em background sem interferir no jogo
- **Sequência Completa**: Pausa cavebot → Limpa área → Heal → Retoma
- **Integração com Batalha**: Prioridades dinâmicas durante combate

### 🛡️ **Detecção de GM v2.0 (Arquitetura Moderna)**
- **4 Tipos de Detecção**: Visual, Chat, Comportamental e Itens
- **Seletor Visual de Áreas**: Interface Tkinter para delimitação precisa de regiões
- **Template Matching Avançado**: Sistema baseado em templates visuais com múltiplas escalas
- **Gerenciamento Completo de Keywords**: 200+ funcionalidades de palavras-chave GM
- **Detector de Cores Configurável**: HSV color space com tolerância ajustável
- **Análise Comportamental**: Detecção de teleporte, velocidade e padrões suspeitos
- **Templates de Verificação**: Sistema completo para setas e itens GM
- **Navegação Automática**: Clique preciso no centro de itens detectados
- **OCR Service**: Leitura inteligente de texto na tela
- **Composite Detector**: Combinação de múltiplos detectores
- **Response System**: Sistema automatizado de respostas com modo stealth
- **Event Service**: Sistema de eventos para integração
- **Cache Integration**: Cache inteligente para otimização

### 📊 **Analytics e Estatísticas Avançadas**
- **Dashboard Completo**: Visualize todas as métricas em tempo real
- **Múltiplos Sistemas**: Analytics de batalha, waypoints, timing e cache
- **Histórico de Sessões**: Acompanhe evolução e performance
- **Relatórios Detalhados**: Exportação de dados para análise
- **Métricas de Eficiência**: XP/hora, mortes, recursos usados
- **Storage Otimizado**: Sistema de armazenamento com rotação automática

### 🎮 **Recursos Avançados**
- **Modo Background**: Funciona sem foco na janela do jogo
- **Multi-Perfil**: Suporte para diferentes configurações por personagem
- **Auto-Detecção de Memória**: Scanner automático de endereços
- **Sistema de Logs Padronizado**: UI Logger centralizado com 500+ prints migrados
- **Interface Limpa**: Sistema ui_logger com mensagens padronizadas
- **Timing Adaptativo**: Sistema que adapta velocidade baseado no contexto
- **Cache Inteligente**: Sistema unificado de cache para melhor performance
- **Integração Total**: Todos os sistemas integrados de forma transparente

---

## 💻 **Requisitos do Sistema**

### **Mínimos**
- **OS**: Windows 10/11 (64-bit)
- **RAM**: 2GB (bot usa ~200MB)
- **CPU**: Dual-core 2.0GHz
- **Armazenamento**: 200MB livres
- **Python**: 3.8+ (incluído no installer)

### **Recomendados**
- **RAM**: 4GB+
- **Resolução**: 1920x1080
- **Jogo**: PokeAlliance em modo janela

---

## 🚀 **Instalação Rápida**

### **Opção 1: Installer Automático (Recomendado)**
```bash
# Download do installer
https://github.com/seu-usuario/poketibia-bot/releases/latest

# Execute o installer
PoketibiaBotSetup.exe

# O installer irá:
# ✅ Instalar Python portável
# ✅ Instalar todas as dependências
# ✅ Configurar o ambiente
# ✅ Criar atalhos
```

### **Opção 2: Instalação Manual**
```bash
# Clone o repositório
git clone https://github.com/seu-usuario/poketibia-bot.git
cd poketibia-bot

# Crie ambiente virtual
python -m venv venv
venv\Scripts\activate

# Instale dependências
pip install -r requirements.txt

# Execute o bot
python start_bot.py
```

---

## 🎮 **Como Usar**

### **1️⃣ Configuração Inicial (2 minutos)**
```
1. Abra o jogo PokeAlliance
2. Execute o bot
3. O sistema irá auto-detectar o jogo
4. Siga o wizard de configuração de memória
5. Pronto! Bot configurado
```

### **2️⃣ Gravando um Caminho**
```
Menu Principal → [1] Gravar Novo Caminho
→ Pressione F8 para iniciar/parar gravação
→ Ande pelo mapa normalmente
→ F8 novamente para finalizar
→ Salve com um nome descritivo
```

### **3️⃣ Configurando Sistema de Batalha**
```
Menu Principal → [3] Sistema de Batalha
→ [1] Capturar Templates (arraste sobre Pokémon)
→ [2] Configurar Região de Detecção
→ [3] Configurar Hotkeys (F1-F5 + Space)
→ [4] Testar Detecção (com múltiplos templates)
→ [6] Ativar Sistema
```

### **4️⃣ Configurando Sistema de Heal**
```
Menu Principal → [7] Configurações → [4] Heal
→ [1] Configurar Região HP
→ [2] Testar OCR
→ [3] Configurar Thresholds
→ [4] Ativar Monitoramento
```

### **5️⃣ Configurando Detecção de GM v2.0**
```
Menu Principal → [8] Sistema de Detecção de GM v2
→ [2] Configurar Detectores:
  • [1] Gerenciar Keywords GM (200+ funções)
  • [2] Configurar Cores GM (HSV + tolerância)
  • [3] Configurar Comportamento (teleporte/velocidade)
  • [4] Configurar Templates de Itens
→ [3] Configurar Áreas:
  • [3] Delimitar Áreas Visualmente (interface drag-drop)
→ [4] Configurar Respostas (modo stealth)
→ [5] Testar Sistema (detecção em tempo real)
→ [6] Capturar Templates de Verificação
→ [1] Ativar Sistema
```

### **6️⃣ Executando o Bot**
```
Menu Principal → [2] Executar Caminho
→ Selecione o caminho desejado
→ Configure opções (loop, batalha, heal)
→ F8 para iniciar execução
```

### **7️⃣ Monitorando Performance**
```
Menu Principal → [6] Analytics & Estatísticas
→ Visualize métricas em tempo real
→ Acompanhe histórico de sessões
→ Exporte relatórios detalhados
```

---

## 📁 **Estrutura do Projeto**

```
poketibia-bot/
├── 🎮 bot_core/              # Núcleo do sistema MVC
│   ├── controllers/           # Lógica de negócio (8 controllers)
│   ├── menu/                  # Interface do usuário
│   └── ui/                    # Componentes visuais
│
├── ⚔️ battle/                # Sistema de batalha
│   ├── battle_detector.py     # Detecção visual OpenCV
│   ├── battle_system.py       # Coordenador central
│   ├── hotkey_system.py       # Execução de hotkeys
│   ├── template_capture.py    # Sistema drag-and-slide
│   └── templates/             # Templates de Pokémon
│
├── 🩹 heal/                  # Sistema de heal
│   ├── heal_system.py         # Lógica principal
│   ├── ocr_reader.py          # Leitura OCR
│   └── hp_region_selector.py  # Seletor visual
│
├── 🛡️ gm_detection_v2/       # Detecção de GM v2.0 (Nova Arquitetura)
│   ├── core/                  # Entidades e casos de uso
│   ├── infrastructure/        # Detectores e serviços
│   ├── application/           # Engine de detecção
│   ├── integration/           # Integração com bot e cache
│   └── ui/                    # Seletores de área avançados
│
├── 🧠 adaptive_timing/       # Sistema de Timing Adaptativo
│   ├── core/                  # Engine principal de timing
│   ├── detectors/             # Detectores de jogo/rede/sistema
│   ├── optimizers/            # Otimizadores de timing
│   └── analytics/             # Analytics de timing
│
├── 💾 cache/                 # Sistema de Cache Unificado
│   ├── unified_manager.py     # Gerenciador principal
│   ├── policies.py            # Políticas de cache
│   ├── metrics.py             # Métricas de performance
│   └── integration.py         # Integração com outros sistemas
│
├── 📍 waypoints/             # Sistema de Waypoints
│   ├── core/                  # Gerenciamento de waypoints
│   ├── analytics/             # Analytics de waypoints
│   ├── detectors/             # Detecção de waypoints
│   └── optimization/          # Otimização de rotas
│
├── 🏃 movement/              # Sistema de movimento
│   ├── core/                  # Motor de movimento
│   ├── pathfinding/           # Algoritmo A*
│   └── input/                 # Controle de input
│
├── 📊 analytics/             # Sistema de analytics
│   ├── analytics_manager.py   # Gerenciador principal
│   ├── metrics.py             # Cálculo de métricas
│   └── storage.py             # Armazenamento de dados
│
├── ⚙️ config/                # Configurações
│   ├── config.json            # Configuração principal
│   ├── memory/                # Auto-detecção de memória
│   └── profiles.json          # Perfis de usuário
│
├── 📝 paths/                 # Caminhos salvos
├── 📄 logs/                  # Sistema de logs
├── 🧪 tests/                 # Testes unitários
└── 📚 docs/                  # Documentação completa
    ├── guides/                # Guias de uso
    ├── tutorials/             # Tutoriais detalhados
    └── installation/          # Guias de instalação
```

---

## 📊 **Estatísticas do Projeto**

- **Linguagem**: Python 3.8+
- **Linhas de Código**: ~18.000+ (com novas funcionalidades)
- **Arquivos Python**: 120+
- **Testes**: 66+ testes unitários
- **Cobertura**: ~85%
- **Prints Migrados**: 500+ para sistema ui_logger padronizado
- **Tamanho**: ~157MB instalado
- **Performance**: <200MB RAM em uso
- **Sistemas Principais**: 8+ sistemas especializados

---

## 🤝 **Contribuindo**

Contribuições são bem-vindas! Por favor, leia nosso [Guia de Contribuição](CONTRIBUTING.md) antes de enviar PRs.

### **Como Contribuir**
1. Fork o projeto
2. Crie sua branch (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

### **Áreas que Precisam de Ajuda**
- 🌍 Traduções para outros idiomas
- 🧪 Mais testes unitários
- 📚 Melhorias na documentação
- 🎨 Interface gráfica (GUI)
- 🐛 Correção de bugs

---

## 📜 **Licença**

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## 🙏 **Agradecimentos**

- Comunidade PokeTibia por feedback e sugestões
- Contribuidores do projeto
- Bibliotecas open source utilizadas

---

## ⚠️ **Aviso Legal**

Este bot é apenas para fins educacionais. O uso de bots pode violar os termos de serviço do jogo. Use por sua própria conta e risco. Os desenvolvedores não se responsabilizam por banimentos ou outras consequências.

---

<div align="center">
  
**[⬆ Voltar ao Topo](#-poketibia-bot-v30---arquitetura-modular-mvc)**

Desenvolvido por d3d0s.

</div>