# 📁 Estrutura Organizada do Projeto

## Diretórios:

### 📂 config/
- `config.json` - Configurações principais do bot
- `config_utils.py` - Utilitários de configuração
- `constants.py` - Constantes globais do projeto

### 📂 coordinates/
- `conversor_de_eixos.py` - Conversor de coordenadas

### 📂 docs/
- Toda documentação do projeto
- Guias de uso e implementação
- Changelogs e notas técnicas

### 📂 logs/
- Arquivos de log gerados pelo bot

### 📂 memory/
- `memory_manager.py` - Gerenciador de memória

### 📂 movement/
- `movement_utils_simple.py` - Sistema de movimento com PathCache integrado

### 📂 paths/
- Arquivos JSON com caminhos gravados
- `TC.json`, `Dedolas.json`, etc.

### 📂 tests/
- Todos os testes do projeto
- `test_pathcache.py` - Testes do cache
- `test_path_offline.py` - Sistema de testes offline
- `test_offline_simple.py` - Versão simplificada
- E outros testes unitários

### 📂 utils/
- `direct_player.py` - Player de caminhos
- `direct_recorder.py` - Gravador de caminhos
- `logging_utils.py` - Sistema de logs
- `offline_tester.py` - Testador offline
- `beautiful_visualizer.py` - Visualizador colorido

## Arquivos na Raiz:

- `start_bot.py` - Ponto de entrada principal
- `README.md` - Documentação principal
- `requirements.txt` - Dependências
- `pytest.ini` - Configuração do pytest
- `.gitignore` - Arquivos ignorados pelo git

## 🎯 Organização Completa!

Todos os arquivos agora estão em suas pastas apropriadas.