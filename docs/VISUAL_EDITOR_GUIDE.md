# 📝 Guia do Editor Visual de Caminhos

## 🎯 Visão Geral

O Editor Visual de Caminhos é uma ferramenta interativa que permite modificar caminhos gravados sem precisar regravá-los completamente. Com ele você pode:

- ✏️ Adicionar, remover e mover pontos
- 🎨 Suavizar segmentos do caminho
- 🚀 Otimizar o caminho removendo pontos redundantes
- 📍 Adicionar checkpoints para melhor controle
- 👁️ Visualizar o caminho em ASCII
- ↩️ Desfazer/refazer alterações

## 🚀 Como Acessar

1. No menu principal, escolha **"Gerenciar Caminhos"**
2. Selecione a opção **"10. ✏️ Editor Visual"**
3. Escolha o caminho que deseja editar

## 📋 Opções do Editor

### 1. 📂 Abrir Caminho
Carrega um caminho existente para edição.

### 2. 💾 Salvar Alterações
Salva as modificações no arquivo original (cria backup automático).

### 3. 📄 Salvar Como
Salva as alterações em um novo arquivo.

### 4. 👁️ Visualizar Caminho
Mostra uma representação ASCII do caminho com:
- **S** = Início
- **E** = Fim
- **•** = Waypoint
- **→←↑↓** = Direção do movimento

### 5. ➕ Adicionar Ponto
Insere um novo ponto em uma posição específica.

### 6. ➖ Remover Ponto
Remove um ponto selecionado do caminho.

### 7. 📍 Mover Ponto
Altera as coordenadas de um ponto existente.

### 8. 🎨 Suavizar Segmento
Aplica suavização entre dois pontos para criar curvas mais naturais.

### 9. 🚀 Otimizar Caminho
Remove pontos redundantes que estão em linha reta.

### 10. 📍 Adicionar Checkpoint
Marca pontos importantes no caminho.

### 11. ↩️ Desfazer
Desfaz a última alteração.

### 12. ↪️ Refazer
Refaz uma alteração desfeita.

## 🎯 Exemplos de Uso

### Corrigir um Desvio

1. Abra o caminho no editor
2. Visualize para identificar o problema
3. Use "Mover Ponto" para ajustar a posição
4. Salve as alterações

### Simplificar um Caminho

1. Abra o caminho no editor
2. Use "Otimizar Caminho" para remover pontos desnecessários
3. Visualize o resultado
4. Salve se estiver satisfeito

### Adicionar uma Parada

1. Abra o caminho no editor
2. Use "Adicionar Ponto" na posição desejada
3. Adicione uma ação de "wait" se necessário
4. Marque como checkpoint se for importante
5. Salve as alterações

## 💡 Dicas

- **Sempre visualize** antes e depois das alterações
- O editor cria **backups automáticos** ao salvar
- Use **checkpoints** para marcar locais importantes
- A **otimização** é útil para caminhos muito longos
- **Suavização** cria movimentos mais naturais

## ⚠️ Avisos

- Alterações drásticas podem tornar o caminho inválido
- Sempre teste o caminho após edições significativas
- Mantenha os backups dos caminhos importantes

## 🔧 Recursos Técnicos

### PathEditor (`editor/path_editor.py`)
- Gerencia operações de edição
- Sistema de undo/redo
- Validação de alterações
- Backup automático

### PathVisualizer (`editor/path_visualizer.py`)
- Renderização ASCII
- Cálculo de escala automático
- Visualização de segmentos
- Indicadores direcionais

### EditorMenu (`bot_core/menu/editor_menu.py`)
- Interface interativa
- Integração com PathController
- Validação de entrada
- Feedback visual

## 📊 Algoritmos Implementados

### Suavização de Bézier
```python
# Cria curvas suaves entre pontos
P(t) = (1-t)²P₀ + 2(1-t)tP₁ + t²P₂
```

### Detecção de Redundância
```python
# Remove pontos colineares
angle = atan2(y2-y1, x2-x1) - atan2(y1-y0, x1-x0)
if abs(angle) < threshold: remove_point
```

### Otimização de Douglas-Peucker
```python
# Simplifica caminhos mantendo a forma
if perpendicular_distance < epsilon:
    remove_intermediate_points
```

## 🚀 Próximos Passos

Funcionalidades planejadas:
- 🎮 Controle de velocidade por segmento
- 🔀 Waypoints condicionais
- 📐 Ferramentas de medição
- 🎨 Temas de visualização
- 📱 Interface gráfica futura