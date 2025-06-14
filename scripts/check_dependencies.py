"""
Verifica se todas as dependências do sistema de batalha estão instaladas
"""
import sys
from utils.ui_logger import info, success, error, warning, header, separator

header("=== Verificando Dependências do Sistema de Batalha ===")
separator()

dependencies = {
    'mss': 'mss',
    'cv2': 'opencv-python',
    'numpy': 'numpy'
}

missing = []

for module, package in dependencies.items():
    try:
        __import__(module)
        success(f"✓ {package} instalado")
    except ImportError:
        error(f"✗ {package} NÃO instalado")
        missing.append(package)

if missing:
    warning(f"\n⚠ Dependências faltando!")
    error(f"Execute: pip install {' '.join(missing)}")
    sys.exit(1)
else:
    success("\n✓ Todas as dependências estão instaladas!")
    info("O sistema de batalha está pronto para uso.")
    
    # Testar importação do módulo
    try:
        sys.path.append('.')
        from battle.battle_detector import PokemonDetector, BattleConfig
        success("✓ Módulo battle_detector importado com sucesso!")
    except Exception as e:
        error(f"✗ Erro ao importar módulo: {e}")