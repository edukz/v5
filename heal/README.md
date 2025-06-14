# 🏥 Sistema de Heal

Sistema completo de cura automática para o PokeTibia Bot, integrado ao sistema de cave hunting.

## 🚀 Características

- **🔍 Detecção de HP via OCR**: Lê valores de HP diretamente da tela usando Tesseract
- **📱 Seletor de Região**: Interface "slide and select" para configurar onde está o HP
- **🤖 Automação Completa**: Executa sequência completa de heal automaticamente
- **⚔️ Integração com Cavebot**: Funciona em paralelo ao sistema de batalha
- **🧪 Sistema de Teste**: Interface gráfica completa para testes e configuração

## 📁 Estrutura

```
heal/
├── __init__.py              # Pacote principal
├── heal_system.py           # Sistema principal de heal
├── ocr_reader.py           # Leitor OCR para HP
├── hp_region_selector.py   # Seletor de região HP
├── heal_tester.py          # Sistema de teste
├── demo_heal.py            # Demonstração de uso
└── README.md               # Esta documentação
```

## 🛠️ Instalação

### Dependências

As dependências já estão incluídas no `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Tesseract OCR

**Windows:**
1. Baixe o [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. Instale no caminho padrão: `C:\Program Files\Tesseract-OCR\`
3. Adicione ao PATH do sistema

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## 🎮 Como Usar

### 1. Configuração Inicial

Acesse o menu do heal no bot:
```
Menu Principal → 7. Sistema de Heal
```

### 2. Configurar Região HP

1. No menu heal, escolha "1. Configurar Região HP"
2. Uma interface será aberta
3. Clique em "Selecionar Região"
4. Arraste para selecionar onde está o HP na tela
5. Teste a região selecionada
6. Salve a configuração

### 3. Iniciar Monitoramento

1. No menu heal, escolha "2. Iniciar Monitoramento"
2. O sistema ficará ativo em segundo plano
3. Quando o HP atingir o threshold, o heal será executado automaticamente

### 4. Configurações

- **Threshold**: Porcentagem mínima de HP para ativar heal (padrão: 30%)
- **Intervalo**: Tempo entre verificações (padrão: 2 segundos)
- **Cooldown**: Tempo mínimo entre heals (padrão: 5 segundos)

## 🔧 Uso Programático

### Exemplo Básico

```python
from heal.heal_system import HealSystem

# Criar sistema
heal_system = HealSystem()

# Configurar callbacks
def on_heal_start(current_hp, max_hp):
    print(f"Heal iniciado - HP: {current_hp}/{max_hp}")

def on_heal_complete():
    print("Heal completado!")

heal_system.set_callbacks(on_heal_start, on_heal_complete)

# Iniciar monitoramento
heal_system.start_monitoring()
```

### Uso do Controlador

```python
from bot_core.controllers.heal_controller import HealController

# Criar controlador
controller = HealController()

# Verificar HP atual
hp_data = controller.get_current_hp()
if hp_data:
    current_hp, max_hp = hp_data
    print(f"HP: {current_hp}/{max_hp}")

# Verificar se precisa heal
if controller.is_heal_needed():
    controller.force_heal()
```

## 🧪 Sistema de Teste

O sistema inclui um testador gráfico completo:

```python
from heal.heal_tester import HealTester

tester = HealTester()
tester.run()
```

Ou execute diretamente:
```bash
python heal/heal_tester.py
```

### Funcionalidades do Testador

- **Configuração de Região**: Interface visual para seleção
- **Teste OCR**: Verificação em tempo real da detecção de HP
- **Monitoramento**: Acompanhamento do status do sistema
- **Debug**: Salvamento de imagens para análise
- **Logs**: Histórico detalhado de todas as operações

## ⚔️ Integração com Cavebot

O sistema de heal integra automaticamente com o sistema de batalha:

### Sequência de Heal

1. **Detecção**: Sistema detecta HP baixo
2. **Pausa**: Cavebot é pausado automaticamente
3. **Limpeza**: Pokémons selvagens são eliminados
4. **Verificação**: Aguarda fim de batalhas ativas
5. **Troca**: Muda para pokémon de heal
6. **Cura**: Executa skill de cura
7. **Reset**: Usa hotkey para resetar cooldown
8. **Retorno**: Volta para pokémon de ataque
9. **Resumo**: Cavebot é retomado

### Configuração de Hotkeys

Configure no arquivo `config/heal_config.json`:

```json
{
  "heal_pokemon_key": "F1",
  "attack_pokemon_key": "F2", 
  "heal_skill_key": "Q",
  "cooldown_reset_key": "F5"
}
```

## 📊 Configurações Detalhadas

### Arquivo de Configuração

`config/heal_config.json`:

```json
{
  "hp_region": [x, y, width, height],
  "heal_threshold": 0.3,
  "check_interval": 2.0,
  "heal_cooldown": 5.0,
  "heal_pokemon_key": "F1",
  "attack_pokemon_key": "F2",
  "heal_skill_key": "Q",
  "cooldown_reset_key": "F5",
  "tesseract_path": null,
  "ocr_config": "--psm 6 -c tessedit_char_whitelist=0123456789/",
  "debug_mode": false
}
```

### Otimização OCR

Para melhorar precisão:

1. **Região Precisa**: Selecione apenas a área do HP
2. **Iluminação**: Teste em diferentes condições de luz
3. **Resolução**: Use escala de zoom adequada no jogo
4. **Contraste**: Certifique-se que HP está bem visível

## 🐛 Solução de Problemas

### HP Não Detectado

1. **Verifique a região**: Reconfigure a área de seleção
2. **Teste OCR**: Use o testador para verificar detecção
3. **Imagens debug**: Ative debug_mode para analisar processamento
4. **Tesseract**: Confirme instalação correta

### Sistema Não Executa Heal

1. **Threshold**: Verifique se HP está abaixo do limite
2. **Cooldown**: Aguarde tempo mínimo entre heals
3. **Configuração**: Confirme hotkeys configuradas
4. **Logs**: Verifique logs para mensagens de erro

### Performance

1. **Intervalo**: Aumente check_interval se CPU alta
2. **Debug**: Desative debug_mode em produção
3. **Região**: Use área mínima necessária para HP

## 📝 Logs

Logs são salvos em:
- `logs/application/heal/`
- Imagens debug: `heal/debug_images/`

## 🔄 Atualizações

Para atualizar configurações em tempo real:

```python
heal_system.update_settings(
    heal_threshold=0.4,    # 40%
    check_interval=1.0,    # 1 segundo
    heal_cooldown=3.0      # 3 segundos
)
```

## ⚠️ Limitações

- **OCR**: Dependente de qualidade da imagem
- **Hotkeys**: Requer configuração manual das teclas
- **Timing**: Pode precisar ajustes conforme latência
- **Resolução**: Funciona melhor em resoluções estáveis

## 🤝 Contribuição

Para melhorar o sistema:

1. Teste em diferentes configurações de jogo
2. Reporte problemas com screenshots
3. Sugira otimizações de OCR
4. Compartilhe configurações que funcionam bem

## 📄 Licença

Parte do PokeTibia Bot - Sistema automatizado para PokeTibia