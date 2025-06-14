#!/usr/bin/env python3
"""
Teste apenas do sistema de hotkeys
Sem dependências de OpenCV/MSS
"""
import sys
import time
from pathlib import Path
from utils.ui_logger import info, success, error, warning, header, separator

# Adicionar path do projeto
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_hotkeys():
    """Teste isolado do sistema de hotkeys"""
    header("TESTE DO SISTEMA DE HOTKEYS")
    separator()
    
    try:
        from battle.hotkey_system import HotkeyManager
        success("Import do HotkeyManager bem-sucedido")
    except ImportError as e:
        error(f"Erro no import: {e}")
        return
    
    # Criar gerenciador
    manager = HotkeyManager()
    success("HotkeyManager criado")
    
    # Configurar hotkeys de teste
    attack_hotkeys = ['f1', 'f2', 'f3']
    support_hotkeys = ['space']
    
    manager.configure_attack_hotkeys(attack_hotkeys, timing=0.5)
    manager.configure_support_hotkeys(support_hotkeys, timing=1.0)
    manager.configure_timing(loop_delay=3.0)
    
    info("\nConfiguração:")
    info(manager.get_config_summary())
    
    warning("\nATENÇÃO:")
    warning("As teclas F1, F2, F3, SPACE serão pressionadas automaticamente!")
    warning("Certifique-se de que isso não causará problemas.\n")
    
    try:
        response = input("Iniciar teste de hotkeys? (s/n): ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        info("\nCancelado.")
        return
        
    if response != 's':
        info("Teste cancelado.")
        return
    
    header("\nIniciando hotkeys...")
    info("Sequência: F1 → F2 → F3 → SPACE (ciclos a cada 3s)")
    info("Pressione CTRL+C para parar.\n")
    
    try:
        # Iniciar sistema
        success_result = manager.start_battle()
        if not success_result:
            error("Falha ao iniciar sistema de hotkeys")
            return
            
        success("Sistema iniciado!")
        
        # Loop de monitoramento
        start_time = time.time()
        while manager.is_running():
            status = manager.get_status()
            elapsed = time.time() - start_time
            
            # Obter informações do executor
            executor_status = status.get('executor', {})
            cycles = executor_status.get('cycles_executed', 0)
            is_running = executor_status.get('running', False)
            
            print(f"\r⏱️ Tempo: {elapsed:.1f}s | Ciclos: {cycles} | Status: {'Ativo' if is_running else 'Parado'}", 
                  end='', flush=True)
            
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        info("\n\nParando sistema...")
    finally:
        manager.stop_battle()
        success("\nSistema parado!")


def test_configuration():
    """Teste de configuração sem executar hotkeys"""
    header("\nTESTE DE CONFIGURAÇÃO")
    separator()
    
    try:
        from battle.hotkey_system import (
            HotkeyManager, HotkeyConfig, HotkeySequence
        )
        success("Imports bem-sucedidos")
    except ImportError as e:
        error(f"Erro no import: {e}")
        return
    
    # Teste de configuração manual
    manager = HotkeyManager()
    
    # Diferentes configurações para teste
    configs = [
        {
            'name': 'PvP Básico',
            'attack': ['f1', 'f2', 'f3'],
            'support': ['space'],
            'timings': (0.2, 0.5, 1.0)
        },
        {
            'name': 'PvP Avançado', 
            'attack': ['f1', 'f2', 'f3', 'f4', 'f5'],
            'support': ['space', 'ctrl'],
            'timings': (0.15, 0.3, 0.8)
        },
        {
            'name': 'Treino',
            'attack': ['1', '2', '3'],
            'support': ['f'],
            'timings': (0.3, 0.7, 2.0)
        }
    ]
    
    for config in configs:
        info(f"\nConfiguração: {config['name']}")
        
        manager.configure_attack_hotkeys(config['attack'], config['timings'][0])
        manager.configure_support_hotkeys(config['support'], config['timings'][1])
        manager.configure_timing(loop_delay=config['timings'][2])
        
        info(f"   {manager.get_config_summary()}")
        
        # Testar criação de sequência
        sequence = manager.build_sequence()
        info(f"   Total de hotkeys: {len(sequence.hotkeys)}")
        
        # Calcular tempo total do ciclo
        total_time = sum(h.timing for h in sequence.hotkeys) + sequence.loop_delay
        info(f"   Tempo por ciclo: {total_time:.1f}s")
    
    success("\nTodos os testes de configuração passaram!")


if __name__ == "__main__":
    header("TESTE DO SISTEMA DE HOTKEYS")
    info("1. Teste de execução (pressiona teclas)")
    info("2. Teste de configuração (apenas verifica)")
    info("0. Sair")
    
    try:
        choice = input("\nEscolha: ").strip()
    except (KeyboardInterrupt, EOFError):
        choice = '0'
    
    if choice == '1':
        test_hotkeys()
    elif choice == '2':
        test_configuration()
    elif choice == '0':
        info("Saindo...")
    else:
        error("Opção inválida!")