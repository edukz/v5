# 📚 Documentação do PokeTibia Bot v3.0

Bem-vindo à documentação completa do PokeTibia Bot! Aqui você encontrará todos os guias, tutoriais e referências técnicas necessárias para utilizar e desenvolver o bot.

## 📖 Índice de Documentação

### 🚀 **Começando**
- [Instalação no Windows](installation/WINDOWS_SETUP.md) - Guia completo de instalação
- [Configuração Inicial](guides/INITIAL_SETUP.md) - Primeiros passos após instalação
- [Tutorial Básico](tutorials/BASIC_TUTORIAL.md) - Aprenda o essencial em 10 minutos

### 🏗️ **Arquitetura e Design**
- [Arquitetura MVC](ARCHITECTURE.md) - Visão geral da arquitetura modular
- [Estrutura do Projeto](PROJECT_STRUCTURE.md) - Organização de diretórios e arquivos
- [Sistema de Logging](LOGGING_SYSTEM.md) - Como funciona o sistema de logs
- [Fluxo de Dados](DATA_FLOW.md) - Como os dados fluem entre componentes

### ⚔️ **Sistema de Batalha**
- [Sistema de Batalha Completo](BATTLE_SYSTEM.md) - Documentação completa do sistema
- [Captura de Templates](TEMPLATE_CAPTURE_GUIDE.md) - Como usar o drag-and-slide
- [Configuração de Hotkeys](HOTKEY_CONFIGURATION.md) - Personalize suas sequências
- [Integração com Movimento](BATTLE_MOVEMENT_INTEGRATION.md) - Como funciona a pausa automática

### 🩹 **Sistema de Heal**
- [Sistema de Heal Automático](HEAL_SYSTEM.md) - Configuração e uso
- [OCR de HP/Mana](OCR_SETUP.md) - Como configurar leitura de valores
- [Configuração de Thresholds](HEAL_THRESHOLDS.md) - Ajuste fino do sistema

### 🛡️ **Detecção de GM v2.0 (Nova Arquitetura)**
- [Sistema de Detecção de GM v2.0](GM_DETECTION_SYSTEM.md) - Documentação completa da v2.0
- [Sistema de Áreas Visuais](VISUAL_AREA_SYSTEM.md) - Delimitação drag-and-drop ⭐ NOVO!
- [Configuração de Detectores](GM_DETECTORS_CONFIG.md) - Keywords, cores, comportamento e templates
- [Navegação Automática GM](GM_AUTO_NAVIGATION.md) - Sistema de clique automático em itens
- [Configuração de Áreas](GM_AREA_DETECTION.md) - Defina zonas de monitoramento (legado)
- [Respostas Automáticas](GM_RESPONSE_SYSTEM.md) - Configure ações de segurança

### 📊 **Analytics e Estatísticas**
- [Sistema de Analytics](ANALYTICS_SYSTEM.md) - Métricas e relatórios
- [Dashboard de Performance](ANALYTICS_DASHBOARD.md) - Visualize seus dados
- [Exportação de Dados](DATA_EXPORT.md) - Como exportar estatísticas

### 🛤️ **Sistema de Caminhos**
- [Gravação de Caminhos](PATH_RECORDING.md) - Como gravar rotas eficientes
- [Editor Visual](VISUAL_EDITOR_GUIDE.md) - Edite caminhos visualmente
- [Otimizador de Rotas](PATH_OPTIMIZER.md) - Melhore seus caminhos automaticamente
- [Sistema de Favoritos](FAVORITES_SYSTEM.md) - Organize suas rotas

### 🎮 **Funcionalidades Avançadas**
- [Modo Background](BACKGROUND_MODE_GUIDE.md) - Use o bot com jogo minimizado
- [Auto-Detecção de Memória](AUTO_DETECTION_GUIDE.md) - Scanner automático
- [Perfis de Configuração](PROFILES_GUIDE.md) - Multi-personagem
- [Configurações de Timing](TIMING_CONFIGURATIONS.md) - Ajuste fino de performance

### 🧪 **Desenvolvimento e Testes**
- [Guia de Testes](TEST_GUIDE.md) - Como executar testes unitários
- [Estratégia de Testes](TEST_STRATEGY.md) - Nossa abordagem de qualidade
- [Guia de Contribuição](../CONTRIBUTING.md) - Como contribuir com o projeto
- [API Reference](API_REFERENCE.md) - Documentação técnica das classes

### 🔧 **Troubleshooting**
- [Problemas Comuns](TROUBLESHOOTING.md) - Soluções para erros frequentes
- [Debug Avançado](DEBUG_GUIDE.md) - Como debugar problemas complexos
- [FAQ](FAQ.md) - Perguntas frequentes

### 📝 **Guias Específicos**
- [Validações e UX](VALIDATIONS_AND_UX.md) - Sistema de validação de entrada
- [Sistema de Captura](CAPTURE_SYSTEM.md) - Captura de Pokémon mortos (descontinuado)
- [Novos Recursos v3.0](NEW_FEATURES_GUIDE.md) - O que há de novo nesta versão

## 🗂️ Estrutura da Documentação

```
docs/
├── README.md                    # Este arquivo (índice principal)
├── guides/                      # Guias práticos
│   ├── INITIAL_SETUP.md
│   └── SISTEMA_PRONTO.md
├── installation/                # Guias de instalação
│   ├── WINDOWS_SETUP.md
│   └── INSTALACAO_WINDOWS.md
├── tutorials/                   # Tutoriais passo-a-passo
│   └── BASIC_TUTORIAL.md
└── *.md                        # Documentação técnica específica
```

## 🔍 Como Navegar

1. **Novo usuário?** Comece com [Instalação](installation/WINDOWS_SETUP.md) → [Configuração Inicial](guides/INITIAL_SETUP.md) → [Tutorial Básico](tutorials/BASIC_TUTORIAL.md)

2. **Quer entender a arquitetura?** Leia [Arquitetura MVC](ARCHITECTURE.md) e [Estrutura do Projeto](PROJECT_STRUCTURE.md)

3. **Configurando recursos específicos?** Vá direto para a seção correspondente (Batalha, Heal, GM, etc)

4. **Problemas?** Consulte [Troubleshooting](TROUBLESHOOTING.md) ou [FAQ](FAQ.md)

## 📊 Status da Documentação

| Seção | Status | Atualizada |
|-------|--------|------------|
| Core/Movimento | ✅ Completa | v3.0 |
| Sistema de Batalha | ✅ Completa | v3.0 |
| Sistema de Heal | ✅ Completa | v2.1 |
| Detecção de GM v2.0 | ✅ Completa | v2.0 |
| Analytics | ✅ Completa | v2.1 |
| Instalação | ✅ Completa | v3.0 |
| Troubleshooting | 🔄 Em progresso | - |

## 🤝 Contribuindo com a Documentação

Encontrou algo desatualizado ou confuso? Ajude-nos a melhorar!

1. Abra uma issue descrevendo o problema
2. Ou envie um PR com a correção
3. Use português claro e exemplos práticos

## 📞 Suporte

- **Issues**: [GitHub Issues](https://github.com/seu-usuario/poketibia-bot/issues)
- **Discussões**: [GitHub Discussions](https://github.com/seu-usuario/poketibia-bot/discussions)
- **Discord**: [Servidor da Comunidade](https://discord.gg/poketibia)

---

<div align="center">

**[↩️ Voltar ao README Principal](../README.md)**

</div>