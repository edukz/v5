# 🔧 Guia de Solução de Problemas - PokeTibia Bot

Este guia ajuda a resolver os problemas mais comuns encontrados ao usar o PokeTibia Bot.

## 📋 Índice

- [Problemas de Instalação](#problemas-de-instalação)
- [Problemas de Execução](#problemas-de-execução)
- [Problemas de Detecção do Jogo](#problemas-de-detecção-do-jogo)
- [Problemas do Sistema de Batalha](#problemas-do-sistema-de-batalha)
- [Problemas do Sistema de Heal](#problemas-do-sistema-de-heal)
- [Problemas de Detecção de GM](#problemas-de-detecção-de-gm)
- [Problemas de Performance](#problemas-de-performance)
- [Erros de Python](#erros-de-python)
- [Logs e Debug](#logs-e-debug)

---

## 🛠️ Problemas de Instalação

### **Erro: "Python não encontrado"**
```
❌ Problema: 'python' não é reconhecido como comando interno
```

**Soluções:**
1. Verifique se o Python está instalado:
   ```bash
   python --version
   # ou
   python3 --version
   ```

2. Se não estiver instalado:
   - Baixe Python 3.8+ em [python.org](https://python.org)
   - Durante instalação, marque "Add Python to PATH"

3. Se estiver instalado mas não reconhecido:
   - Adicione Python ao PATH do Windows
   - Reinicie o terminal/prompt

### **Erro: "pip não encontrado"**
```
❌ Problema: 'pip' não é reconhecido como comando
```

**Soluções:**
1. Tente usar pip3:
   ```bash
   pip3 install -r requirements.txt
   ```

2. Reinstale pip:
   ```bash
   python -m ensurepip
   python -m pip install --upgrade pip
   ```

### **Erro ao instalar dependências**
```
❌ Problema: ERROR: Failed building wheel for opencv-python
```

**Soluções:**
1. Instale Visual C++ Build Tools:
   - Baixe de [Microsoft](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
   - Instale "Desktop development with C++"

2. Use versões pré-compiladas:
   ```bash
   pip install opencv-python-headless
   ```

3. Para Windows 64-bit:
   ```bash
   pip install --only-binary :all: opencv-python
   ```

---

## 🚀 Problemas de Execução

### **Bot fecha imediatamente**
```
❌ Problema: Bot abre e fecha rapidamente
```

**Soluções:**
1. Execute pelo terminal para ver erros:
   ```bash
   cd caminho/para/bot
   python start_bot.py
   ```

2. Verifique logs em `logs/poketibia_bot.log`

3. Teste importações:
   ```bash
   python -c "import cv2; print('OpenCV OK')"
   python -c "import pytesseract; print('Tesseract OK')"
   ```

### **Erro: "ModuleNotFoundError"**
```
❌ Problema: ModuleNotFoundError: No module named 'keyboard'
```

**Soluções:**
1. Instale a dependência faltante:
   ```bash
   pip install keyboard
   ```

2. Reinstale todas as dependências:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

3. Verifique se está no ambiente virtual correto:
   ```bash
   # Ative o ambiente virtual
   venv\Scripts\activate  # Windows
   ```

---

## 🎮 Problemas de Detecção do Jogo

### **Jogo não detectado**
```
❌ Problema: "Jogo não encontrado" ou "Status: Desconectado"
```

**Soluções:**
1. **Execute como Administrador**:
   - Clique direito em start_bot.py → "Executar como administrador"

2. **Verifique processos do jogo**:
   - Abra o arquivo `config/config.json`
   - Adicione o nome do processo do seu cliente:
   ```json
   {
     "target_processes": [
       "client.exe",
       "SEU_CLIENTE.exe"
     ]
   }
   ```

3. **Modo Janela**:
   - O jogo DEVE estar em modo janela (não fullscreen)
   - Configure resolução fixa (ex: 1024x768)

### **Erro de memória/scanner**
```
❌ Problema: "Failed to scan memory" ou "Access denied"
```

**Soluções:**
1. **Permissões**:
   - SEMPRE execute o bot como Administrador
   - Desative temporariamente antivírus

2. **Compatibilidade**:
   - Propriedades do bot → Compatibilidade → Windows 7/8

3. **Reconfigurar scanner**:
   ```
   Menu → Configurações → Memory Scanner → Reconfigurar
   ```

---

## ⚔️ Problemas do Sistema de Batalha

### **Templates não detectam Pokémon**
```
❌ Problema: Sistema não detecta Pokémon na tela
```

**Soluções:**
1. **Recapturar templates**:
   - Delete templates antigos em `battle/templates/`
   - Recapture com iluminação atual do jogo

2. **Ajustar threshold**:
   - Edite `battle/battle_detector.py`
   - Reduza threshold de 0.8 para 0.7:
   ```python
   threshold = 0.7  # Era 0.8
   ```

3. **Verificar região**:
   - Reconfigure a região de detecção
   - Certifique-se que inclui toda área de batalha

### **Hotkeys não funcionam**
```
❌ Problema: Teclas configuradas não são executadas
```

**Soluções:**
1. **Permissões**:
   - Execute como Administrador

2. **Conflito de teclas**:
   - Evite F1-F12 se o jogo as usa
   - Use combinações como Ctrl+1, Ctrl+2

3. **Modo background**:
   - Verifique se o jogo aceita input em background
   - Alguns jogos bloqueiam input sintético

---

## 🏥 Problemas do Sistema de Heal

### **OCR não lê HP corretamente**
```
❌ Problema: Leitura incorreta ou "???" no HP
```

**Soluções:**
1. **Instalar Tesseract**:
   ```bash
   # Windows - baixe e instale:
   https://github.com/UB-Mannheim/tesseract/wiki
   ```

2. **Configurar caminho**:
   ```python
   # Em heal/tesseract_setup.py
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

3. **Reconfigurar região HP**:
   - Menu → Sistema de Heal → Configurar Região HP
   - Selecione APENAS os números do HP

4. **Testar configurações OCR**:
   - Menu → Sistema de Heal → Testar OCR
   - Experimente diferentes configurações

### **Heal não ativa**
```
❌ Problema: Sistema detecta HP baixo mas não heala
```

**Soluções:**
1. **Verificar teclas**:
   - Configure tecla de heal correta
   - Teste manualmente a tecla no jogo

2. **Ajustar delays**:
   - Aumente delay entre ações em `heal/heal_system.py`

3. **Prioridades**:
   - Verifique se não há conflito com sistema de batalha

---

## 🛡️ Problemas de Detecção de GM

### **Muitos falsos positivos**
```
❌ Problema: Sistema detecta GM quando não há
```

**Soluções:**
1. **Ajustar sensibilidade**:
   - Reduza sensibilidade em configurações
   - Aumente threshold de detecção

2. **Refinar keywords**:
   - Remova palavras muito comuns
   - Menu → GM Detection → Gerenciar Keywords

3. **Delimitar áreas melhor**:
   - Reconfigure áreas de detecção
   - Exclua áreas de chat público

### **GM não é detectado**
```
❌ Problema: Sistema não detecta GM presente
```

**Soluções:**
1. **Verificar detectores ativos**:
   - Ative todos os detectores necessários
   - Visual, Chat, Comportamental, Itens

2. **Atualizar templates**:
   - Capture novos templates de GM
   - Inclua variações de cores/skins

3. **Logs de debug**:
   - Ative modo debug para ver o que está sendo analisado

---

## 📊 Problemas de Performance

### **Bot está lento/travando**
```
❌ Problema: Alto uso de CPU ou travamentos
```

**Soluções:**
1. **Desativar funcionalidades**:
   - Desative sistemas não usados (GM detection, analytics)
   - Reduza frequência de scans

2. **Ajustar timings**:
   ```python
   # Em config/adaptive_timing.json
   {
     "scan_interval": 1.0,  // Aumentar para 2.0
     "battle_check_interval": 0.5  // Aumentar para 1.0
   }
   ```

3. **Limpar logs/cache**:
   ```bash
   # Limpar logs antigos
   python utils/log_cleanup.py
   
   # Limpar cache
   rm -rf cache/*.json
   ```

### **Uso excessivo de memória**
```
❌ Problema: Bot usando muita RAM
```

**Soluções:**
1. **Limitar cache**:
   - Configure limite em `cache/cache_config.json`

2. **Reduzir histórico**:
   - Diminua retention de analytics

3. **Reiniciar periodicamente**:
   - Configure auto-restart a cada X horas

---

## 🐍 Erros de Python

### **SyntaxError ou IndentationError**
```
❌ Problema: SyntaxError: invalid syntax
```

**Soluções:**
1. **Versão do Python**:
   - Requer Python 3.8+
   - Verifique: `python --version`

2. **Encoding**:
   - Arquivos devem ser UTF-8
   - Não edite com Notepad do Windows

3. **Identação**:
   - Use sempre 4 espaços
   - Não misture tabs e espaços

### **PermissionError**
```
❌ Problema: PermissionError: [Errno 13] Permission denied
```

**Soluções:**
1. **Arquivos em uso**:
   - Feche o arquivo no Excel/editor
   - Reinicie o bot

2. **Permissões de pasta**:
   - Dê permissão total à pasta do bot
   - Não instale em Program Files

---

## 📝 Logs e Debug

### **Onde encontrar logs**
```
logs/
├── poketibia_bot.log          # Log principal
├── application/               # Logs por módulo
│   ├── battle/
│   ├── analytics/
│   └── main/
└── visual/                    # Screenshots de debug
```

### **Ativar modo debug**
1. Edite `start_bot.py`:
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. Para módulos específicos:
   ```python
   # Em qualquer arquivo
   logger.setLevel(logging.DEBUG)
   ```

### **Interpretar logs**
```
INFO     - Operações normais
WARNING  - Possíveis problemas
ERROR    - Erros recuperáveis
CRITICAL - Erros fatais
```

---

## 🆘 Ainda com Problemas?

1. **Verifique a documentação**:
   - [README.md](../README.md)
   - [Guias específicos](guides/)

2. **Colete informações**:
   - Versão do Python: `python --version`
   - Sistema operacional
   - Logs completos
   - Screenshots do erro

3. **Contate suporte**:
   - Abra issue no GitHub com as informações
   - Descreva passos para reproduzir

---

## 🔍 Comandos Úteis de Debug

```bash
# Verificar instalação
python -c "import sys; print(sys.version)"
pip list

# Testar dependências principais
python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"
python -c "import PIL; print(f'Pillow: {PIL.__version__}')"

# Limpar e reinstalar
pip uninstall -r requirements.txt -y
pip install -r requirements.txt

# Verificar processos
tasklist | findstr "client"

# Logs em tempo real
tail -f logs/poketibia_bot.log
```

---

💡 **Dica**: A maioria dos problemas são resolvidos executando como Administrador e garantindo que o jogo está em modo janela!