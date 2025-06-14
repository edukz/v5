# ❓ FAQ - Perguntas Frequentes

Respostas para as perguntas mais comuns sobre o PokeTibia Bot.

## 📋 Índice

- [Geral](#geral)
- [Instalação e Configuração](#instalação-e-configuração)
- [Funcionalidades](#funcionalidades)
- [Segurança e Detecção](#segurança-e-detecção)
- [Performance](#performance)
- [Problemas Comuns](#problemas-comuns)
- [Desenvolvimento](#desenvolvimento)

---

## 🌐 Geral

### **O que é o PokeTibia Bot?**
O PokeTibia Bot é um assistente automatizado para PokeTibia com funcionalidades avançadas como:
- Sistema de gravação e reprodução de caminhos
- Detecção e batalha automática
- Sistema de heal inteligente
- Detecção avançada de GM
- Analytics e estatísticas detalhadas

### **É seguro usar o bot?**
O bot foi desenvolvido com várias camadas de segurança:
- ✅ Sistema de detecção de GM v2.0
- ✅ Modo stealth e respostas automáticas
- ✅ Timings adaptativos para parecer humano
- ✅ Funciona em modo background

⚠️ **Aviso**: Use por sua conta e risco. Bots podem violar ToS do jogo.

### **Quais sistemas operacionais são suportados?**
- ✅ **Windows 10/11** (64-bit) - Totalmente suportado
- ⚠️ **Windows 7/8** - Pode funcionar com compatibilidade
- ❌ **Linux/Mac** - Não suportado oficialmente

### **Preciso saber programar para usar?**
Não! O bot possui:
- Interface de menu intuitiva
- Wizards de configuração automática
- Documentação detalhada
- Sistema drag-and-drop para captura

---

## 🛠️ Instalação e Configuração

### **Quais são os requisitos mínimos?**
- **Sistema**: Windows 10/11 64-bit
- **RAM**: 2GB (bot usa ~200MB)
- **CPU**: Dual-core 2.0GHz
- **Espaço**: 200MB livres
- **Python**: 3.8+ (incluído no installer)

### **Preciso instalar o Python separadamente?**
- **Installer Automático**: Não, já inclui Python portável
- **Instalação Manual**: Sim, precisa Python 3.8+

### **Como atualizo o bot?**
1. **Via Git**:
   ```bash
   git pull origin main
   pip install -r requirements.txt --upgrade
   ```

2. **Manual**:
   - Baixe a nova versão
   - Copie suas configs e paths
   - Execute no novo diretório

### **Posso ter múltiplas configurações?**
Sim! O bot suporta perfis:
```
Menu → Configurações → Perfis → Criar Novo Perfil
```

### **O bot funciona com qualquer servidor?**
O bot foi otimizado para PokeAlliance, mas pode funcionar em outros servidores com ajustes:
- Reconfigure memory scanner
- Ajuste processos alvo em `config.json`
- Recapture templates de Pokémon

---

## 🎮 Funcionalidades

### **Como gravo um caminho?**
1. Menu Principal → `[1] Gravar Novo Caminho`
2. Pressione `F8` para iniciar gravação
3. Ande normalmente pelo mapa
4. `F8` novamente para parar
5. Salve com nome descritivo

### **Posso editar caminhos gravados?**
Sim! Várias opções:
- **Editor Visual**: Visualize e edite pontos
- **Otimizador**: Remove pontos redundantes
- **Waypoints**: Adicione pontos de referência

### **Como configuro o sistema de batalha?**
1. Capture templates dos Pokémon (drag-and-drop)
2. Configure região de detecção na tela
3. Configure suas hotkeys (F1-F5)
4. Ative o sistema

### **O heal funciona com qualquer jogo?**
O sistema usa OCR (leitura de texto), então funciona com jogos que mostram HP numericamente. Pode precisar ajustes na região e configurações do OCR.

### **Posso usar múltiplos bots ao mesmo tempo?**
Tecnicamente sim, mas:
- Cada instância precisa de pasta separada
- Aumenta uso de recursos
- Maior risco de detecção

---

## 🛡️ Segurança e Detecção

### **Como o sistema anti-GM funciona?**
Sistema multi-camadas:
1. **Visual**: Detecta elementos visuais de GM
2. **Chat**: Analisa mensagens suspeitas
3. **Comportamental**: Identifica teleports/velocidade anormal
4. **Itens**: Detecta itens de verificação

### **O que acontece quando detecta um GM?**
Comportamento configurável:
- Para todas as ações
- Envia resposta automática
- Tira screenshot
- Alerta sonoro (opcional)
- Logout automático (opcional)

### **O bot pode ser detectado?**
Todo bot tem risco. Minimizamos com:
- Timings aleatórios
- Movimentos humanizados
- Input em background
- Sem modificação de memória

### **É detectável pelo anticheat?**
O bot:
- ✅ Não modifica arquivos do jogo
- ✅ Não injeta código
- ✅ Usa apenas leitura de tela e input
- ⚠️ Mas padrões podem ser detectados

---

## 📊 Performance

### **O bot deixa o PC lento?**
Impacto mínimo:
- **RAM**: ~200MB
- **CPU**: 5-15% em uso normal
- **GPU**: Mínimo (só para OpenCV)

### **Posso jogar outros jogos com o bot rodando?**
Sim, especialmente com:
- Sistema em background ativo
- PC com specs recomendados
- Outros jogos não muito pesados

### **Como otimizo a performance?**
1. Desative sistemas não usados
2. Aumente intervalos de scan
3. Reduza logging verbose
4. Use cache agressivo
5. Limite histórico do analytics

### **Por que o bot está usando muita CPU?**
Possíveis causas:
- Template matching com muitos templates
- Região de detecção muito grande
- OCR com configuração pesada
- Logs em modo DEBUG

---

## ❌ Problemas Comuns

### **"Jogo não encontrado"**
1. Execute como Administrador
2. Jogo deve estar em modo janela
3. Adicione processo em `config.json`
4. Verifique antivírus

### **"Failed to read HP"**
1. Instale Tesseract OCR
2. Configure caminho correto
3. Reconfigure região do HP
4. Teste diferentes configs OCR

### **Hotkeys não funcionam**
1. Sempre como Administrador
2. Evite teclas já usadas pelo jogo
3. Teste modo background
4. Verifique permissões

### **Bot trava ao iniciar**
1. Verifique dependências: `pip list`
2. Python 3.8+ instalado
3. Veja logs em `logs/`
4. Execute pelo terminal

---

## 👨‍💻 Desenvolvimento

### **Posso contribuir com o projeto?**
Sim! Contribuições são bem-vindas:
- Report bugs
- Sugira features
- Envie pull requests
- Melhore documentação

### **Como adiciono uma nova funcionalidade?**
1. Fork o repositório
2. Crie branch: `feature/nova-funcionalidade`
3. Siga arquitetura MVC
4. Adicione testes
5. Envie PR

### **Onde posso aprender sobre o código?**
- `docs/ARCHITECTURE.md` - Visão geral
- `docs/PROJECT_STRUCTURE.md` - Estrutura
- Código bem comentado
- Controllers são bom ponto de partida

### **Como rodo os testes?**
```bash
# Todos os testes
pytest

# Teste específico
pytest tests/test_battle.py

# Com coverage
pytest --cov=. --cov-report=html
```

---

## 🔧 Dicas Avançadas

### **Modo Developer**
```python
# Em start_bot.py
DEBUG_MODE = True  # Ativa logs detalhados
```

### **Performance Profiling**
```bash
python -m cProfile -o profile.stats start_bot.py
```

### **Custom Detectors**
Crie seu próprio detector:
```python
from gm_detection_v2.core.interfaces import Detector

class MyDetector(Detector):
    def detect(self, screenshot):
        # Sua lógica aqui
        pass
```

### **Webhook Integration**
Configure alertas:
```python
# Em config/config.json
"webhooks": {
    "gm_alert": "https://discord.com/api/webhooks/..."
}
```

---

## 📞 Suporte

### **Onde consigo ajuda?**
1. 📖 Documentação completa em `docs/`
2. 🔧 [Troubleshooting](TROUBLESHOOTING.md)
3. 💬 Issues no GitHub
4. 🎮 Comunidade PokeTibia

### **Como reporto um bug?**
1. Verifique se já não foi reportado
2. Colete informações:
   - Versão do bot
   - Logs do erro
   - Passos para reproduzir
3. Abra issue no GitHub

### **Funcionalidade X vai ser adicionada?**
Verifique:
- Issues abertas no GitHub
- Roadmap do projeto
- Sugira se não existir!

---

💡 **Dica Final**: A maioria dos problemas se resolve executando como Administrador e mantendo o jogo em modo janela!

---

Ainda tem dúvidas? Consulte o [Guia de Troubleshooting](TROUBLESHOOTING.md) ou abra uma issue!