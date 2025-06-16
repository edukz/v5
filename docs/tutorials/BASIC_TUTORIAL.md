# 🎮 Tutorial Básico - PokeTibia Bot

Este tutorial vai te ensinar a usar as funcionalidades principais do bot, passo a passo.

## 📋 Pré-requisitos

Antes de começar, certifique-se que:
- ✅ Bot está instalado e configurado ([Guia de Setup](../guides/INITIAL_SETUP.md))
- ✅ Jogo está aberto em modo janela
- ✅ Bot executado como Administrador
- ✅ Memory Scanner configurado e funcionando

---

## 🎯 Parte 1: Gravando Seu Primeiro Caminho

### Objetivo
Aprender a gravar um caminho simples do banco até o centro Pokémon.

### Passo a Passo

1. **Abra o bot e o jogo**
   - Execute `start_bot.py` como Administrador
   - Certifique-se que o jogo está detectado (Status: ✅ Conectado)

2. **Acesse o menu de gravação**
   ```
   Menu Principal → [1] 🔴 Gravar Novo Caminho
   ```

3. **Posicione seu personagem**
   - Vá até o ponto inicial (ex: porta do banco)
   - Certifique-se que está em local seguro

4. **Inicie a gravação**
   - Pressione `F8` para começar
   - Você verá: "🔴 Gravação iniciada!"

5. **Grave o caminho**
   - Ande normalmente até o destino
   - Evite correr ou usar teleports
   - O bot registra cada passo

6. **Finalize a gravação**
   - No destino, pressione `F8` novamente
   - Você verá: "⏹️ Gravação finalizada!"

7. **Salve o caminho**
   ```
   Nome do caminho: banco_para_cp
   Descrição: Caminho do banco até o Centro Pokémon
   ```

### 💡 Dicas
- Grave caminhos em horários com menos movimento
- Evite áreas com muitos obstáculos móveis
- Caminhos mais curtos são mais confiáveis

---

## 🔄 Parte 2: Executando um Caminho

### Objetivo
Executar o caminho que acabamos de gravar.

### Passo a Passo

1. **Acesse o menu de execução**
   ```
   Menu Principal → [2] ▶️ Executar Caminho
   ```

2. **Selecione o caminho**
   ```
   Caminhos disponíveis:
   [1] banco_para_cp - Caminho do banco até o Centro Pokémon
   
   Selecione: 1
   ```

3. **Configure as opções**
   ```
   Loop infinito? (s/n): n
   Ativar sistema de batalha? (s/n): n
   Ativar sistema de heal? (s/n): n
   ```

4. **Posicione no início**
   - Volte ao ponto inicial (porta do banco)
   - Garanta que está na posição correta

5. **Execute o caminho**
   - Pressione `F8` para iniciar
   - O bot começará a andar automaticamente

6. **Monitorando a execução**
   - Observe o bot seguindo o caminho
   - `F9` pausa temporariamente
   - `F8` para completamente

### 🚨 Solução de Problemas
- **Bot travou?** Pressione `F8` para parar
- **Caminho errado?** Pode haver obstáculos novos
- **Muito lento?** Ajuste velocidade nas configurações

---

## ⚔️ Parte 3: Configurando Batalha Automática

### Objetivo
Configurar o bot para lutar automaticamente com Pokémon selvagens.

### Passo a Passo

1. **Acesse o sistema de batalha**
   ```
   Menu Principal → [3] ⚔️ Sistema de Batalha
   ```

2. **Capture template de um Pokémon**
   ```
   [1] Capturar Templates
   ```
   - Encontre um Pokémon na tela
   - Clique e arraste para selecionar
   - Salve com nome (ex: "rattata")

3. **Configure a região de detecção**
   ```
   [2] Configurar Região de Detecção
   ```
   - Selecione a área onde aparecem Pokémon
   - Geralmente o centro da tela

4. **Configure suas hotkeys**
   ```
   [3] Configurar Hotkeys
   
   Ataque 1: F1
   Ataque 2: F2
   Ataque 3: F3
   Target: Space
   ```

5. **Teste a detecção**
   ```
   [4] Testar Detecção
   ```
   - Encontre um Pokémon
   - Deve mostrar: "✅ 1 Pokémon detectado!"

6. **Ative o sistema**
   ```
   [6] Ativar Sistema de Batalha
   ```

### Testando com um Caminho

1. Execute um caminho com batalha ativada:
   ```
   Menu → [2] Executar Caminho
   → Ativar sistema de batalha? (s/n): s
   ```

2. O bot agora:
   - Para quando detecta Pokémon
   - Executa sequência de ataques
   - Continua o caminho após vitória

---

## 🏥 Parte 4: Sistema de Heal Automático

### Objetivo
Configurar healing automático quando HP ficar baixo.

### Passo a Passo

1. **Acesse o sistema de heal**
   ```
   Menu Principal → [7] 🏥 Sistema de Heal
   ```

2. **Configure a região do HP**
   ```
   [1] Configurar Região HP/Mana
   ```
   - Clique e arraste APENAS sobre os números do HP
   - Não inclua a barra, apenas os números

3. **Teste o OCR**
   ```
   [2] Testar Leitura OCR
   
   HP Detectado: 1250/1500 ✅
   ```
   - Se não funcionar, reconfigure a região

4. **Configure thresholds**
   ```
   [3] Configurar Thresholds
   
   HP mínimo para heal (%): 50
   Mana mínima (%): 30
   ```

5. **Configure teclas de heal**
   ```
   [4] Configurar Teclas
   
   Tecla de HP: F1
   Tecla de Mana: F2
   ```

6. **Ative o monitoramento**
   ```
   [6] Ativar Monitoramento
   ```

### Integração com Caminhos

Agora ao executar caminhos:
```
Ativar sistema de heal? (s/n): s
```

O bot irá:
- Monitorar HP constantemente
- Pausar e healar quando necessário
- Continuar o caminho após heal

---

## 📊 Parte 5: Usando o Sistema de Analytics

### Objetivo
Entender as estatísticas e métricas do bot.

### Passo a Passo

1. **Acesse o analytics**
   ```
   Menu Principal → [4] 📊 Analytics & Estatísticas
   ```

2. **Visualize estatísticas gerais**
   ```
   [1] Estatísticas Gerais
   
   📊 ESTATÍSTICAS GERAIS
   ├─ Tempo Total: 2h 34m
   ├─ Distância Percorrida: 15.2km
   ├─ Batalhas Vencidas: 47
   └─ XP Estimado: 12,500
   ```

3. **Veja detalhes por sessão**
   ```
   [2] Histórico de Sessões
   
   Sessão de 14/06/2025:
   - Duração: 45 minutos
   - Caminhos executados: 3
   - Pokémon derrotados: 15
   ```

4. **Exporte relatórios**
   ```
   [5] Exportar Relatório
   
   Relatório salvo em: analytics/reports/
   ```

---

## 🛡️ Parte 6: Detecção de GM (Essencial!)

### Objetivo
Proteger sua conta configurando detecção de GM.

### Passo a Passo

1. **Acesse detecção de GM**
   ```
   Menu Principal → [6] 🛡️ Detecção de GM
   ```

2. **Configure keywords básicas**
   ```
   [2] Configurar Detectores → [1] Gerenciar Keywords
   
   Adicione palavras como:
   - gm
   - gamemaster
   - staff
   - admin
   ```

3. **Configure áreas de detecção**
   ```
   [3] Configurar Áreas → [1] Área de Chat
   ```
   - Selecione área do chat do jogo

4. **Configure resposta automática**
   ```
   [4] Configurar Respostas
   
   Mensagem padrão: "oi, tudo bem?"
   Delay: 2-5 segundos
   ```

5. **Ative o sistema**
   ```
   [1] Ativar Sistema de Detecção
   ```

### O que acontece ao detectar GM?
- Bot para todas as ações
- Tira screenshot
- Envia resposta (se configurado)
- Alerta sonoro
- Aguarda sua intervenção

---

## 🎯 Exercícios Práticos

### Exercício 1: Rota de Farm Básica
1. Grave caminho: cidade → área de hunt → cidade
2. Configure para loop infinito
3. Ative sistemas de batalha e heal
4. Execute por 30 minutos

### Exercício 2: Multi-Rotas
1. Grave 3 caminhos diferentes
2. Use o sistema de favoritos
3. Alterne entre eles

### Exercício 3: Otimização
1. Use o editor visual para ver o caminho
2. Remova pontos desnecessários
3. Teste a versão otimizada

---

## 💡 Dicas Avançadas

### Comandos Úteis
- `F8` - Iniciar/Parar qualquer ação
- `F9` - Pausa temporária
- `ESC` - Voltar menu anterior
- `Ctrl+C` - Parada de emergência

### Performance
1. **Reduza delay entre ações**:
   ```
   Configurações → Timings → Delay movimento: 100ms
   ```

2. **Use cache de caminhos**:
   ```
   Configurações → Performance → Ativar PathCache
   ```

3. **Desative logs verbose**:
   ```
   Configurações → Logs → Nível: INFO
   ```

### Segurança Extra
1. **Varie seus horários** de uso
2. **Alterne entre diferentes rotas**
3. **Faça pausas** periódicas
4. **Interaja** ocasionalmente de forma manual

---

## 🎉 Parabéns!

Você completou o tutorial básico! Agora você sabe:
- ✅ Gravar e executar caminhos
- ✅ Configurar batalha automática
- ✅ Usar sistema de heal
- ✅ Monitorar estatísticas
- ✅ Proteger-se com detecção de GM

### Próximos Passos
1. 📖 Leia guias avançados em `docs/guides/`
2. 🧪 Experimente features avançadas
3. 🤝 Contribua com melhorias
4. 💬 Compartilhe suas rotas

---

## ❓ Precisa de Ajuda?

- 📋 Consulte o [FAQ](../FAQ.md)
- 🔧 Veja [Troubleshooting](../TROUBLESHOOTING.md)
- 💬 Abra uma issue no GitHub

---

🎮 **Bom jogo e use com responsabilidade!**