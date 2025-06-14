# 🚀 PokeTibia Bot - Instalação Windows

## Pré-requisitos

### 1. Python 3.8+
- Baixe de: https://python.org/downloads/
- **IMPORTANTE**: Durante a instalação, marque "Add Python to PATH"
- Verifique: `python --version` no cmd

### 2. Git (Opcional)
- Baixe de: https://git-scm.com/downloads
- Para clonar o repositório

## Instalação Rápida

### Opção 1: Script Automático
1. Baixe todos os arquivos do bot
2. Execute: `install_requirements.bat`
3. Siga as instruções na tela

### Opção 2: Manual
```cmd
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Baixar Tesseract OCR
# https://github.com/UB-Mannheim/tesseract/wiki
# Marcar "Add to PATH" durante instalação

# 3. Testar
python start_bot.py
```

## Tesseract OCR (Recomendado)

### Download
- Link: https://github.com/UB-Mannheim/tesseract/wiki
- Baixe a versão mais recente para Windows

### Instalação
1. Execute o instalador
2. **MARQUE**: "Add Tesseract-OCR to the system PATH"
3. Instale em: `C:\Program Files\Tesseract-OCR`

### Verificação
```cmd
tesseract --version
```

Se não funcionar, adicione manualmente ao PATH:
- Vá em: Sistema → Variáveis de Ambiente
- Adicione: `C:\Program Files\Tesseract-OCR`

## Estrutura de Arquivos

```
PokeTibia_Bot/
├── start_bot.py           # Arquivo principal
├── requirements.txt       # Dependências
├── install_requirements.bat # Instalador automático
├── bot_core/             # Core do sistema
├── gm_detection/         # Sistema de detecção GM
├── capture/              # Sistema de captura
├── config/               # Configurações
└── docs/                 # Documentação
```

## Primeira Execução

1. **Iniciar o bot**:
   ```cmd
   python start_bot.py
   ```

2. **Menu principal aparecerá**:
   - Opção 10: Sistema de Detecção de GM
   - Opção 4: Sistema de Captura
   - Opção 1: Gravar Caminho

3. **Configurar primeiro uso**:
   - Sistema fará verificações automáticas
   - Configure coordenadas se necessário

## Sistema de Detecção de GM

### Ativação
1. Menu principal → Opção 10
2. Escolher "Iniciar Sistema"
3. Configurar sensibilidade se necessário

### Funcionalidades
- ✅ Detecção visual (nomes coloridos, efeitos)
- ✅ Monitoramento de chat (comandos, perguntas)
- ✅ Análise comportamental (teleporte, velocidade)
- ✅ Respostas automáticas (pausa, screenshot, alerta)
- ✅ Modo stealth (simula jogador humano)

## Solução de Problemas

### "python não é reconhecido"
- Reinstale Python marcando "Add to PATH"
- Ou adicione manualmente ao PATH

### "No module named 'cv2'"
```cmd
pip install opencv-python
```

### "No module named 'pytesseract'"
```cmd
pip install pytesseract
# + Instalar Tesseract OCR
```

### Sistema lento
- Feche outros programas
- Reduza intervalo de detecção GM
- Use SSD se possível

### Falsos positivos GM
- Aumente threshold para 80%+
- Desative detecções problemáticas
- Ajuste palavras-chave por servidor

## Configurações Recomendadas

### Para Máxima Segurança
```
Threshold: 60-70%
Detecção Visual: ✅ Ativa
Detecção Chat: ✅ Ativa  
Detecção Comportamental: ✅ Ativa
Modo Stealth: ✅ Ativo
```

### Para Performance
```
Threshold: 80%+
Intervalo: 2-3 segundos
Detecções menos críticas: ❌ Desativadas
```

## Suporte

### Logs
- Verifique: `gm_detection/logs/`
- Screenshots: `gm_detection/screenshots/`

### Erro Crítico
1. Verifique dependências: `pip list`
2. Reinstale: `pip install -r requirements.txt --upgrade`
3. Teste módulos individualmente

### Performance
- Monitor de recursos: Ctrl+Shift+Esc
- CPU/RAM recomendado: 4GB+ RAM, CPU i3+
- Resolução testada: 1920x1080

---

## 🎮 Pronto para Usar!

Execute `python start_bot.py` e aproveite o PokeTibia Bot com sistema de detecção de GM integrado!