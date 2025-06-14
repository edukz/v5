# Sistema de Favoritos - PokeTibia Bot

## Visão Geral

O Sistema de Favoritos permite marcar caminhos gravados como favoritos para acesso rápido através de hotkeys numéricas (1-9) ou pelo menu dedicado. Isso agiliza a execução de caminhos frequentemente utilizados.

## Funcionalidades

### 1. Gerenciamento de Favoritos
- **Adicionar favoritos**: Marque qualquer caminho gravado como favorito
- **Aliases personalizados**: Atribua nomes amigáveis aos favoritos
- **Hotkeys rápidas**: Configure teclas 1-9 para acesso instantâneo
- **Remover favoritos**: Remove caminhos da lista de favoritos
- **Estatísticas de uso**: Rastreia quantas vezes cada favorito foi executado

### 2. Acesso Rápido
- **Por hotkey**: Digite o número (1-9) no menu de reprodução
- **Por alias**: Use o nome personalizado do favorito
- **Por menu**: Acesse através do Gerenciador de Favoritos

### 3. Organização
- **Ordenação por uso**: Favoritos mais usados aparecem primeiro
- **Ordenação por nome**: Lista alfabética por alias
- **Ordenação por data**: Favoritos mais recentes primeiro

## Como Usar

### Acessar o Gerenciador de Favoritos
1. No menu principal, selecione opção `4. Gerenciar Favoritos ⭐`
2. O gerenciador mostrará todos os favoritos atuais com suas hotkeys e estatísticas de uso

### Adicionar um Favorito
1. No Gerenciador de Favoritos, escolha `1. Adicionar favorito`
2. Selecione o caminho desejado da lista
3. (Opcional) Digite um alias/apelido amigável
4. (Opcional) Escolha uma hotkey disponível (1-9)

### Executar um Favorito

#### Método 1: Via Menu de Reprodução
1. Selecione `2. Reproduzir Caminho Gravado` no menu principal
2. Digite a hotkey do favorito (1-9) diretamente

#### Método 2: Via Gerenciador de Favoritos
1. No Gerenciador de Favoritos, escolha `4. Executar favorito`
2. Digite o número, alias ou hotkey do favorito

### Remover um Favorito
1. No Gerenciador de Favoritos, escolha `2. Remover favorito`
2. Digite o número, alias ou hotkey do favorito a remover

### Atualizar Hotkey
1. No Gerenciador de Favoritos, escolha `3. Atualizar hotkey`
2. Selecione o favorito
3. Digite a nova hotkey ou pressione ENTER para remover

## Estrutura de Dados

Os favoritos são armazenados em `favorites/favorites.json`:

```json
{
    "favorites": [
        {
            "path": "hause.json",
            "alias": "Casa",
            "hotkey": "1",
            "added_at": "2024-01-15T10:30:00"
        }
    ],
    "usage_stats": {
        "hause.json": 15
    },
    "last_updated": "2024-01-15T14:45:00"
}
```

## Limitações

- Máximo de 9 favoritos com hotkeys (teclas 1-9)
- Favoritos ilimitados sem hotkeys
- O arquivo de caminho deve existir em `paths/` para ser adicionado
- Hotkeys não podem ser duplicadas

## Integração com Sistema Existente

O sistema de favoritos foi projetado para ser não-invasivo:
- Não modifica arquivos de caminho existentes
- Não interfere com funcionalidades originais
- Dados armazenados separadamente em `favorites/`
- Pode ser desativado simplesmente não usando o menu de favoritos