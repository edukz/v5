# 🚀 Guia de Configuração Inicial - PokeTibia Bot

Este guia vai te ajudar a configurar o PokeTibia Bot pela primeira vez, passo a passo.

## 📋 Pré-requisitos

Antes de começar, certifique-se de ter:

- ✅ Windows 10/11 (64-bit)
- ✅ Pelo menos 2GB de RAM livre
- ✅ 200MB de espaço em disco
- ✅ Cliente do PokeTibia instalado
- ✅ Permissões de administrador no Windows

---

## 🎯 Passo 1: Instalação

### Opção A: Installer Automático (Recomendado)
1. Baixe o instalador mais recente
2. Execute `PoketibiaBotSetup.exe` como Administrador
3. Siga o assistente de instalação
4. O installer cuidará de tudo!

### Opção B: Instalação Manual
1. **Instale o Python 3.8+**:
   - Baixe de [python.org](https://python.org)
   - Durante instalação, marque ✅ "Add Python to PATH"

2. **Clone ou baixe o bot**:
   ```bash
   git clone https://github.com/seu-repo/poketibia-bot.git
   cd poketibia-bot
   ```

3. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🎮 Passo 2: Preparar o Jogo

### Configurações Importantes do Jogo:

1. **Modo Janela** (OBRIGATÓRIO):
   - O jogo NÃO pode estar em fullscreen
   - Configure uma resolução fixa (ex: 1024x768)
   - Mantenha a janela visível

2. **Configurações Gráficas**:
   - Desative efeitos que mudam muito a tela
   - Use configurações estáveis
   - Evite transparências no UI

3. **Posição da Janela**:
   - Coloque em posição fixa
   - Não sobreponha com outras janelas
   - Deixe as barras de HP/Mana visíveis

---

## 🤖 Passo 3: Primeira Execução

1. **Execute o bot como Administrador**:
   ```bash
   # Clique direito em start_bot.py → Executar como Administrador
   # Ou pelo terminal (como admin):
   python start_bot.py
   ```

2. **Verificação Inicial**:
   - O bot fará verificações automáticas
   - Aguarde a mensagem "✅ Sistema pronto para uso!"

3. **Se aparecer "Jogo não encontrado"**:
   - Certifique-se que o jogo está aberto
   - Verifique se está em modo janela
   - Veja [Troubleshooting](../TROUBLESHOOTING.md)

---

## ⚙️ Passo 4: Configuração do Memory Scanner

Na primeira vez, o bot precisará configurar o scanner de memória:

1. **Menu Principal** → `[5] Configurações` → `[5] Memory Scanner`

2. **Siga o Wizard**:
   ```
   🔍 CONFIGURAÇÃO DO MEMORY SCANNER
   
   1. Certifique-se que está logado no jogo
   2. Anote seu HP/Mana atual
   3. Pressione Enter para iniciar scan
   ```

3. **Digite os valores**:
   - HP atual: (digite o valor exato)
   - Mana atual: (digite o valor exato)
   - Level: (digite seu level)

4. **Aguarde o scan**:
   - Pode demorar 1-3 minutos
   - Se bem-sucedido: "✅ Configuração salva!"

---

## 🎯 Passo 5: Testar Funcionalidades Básicas

### A. Teste de Leitura de Coordenadas
1. **Menu Principal** → `[7] Configurações` → `[6] Testar Coordenadas`
2. Ande pelo jogo e veja se as coordenadas mudam
3. Se não funcionar, reconfigure o Memory Scanner

### B. Teste de Movimento
1. **Menu Principal** → `[1] Gravar Novo Caminho`
2. Pressione `F8` para iniciar
3. Ande alguns passos
4. `F8` para parar
5. Salve como "teste"

### C. Executar o Teste
1. **Menu Principal** → `[2] Executar Caminho`
2. Selecione "teste"
3. `F8` para iniciar
4. O bot deve repetir seus movimentos

---

## 🏥 Passo 6: Configurar Sistema de Heal

1. **Instale o Tesseract OCR**:
   - Baixe: [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
   - Instale no caminho padrão

2. **Configure a Região do HP**:
   ```
   Menu → [7] Sistema de Heal → [1] Configurar Região HP
   ```
   - Clique e arraste para selecionar APENAS os números do HP

3. **Teste o OCR**:
   ```
   Menu → [7] Sistema de Heal → [2] Testar OCR
   ```
   - Deve mostrar seu HP atual corretamente

4. **Configure Thresholds**:
   - HP mínimo para heal: 50%
   - Tecla de potion: F1 (ou sua preferida)

---

## ⚔️ Passo 7: Sistema de Batalha (Opcional)

1. **Capture Templates de Pokémon**:
   ```
   Menu → [3] Sistema de Batalha → [1] Capturar Templates
   ```
   - Use drag-and-drop para selecionar o Pokémon na tela

2. **Configure Região de Batalha**:
   ```
   Menu → [3] Sistema de Batalha → [2] Configurar Região
   ```
   - Selecione a área onde aparecem os Pokémon

3. **Configure Hotkeys**:
   - F1-F5: Ataques
   - Space: Target
   - Configure conforme seu jogo

---

## 🛡️ Passo 8: Detecção de GM (Recomendado)

1. **Configure Keywords**:
   ```
   Menu → [6] Detecção de GM → [2] Configurar → [1] Keywords
   ```
   - Adicione palavras típicas de GM

2. **Configure Áreas de Detecção**:
   ```
   Menu → [6] Detecção de GM → [3] Configurar Áreas
   ```
   - Delimite área do chat
   - Delimite área principal do jogo

3. **Ative o Sistema**:
   ```
   Menu → [6] Detecção de GM → [1] Ativar
   ```

---

## ✅ Passo 9: Verificação Final

Execute a verificação completa do sistema:

```
Menu Principal → [8] 💊 Verificar Saúde do Sistema
```

Todos os itens devem estar ✅. Se algum estiver ❌:
- Consulte o [Troubleshooting](../TROUBLESHOOTING.md)
- Verifique a mensagem de erro específica

---

## 🎉 Pronto para Usar!

### Próximos Passos:
1. 📖 Leia o [Tutorial Básico](../tutorials/BASIC_TUTORIAL.md)
2. 🎮 Grave seus primeiros caminhos
3. ⚔️ Configure o sistema de batalha
4. 📊 Explore o Analytics

### Dicas Importantes:
- 🔧 **Sempre** execute como Administrador
- 🪟 Mantenha o jogo em modo janela
- 💾 Faça backup das suas configurações
- 🔄 Atualize regularmente

### Comandos Úteis:
- `F8` - Iniciar/Parar ações
- `F9` - Pausa de emergência
- `ESC` - Voltar ao menu anterior

---

## ❓ Problemas?

- 📋 Consulte o [FAQ](../FAQ.md)
- 🔧 Veja o [Troubleshooting](../TROUBLESHOOTING.md)
- 💬 Abra uma issue no GitHub

---

## 🎯 Checklist de Configuração

Use esta checklist para garantir que tudo está configurado:

- [ ] Python 3.8+ instalado
- [ ] Dependências instaladas (`pip install -r requirements.txt`)
- [ ] Jogo em modo janela
- [ ] Bot executado como Administrador
- [ ] Memory Scanner configurado
- [ ] Teste de coordenadas funcionando
- [ ] Teste de gravação/reprodução OK
- [ ] Sistema de Heal configurado (opcional)
- [ ] Sistema de Batalha configurado (opcional)
- [ ] Detecção de GM ativada (recomendado)
- [ ] Verificação de saúde do sistema ✅

---

🎮 **Parabéns!** Seu PokeTibia Bot está pronto para uso. Divirta-se e use com responsabilidade!