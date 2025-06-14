# Sistema de Auto-Detecção de Memória

## Visão Geral

O sistema de auto-detecção automatiza o processo de encontrar endereços de memória para coordenadas X, Y, Z do jogo, eliminando a necessidade de configuração manual com Cheat Engine na maioria dos casos.

## Como Usar

### 1. Primeira Execução
- Execute `python start_bot.py`
- Se os endereços não estiverem configurados, o sistema perguntará se deseja tentar detecção automática
- Escolha "S" para sim ou "n" para configurar manualmente depois

### 2. Menu de Configuração
No menu principal:
1. Escolha opção **8** (Configurar Coordenadas)
2. Escolha uma das opções:
   - **1. Detecção automática** (recomendado)
   - **2. Configuração manual** (Cheat Engine tradicional)
   - **3. Gerenciar perfis** (ver/deletar perfis salvos)

### 3. Métodos de Detecção

#### Busca Guiada (Recomendado)
- Pede para você se mover para posições específicas
- Mais preciso mas requer interação
- Ideal para primeira configuração

#### Busca Automática
- Escaneia automaticamente sem interação
- Mais rápido mas menos preciso
- Usa heurísticas e patterns conhecidos

#### Entrada Manual
- Permite inserir endereços conhecidos
- Útil se você já souber os endereços corretos
- Aceita formato hexadecimal (0x...) ou decimal

## Sistema de Perfis

### Como Funciona
- Cada versão do jogo é identificada por um hash MD5 único
- Endereços são salvos automaticamente após detecção bem-sucedida
- Na próxima execução, o sistema reutiliza perfis compatíveis

### Verificação Automática
- Perfis são verificados automaticamente
- Se não funcionarem mais, nova busca é solicitada
- Última verificação é registrada

### Gerenciamento
- Ver todos os perfis salvos
- Limpar perfis antigos
- Informações detalhadas (data criação, última verificação, etc.)

## Requisitos

### Sistema Operacional
- **Windows**: Suporte completo com memory scanning
- **Linux/WSL**: Apenas gerenciamento de perfis e entrada manual

### Dependências
- `psutil`: Para encontrar processos
- `ctypes`: Para acessar APIs do Windows (apenas no Windows)

### Jogo
- O processo do jogo deve estar rodando durante a detecção
- Padrão: procura por "PokeXGames" ou configurado em `config.json`

## Arquivos

### config/address_profiles.json
```json
{
  "profiles": {
    "hash_do_executavel": {
      "process_name": "PokeXGames",
      "addresses": {"x": 12345, "y": 12349, "z": 12353},
      "created_at": "2025-01-20T...",
      "last_verified": "2025-01-20T..."
    }
  }
}
```

### config/config.json
Endereços são salvos no formato:
```json
{
  "pointer_chains": {
    "x": {"base_offset": 12345, "offsets": []},
    "y": {"base_offset": 12349, "offsets": []},
    "z": {"base_offset": 12353, "offsets": []}
  }
}
```

## Solução de Problemas

### "Memory scanning não disponível"
- Você está no Linux/WSL
- Use a opção de entrada manual
- Configure endereços pelo Cheat Engine no Windows

### "Processo não encontrado"
- Certifique-se que o jogo está aberto
- Verifique o nome do processo em `config.json` (`module_name`)
- Execute como administrador se necessário

### "Endereços não são válidos"
- A versão do jogo pode ter mudado
- Tente nova detecção automática
- Use configuração manual como fallback

### "Perfil não funciona mais"
- Versão do jogo foi atualizada
- Sistema automaticamente solicita nova configuração
- Perfil antigo será substituído pelo novo

## Integração

O sistema se integra automaticamente com:
- Menu principal do bot
- Sistema de configuração existente
- Wizard de configuração inicial
- Health checks

## Logs

Informações de debug são registradas em:
- Arquivo de log principal
- Console durante execução
- Mensagens de status detalhadas