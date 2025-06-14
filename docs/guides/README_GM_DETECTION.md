# 🛡️ Sistema de Detecção de GM - Guia Rápido

## Instalação

1. **Instalar dependências**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Instalar Tesseract OCR**:
   - Baixe e instale [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
   - Durante a instalação, marque "Add to PATH"
   - Ou adicione manualmente: `C:\Program Files\Tesseract-OCR` ao PATH

## Como Usar

1. **Iniciar o bot**:
   ```bash
   python start_bot.py
   ```

2. **Acessar o sistema**:
   - No menu principal, escolha opção `10` - Detecção de GM

3. **Ativar detecção**:
   - Escolha opção `1` para iniciar o sistema
   - O sistema rodará em background

## Funcionalidades

### 🔍 Detecção Visual
- Detecta nomes coloridos (vermelho, laranja, amarelo)
- Identifica tags como [GM], [ADM], [MOD]
- Reconhece efeitos visuais especiais

### 💬 Detecção por Chat
- Monitora palavras-chave suspeitas
- Detecta comandos de GM (/goto, /teleport)
- Analisa perguntas sobre bot/macro

### 🏃 Detecção Comportamental
- Identifica teleportes súbitos
- Detecta velocidade anormal
- Reconhece quando está sendo seguido

### 🚨 Respostas Automáticas
- ⏸️ Pausa o bot imediatamente
- 📸 Tira screenshot da tela
- 🔔 Toca alerta sonoro
- 💬 Mostra popup de aviso
- 🥷 Ativa modo stealth

## Modo Stealth

Simula comportamento humano:
- Pausas aleatórias
- Checa inventário
- Responde no chat ("oi", "sim?")
- Movimentos pequenos
- Verifica skills

## Configurações

### Ajustar Sensibilidade
- Threshold padrão: 70%
- Aumentar: menos detecções (mais seguro contra falsos positivos)
- Diminuir: mais detecções (mais seguro contra GMs)

### Desabilitar Funcionalidades
Se tiver muitos falsos positivos:
1. Menu GM → Configurar Detecção Visual/Chat/Comportamental
2. Desative as que causam problemas

## Limitações

- **Performance**: Pode usar recursos consideráveis durante monitoramento
- **Tesseract**: Requer instalação separada para melhor detecção de texto
- **Resolução**: Funciona melhor em resoluções padrão (1920x1080)

## Dicas de Segurança

1. ⚠️ **Sempre responda naturalmente se um GM falar com você**
2. 🎮 **Mantenha o jogo em foco para melhor detecção**
3. 📊 **Verifique o histórico regularmente**
4. 🔧 **Ajuste as configurações para seu servidor**

## Troubleshooting

### "No module named pytesseract"
- Instale: `pip install pytesseract`
- Instale Tesseract OCR e adicione ao PATH

### Muitos falsos positivos
- Aumente threshold para 80%+
- Desative detecções problemáticas

### GM não foi detectado
- Reduza threshold para 60%
- Verifique se todas detecções estão ativas
- Adicione palavras-chave específicas do servidor

## Arquivos Importantes

- **Screenshots**: `gm_detection/screenshots/`
- **Logs**: `gm_detection/logs/`
- **Config**: `config/gm_detection.json`

---

⚠️ **AVISO**: Este sistema é uma camada adicional de segurança, mas não garante 100% de proteção. Use com responsabilidade!