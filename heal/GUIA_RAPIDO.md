# 🏥 GUIA RÁPIDO - Sistema de Heal

## ❌ **PROBLEMA ATUAL**
```
Erro: tesseract is not installed or it's not in your PATH
```

## ✅ **SOLUÇÃO RÁPIDA**

### **Opção 1: Pelo Menu do Bot**
1. Execute o bot: `python start_bot.py`
2. Vá para: `7. Sistema de Heal`
3. Escolha: `9. Configurar Tesseract`
4. Siga as instruções

### **Opção 2: Script Direto**
```bash
python heal/quick_tesseract_fix.py
```

### **Opção 3: Instalação Manual**

#### **Windows:**
1. **Baixe**: https://github.com/UB-Mannheim/tesseract/wiki
2. **Instale**: Executar como administrador
3. **Caminho**: `C:\Program Files\Tesseract-OCR\`
4. **Configure**: Execute `python heal/quick_tesseract_fix.py`

#### **Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## 🎯 **COMO USAR O SISTEMA DE HEAL**

### **1. Configurar Região HP**
- Menu → 7 → 1
- Arraste sobre o HP na tela (4075/4075)
- Teste a região selecionada

### **2. Configurar Hotkeys**
Edite `config/heal_config.json`:
```json
{
  "heal_pokemon_key": "F1",     // Pokémon de heal
  "attack_pokemon_key": "F2",   // Pokémon de ataque  
  "heal_skill_key": "Q",        // Skill de cura
  "cooldown_reset_key": "F5"    // Reset de cooldown
}
```

### **3. Ajustar Configurações**
- **Threshold**: 30% (quando ativar heal)
- **Intervalo**: 2s (frequência de verificação)
- **Cooldown**: 5s (tempo entre heals)

### **4. Iniciar Sistema**
- Menu → 7 → 2 (Iniciar Monitoramento)
- Sistema fica ativo em paralelo ao cavebot

## 🧪 **TESTES**

### **Teste Básico**
- Menu → 7 → 8 (Verificar HP Atual)
- Deve detectar: `4075/4075`

### **Teste Completo**
- Menu → 7 → 7 (Testar Sistema)
- Interface gráfica com todos os testes

## 🔧 **OTIMIZAÇÕES PARA SUA INTERFACE**

### **Para Melhorar Detecção:**
1. **Região Precisa**: Selecione apenas a área do HP
2. **Zoom**: Mantenha zoom estável no jogo
3. **Contraste**: HP deve estar bem visível
4. **Posição**: Mantenha HP sempre no mesmo local

### **Se Ainda Não Funcionar:**
1. Teste diferentes regiões menores
2. Ajuste zoom do jogo
3. Verifique iluminação da tela
4. Use modo debug para ver processamento

## 📊 **EXEMPLO FUNCIONAL**

Com a imagem que você mostrou (4075/4075), o sistema deve:

1. **Detectar região**: ✅ (já configurada)
2. **Ler números**: ❌ (Tesseract missing)
3. **Extrair HP**: Após instalar Tesseract

## 🚀 **PRÓXIMOS PASSOS**

1. **Instale Tesseract** (opções acima)
2. **Teste detecção** com sua interface atual
3. **Ajuste threshold** para seu nível de HP
4. **Configure hotkeys** conforme seu setup
5. **Inicie monitoramento** durante cave hunting

## 💡 **DICAS**

- Sistema funciona em **paralelo** ao cavebot
- **Não interfere** no funcionamento normal
- **Pausa batalha** → **executa heal** → **retoma**
- Logs detalhados em `logs/application/heal/`

---

**✅ Após seguir este guia, seu sistema de heal estará 100% funcional!**