#!/usr/bin/env python3
"""
Script para testar caminhos JSON offline
Permite simular e visualizar caminhos sem estar no jogo
"""
import sys
import os
import argparse
import json
from utils.ui_logger import info, success, error, warning, header, separator

# Adicionar diretórios ao path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'utils'))

# Variáveis globais para uso nas funções
SCRIPT_DIR = script_dir
PROJECT_ROOT = project_root

# Debug para Windows
if not os.path.exists(os.path.join(project_root, 'utils', 'offline_tester.py')):
    error(f"Não encontrado offline_tester.py em {os.path.join(project_root, 'utils')}")
    info(f"Diretório atual: {script_dir}")
    info(f"Arquivos em utils: {os.listdir(os.path.join(project_root, 'utils')) if os.path.exists(os.path.join(project_root, 'utils')) else 'Pasta não existe'}")
    sys.exit(1)

try:
    from utils.offline_tester import OfflinePathTester
except ImportError as e:
    # Tentar import direto
    sys.path.insert(0, os.path.join(project_root, 'utils'))
    from offline_tester import OfflinePathTester


def list_paths():
    """Lista todos os arquivos JSON de caminhos disponíveis"""
    paths_dir = os.path.join(project_root, 'paths')
    
    header("CAMINHOS DISPONÍVEIS")
    separator()
    
    if not os.path.exists(paths_dir):
        error(f"Pasta '{paths_dir}' não encontrada!")
        return
    
    json_files = [f for f in os.listdir(paths_dir) if f.endswith('.json')]
    
    if not json_files:
        error("Nenhum arquivo JSON encontrado!")
        return
    
    for i, file in enumerate(json_files, 1):
        path = os.path.join(paths_dir, file)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Suportar formato antigo (array) e novo (objeto com coordinates)
                if isinstance(data, list):
                    # Formato antigo - array direto
                    name = file.replace('.json', '')
                    coords = len(data)
                    loop = "Desconhecido"
                else:
                    # Formato novo - objeto
                    name = data.get('name', 'Sem nome')
                    coords = len(data.get('coordinates', []))
                    loop = "Loop" if data.get('loop', False) else "Linear"
                
                info(f"{i}. {file:20} - {name:30} ({coords} pontos, {loop})")
        except Exception as e:
            error(f"{i}. {file:20} - [Erro ao ler arquivo: {e}]")


def test_with_visualizer(json_file: str, mode: str = 'simulate', speed: float = 1.0, no_viz: bool = False, beautiful: bool = False):
    """Testa usando o visualizador offline"""
    tester = OfflinePathTester()
    
    # Se não tem extensão, adicionar .json
    if not json_file.endswith('.json'):
        json_file += '.json'
    
    # Se não tem caminho, procurar na pasta paths
    if not os.path.exists(json_file):
        json_file = os.path.join(PROJECT_ROOT, 'paths', json_file)
    
    if not tester.load_path(json_file):
        return
    
    if mode == 'simulate':
        tester.simulate_movement(speed=speed, show_visualization=not no_viz, beautiful=beautiful)
    elif mode == 'analyze':
        tester.analyze_path()
    elif mode == 'interactive':
        tester.interactive_mode()


def test_with_dryrun(json_file: str):
    """Testa usando o player em modo dry-run"""
    header("TESTE COM PLAYER EM MODO DRY-RUN")
    separator()
    
    try:
        # Importar apenas quando necessário
        from utils.direct_player import PathPlayer
    except ImportError as e:
        error(f"Erro ao importar PathPlayer: {e}")
        warning("Dica: Use o modo simulação/análise que não requer dependências do jogo")
        return
    
    # Se não tem extensão, adicionar .json
    if not json_file.endswith('.json'):
        json_file += '.json'
    
    # Se não tem caminho, procurar na pasta paths
    if not os.path.exists(json_file):
        json_file = os.path.join(PROJECT_ROOT, 'paths', json_file)
    
    if not os.path.exists(json_file):
        error(f"Arquivo não encontrado: {json_file}")
        return
    
    try:
        # Carregar dados do JSON
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Verificar formato do arquivo
        if isinstance(data, list):
            # Formato antigo - array direto
            coordinates = data
        else:
            # Formato novo - objeto com coordinates
            coordinates = data.get('coordinates', [])
        
        # Criar player em modo dry-run
        player = PathPlayer(
            path_data=coordinates,
            path_file=json_file,
            dry_run=True
        )
        
        # Executar
        player.start()
        
    except Exception as e:
        error(f"Erro ao executar: {e}")


def main():
    """Função principal"""
    parser = argparse.ArgumentParser(
        description='Testador offline de caminhos JSON para o Poke Bot',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s --list                           # Lista todos os caminhos disponíveis
  %(prog)s TC.json                          # Simula o caminho TC.json com visualização
  %(prog)s TC.json --analyze                # Analisa o caminho TC.json
  %(prog)s TC.json --interactive            # Modo interativo para TC.json
  %(prog)s TC.json --speed 2.0              # Simula 2x mais rápido
  %(prog)s TC.json --no-viz                 # Simula sem visualização ASCII
  %(prog)s TC.json --dryrun                 # Testa com o player em modo dry-run
        """
    )
    
    parser.add_argument('json_file', nargs='?', help='Arquivo JSON do caminho (ou nome sem extensão)')
    parser.add_argument('--list', action='store_true', help='Lista todos os caminhos disponíveis')
    parser.add_argument('--mode', choices=['simulate', 'analyze', 'interactive'], 
                       default='simulate', help='Modo de operação (padrão: simulate)')
    parser.add_argument('--speed', type=float, default=1.0, 
                       help='Velocidade da simulação (1.0 = normal, 2.0 = 2x mais rápido)')
    parser.add_argument('--no-viz', action='store_true', 
                       help='Desabilitar visualização ASCII')
    parser.add_argument('--beautiful', '-b', action='store_true',
                       help='Usar visualização bonita com cores e emojis')
    parser.add_argument('--dryrun', action='store_true',
                       help='Usar o player real em modo dry-run (sem enviar comandos)')
    
    args = parser.parse_args()
    
    # Se --list, mostrar lista e sair
    if args.list:
        list_paths()
        return
    
    # Se não especificou arquivo, mostrar ajuda
    if not args.json_file:
        parser.print_help()
        warning("Dica: Use --list para ver os caminhos disponíveis")
        return
    
    # Executar teste
    if args.dryrun:
        test_with_dryrun(args.json_file)
    else:
        test_with_visualizer(args.json_file, args.mode, args.speed, args.no_viz, args.beautiful)


if __name__ == "__main__":
    main()