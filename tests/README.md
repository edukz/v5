# 🧪 Testes Automatizados - PokeTibia Bot

## 📋 Visão Geral

Este diretório contém todos os testes automatizados do PokeTibia Bot. Os testes garantem que o código funcione corretamente e ajudam a prevenir regressões.

## 🚀 Como Executar os Testes

### Instalação das Dependências

```bash
# Instalar dependências de teste
pip install -r requirements-dev.txt
```

### Executar Todos os Testes

```bash
# Executa todos os testes
pytest

# Executa com saída detalhada
pytest -v

# Executa com cobertura de código
pytest --cov=. --cov-report=html
```

### Executar Testes Específicos

```bash
# Testar apenas o módulo de movimento
pytest tests/test_movement.py

# Testar apenas uma função específica
pytest tests/test_movement.py::TestDirectionPriority::test_diagonal_priority_when_possible

# Executar testes por marcador
pytest -m unit  # Apenas testes unitários
```

## 📁 Estrutura dos Testes

```
tests/
├── __init__.py           # Marca como pacote Python
├── test_movement.py      # Testes do sistema de movimento/pathfinding
├── test_memory.py        # Testes do gerenciador de memória
├── test_recorder.py      # Testes do gravador de caminhos
├── test_player.py        # Testes do reprodutor de caminhos
└── README.md            # Este arquivo
```

## 🎯 O que é Testado

### test_movement.py
- ✅ Algoritmo A* de pathfinding
- ✅ Priorização de movimentos diagonais
- ✅ Detecção e contorno de obstáculos
- ✅ Sistema de tracking de obstáculos
- ✅ Casos extremos (sem caminho, já no destino, etc.)

### test_memory.py
- ✅ Conexão com processo
- ✅ Leitura de coordenadas
- ✅ Sistema de cache
- ✅ Reconexão automática
- ✅ Tratamento de erros

### test_recorder.py
- ✅ Início/parada de gravação
- ✅ Gravação de movimentos
- ✅ Gravação de cliques do mouse
- ✅ Salvamento em arquivo
- ✅ Filtragem de duplicatas

### test_player.py
- ✅ Carregamento de arquivos
- ✅ Reprodução de ações
- ✅ Sistema pause/resume
- ✅ Salvamento/carregamento de estado
- ✅ Tratamento de erros

## 🔧 Configuração do Pytest

O arquivo `pytest.ini` na raiz do projeto configura:
- Diretórios de teste
- Padrões de arquivos/funções
- Opções de saída
- Marcadores customizados

## 💡 Boas Práticas

1. **Escreva testes ANTES de corrigir bugs**
   - Garante que o bug não volte

2. **Use fixtures para setup comum**
   ```python
   @pytest.fixture
   def movement_manager():
       return SimpleMovementManager()
   ```

3. **Teste casos extremos**
   - Valores nulos/vazios
   - Limites máximos/mínimos
   - Condições de erro

4. **Use mocks para dependências externas**
   ```python
   @patch('memory_manager.psutil.process_iter')
   def test_something(mock_process_iter):
       # Testa sem precisar do processo real
   ```

## 📊 Cobertura de Código

Para ver a cobertura detalhada:

```bash
# Gera relatório HTML
pytest --cov=. --cov-report=html

# Abre o relatório
# Windows
start htmlcov/index.html

# Linux/Mac
open htmlcov/index.html
```

## 🐛 Debugando Testes

```bash
# Executa teste específico com debugger
pytest tests/test_movement.py::test_name -s --pdb

# Mostra print statements
pytest -s

# Para teste que falha
pytest --lf  # Executa apenas últimos que falharam
```

## ✅ Checklist para Novos Testes

- [ ] Nome descritivo do teste
- [ ] Docstring explicando o que testa
- [ ] Arrange-Act-Assert estrutura clara
- [ ] Testa uma coisa por vez
- [ ] Usa mocks quando apropriado
- [ ] Verifica comportamento, não implementação

## 🤝 Contribuindo

Ao adicionar novo código:
1. Escreva testes para ele
2. Garanta que todos os testes passam
3. Mantenha cobertura acima de 80%

---

**Lembre-se**: Testes são documentação executável! 📚