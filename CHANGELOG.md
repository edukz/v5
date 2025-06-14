# 📝 Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Unreleased]

### 🆕 Adicionado
- Documentação completa: TROUBLESHOOTING.md, FAQ.md, INITIAL_SETUP.md
- Guia de contribuição (CONTRIBUTING.md)
- Tutorial básico para novos usuários
- Sistema de cache LRU para otimização de performance

### 🔧 Corrigido
- Links quebrados na documentação principal
- Referências para arquivos inexistentes

### 📝 Documentação
- Criados 6 novos arquivos de documentação essenciais
- Melhorada organização e navegação dos docs

---

## [3.0.0] - 2024-06-01

### 🎉 Mudanças Principais
- **Arquitetura MVC Completa**: Refatoração total do código para padrão MVC
- **Sistema de Batalha v2.0**: Novo sistema com captura drag-and-slide
- **GM Detection v2.0**: Arquitetura limpa com detecção multi-modal
- **Redução Massiva**: start_bot.py reduzido de 1328 → 71 linhas (95% menor!)

### 🆕 Adicionado
- **Sistema de Controllers**: 8 controllers especializados
  - AnalyticsController
  - BattleController
  - ConfigController
  - FavoritesController
  - HealController
  - PathController
  - PlaybackController
  - RecordingController
- **Sistema de Menus Modular**: Interface baseada em classes com herança
- **66+ Testes Unitários**: Cobertura completa de funcionalidades
- **UI Logger**: Sistema centralizado com 500+ prints migrados
- **PathCache Inteligente**: Cache de caminhos com algoritmo A*
- **Adaptive Timing**: Sistema inteligente de temporização
- **Cache Unificado**: Sistema avançado com políticas de expiração
- **Templates Multi-escala**: Suporte para variações de tamanho
- **Seletor Visual de Áreas**: Interface drag-and-drop para GM detection
- **Analytics Dashboard**: Visualização em tempo real de métricas

### 🔄 Alterado
- Migração completa para arquitetura MVC
- Sistema de batalha agora usa OpenCV otimizado
- GM Detection reescrito com Domain-Driven Design
- Logs agora são rotativos e categorizados
- Memory Scanner com auto-detecção melhorada
- Interface de usuário completamente reformulada

### 🔧 Corrigido
- Vazamentos de memória em threads de longa duração
- Problemas de sincronização em sistemas paralelos
- Falsos positivos na detecção de GM
- Performance do template matching
- Compatibilidade com Windows 11

### 🗑️ Removido
- Código legado do sistema antigo
- Dependências desnecessárias
- Arquivos de configuração obsoletos
- Sistema de logs antigo

### 🔒 Segurança
- Validação aprimorada de inputs
- Sanitização de caminhos de arquivo
- Proteção contra injeção em comandos
- Criptografia de dados sensíveis

---

## [2.5.0] - 2024-03-15

### 🆕 Adicionado
- Sistema básico de waypoints
- Detecção simples de obstáculos
- Backup automático de configurações

### 🔄 Alterado
- Melhorada precisão do OCR
- Otimizado consumo de CPU

### 🔧 Corrigido
- Bug no sistema de heal
- Problema com hotkeys customizadas

---

## [2.0.0] - 2024-01-10

### 🎉 Mudanças Principais
- Primeira versão modular do bot
- Sistema de plugins básico

### 🆕 Adicionado
- Sistema de gravação/reprodução
- OCR básico para HP
- Detecção simples de batalha
- Menu em terminal

### 🔄 Alterado
- Migração de script único para módulos
- Nova estrutura de diretórios

---

## [1.0.0] - 2023-11-01

### 🎉 Lançamento Inicial
- Funcionalidades básicas de automação
- Suporte para movimento simples
- Configuração manual

---

## Convenções

### Tipos de Mudança
- 🆕 **Adicionado** para novas funcionalidades
- 🔄 **Alterado** para mudanças em funcionalidades existentes
- 🗑️ **Removido** para funcionalidades removidas
- 🔧 **Corrigido** para correções de bugs
- 🚨 **Obsoleto** para funcionalidades que serão removidas
- 🔒 **Segurança** para vulnerabilidades corrigidas
- 📝 **Documentação** para mudanças apenas na documentação

### Versionamento
- **MAJOR.MINOR.PATCH**
- **MAJOR**: Mudanças incompatíveis na API
- **MINOR**: Funcionalidades adicionadas de forma compatível
- **PATCH**: Correções de bugs compatíveis

---

[Unreleased]: https://github.com/seu-repo/poketibia-bot/compare/v3.0.0...HEAD
[3.0.0]: https://github.com/seu-repo/poketibia-bot/compare/v2.5.0...v3.0.0
[2.5.0]: https://github.com/seu-repo/poketibia-bot/compare/v2.0.0...v2.5.0
[2.0.0]: https://github.com/seu-repo/poketibia-bot/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/seu-repo/poketibia-bot/releases/tag/v1.0.0