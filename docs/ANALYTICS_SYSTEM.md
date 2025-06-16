# Sistema de Analytics - PokeTibia Bot

## Visão Geral

O Sistema de Analytics coleta e analisa métricas de uso do bot de forma não-intrusiva, fornecendo insights sobre performance, padrões de uso e taxas de sucesso. Todas as coletas são feitas em background sem afetar a execução normal do bot.

## Métricas Coletadas

### 1. Métricas de Sessão
- **Duração**: Tempo total de uso do bot
- **Caminhos executados**: Lista e contagem de caminhos
- **Distância total**: Soma de todas as distâncias percorridas
- **Taxa de erros**: Proporção de execuções com falha
- **Eficiência de cache**: Taxa de cache hits vs misses

### 2. Métricas de Caminho
- **Execuções totais**: Quantas vezes cada caminho foi executado
- **Taxa de sucesso**: Percentual de execuções bem-sucedidas
- **Duração média**: Tempo médio de execução
- **Distância percorrida**: Total de tiles percorridos
- **Obstáculos encontrados**: Média de obstáculos por execução
- **Últimos erros**: Histórico dos 10 erros mais recentes

### 3. Métricas Globais
- **Total de sessões**: Número de vezes que o bot foi usado
- **Tempo total de uso**: Soma de todas as durações
- **Caminhos mais populares**: Ranking por frequência de uso
- **Horários de pico**: Distribuição de uso por hora do dia
- **Taxa de sucesso geral**: Performance global do sistema

## Dashboard de Analytics

### Acessar as Estatísticas
1. No menu principal, selecione `5. Analytics & Estatísticas 📊`
2. O sistema mostra um resumo visual das métricas principais

### Seções do Sistema

#### 📈 Métricas Globais
- Estatísticas gerais do sistema
- Performance acumulada
- Totais de uso

#### 🏆 Top 5 Caminhos
- Caminhos mais executados
- Taxa de sucesso individual
- Tempo médio de execução

#### 🕐 Sessões Recentes
- Últimas 3 sessões
- Duração e número de caminhos
- Contagem de erros

### Exportação de Dados

#### Formatos Disponíveis
1. **CSV**: Para análise em Excel/Google Sheets
2. **JSON**: Para processamento programático

#### Como Exportar
1. No Dashboard, escolha `1. Exportar dados`
2. Selecione o formato desejado
3. O arquivo será salvo no diretório do bot

## Estrutura de Dados

### Arquivos de Analytics
```
analytics/data/
├── sessions.json      # Histórico de sessões (últimas 100)
└── statistics.json    # Estatísticas agregadas de caminhos
```

### Formato sessions.json
```json
{
    "sessions": [
        {
            "session_id": "uuid",
            "start_time": "2024-01-15T10:00:00",
            "end_time": "2024-01-15T11:30:00",
            "duration": 5400.0,
            "paths_executed": ["path1.json", "path2.json"],
            "paths_count": 2,
            "total_distance": 1500.0,
            "total_actions": 300,
            "errors_count": 0,
            "cache_efficiency": 0.85
        }
    ]
}
```

### Formato statistics.json
```json
{
    "global_metrics": {
        "total_sessions": 50,
        "total_paths_executed": 250,
        "total_time_seconds": 180000,
        "success_rate": 0.92
    },
    "path_statistics": {
        "hause.json": {
            "total_executions": 45,
            "successful_executions": 43,
            "total_duration": 2700.0,
            "average_duration": 60.0,
            "success_rate": 0.956,
            "last_executed": "2024-01-15T11:25:00"
        }
    }
}
```

## Integração com Sistema

### Coleta Automática
- Analytics inicia automaticamente com o bot
- Cada execução de caminho é rastreada
- Erros são registrados com contexto
- Cache hits/misses são monitorados

### Sem Impacto na Performance
- Coleta assíncrona em background
- Dados salvos periodicamente
- Limite de histórico (100 sessões)
- Arquivos compactos em JSON

## Privacidade e Segurança

- **Dados locais**: Todos os dados ficam no seu computador
- **Sem telemetria**: Nenhum dado é enviado externamente
- **Sem informações sensíveis**: Apenas métricas de uso
- **Controle total**: Você pode deletar os dados a qualquer momento

## Casos de Uso

### 1. Identificar Caminhos Problemáticos
- Veja quais caminhos têm baixa taxa de sucesso
- Analise erros recorrentes
- Otimize rotas com muitos obstáculos

### 2. Monitorar Performance
- Acompanhe tempo médio de execução
- Identifique degradação de performance
- Verifique eficiência do cache

### 3. Padrões de Uso
- Descubra horários de pico
- Identifique caminhos mais importantes
- Planeje manutenção baseada em uso

### 4. Relatórios
- Exporte dados para análise externa
- Crie gráficos e visualizações
- Compartilhe estatísticas de uso

## Limitações

- Máximo de 100 sessões no histórico
- Últimos 10 erros por caminho
- Dados resetados se arquivos forem deletados
- Estatísticas calculadas localmente