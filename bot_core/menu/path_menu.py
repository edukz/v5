"""
Menu de gerenciamento de caminhos.
Migrado do start_bot.py e integrado com PathController.
"""
from bot_core.menu.base_menu import BaseMenu
from bot_core.controllers.path_controller import PathController
from bot_core.ui.display import print_table, format_file_size, format_duration
from utils.unified_logging import get_ui_logger, get_logger
from utils.ui_logger import info, error, warning, success, separator


class PathMenu(BaseMenu):
    """Menu para gerenciar caminhos gravados."""
    
    def __init__(self):
        super().__init__("GERENCIAMENTO DE CAMINHOS")
        self.controller = PathController()
        self.logger = get_logger(__name__)
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📋 Listar Todos os Caminhos', self._list_paths)
        self.add_option('2', '🔍 Ver Detalhes do Caminho', self._view_details)
        self.add_option('3', '✏️ Renomear Caminho', self._rename_path)
        self.add_option('4', '📋 Duplicar Caminho', self._duplicate_path)
        self.add_option('5', '🗑️ Excluir Caminho', self._delete_path)
        self.add_option('6', '✅ Validar Caminho', self._validate_path)
        self.add_option('7', '📊 Estatísticas Gerais', self._show_statistics)
        self.add_option('8', '📤 Exportar Caminho', self._export_path)
        self.add_option('9', '📥 Importar Caminho', self._import_path)
        self.add_option('10', '✏️ Editor Visual', self._open_editor)
        self.add_option('11', '⚡ Otimizar Caminho', self._optimize_path)
        self.add_option('12', '📊 Analisar Performance', self._analyze_performance)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _list_paths(self):
        """Lista todos os caminhos com informações detalhadas."""
        self.logger.info("Listando caminhos gravados")
        info("\n📋 LISTA DE CAMINHOS GRAVADOS")
        separator("-", 60)
        
        paths = self.controller.list_paths()
        
        if not paths:
            info("\n❌ Nenhum caminho encontrado.")
            info("   Use a opção de gravação para criar caminhos.")
            self.logger.warning("Nenhum caminho encontrado")
            return
        
        # Preparar dados para tabela
        headers = ["#", "Nome", "Ações", "Tamanho", "Modificado"]
        rows = []
        
        for i, path_file in enumerate(paths, 1):
            details = self.controller.get_path_details(path_file)
            if details:
                rows.append([
                    str(i),
                    details['display_name'][:30] + "..." if len(details['display_name']) > 30 else details['display_name'],
                    f"{details['total_actions']} ({details['moves']}M/{details['clicks']}C/{details['waits']}W)",
                    f"{details['file_size_kb']} KB",
                    details['modified_str']
                ])
            else:
                rows.append([str(i), path_file, "ERRO", "?", "?"])
        
        print_table(headers, rows)
        
        info(f"\n📊 Total: {len(paths)} caminhos")
    
    def _view_details(self):
        """Visualiza detalhes completos de um caminho."""
        path_file = self._select_path("Ver detalhes de qual caminho?")
        if not path_file:
            return
        
        details = self.controller.get_path_details(path_file)
        if not details:
            info(f"\n❌ Não foi possível carregar detalhes de '{path_file}'")
            return
        
        info(f"\n🔍 DETALHES: {details['display_name']}")
        separator("=", 60)
        
        info(f"\n📄 Arquivo: {details['name']}")
        info(f"📊 Total de ações: {details['total_actions']}")
        info(f"   • Movimentos: {details['moves']}")
        info(f"   • Cliques: {details['clicks']}")
        info(f"   • Esperas: {details['waits']}")
        
        info(f"\n💾 Tamanho: {details['file_size_kb']} KB ({details['file_size_bytes']} bytes)")
        info(f"📅 Modificado: {details['modified_str']}")
        
        # Análise das primeiras e últimas ações
        data = details['data']
        if len(data) > 0:
            info(f"\n🔄 Primeira ação: {data[0].get('type', 'desconhecido')}")
            if len(data) > 1:
                info(f"🏁 Última ação: {data[-1].get('type', 'desconhecido')}")
        
        # Verificar validade
        valid, message, stats = self.controller.validate_path_file(path_file)
        info(f"\n✅ Validação: {message}")
        
        if stats and stats.get('warnings'):
            info("\n⚠️ Avisos:")
            for warning in stats['warnings'][:5]:  # Mostrar apenas os primeiros 5
                info(f"   • {warning}")
            if len(stats['warnings']) > 5:
                info(f"   ... e mais {len(stats['warnings']) - 5} avisos")
    
    def _rename_path(self):
        """Renomeia um caminho."""
        from utils.safe_input import SafeInput
        
        path_file = self._select_path("Renomear qual caminho?")
        if not path_file:
            return
        
        current_name = self.controller.get_path_details(path_file)
        if not current_name:
            info(f"\n❌ Caminho '{path_file}' não encontrado.")
            return
        
        info(f"\n✏️ RENOMEAR: {current_name['display_name']}")
        separator("-", 40)
        info(f"Nome atual: {current_name['display_name']}")
        
        # Usar SafeInput para validação
        new_name = SafeInput.get_path_name("\nNovo nome do caminho")
        
        if not new_name:
            info("\n❌ Operação cancelada.")
            return
        
        success, message = self.controller.rename_path(path_file, new_name)
        
        if success:
            success(f"\n✅ {message}")
            self.logger.info(f"Caminho renomeado: {path_file} -> {new_name}")
        else:
            error(f"\n❌ {message}")
            self.logger.error(f"Erro ao renomear caminho: {message}")
    
    def _duplicate_path(self):
        """Duplica um caminho."""
        path_file = self._select_path("Duplicar qual caminho?")
        if not path_file:
            return
        
        current_name = self.controller.get_path_details(path_file)
        if not current_name:
            info(f"\n❌ Caminho '{path_file}' não encontrado.")
            return
        
        info(f"\n📋 DUPLICAR: {current_name['display_name']}")
        separator("-", 40)
        
        from utils.safe_input import SafeInput
        
        suggested_name = f"{current_name['display_name']}_copia"
        info(f"Nome sugerido: {suggested_name}")
        
        # Usar SafeInput com default
        new_name = SafeInput.get_path_name("Nome da cópia")
        
        if new_name is None:  # Usuário cancelou
            info("\n❌ Operação cancelada.")
            return
        elif not new_name:  # Usuário pressionou ENTER (usar sugerido)
            new_name = suggested_name
        
        success, message = self.controller.duplicate_path(path_file, new_name)
        
        if success:
            success(f"\n✅ {message}")
            self.logger.info(f"Caminho duplicado: {path_file} -> {new_name}")
        else:
            error(f"\n❌ {message}")
            self.logger.error(f"Erro ao duplicar caminho: {message}")
    
    def _delete_path(self):
        """Exclui um caminho."""
        path_file = self._select_path("Excluir qual caminho?")
        if not path_file:
            return
        
        current_name = self.controller.get_path_details(path_file)
        if not current_name:
            info(f"\n❌ Caminho '{path_file}' não encontrado.")
            return
        
        info(f"\n🗑️ EXCLUIR: {current_name['display_name']}")
        separator("-", 40)
        
        if not self.confirm_action(f"Tem certeza que deseja excluir '{current_name['display_name']}'?"):
            info("\n❌ Operação cancelada.")
            return
        
        success, message = self.controller.delete_path(path_file)
        
        if success:
            success(f"\n✅ {message}")
            info("   💡 O arquivo foi movido para a pasta '.deleted' como backup.")
            self.logger.info(f"Caminho excluído: {path_file}")
        else:
            error(f"\n❌ {message}")
            self.logger.error(f"Erro ao excluir caminho: {message}")
    
    def _validate_path(self):
        """Valida um caminho."""
        path_file = self._select_path("Validar qual caminho?")
        if not path_file:
            return
        
        info(f"\n✅ VALIDANDO: {path_file}")
        separator("-", 40)
        
        valid, message, stats = self.controller.validate_path_file(path_file)
        
        info(f"\nResultado: {message}")
        
        if stats:
            info(f"\n📊 Estatísticas:")
            info(f"   • Total de ações: {stats['total_actions']}")
            info(f"   • Movimentos: {stats['move_actions']}")
            info(f"   • Cliques: {stats['click_actions']}")
            info(f"   • Esperas: {stats['wait_actions']}")
            
            if stats['unknown_actions'] > 0:
                info(f"   • Ações desconhecidas: {stats['unknown_actions']}")
            
            if stats['invalid_actions'] > 0:
                info(f"   • Ações inválidas: {stats['invalid_actions']}")
            
            if stats['warnings']:
                info(f"\n⚠️ Avisos ({len(stats['warnings'])} encontrados):")
                for warning in stats['warnings'][:10]:  # Mostrar apenas os primeiros 10
                    info(f"   • {warning}")
                if len(stats['warnings']) > 10:
                    info(f"   ... e mais {len(stats['warnings']) - 10} avisos")
    
    def _show_statistics(self):
        """Mostra estatísticas gerais dos caminhos."""
        info("\n📊 ESTATÍSTICAS GERAIS")
        separator("=", 50)
        
        stats = self.controller.get_path_statistics()
        
        if 'error' in stats:
            info(f"\n❌ Erro ao calcular estatísticas: {stats['error']}")
            return
        
        if stats['total_paths'] == 0:
            info("\n❌ Nenhum caminho encontrado.")
            return
        
        info(f"\n📁 Total de caminhos: {stats['total_paths']}")
        info(f"💾 Tamanho total: {format_file_size(stats['total_size_bytes'])}")
        info(f"🎬 Total de ações: {stats['total_actions']}")
        
        if stats['total_paths'] > 0:
            info(f"📊 Média de ações por caminho: {stats['avg_actions']:.1f}")
            info(f"📏 Tamanho médio: {stats['avg_size_kb']:.1f} KB")
        
        info(f"\n📈 Distribuição por tamanho:")
        info(f"   • Pequenos (< 50 ações): {stats['paths_by_size']['small']}")
        info(f"   • Médios (50-200 ações): {stats['paths_by_size']['medium']}")
        info(f"   • Grandes (> 200 ações): {stats['paths_by_size']['large']}")
        
        if stats['newest_path']:
            info(f"\n🆕 Mais recente: {stats['newest_path']}")
        if stats['oldest_path']:
            info(f"📅 Mais antigo: {stats['oldest_path']}")
        if stats['most_actions']:
            info(f"🔝 Mais ações: {stats['most_actions']}")
    
    def _export_path(self):
        """Exporta um caminho."""
        path_file = self._select_path("Exportar qual caminho?")
        if not path_file:
            return
        
        info(f"\n📤 EXPORTAR: {path_file}")
        separator("-", 40)
        
        try:
            export_dir = input("\nDigite o diretório de destino (ENTER para Desktop): ").strip()
        except (KeyboardInterrupt, EOFError):
            info("\n❌ Operação cancelada.")
            return
        
        if not export_dir:
            import os
            export_dir = os.path.join(os.path.expanduser("~"), "Desktop", "PokeTibia_Paths")
        
        success, message = self.controller.export_path(path_file, export_dir)
        
        if success:
            success(f"\n✅ {message}")
            self.logger.info(f"Caminho exportado: {path_file} -> {export_dir}")
        else:
            error(f"\n❌ {message}")
            self.logger.error(f"Erro ao exportar caminho: {message}")
    
    def _import_path(self):
        """Importa um caminho."""
        info("\n📥 IMPORTAR CAMINHO")
        separator("-", 40)
        
        try:
            source_file = input("\nDigite o caminho completo do arquivo: ").strip()
        except (KeyboardInterrupt, EOFError):
            info("\n❌ Operação cancelada.")
            return
        
        if not source_file:
            info("\n❌ Operação cancelada.")
            return
        
        try:
            new_name = input("Nome para o caminho (ENTER para usar nome original): ").strip()
        except (KeyboardInterrupt, EOFError):
            info("\n❌ Operação cancelada.")
            return
        if not new_name:
            new_name = None
        
        success, message = self.controller.import_path(source_file, new_name)
        
        if success:
            success(f"\n✅ {message}")
            self.logger.info(f"Caminho importado: {source_file} -> {new_name}")
        else:
            error(f"\n❌ {message}")
            self.logger.error(f"Erro ao importar caminho: {message}")
    
    def _select_path(self, prompt: str = "Escolha um caminho:") -> str:
        """
        Permite ao usuário selecionar um caminho da lista.
        
        Args:
            prompt: Mensagem para o usuário
            
        Returns:
            Nome do arquivo selecionado ou None se cancelado
        """
        paths = self.controller.list_paths()
        
        if not paths:
            info("\n❌ Nenhum caminho encontrado.")
            return None
        
        info(f"\n{prompt}")
        separator("-", 40)
        
        for i, path_file in enumerate(paths, 1):
            details = self.controller.get_path_details(path_file)
            display_name = details['display_name'] if details else path_file
            info(f"  [{i}] {display_name}")
        
        while True:
            try:
                try:
                    choice = input(f"\n➤ Escolha o número (1-{len(paths)}, 0 para cancelar): ").strip()
                except (KeyboardInterrupt, EOFError):
                    return None
                
                if choice == '0':
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(paths):
                    return paths[index]
                else:
                    error(f"❌ Número inválido!")
                    
            except ValueError:
                error(f"❌ Digite apenas números!")
            except (KeyboardInterrupt, EOFError):
                return None
    
    def _open_editor(self):
        """Abre o editor visual de caminhos"""
        from bot_core.menu.editor_menu import EditorMenu
        
        try:
            # Criar e executar o editor diretamente
            self.logger.info("Abrindo editor visual de caminhos")
            editor_menu = EditorMenu(self.controller)
            editor_menu.run()
        except Exception as e:
            error(f"\n❌ Erro ao abrir editor: {e}")
            self.logger.error(f"Erro ao abrir editor: {e}")
            self.pause_for_user("📌 Pressione Enter para continuar...")
    
    def _optimize_path(self):
        """Otimiza um caminho usando algoritmos avançados."""
        path_file = self._select_path("Otimizar qual caminho?")
        if not path_file:
            return
        
        try:
            from optimizer.path_optimizer import PathOptimizer
            
            info(f"\n⚡ OTIMIZANDO: {path_file}")
            separator("=", 60)
            
            optimizer = PathOptimizer()
            
            # Primeiro: analisar o caminho
            info("\n🔍 Analisando caminho...")
            analysis = optimizer.analyze_path(os.path.join("paths", path_file))
            
            if 'error' in analysis:
                error(f"\n❌ Erro na análise: {analysis['error']}")
                self.logger.error(f"Erro na análise de otimização: {analysis['error']}")
                return
            
            # Mostrar estatísticas originais
            original_stats = analysis['original_stats']
            info(f"\n📊 ESTATÍSTICAS ORIGINAIS:")
            info(f"   • Total de ações: {original_stats['total_actions']}")
            info(f"   • Movimentos: {original_stats['move_actions']}")
            info(f"   • Distância total: {original_stats.get('total_distance', 'N/A')}")
            info(f"   • Tempo estimado: {original_stats.get('estimated_time', 'N/A')}s")
            
            # Mostrar problemas encontrados
            if analysis['issues']:
                info(f"\n⚠️ PROBLEMAS DETECTADOS:")
                
                if 'redundant_points' in analysis['issues']:
                    redundant = analysis['issues']['redundant_points']
                    info(f"   • {redundant['count']} pontos redundantes")
                
                if 'loops' in analysis['issues']:
                    loops = analysis['issues']['loops']
                    info(f"   • {loops['count']} loops detectados")
                    info(f"   • {loops['total_wasted_steps']} passos desperdiçados")
                
                if 'waits' in analysis['issues']:
                    waits = analysis['issues']['waits']
                    if waits['issues']:
                        info(f"   • Problemas de timing: {len(waits['issues'])}")
            
            # Mostrar otimizações possíveis
            if analysis['optimizations']:
                info(f"\n✅ OTIMIZAÇÕES DISPONÍVEIS:")
                
                if 'shortcuts' in analysis['optimizations']:
                    shortcuts = analysis['optimizations']['shortcuts']
                    info(f"   • {shortcuts['count']} atalhos possíveis")
                    info(f"   • Economia potencial: {shortcuts['potential_savings']} passos")
                
                if 'smoothing' in analysis['optimizations']:
                    smoothing = analysis['optimizations']['smoothing']
                    if smoothing['can_smooth']:
                        info(f"   • Suavização possível: {smoothing['rough_sections']} seções")
            
            # Score de otimização
            score = analysis['optimization_score']
            info(f"\n📈 Score de otimização: {score:.1f}/10.0")
            
            if score < 5.0:
                info("💡 Este caminho tem muito potencial de melhoria!")
            elif score < 7.0:
                info("💡 Este caminho pode ser melhorado.")
            else:
                info("✅ Este caminho já está bem otimizado!")
            
            # Perguntar se quer aplicar otimizações
            if analysis['optimizations'] or analysis['issues']:
                if self.confirm_action("\nDeseja aplicar as otimizações?"):
                    info("\n⚡ Aplicando otimizações...")
                    
                    # Aplicar otimizações
                    optimized = optimizer.optimize_path(os.path.join("paths", path_file))
                    
                    if optimized and 'optimized_path' in optimized:
                        # Salvar versão otimizada
                        backup_name = path_file.replace('.json', '_backup.json')
                        optimized_name = path_file.replace('.json', '_otimizado.json')
                        
                        # Fazer backup do original
                        import shutil
                        shutil.copy(os.path.join("paths", path_file), 
                                  os.path.join("paths", backup_name))
                        
                        # Salvar versão otimizada
                        import json
                        with open(os.path.join("paths", optimized_name), 'w', encoding='utf-8') as f:
                            json.dump(optimized['optimized_path'], f, indent=2, ensure_ascii=False)
                        
                        # Mostrar resultados
                        new_stats = optimized['new_stats']
                        saved_actions = original_stats['total_actions'] - new_stats['total_actions']
                        saved_distance = original_stats.get('total_distance', 0) - new_stats.get('total_distance', 0)
                        
                        info(f"\n🎉 OTIMIZAÇÃO CONCLUÍDA!")
                        info(f"   ✅ Backup salvo como: {backup_name}")
                        info(f"   ✅ Versão otimizada: {optimized_name}")
                        info(f"   📊 Ações reduzidas: {saved_actions}")
                        if saved_distance > 0:
                            info(f"   📏 Distância reduzida: {saved_distance:.1f}")
                        
                        # Perguntar se quer substituir o original
                        if self.confirm_action("Substituir o arquivo original pela versão otimizada?"):
                            shutil.move(os.path.join("paths", optimized_name), 
                                      os.path.join("paths", path_file))
                            info(f"✅ Arquivo original substituído!")
                    else:
                        info("\n❌ Falha ao aplicar otimizações.")
                else:
                    info("\n❌ Otimização cancelada.")
            else:
                info("\n✅ Este caminho não precisa de otimizações!")
                
        except ImportError:
            error("\n❌ Sistema de otimização não disponível.")
            info("💡 Certifique-se de que o módulo 'optimizer' está instalado.")
            self.logger.warning("Módulo optimizer não encontrado")
        except Exception as e:
            error(f"\n❌ Erro durante otimização: {e}")
            self.logger.error(f"Erro durante otimização: {e}", exc_info=True)
    
    def _analyze_performance(self):
        """Analisa performance detalhada de um caminho."""
        path_file = self._select_path("Analisar performance de qual caminho?")
        if not path_file:
            return
        
        try:
            from optimizer.path_optimizer import PathOptimizer
            
            info(f"\n📊 ANÁLISE DE PERFORMANCE: {path_file}")
            separator("=", 60)
            
            optimizer = PathOptimizer()
            
            # Obter sugestões de otimização
            info("\n🔍 Gerando sugestões de otimização...")
            suggestions = optimizer.suggest_optimizations(os.path.join("paths", path_file))
            
            if 'error' in suggestions:
                error(f"\n❌ Erro na análise: {suggestions['error']}")
                self.logger.error(f"Erro na análise de performance: {suggestions['error']}")
                return
            
            # Mostrar sugestões por categoria
            if suggestions.get('suggestions'):
                for category, items in suggestions['suggestions'].items():
                    if items:
                        info(f"\n💡 {category.upper()}:")
                        for item in items[:5]:  # Mostrar top 5 de cada categoria
                            priority = item.get('priority', 'Médio')
                            impact = item.get('impact', 'Desconhecido')
                            description = item.get('description', 'Sem descrição')
                            
                            priority_emoji = {'Alto': '🔴', 'Médio': '🟡', 'Baixo': '🟢'}.get(priority, '⚪')
                            
                            info(f"   {priority_emoji} {description}")
                            if 'details' in item:
                                info(f"      Impacto: {impact}")
                                if 'savings' in item:
                                    info(f"      Economia: {item['savings']}")
            
            # Análise de padrões
            if suggestions.get('patterns'):
                info(f"\n🔍 PADRÕES DETECTADOS:")
                for pattern_name, pattern_data in suggestions['patterns'].items():
                    info(f"   • {pattern_name}: {pattern_data.get('description', 'N/A')}")
                    if 'frequency' in pattern_data:
                        info(f"     Frequência: {pattern_data['frequency']}")
            
            # Score geral
            overall_score = suggestions.get('overall_score', 0)
            info(f"\n📈 SCORE GERAL DE PERFORMANCE: {overall_score:.1f}/10.0")
            
            if overall_score >= 8.0:
                info("🌟 Excelente! Este caminho está muito bem otimizado.")
            elif overall_score >= 6.0:
                info("✅ Bom! Este caminho tem boa performance.")
            elif overall_score >= 4.0:
                info("⚠️ Regular. Este caminho pode ser melhorado.")
            else:
                info("❌ Ruim. Este caminho precisa de otimização urgente.")
            
            # Recomendações específicas
            if suggestions.get('recommendations'):
                info(f"\n🎯 RECOMENDAÇÕES PRIORITÁRIAS:")
                for i, rec in enumerate(suggestions['recommendations'][:3], 1):
                    info(f"   {i}. {rec.get('action', 'N/A')}")
                    if 'reason' in rec:
                        info(f"      Motivo: {rec['reason']}")
            
        except ImportError:
            error("\n❌ Sistema de análise não disponível.")
            info("💡 Certifique-se de que o módulo 'optimizer' está instalado.")
            self.logger.warning("Módulo optimizer não encontrado para análise")
        except Exception as e:
            error(f"\n❌ Erro durante análise: {e}")
            self.logger.error(f"Erro durante análise de performance: {e}", exc_info=True)