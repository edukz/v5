# 🚀 Setup Completo para Windows

## ⚠️ IMPORTANTE
Este bot foi desenvolvido para Windows. O WSL é usado apenas para desenvolvimento.

## Passo 1: Instalar Python

1. **Baixe Python 3.8+ de**: https://python.org/downloads/
2. **Durante a instalação**:
   - ✅ Marque "Add Python to PATH"
   - ✅ Marque "Install for all users" (recomendado)
3. **Teste no CMD**:
   ```cmd
   python --version
   pip --version
   ```

## Passo 2: Instalar Tesseract OCR

1. **Baixe de**: https://github.com/UB-Mannheim/tesseract/wiki
2. **Execute o instalador**
3. **IMPORTANTE**: Marque "Add Tesseract-OCR to the system PATH"
4. **Instale em**: `C:\Program Files\Tesseract-OCR` (padrão)
5. **Teste no CMD**:
   ```cmd
   tesseract --version
   ```

### Se Tesseract não for reconhecido:
1. Vá em **Sistema → Variáveis de Ambiente**
2. Em **Variáveis do Sistema**, edite `PATH`
3. Adicione: `C:\Program Files\Tesseract-OCR`
4. **Reinicie o CMD**

## Passo 3: Instalar Dependências do Bot

### Opção A: Script Automático
```cmd
install_requirements.bat
```

### Opção B: Manual
```cmd
pip install -r requirements.txt
```

## Passo 4: Verificar Instalação

```cmd
# Testar imports principais
python -c "import cv2; print('OpenCV OK')"
python -c "import pytesseract; print('Tesseract OK')"  
python -c "import pyautogui; print('PyAutoGUI OK')"
python -c "import mss; print('MSS OK')"
```

## Passo 5: Executar o Bot

```cmd
python start_bot.py
```

## 🛡️ Sistema de Detecção de GM

Após a instalação:

1. **Execute**: `python start_bot.py`
2. **No menu principal**, escolha: `10 - Detecção de GM`
3. **Ative o sistema**: Opção `1 - Iniciar Sistema`
4. **Configure conforme necessário**

### Funcionalidades:
- ✅ **Detecção Visual**: Nomes coloridos, efeitos especiais
- ✅ **Monitoramento Chat**: Comandos GM, perguntas suspeitas  
- ✅ **Análise Comportamental**: Teleporte, velocidade anormal
- ✅ **Respostas Automáticas**: Pausa, screenshot, alerta sonoro
- ✅ **Modo Stealth**: Simula comportamento humano

## Troubleshooting

### "python não é reconhecido"
- Reinstale Python marcando "Add to PATH"
- Reinicie o CMD após instalação

### "No module named 'cv2'"
```cmd
pip install opencv-python
```

### "No module named 'pytesseract'"
```cmd
pip install pytesseract
```
- Certifique-se que Tesseract OCR está instalado e no PATH

### "tesseract is not installed"
- Baixe e instale Tesseract OCR
- Adicione ao PATH: `C:\Program Files\Tesseract-OCR`

### Bot funciona mas sem detecção de texto
- Verifique se Tesseract está no PATH
- Teste: `tesseract --version`

### Performance ruim
- Feche programas desnecessários
- Use SSD se possível
- Ajuste intervalo de detecção para 2+ segundos

## Configurações Recomendadas

### Para Máxima Segurança:
```
Threshold de Confiança: 60-70%
Todas as detecções: ✅ Ativas
Modo Stealth: ✅ Ativo
Screenshots: ✅ Ativas
```

### Para Performance:
```
Threshold de Confiança: 80%+
Intervalo de Detecção: 2-3 segundos  
Detecções menos críticas: ❌ Desativadas
```

## Arquivos Importantes

- **Config**: `config/gm_detection.json`
- **Screenshots**: `gm_detection/screenshots/`
- **Logs**: `gm_detection/logs/`

---

## ✅ Pronto!

Agora você tem o PokeTibia Bot completamente funcional no Windows com sistema de detecção de GM integrado!

### Para iniciar:
```cmd
python start_bot.py
```