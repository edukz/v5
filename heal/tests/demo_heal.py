"""
Demonstração do Sistema de Heal
===============================

Script de demonstração que mostra como usar o sistema de heal.
"""

import time
import threading
from heal.heal_system import HealSystem
from heal.heal_tester import HealTester
from bot_core.controllers.heal_controller import HealController

def demo_basic_usage():
    """Demonstra uso básico do sistema."""
    print("=== DEMO: Uso Básico do Sistema de Heal ===\n")
    
    # 1. Criar sistema de heal
    print("1. Criando sistema de heal...")
    heal_system = HealSystem()
    print("   ✅ Sistema criado")
    
    # 2. Verificar se região está configurada
    print("\n2. Verificando configuração...")
    region = heal_system.region_selector.get_hp_region()
    if region:
        print(f"   ✅ Região HP configurada: {region}")
    else:
        print("   ❌ Região HP não configurada")
        print("   💡 Use heal_system.configure_region() para configurar")
    
    # 3. Configurar callbacks
    print("\n3. Configurando callbacks...")
    
    def on_heal_start(current_hp, max_hp):
        print(f"   🚨 HEAL INICIADO - HP: {current_hp}/{max_hp}")
    
    def on_heal_complete():
        print("   ✅ HEAL COMPLETADO")
    
    def on_error(error):
        print(f"   ❌ ERRO: {error}")
    
    heal_system.set_callbacks(on_heal_start, on_heal_complete, on_error)
    print("   ✅ Callbacks configurados")
    
    # 4. Mostrar status
    print("\n4. Status do sistema:")
    status = heal_system.get_status()
    for key, value in status.items():
        print(f"   {key}: {value}")
    
    # 5. Atualizar configurações
    print("\n5. Atualizando configurações...")
    heal_system.update_settings(
        heal_threshold=0.4,  # 40%
        check_interval=1.5,  # 1.5 segundos
        heal_cooldown=3.0    # 3 segundos
    )
    print("   ✅ Configurações atualizadas")
    
    print("\n=== FIM DO DEMO BÁSICO ===\n")

def demo_controller_usage():
    """Demonstra uso do controlador."""
    print("=== DEMO: Uso do Controlador de Heal ===\n")
    
    # 1. Criar controlador
    print("1. Criando controlador...")
    controller = HealController()
    print("   ✅ Controlador criado")
    
    # 2. Verificar status
    print("\n2. Status do controlador:")
    status = controller.get_heal_status()
    for key, value in status.items():
        print(f"   {key}: {value}")
    
    # 3. Verificar HP atual (se região configurada)
    print("\n3. Verificando HP atual...")
    try:
        hp_data = controller.get_current_hp()
        if hp_data:
            current_hp, max_hp = hp_data
            print(f"   ✅ HP: {current_hp}/{max_hp}")
            
            # Verificar se precisa heal
            is_needed = controller.is_heal_needed()
            if is_needed is not None:
                print(f"   Heal necessário: {'Sim' if is_needed else 'Não'}")
        else:
            print("   ❌ HP não detectado")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # 4. Atualizar configurações
    print("\n4. Atualizando configurações do controlador...")
    success = controller.update_heal_settings(heal_threshold=0.35)
    print(f"   {'✅' if success else '❌'} Atualização: {success}")
    
    print("\n=== FIM DO DEMO CONTROLADOR ===\n")

def demo_integration_example():
    """Demonstra integração com sistema de batalha."""
    print("=== DEMO: Integração com Sistema de Batalha ===\n")
    
    # Simular sistema de batalha
    class MockBattleSystem:
        def __init__(self):
            self.is_paused = False
            
        def pause_battle(self):
            self.is_paused = True
            print("   🔄 Sistema de batalha PAUSADO para heal")
            
        def resume_battle(self):
            self.is_paused = False
            print("   ▶️ Sistema de batalha RETOMADO após heal")
    
    # 1. Criar sistemas
    print("1. Criando sistemas...")
    battle_system = MockBattleSystem()
    controller = HealController(battle_system)
    print("   ✅ Sistemas criados e integrados")
    
    # 2. Simular heal
    print("\n2. Simulando processo de heal...")
    
    def simulate_heal():
        time.sleep(1)
        controller.on_heal_start(25, 100)  # HP baixo
        time.sleep(2)
        controller.on_heal_complete()
    
    # Executar simulação
    heal_thread = threading.Thread(target=simulate_heal)
    heal_thread.start()
    heal_thread.join()
    
    print("\n   ✅ Simulação completada")
    print(f"   Estado da batalha: {'Pausado' if battle_system.is_paused else 'Ativo'}")
    
    print("\n=== FIM DO DEMO INTEGRAÇÃO ===\n")

def demo_tester():
    """Demonstra uso do testador."""
    print("=== DEMO: Sistema de Teste ===\n")
    
    print("O testador oferece interface gráfica completa para:")
    print("• ⚙️ Configurar região HP")
    print("• 🔍 Testar OCR")
    print("• 💊 Forçar heal")
    print("• 📊 Monitorar sistema")
    print("• 🧪 Executar testes")
    
    print("\nPara usar o testador:")
    print("```python")
    print("from heal.heal_tester import HealTester")
    print("tester = HealTester()")
    print("tester.run()")
    print("```")
    
    print("\nOu execute diretamente:")
    print("python heal/heal_tester.py")
    
    print("\n=== FIM DO DEMO TESTADOR ===\n")

def main():
    """Executa todas as demonstrações."""
    print("🏥 SISTEMA DE HEAL - DEMONSTRAÇÃO COMPLETA")
    print("=" * 50)
    
    try:
        demo_basic_usage()
        time.sleep(1)
        
        demo_controller_usage()
        time.sleep(1)
        
        demo_integration_example()
        time.sleep(1)
        
        demo_tester()
        
        print("✅ TODAS AS DEMONSTRAÇÕES CONCLUÍDAS!")
        print("\n💡 PRÓXIMOS PASSOS:")
        print("1. Configure a região HP usando o menu do bot")
        print("2. Teste o OCR com diferentes condições de HP")
        print("3. Ajuste o threshold conforme necessário")
        print("4. Integre ao seu sistema de batalha")
        print("5. Inicie o monitoramento durante o cave hunting")
        
    except Exception as e:
        print(f"❌ Erro na demonstração: {e}")

if __name__ == "__main__":
    main()