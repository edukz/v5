# Estratégia de Testes - PokeTibia Bot

## Situação Atual (CRÍTICA)

### 📊 Estatísticas
- **30 arquivos Python** principais
- **14 arquivos de teste**
- **1 módulo (CONFIG) sem NENHUM teste** 🔴
- **Cobertura real estimada: < 40%**

### 🚨 Riscos Identificados

#### CRÍTICOS (Podem quebrar o bot completamente)
1. **Módulo `config` sem testes**
   - `config_utils.py` - Carregamento de configurações
   - `memory_scanner.py` - Detecção do processo do jogo
   - Falha = Bot não inicia

2. **`memory_manager.py` com testes superficiais**
   - Leitura/escrita de memória
   - Falha = Bot não consegue rastrear posição

#### ALTOS
3. **Analytics com 25% de cobertura**
   - Métricas incorretas
   - Dados corrompidos

4. **Utils críticos sem testes**
   - `logging_utils.py` - Sistema de logs
   - `health_check.py` - Verificação de saúde

#### MÉDIOS
5. **Movement refatorado sem testes completos**
   - Novos módulos `core/*` sem testes específicos
   - Regressões possíveis

## Proposta de Estratégia

### 🎯 Fase 1: Testes Críticos (1 semana)

#### 1.1 Config Module (URGENTE)
```python
# tests/test_config_utils.py
- test_load_config_default
- test_load_config_custom
- test_config_validation
- test_missing_config_file
- test_corrupted_config
- test_config_migration
```

#### 1.2 Memory Scanner (URGENTE)
```python
# tests/test_memory_scanner.py
- test_find_process
- test_process_not_found
- test_scan_memory_patterns
- test_validate_addresses
```

#### 1.3 Logging Utils
```python
# tests/test_logging_utils.py
- test_logger_creation
- test_file_logging
- test_log_rotation
- test_log_levels
```

### 🎯 Fase 2: Testes de Integração (2 semanas)

#### 2.1 End-to-End Tests
```python
# tests/test_e2e_recording.py
- test_record_simple_path
- test_record_with_obstacles
- test_record_playback_cycle

# tests/test_e2e_movement.py
- test_movement_with_pathfinding
- test_movement_obstacle_avoidance
- test_movement_recovery
```

#### 2.2 Integration Tests
```python
# tests/test_integration_config_memory.py
- test_config_loads_memory_addresses
- test_memory_reads_with_config

# tests/test_integration_movement_analytics.py
- test_movement_logs_analytics
- test_analytics_tracks_obstacles
```

### 🎯 Fase 3: Cobertura Completa (1 mês)

#### 3.1 Configurar CI/CD
```yaml
# .github/workflows/tests.yml
- pytest com pytest-cov
- Cobertura mínima: 80%
- Falhar PR se cobertura cair
```

#### 3.2 Testes de Performance
```python
# tests/test_performance.py
- test_pathfinding_large_map
- test_cache_performance
- test_memory_read_speed
```

#### 3.3 Testes de Estresse
```python
# tests/test_stress.py
- test_long_path_execution
- test_multiple_obstacles
- test_memory_leak_detection
```

## Implementação Imediata

### Teste Crítico #1: ConfigManager
```python
import pytest
import json
import tempfile
from config.config_utils import ConfigManager, get_config

class TestConfigManager:
    def test_load_default_config(self):
        """Testa carregamento com configuração padrão."""
        config = ConfigManager()
        assert config.get("module_name") == "PokeAlliance_dx.exe"
        assert config.get("include_z") == True
    
    def test_load_custom_config(self):
        """Testa carregamento de config customizada."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json') as f:
            json.dump({"module_name": "Test.exe"}, f)
            f.flush()
            
            config = ConfigManager(f.name)
            assert config.get("module_name") == "Test.exe"
    
    def test_missing_config_creates_default(self):
        """Testa criação de config padrão quando arquivo não existe."""
        config = ConfigManager("non_existent.json")
        assert config.get("module_name") is not None
    
    def test_corrupted_config_fallback(self):
        """Testa fallback quando config está corrompida."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json') as f:
            f.write("invalid json{")
            f.flush()
            
            config = ConfigManager(f.name)
            assert config.get("module_name") == "PokeAlliance_dx.exe"
```

### Teste Crítico #2: MemoryScanner
```python
import pytest
from unittest.mock import patch, MagicMock
from config.memory_scanner import MemoryScanner

class TestMemoryScanner:
    @patch('psutil.process_iter')
    def test_find_process_success(self, mock_process_iter):
        """Testa detecção bem-sucedida do processo."""
        mock_process = MagicMock()
        mock_process.name.return_value = "PokeAlliance_dx.exe"
        mock_process.pid = 1234
        mock_process_iter.return_value = [mock_process]
        
        scanner = MemoryScanner("PokeAlliance_dx.exe")
        assert scanner.find_process() == True
        assert scanner.pid == 1234
    
    def test_scan_memory_patterns(self):
        """Testa busca de padrões na memória."""
        # Implementar com mocks do ReadProcessMemory
        pass
```

## Métricas de Sucesso

### Curto Prazo (1 mês)
- ✅ 100% dos módulos críticos com testes
- ✅ Cobertura total > 60%
- ✅ CI/CD configurado

### Médio Prazo (3 meses)
- ✅ Cobertura total > 80%
- ✅ Todos os bugs críticos cobertos
- ✅ Testes de performance implementados

### Longo Prazo (6 meses)
- ✅ Cobertura > 90%
- ✅ Testes de mutação
- ✅ Documentação de testes completa

## Ferramentas Recomendadas

1. **pytest** - Framework de testes
2. **pytest-cov** - Cobertura de código
3. **pytest-mock** - Mocking
4. **pytest-benchmark** - Performance
5. **hypothesis** - Property-based testing
6. **tox** - Testar em múltiplos ambientes

## Comando para Executar Testes

```bash
# Instalar dependências
pip install pytest pytest-cov pytest-mock

# Executar todos os testes com cobertura
pytest --cov=. --cov-report=html --cov-report=term

# Executar apenas testes críticos
pytest -m critical

# Executar com verbosidade
pytest -v --tb=short
```

## Conclusão

A situação atual é **CRÍTICA para produção**. Sem testes no módulo de configuração, qualquer mudança pode quebrar o bot completamente. A implementação desta estratégia é **URGENTE** para garantir estabilidade e confiabilidade do sistema.