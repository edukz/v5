#!/usr/bin/env python3
"""
Script de migração automática do sistema de logging.
Migra todos os imports de logging_utils para unified_logging.
"""
import os
import re
import sys
from pathlib import Path

def migrate_logging_imports():
    """Migra automaticamente todos os imports de logging."""
    
    # Padrões a serem substituídos
    patterns = [
        (r'from utils\.logging_utils import (.+)', r'from utils.unified_logging import \1'),
        (r'from utils\.logging_factory import (.+)', r'from utils.unified_logging import \1'),
        (r'from utils\.ui_logger import (.+)', r'from utils.unified_logging import get_ui_logger'),
        (r'from utils\.log_manager import (.+)', r'from utils.unified_logging import get_logger'),
    ]
    
    # Encontrar todos os arquivos Python
    python_files = []
    for root, dirs, files in os.walk('.'):
        # Ignorar pastas específicas
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache']]
        
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    migrated_files = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # Aplicar substituições
            for pattern, replacement in patterns:
                content = re.sub(pattern, replacement, content)
            
            # Se houve mudanças, salvar arquivo
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                migrated_files.append(file_path)
                print(f"✅ Migrado: {file_path}")
        
        except Exception as e:
            print(f"❌ Erro em {file_path}: {e}")
    
    return migrated_files

def remove_deprecated_files():
    """Remove arquivos de logging deprecated após migração."""
    deprecated_files = [
        'utils/logging_utils.py',
        'utils/ui_logger.py', 
        'utils/log_manager.py'
    ]
    
    removed = []
    for file_path in deprecated_files:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                removed.append(file_path)
                print(f"🗑️ Removido: {file_path}")
            except Exception as e:
                print(f"❌ Erro ao remover {file_path}: {e}")
    
    return removed

def validate_migration():
    """Valida se a migração foi bem-sucedida."""
    print("\n🔍 Validando migração...")
    
    # Verificar se ainda há imports antigos
    os.system("grep -r 'from utils.logging_utils' --include='*.py' . || echo '✅ Nenhum import antigo encontrado'")
    
    # Testar sistema principal
    try:
        print("\n🧪 Testando sistema principal...")
        result = os.system("python3 utils/unified_logging.py > /dev/null 2>&1")
        if result == 0:
            print("✅ Sistema de logging funcionando")
        else:
            print("❌ Erro no sistema de logging")
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

if __name__ == "__main__":
    print("🔄 MIGRAÇÃO AUTOMÁTICA DO SISTEMA DE LOGGING")
    print("=" * 50)
    
    # Migrar imports
    migrated = migrate_logging_imports()
    print(f"\n📊 Total de arquivos migrados: {len(migrated)}")
    
    # Remover deprecated (com confirmação)
    if migrated:
        print("\n❓ Remover arquivos deprecated? (y/N): ", end="")
        response = input().strip().lower()
        if response == 'y':
            removed = remove_deprecated_files()
            print(f"📊 Total de arquivos removidos: {len(removed)}")
    
    # Validar
    validate_migration()
    
    print("\n🎉 Migração concluída!")