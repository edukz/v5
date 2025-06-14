# 🧪 Guia Completo de Testes - Cache e Sistema Offline

Este guia mostra como testar TODAS as implementações realizadas.

---

## 📋 Checklist Rápido

- [ ] Testar Cache de Pathfinding
- [ ] Testar Sistema Offline - Visualização ASCII
- [ ] Testar Sistema Offline - Visualização Bonita
- [ ] Testar Modo Dry-Run
- [ ] Testar Análise de Caminhos
- [ ] Testar Modo Interativo
- [ ] Verificar Compatibilidade

---

## 1️⃣ Testar Cache de Pathfinding

### A) Teste Unitário do Cache

```bash
# Executar teste manual (sem pytest)
python tests/test_pathcache_manual.py
```

**O que verificar:**
- ✅ Teste básico do cache: PASSOU
- ✅ Teste de integração com A*: PASSOU
- ✅ Teste de expiração: PASSOU
- ✅ Teste de invalidação: PASSOU

### B) Teste em Produção (com o jogo)

1. **Iniciar o bot normalmente:**
```bash
python start_bot.py
```

2. **Escolher um caminho e executar**

3. **Observar os logs a cada 50 movimentos:**
```
[INFO] PathCache Stats: X hits, Y misses (Z% hit rate), A/100 entries
```

4. **Verificar se o hit rate aumenta** ao repetir rotas similares

### C) Verificar Performance

```python
# Criar um script de teste
# test_cache_performance.py

import time
from movement.movement_utils_simple import PathCache, AStar

# Criar cache
cache = PathCache()

# Testar sem cache
start = time.time()
for i in range(100):
    path = AStar.find_path((0,0), (10,10), set())
print(f"Sem cache: {time.time() - start:.3f}s")

# Testar com cache
start = time.time()
for i in range(100):
    path = AStar.find_path((0,0), (10,10), set(), path_cache=cache)
print(f"Com cache: {time.time() - start:.3f}s")
print(f"Stats: {cache.get_stats()}")
```

---

## 2️⃣ Testar Sistema Offline

### A) Listar Caminhos Disponíveis

```bash
python test_path_offline.py --list
```

**Verificar:**
- Lista todos os arquivos .json na pasta paths/
- Mostra nome, quantidade de pontos e tipo (loop/linear)

### B) Visualização ASCII Simples

```bash
# Testar com caminho pequeno
python test_path_offline.py TC

# Testar com velocidade maior
python test_path_offline.py TC --speed 3.0

# Testar sem visualização (só logs)
python test_path_offline.py TC --no-viz
```

**O que observar:**
- Mapa ASCII sendo atualizado
- @ se movendo pelo caminho
- Estatísticas sendo atualizadas
- Teclas (w,a,s,d) sendo mostradas

### C) Visualização Bonita com Cores

```bash
# Visualização colorida
python test_path_offline.py TC --beautiful

# Versão curta
python test_path_offline.py TC -b

# Com velocidade customizada
python test_path_offline.py TC -b --speed 2.0

# Ver preview estático
python preview_beautiful.py
```

**Verificar:**
- 🎨 Cores aparecem corretamente
- 📊 Painel de status com barra de progresso
- 🧙 Personagem se movendo
- 🌲 Decorações do ambiente

### D) Modo Análise

```bash
python test_path_offline.py TC --mode analyze
```

**Verificar saída:**
- Total de pontos
- Distância total em SQMs
- Maior salto entre pontos
- Tempo estimado
- Visualização completa do caminho

### E) Modo Interativo

```bash
python test_path_offline.py TC --mode interactive
```

**Testar comandos:**
- `n` - próximo ponto
- `p` - ponto anterior
- `g 5` - ir para ponto 5
- `r` - resetar
- `q` - sair

---

## 3️⃣ Testar Modo Dry-Run

### A) Com Dependências do Jogo

```bash
# Se tiver keyboard, mouse, etc instalados
python test_path_offline.py TC --dryrun
```

**Verificar:**
- Logs mostram "[DRY-RUN]" nas ações
- Nenhum comando real é enviado
- Simulação completa do fluxo

### B) Direto no Player

```python
# test_dryrun.py
from utils.direct_player import PathPlayer
import json

# Carregar caminho
with open('paths/TC.json', 'r') as f:
    coords = json.load(f)

# Criar player em dry-run
player = PathPlayer(
    path_data=coords,
    dry_run=True
)

# Executar
player.start()
```

---

## 4️⃣ Testes de Compatibilidade

### A) Verificar que Nada Quebrou

1. **Executar o bot normalmente** (sem usar novos recursos):
```bash
python start_bot.py
```

2. **Verificar que funciona como antes:**
- Movimento normal
- Pathfinding funcionando
- Sem erros ou warnings novos

### B) Testar Formatos de Arquivo

```bash
# Formato antigo (array direto)
python test_path_offline.py TC --mode analyze

# Criar formato novo para teste
echo '{"name": "Teste", "coordinates": [{"x":0,"y":0},{"x":1,"y":1}], "loop": true}' > paths/teste_novo.json

# Testar formato novo
python test_path_offline.py teste_novo --mode analyze
```

---

## 5️⃣ Teste de Stress

### A) Cache com Muitos Obstáculos

```python
# test_cache_stress.py
from movement.movement_utils_simple import PathCache, AStar
import random

cache = PathCache(max_size=50)

# Criar obstáculos aleatórios
obstacles = {(random.randint(0,20), random.randint(0,20)) for _ in range(100)}

# Testar muitas rotas diferentes
for i in range(200):
    start = (random.randint(0,20), random.randint(0,20))
    goal = (random.randint(0,20), random.randint(0,20))
    path = AStar.find_path(start, goal, obstacles, path_cache=cache)

print(f"Stats após stress test: {cache.get_stats()}")
```

### B) Visualização com Caminho Grande

```bash
# Se tiver um caminho grande
python test_path_offline.py caminho_grande -b --speed 5.0
```

---

## 6️⃣ Scripts de Teste Automatizado

### Criar Script de Teste Completo

```bash
# create_test_all.sh
#!/bin/bash

echo "=== TESTANDO TUDO ==="

echo -e "\n1. Cache de Pathfinding"
python tests/test_pathcache_manual.py

echo -e "\n2. Lista de Caminhos"
python test_path_offline.py --list

echo -e "\n3. Análise de Caminho"
python test_path_offline.py TC --mode analyze

echo -e "\n4. Preview Bonito"
python preview_beautiful.py

echo -e "\n5. Teste Rápido de Simulação"
timeout 5 python test_path_offline.py TC --speed 10.0 --no-viz

echo -e "\n✅ Todos os testes concluídos!"
```

---

## 🔍 Verificação Final

### Checklist de Sucesso:

1. **Cache funcionando:**
   - [ ] Hit rate > 0% após rotas repetidas
   - [ ] Estatísticas aparecem nos logs
   - [ ] Performance melhorada em rotas conhecidas

2. **Sistema Offline funcionando:**
   - [ ] Visualização ASCII funciona
   - [ ] Visualização bonita com cores
   - [ ] Análise mostra estatísticas corretas
   - [ ] Modo interativo responde aos comandos

3. **Compatibilidade mantida:**
   - [ ] Bot funciona normalmente em produção
   - [ ] Sem erros novos
   - [ ] Formatos antigos ainda funcionam

4. **Dry-run funcionando:**
   - [ ] Simula sem enviar comandos reais
   - [ ] Logs mostram [DRY-RUN]

---

## 🚨 Troubleshooting

### Problema: "ModuleNotFoundError"
```bash
# Executar da pasta raiz do projeto
cd /mnt/c/Users/edukz/Desktop/Poke_bot_v1
python test_path_offline.py TC
```

### Problema: "Cores não aparecem"
- No Windows: Usar Windows Terminal ou habilitar ANSI
- No Linux/Mac: Deve funcionar automaticamente

### Problema: "Cache hit rate 0%"
- Normal na primeira execução
- Execute a mesma rota várias vezes
- Verifique se obstáculos não estão mudando muito

### Problema: "Visualização quebrada"
```bash
# Usar modo sem visualização
python test_path_offline.py TC --no-viz

# Ou ajustar tamanho do terminal
```

---

## 📊 Resultados Esperados

### Cache:
- Hit rate: 30-70% em uso normal
- Performance: 10-50ms economizados por hit
- Memória: < 1MB para 100 entradas

### Sistema Offline:
- Análise: Instantânea
- Simulação: ~0.2s por movimento
- Visualização: 30-60 FPS

---

## 🎯 Comando Rápido para Testar Tudo

```bash
# Linux/Mac
cd /mnt/c/Users/edukz/Desktop/Poke_bot_v1 && \
python tests/test_pathcache_manual.py && \
python test_path_offline.py --list && \
python test_path_offline.py TC --mode analyze && \
echo "✅ Testes básicos OK!"

# Windows
cd C:\Users\edukz\Desktop\Poke_bot_v1
python tests\test_pathcache_manual.py
python test_path_offline.py --list
python test_path_offline.py TC --mode analyze
```