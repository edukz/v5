# Pull Request

## 📋 Descrição

Breve descrição do que este PR faz:

<!-- Descreva claramente as mudanças implementadas -->

## 🔄 Tipo de Mudança

- [ ] 🐛 Bug fix (mudança que corrige um problema)
- [ ] ✨ Nova funcionalidade (mudança que adiciona funcionalidade)
- [ ] 💥 Breaking change (mudança que quebra compatibilidade)
- [ ] 📚 Atualização de documentação
- [ ] 🎨 Melhoria de código (refactoring, formatação, etc.)
- [ ] ⚡ Melhoria de performance
- [ ] 🧪 Adição/atualização de testes
- [ ] 🔧 Alteração de configuração/build

## 🎯 Sistema Afetado

- [ ] ⚔️ Sistema de Batalha
- [ ] 🩹 Sistema de Heal
- [ ] 🛡️ GM Detection v2.0
- [ ] 📊 Analytics
- [ ] 🎮 Interface/Menu
- [ ] 🗂️ Configurações
- [ ] 🚀 Core/Framework
- [ ] 📦 Cache System
- [ ] 🧪 Testes
- [ ] 📖 Documentação

## 🧪 Testes Realizados

Descreva os testes que você executou:

- [ ] Testes unitários passam (`python -m pytest tests/`)
- [ ] Testes de integração passam
- [ ] Testado manualmente no jogo
- [ ] Verificado imports (`python -c "import bot_core"`)
- [ ] Verificado configurações JSON válidas
- [ ] Testado com Python 3.8+

**Cenários testados:**
- [ ] Cenário 1: ...
- [ ] Cenário 2: ...

## 📝 Checklist

### Código
- [ ] Código segue o padrão do projeto
- [ ] Adicionei comentários em código complexo
- [ ] Removi código não utilizado
- [ ] Atualizei versões se necessário

### Logging
- [ ] Uso `self.logger` ao invés de `logger` global
- [ ] Migrei `print()` para `ui_logger` onde apropriado
- [ ] Mensagens de log são informativas

### Configuração
- [ ] Arquivos JSON são válidos
- [ ] Configurações backward-compatible
- [ ] Valores padrão sensatos

### Documentação
- [ ] Atualizei README se necessário
- [ ] Atualizei docstrings
- [ ] Adicionei comentários explicativos

### Segurança
- [ ] Não expus informações sensíveis
- [ ] Validei inputs do usuário
- [ ] Usei práticas seguras

## 📊 Impacto na Performance

- [ ] ✅ Sem impacto negativo
- [ ] ⚡ Melhoria de performance
- [ ] ⚠️ Possível impacto (explicar abaixo)

**Detalhes:**
<!-- Se há impacto na performance, explique -->

## 🔗 Issues Relacionadas

Resolve: #ISSUE_NUMBER
Relacionado a: #ISSUE_NUMBER

## 📸 Screenshots/Videos

<!-- Se aplicável, adicione screenshots ou videos demonstrando a funcionalidade -->

## 📋 Notas para Review

<!-- Informações importantes para o revisor -->

### Pontos de Atenção
- [ ] Verificar arquivo X
- [ ] Validar configuração Y
- [ ] Testar cenário Z

### Perguntas para o Revisor
- [ ] Abordagem implementada faz sentido?
- [ ] Há algo que poderia ser melhorado?
- [ ] Documentação está clara?

## 🚀 Deploy/Release Notes

<!-- Para mudanças que afetam usuários finais -->

**Versão sugerida:** v3.X.X

**Notas de release:**
- ✨ Nova funcionalidade: ...
- 🐛 Correção: ...
- ⚡ Melhoria: ...

## ⚠️ Breaking Changes

<!-- Se há breaking changes, liste aqui -->

- [ ] ❌ Nenhuma breaking change
- [ ] ⚠️ Mudança na API: ...
- [ ] ⚠️ Mudança na configuração: ...
- [ ] ⚠️ Mudança nos requisitos: ...

---

**Checklist final:**
- [ ] PR está pronto para review
- [ ] Todos os checks automáticos passaram
- [ ] Documentação está atualizada
- [ ] Testado adequadamente