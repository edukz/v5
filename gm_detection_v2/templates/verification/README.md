# Templates de Verificação GM

Este diretório contém templates de imagens para detectar setas/itens de verificação sumonados por GMs.

## Templates Suportados:

### 1. `arrow_verification.png`
- **Descrição**: Seta padrão de verificação GM
- **Uso**: Detecção da seta que o GM sumona para verificação
- **Formato**: PNG com fundo transparente (recomendado)

### 2. `gm_summon_arrow.png`
- **Descrição**: Seta específica sumonada por GM
- **Uso**: Variação da seta de verificação
- **Formato**: PNG

### 3. `item_verification.png`
- **Descrição**: Item de verificação (não-seta)
- **Uso**: Outros itens usados para verificação
- **Formato**: PNG

### 4. `special_marker.png`
- **Descrição**: Marcador especial de verificação
- **Uso**: Outros tipos de marcadores GM
- **Formato**: PNG

### 5. `verification_item.png`
- **Descrição**: Item genérico de verificação
- **Uso**: Backup para diferentes tipos de verificação
- **Formato**: PNG

## Como Adicionar Templates:

1. **Capture a imagem** da seta/item no jogo
2. **Edite a imagem** para remover fundo desnecessário
3. **Salve como PNG** com nome apropriado
4. **Teste a detecção** no menu GM Detection

## Configurações:

- **Threshold padrão**: 0.8 (80% de similaridade)
- **Pixel para SQM**: 32 pixels = 1 SQM (configurável)
- **Scan interval**: 1.0 segundo

## Exemplo de Configuração:

```json
{
  "verification_handler": {
    "enabled": true,
    "template_threshold": 0.8,
    "verification_wait_time": 3.0,
    "pixel_to_sqm_ratio": 32,
    "scan_interval": 1.0
  }
}
```

## Dicas:

- Use imagens pequenas e específicas (apenas a seta/item)
- Remova elementos de fundo que podem variar
- Teste com diferentes condições de iluminação
- Mantenha threshold entre 0.7-0.9 para melhor detecção