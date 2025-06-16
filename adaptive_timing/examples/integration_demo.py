#!/usr/bin/env python3
"""
Demonstração completa do Sistema de Timing Adaptativo
====================================================

Este script demonstra como usar o sistema de timing adaptativo
integrado com os sistemas de movimento e batalha do bot.

Funcionalidades demonstradas:
- Inicialização automática do sistema
- Integração com movimento
- Detecção de lag em tempo real
- Otimização automática de delays
- Métricas e analytics
"""

import time
import sys
import os
from typing import Dict, Any

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from adaptive_timing import (
    initialize_adaptive_timing,
    get_timing_engine,
    get_optimal_delay,
    record_action_result
)
from utils.unified_logging import get_logger


class AdaptiveTimingDemo:
    """Demonstração do sistema de timing adaptativo."""
    
    def __init__(self):
        self.logger = get_logger('AdaptiveTimingDemo')
        self.engine = None
        
    def initialize_system(self):
        """Inicializa o sistema de timing adaptativo."""
        self.logger.info("🚀 Inicializando Sistema de Timing Adaptativo...")
        
        try:
            # Inicializar com configuração automática do arquivo JSON
            self.engine = initialize_adaptive_timing()
            
            if self.engine:
                self.logger.info("✅ Sistema inicializado com sucesso!")
                self._show_system_status()
            else:
                self.logger.error("❌ Falha na inicialização do sistema")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro na inicialização: {e}")
            return False
        
        return True
    
    def _show_system_status(self):
        """Mostra status atual do sistema."""
        self.logger.info("\n📊 Status do Sistema:")
        self.logger.info(f"   Detectores ativos: {len(self.engine.detectors)}")
        self.logger.info(f"   Otimizador: {'✅' if self.engine.optimizer else '❌'}")
        self.logger.info(f"   Analytics: {'✅' if self.engine.analytics else '❌'}")
        self.logger.info(f"   Perfis carregados: {len(self.engine.timing_profiles)}")
    
    def demonstrate_basic_usage(self):
        """Demonstra uso básico do sistema."""
        self.logger.info("\n🎯 Demonstração de Uso Básico")
        
        # Obter delays otimizados para diferentes ações
        actions = ['movement', 'battle_attack', 'item_use', 'menu_navigation', 'skill_cast']
        
        for action in actions:
            delay = get_optimal_delay(action)
            self.logger.info(f"   {action}: {delay:.3f}s")
    
    def demonstrate_movement_integration(self):
        """Demonstra integração com sistema de movimento."""
        self.logger.info("\n🏃 Demonstração de Integração com Movimento")
        
        # Simular sequência de movimentos
        positions = [
            {'x': 100, 'y': 100},
            {'x': 101, 'y': 100},
            {'x': 102, 'y': 100},
            {'x': 102, 'y': 101},
            {'x': 102, 'y': 102}
        ]
        
        for i, pos in enumerate(positions):
            # Obter delay otimizado
            optimal_delay = get_optimal_delay('movement')
            
            self.logger.info(f"   Movimento {i+1}: para ({pos['x']}, {pos['y']}) - delay: {optimal_delay:.3f}s")
            
            # Simular movimento
            start_time = time.time()
            time.sleep(optimal_delay)
            actual_delay = time.time() - start_time
            
            # Simular sucesso/falha (90% de sucesso)
            import random
            success = random.random() > 0.1
            
            # Registrar resultado para aprendizado
            record_action_result('movement', optimal_delay, actual_delay, success)
            
            status = "✅ Sucesso" if success else "❌ Falha"
            self.logger.info(f"   Resultado: {status} (delay real: {actual_delay:.3f}s)")
    
    def demonstrate_battle_integration(self):
        """Demonstra integração com sistema de batalha."""
        self.logger.info("\n⚔️ Demonstração de Integração com Batalha")
        
        # Simular sequência de ataques
        attack_sequence = [
            'battle_attack',
            'skill_cast',
            'item_use',
            'battle_attack',
            'battle_attack'
        ]
        
        for i, action in enumerate(attack_sequence):
            # Obter delay otimizado
            optimal_delay = get_optimal_delay(action)
            
            self.logger.info(f"   Ação {i+1}: {action} - delay: {optimal_delay:.3f}s")
            
            # Simular ação
            start_time = time.time()
            time.sleep(optimal_delay * 0.1)  # Simular delay reduzido para demo
            actual_delay = time.time() - start_time
            
            # Simular sucesso/falha
            import random
            success = random.random() > 0.05  # 95% de sucesso para batalha
            
            # Registrar resultado
            record_action_result(action, optimal_delay, actual_delay, success)
            
            status = "✅ Sucesso" if success else "❌ Falha"
            self.logger.info(f"   Resultado: {status}")
    
    def demonstrate_lag_detection(self):
        """Demonstra detecção de lag."""
        self.logger.info("\n🌐 Demonstração de Detecção de Lag")
        
        if not self.engine:
            self.logger.warning("   Sistema não inicializado")
            return
        
        # Iniciar monitoramento
        self.engine.start_monitoring()
        self.logger.info("   Monitoramento iniciado...")
        
        # Aguardar algumas medições
        for i in range(5):
            time.sleep(1)
            
            if self.engine.current_lag_context:
                lag = self.engine.current_lag_context
                self.logger.info(
                    f"   Medição {i+1}: "
                    f"Rede={lag.network_lag:.0f}ms, "
                    f"Sistema={lag.system_lag:.0f}ms, "
                    f"Jogo={lag.game_lag:.0f}ms, "
                    f"Total={lag.total_lag:.0f}ms"
                )
            else:
                self.logger.info(f"   Medição {i+1}: Aguardando dados...")
        
        # Para monitoramento
        self.engine.stop_monitoring()
        self.logger.info("   Monitoramento parado")
    
    def show_performance_summary(self):
        """Mostra resumo de performance."""
        self.logger.info("\n📈 Resumo de Performance")
        
        if not self.engine:
            self.logger.warning("   Sistema não inicializado")
            return
        
        try:
            summary = self.engine.get_performance_summary()
            
            if 'error' in summary:
                self.logger.warning(f"   {summary['error']}")
                return
            
            self.logger.info(f"   Detectores ativos: {summary.get('detectors_active', 0)}")
            self.logger.info(f"   Lag atual: {summary.get('current_lag', 0):.0f}ms")
            self.logger.info(f"   Cache size: {summary.get('cache_size', 0)}")
            self.logger.info(f"   Medições: {summary.get('measurements_count', 0)}")
            self.logger.info(f"   Otimizador: {'✅' if summary.get('optimizer_active') else '❌'}")
            self.logger.info(f"   Monitoramento: {'✅' if summary.get('monitoring_active') else '❌'}")
            
        except Exception as e:
            self.logger.error(f"   Erro ao obter resumo: {e}")
    
    def show_timing_insights(self):
        """Mostra insights do sistema."""
        self.logger.info("\n💡 Insights do Sistema")
        
        if not self.engine:
            self.logger.warning("   Sistema não inicializado")
            return
        
        try:
            insights = self.engine.get_timing_insights()
            
            if insights:
                for insight in insights:
                    self.logger.info(f"   {insight}")
            else:
                self.logger.info("   Nenhum insight disponível no momento")
                
        except Exception as e:
            self.logger.error(f"   Erro ao obter insights: {e}")
    
    def cleanup(self):
        """Limpeza final do sistema."""
        self.logger.info("\n🧹 Finalizando Sistema...")
        
        if self.engine:
            try:
                self.engine.shutdown()
                self.logger.info("✅ Sistema finalizado com sucesso!")
            except Exception as e:
                self.logger.error(f"❌ Erro na finalização: {e}")
    
    def run_complete_demo(self):
        """Executa demonstração completa."""
        self.logger.info("=" * 60)
        self.logger.info("🎮 DEMONSTRAÇÃO COMPLETA - ADAPTIVE TIMING SYSTEM")
        self.logger.info("=" * 60)
        
        try:
            # Inicializar sistema
            if not self.initialize_system():
                return
            
            # Demonstrações
            self.demonstrate_basic_usage()
            self.demonstrate_movement_integration()
            self.demonstrate_battle_integration()
            self.demonstrate_lag_detection()
            
            # Estatísticas finais
            self.show_performance_summary()
            self.show_timing_insights()
            
        except KeyboardInterrupt:
            self.logger.info("\n⏹️ Demonstração interrompida pelo usuário")
        except Exception as e:
            self.logger.error(f"\n❌ Erro na demonstração: {e}")
        finally:
            self.cleanup()
        
        self.logger.info("\n✅ Demonstração concluída!")
        self.logger.info("=" * 60)


def main():
    """Função principal."""
    demo = AdaptiveTimingDemo()
    demo.run_complete_demo()


if __name__ == "__main__":
    main()