# 🤝 Guia de Contribuição - PokeTibia Bot

Obrigado por considerar contribuir para o PokeTibia Bot! Este documento explica como você pode ajudar a melhorar o projeto.

## 📋 Índice

- [Código de Conduta](#código-de-conduta)
- [Como Posso Contribuir?](#como-posso-contribuir)
- [Configurando o Ambiente de Desenvolvimento](#configurando-o-ambiente-de-desenvolvimento)
- [Diretrizes de Desenvolvimento](#diretrizes-de-desenvolvimento)
- [Processo de Submissão](#processo-de-submissão)
- [Padrões de Código](#padrões-de-código)
- [Documentação](#documentação)

---

## 📜 Código de Conduta

### Nossos Princípios
- 🤝 Seja respeitoso e inclusivo
- 💬 Comunicação clara e construtiva
- 🎯 Foco na melhoria do projeto
- 🚫 Não toleramos assédio ou discriminação

### Comportamento Esperado
- Use linguagem acolhedora e inclusiva
- Respeite diferentes pontos de vista
- Aceite críticas construtivas graciosamente
- Foque no que é melhor para a comunidade

---

## 🎯 Como Posso Contribuir?

### 🐛 Reportando Bugs
Encontrou um bug? Ajude-nos a corrigi-lo!

1. **Verifique se já foi reportado**:
   - Procure nas [Issues](https://github.com/seu-repo/issues) existentes

2. **Crie uma nova issue** com:
   ```markdown
   ### Descrição do Bug
   Descreva claramente o problema
   
   ### Passos para Reproduzir
   1. Vá para '...'
   2. Clique em '...'
   3. Role até '...'
   4. Veja o erro
   
   ### Comportamento Esperado
   O que deveria acontecer
   
   ### Comportamento Atual
   O que está acontecendo
   
   ### Screenshots
   Se aplicável, adicione screenshots
   
   ### Ambiente
   - OS: [ex: Windows 10]
   - Python: [ex: 3.8.0]
   - Versão do Bot: [ex: v3.0]
   
   ### Logs
   ```
   Cole logs relevantes aqui
   ```
   ```

### 💡 Sugerindo Melhorias
Tem uma ideia para melhorar o bot?

1. **Verifique sugestões existentes**
2. **Abra uma issue** do tipo "Feature Request":
   ```markdown
   ### Descrição da Feature
   Explicação clara da funcionalidade
   
   ### Motivação
   Por que isso seria útil?
   
   ### Implementação Sugerida
   Como você imagina que funcionaria
   
   ### Alternativas Consideradas
   Outras formas de resolver o problema
   ```

### 🔧 Contribuindo com Código

#### Para Pequenas Correções:
1. Fork o repositório
2. Crie sua branch: `git checkout -b fix/nome-do-bug`
3. Faça suas alterações
4. Commit: `git commit -m "Fix: descrição do bug"`
5. Push: `git push origin fix/nome-do-bug`
6. Abra um Pull Request

#### Para Novas Features:
1. **Discuta primeiro**: Abra uma issue para discussão
2. Fork e crie branch: `git checkout -b feature/nova-feature`
3. Desenvolva seguindo nossos padrões
4. Adicione testes
5. Atualize documentação
6. Commit e Push
7. Abra Pull Request detalhado

---

## 🛠️ Configurando o Ambiente de Desenvolvimento

### 1. Fork e Clone
```bash
# Fork pelo GitHub, então:
git clone https://github.com/SEU-USUARIO/poketibia-bot.git
cd poketibia-bot
git remote add upstream https://github.com/ORIGINAL/poketibia-bot.git
```

### 2. Ambiente Virtual
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Instalar dependências
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 3. Configurar Pre-commit Hooks
```bash
# Instalar pre-commit
pip install pre-commit

# Configurar hooks
pre-commit install
```

### 4. Executar Testes
```bash
# Todos os testes
pytest

# Com coverage
pytest --cov=. --cov-report=html

# Testes específicos
pytest tests/test_battle.py
```

---

## 📐 Diretrizes de Desenvolvimento

### Arquitetura MVC
O projeto segue arquitetura MVC. Mantenha:
- **Models**: Lógica de dados em classes apropriadas
- **Views**: Interface em `bot_core/menu/`
- **Controllers**: Lógica de negócio em `bot_core/controllers/`

### Estrutura de Arquivos
```
nova_feature/
├── __init__.py
├── core/           # Lógica principal
├── tests/          # Testes unitários
└── docs/           # Documentação
```

### Princípios SOLID
- **S**ingle Responsibility
- **O**pen/Closed
- **L**iskov Substitution
- **I**nterface Segregation
- **D**ependency Inversion

### Exemplo de Novo Módulo
```python
# nova_feature/core/feature_manager.py
from typing import Optional, List
from utils.logging_utils import get_logger

class FeatureManager:
    """Gerenciador para nova funcionalidade."""
    
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self._initialized = False
    
    def initialize(self) -> bool:
        """Inicializa a funcionalidade."""
        try:
            # Sua lógica aqui
            self._initialized = True
            self.logger.info("Feature inicializada com sucesso")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao inicializar: {e}")
            return False
```

---

## 📝 Padrões de Código

### Python Style Guide
Seguimos PEP 8 com algumas extensões:

```python
# ✅ BOM
class BattleDetector:
    """Detecta batalhas no jogo."""
    
    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold
        self.logger = get_logger(self.__class__.__name__)
    
    def detect_pokemon(self, screenshot: np.ndarray) -> List[Detection]:
        """
        Detecta Pokémon na screenshot.
        
        Args:
            screenshot: Array numpy da captura de tela
            
        Returns:
            Lista de detecções encontradas
        """
        # Implementação
        pass

# ❌ RUIM
class battle_detector:
    def __init__(self,threshold=0.8):
        self.threshold=threshold
    def detectPokemon(self,ss):
        # sem docstring
        pass
```

### Convenções de Nomenclatura
- **Classes**: PascalCase (`BattleSystem`)
- **Funções/Métodos**: snake_case (`calculate_damage`)
- **Constantes**: UPPER_SNAKE_CASE (`MAX_RETRIES`)
- **Privados**: Prefixo underscore (`_internal_method`)

### Type Hints
Use type hints sempre que possível:
```python
from typing import Dict, List, Optional, Union

def process_data(
    input_data: Dict[str, Any],
    options: Optional[Dict[str, str]] = None
) -> Union[str, List[str]]:
    """Processa dados com opções opcionais."""
    pass
```

### Imports
Organize imports em grupos:
```python
# 1. Standard library
import os
import sys
from typing import List, Dict

# 2. Third-party
import numpy as np
import cv2

# 3. Local
from utils.logging_utils import get_logger
from core.interfaces import BaseDetector
```

---

## 🚀 Processo de Submissão

### 1. Antes de Submeter
- [ ] Código segue os padrões do projeto
- [ ] Todos os testes passam
- [ ] Novos testes foram adicionados
- [ ] Documentação foi atualizada
- [ ] Commits têm mensagens claras

### 2. Formato de Commit
```
<tipo>: <descrição curta>

<descrição detalhada opcional>

<footer opcional>
```

**Tipos**:
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Apenas documentação
- `style`: Formatação, ponto e vírgula faltando, etc
- `refactor`: Refatoração de código
- `test`: Adicionando testes
- `chore`: Manutenção, dependências, etc

**Exemplos**:
```bash
feat: adiciona sistema de notificações

Implementa notificações visuais e sonoras para eventos
importantes como detecção de GM e conclusão de tarefas.

Closes #123
```

### 3. Pull Request Template
```markdown
## Descrição
Breve descrição das mudanças

## Tipo de Mudança
- [ ] Bug fix
- [ ] Nova feature
- [ ] Breaking change
- [ ] Documentação

## Como Foi Testado?
Descreva os testes realizados

## Checklist:
- [ ] Meu código segue os padrões do projeto
- [ ] Fiz self-review do meu código
- [ ] Comentei código complexo
- [ ] Atualizei a documentação
- [ ] Minhas mudanças não geram warnings
- [ ] Adicionei testes
- [ ] Todos os testes passam
```

---

## 📚 Documentação

### Docstrings
Use Google-style docstrings:
```python
def calculate_path(
    start: Tuple[int, int],
    end: Tuple[int, int],
    obstacles: List[Tuple[int, int]] = None
) -> List[Tuple[int, int]]:
    """
    Calcula o caminho mais curto entre dois pontos.
    
    Args:
        start: Coordenadas iniciais (x, y)
        end: Coordenadas finais (x, y)
        obstacles: Lista de coordenadas com obstáculos
        
    Returns:
        Lista de coordenadas representando o caminho
        
    Raises:
        ValueError: Se start ou end forem inválidos
        PathNotFoundError: Se não houver caminho possível
        
    Example:
        >>> path = calculate_path((0, 0), (10, 10))
        >>> print(path)
        [(0, 0), (1, 1), ..., (10, 10)]
    """
```

### Comentários
```python
# ✅ BOM: Explica o "por quê"
# Usamos threshold menor aqui porque a iluminação
# do jogo varia muito nesta área
threshold = 0.6

# ❌ RUIM: Explica o "o quê" (óbvio)
# Define threshold como 0.8
threshold = 0.8
```

### Documentação de Features
Para novas features, crie:
1. **README.md** no diretório da feature
2. **Guia de uso** em `docs/guides/`
3. **Exemplos** em `examples/` se aplicável

---

## 🧪 Testes

### Estrutura de Testes
```python
# tests/test_nova_feature.py
import pytest
from nova_feature.core import FeatureManager

class TestFeatureManager:
    """Testes para o FeatureManager."""
    
    def setup_method(self):
        """Setup executado antes de cada teste."""
        self.manager = FeatureManager()
    
    def test_initialization(self):
        """Testa inicialização básica."""
        assert self.manager.initialize()
        assert self.manager._initialized
    
    def test_invalid_input(self):
        """Testa comportamento com entrada inválida."""
        with pytest.raises(ValueError):
            self.manager.process(None)
    
    @pytest.mark.slow
    def test_performance(self):
        """Testa performance com grande volume."""
        # Teste que demora mais
        pass
```

### Coverage Mínima
- Novas features: 80% de coverage
- Bug fixes: Inclua teste que reproduz o bug

---

## 🎉 Reconhecimento

Contribuidores são reconhecidos em:
- README.md na seção de contribuidores
- CHANGELOG.md nas releases
- Comentários no código quando apropriado

---

## ❓ Dúvidas?

- 💬 Abra uma issue com a tag "question"
- 📧 Contate os mantenedores
- 💡 Participe das discussões

---

## 🚦 Quick Start para Contribuidores

```bash
# 1. Fork e clone
git clone https://github.com/SEU-USER/poketibia-bot.git

# 2. Crie branch
git checkout -b feature/minha-feature

# 3. Desenvolva e teste
# ... faça suas mudanças ...
pytest

# 4. Commit
git add .
git commit -m "feat: adiciona minha feature"

# 5. Push e PR
git push origin feature/minha-feature
# Abra PR no GitHub
```

---

Obrigado por contribuir! 🎮✨