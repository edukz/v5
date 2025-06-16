#!/usr/bin/env python3
"""
Health Check automático para PokeTibia Bot v4.0
Valida integridade do sistema após mudanças.
"""
import os
import sys
import subprocess
import json
from pathlib import Path

class HealthChecker:
    def __init__(self):
        self.results = {
            'logging': {'status': '❓', 'details': []},
            'imports': {'status': '❓', 'details': []},
            'config': {'status': '❓', 'details': []},
            'core_functions': {'status': '❓', 'details': []},
            'dependencies': {'status': '❓', 'details': []},
        }
    
    def check_logging_system(self):
        """Verifica integridade do sistema de logging."""
        print("🔍 Verificando sistema de logging...")
        
        try:
            # Testar import
            sys.path.insert(0, '.')
            from utils.unified_logging import get_logger, get_ui_logger
            
            # Testar criação de loggers
            logger = get_logger('test')
            ui_logger = get_ui_logger('test')
            
            self.results['logging']['status'] = '✅'
            self.results['logging']['details'] = ['Sistema unificado funcionando']
            
        except Exception as e:
            self.results['logging']['status'] = '❌'
            self.results['logging']['details'] = [f'Erro: {e}']
    
    def check_imports(self):
        """Verifica se ainda há imports deprecated."""
        print("🔍 Verificando imports deprecated...")
        
        try:
            # Buscar imports antigos
            result = subprocess.run(
                ["grep", "-r", "from utils.logging_utils", "--include=*.py", "."],
                capture_output=True, text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                files_with_old_imports = result.stdout.strip().split('\n')
                self.results['imports']['status'] = '⚠️'
                self.results['imports']['details'] = [
                    f'{len(files_with_old_imports)} arquivos com imports antigos'
                ]
            else:
                self.results['imports']['status'] = '✅'
                self.results['imports']['details'] = ['Nenhum import deprecated encontrado']
                
        except Exception as e:
            self.results['imports']['status'] = '❌'
            self.results['imports']['details'] = [f'Erro: {e}']
    
    def check_config_integrity(self):
        """Verifica integridade das configurações."""
        print("🔍 Verificando configurações...")
        
        try:
            config_path = Path('config/config.json')
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                
                # Verificar seções críticas
                critical_sections = ['stairs', 'movement', 'playback']
                missing = [s for s in critical_sections if s not in config]
                
                if missing:
                    self.results['config']['status'] = '⚠️'
                    self.results['config']['details'] = [f'Seções ausentes: {missing}']
                else:
                    self.results['config']['status'] = '✅'
                    self.results['config']['details'] = ['Configuração completa']
            else:
                self.results['config']['status'] = '❌'
                self.results['config']['details'] = ['config.json não encontrado']
                
        except Exception as e:
            self.results['config']['status'] = '❌'
            self.results['config']['details'] = [f'Erro: {e}']
    
    def check_core_functions(self):
        """Verifica funcionalidades principais."""
        print("🔍 Verificando funcionalidades principais...")
        
        tests = [
            ('direct_player.py --dry-run', 'paths/exemplo_escadas.json'),
            ('unified_logging.py', None),
        ]
        
        working = 0
        total = len(tests)
        details = []
        
        for script, args in tests:
            try:
                cmd = ['python3', f'utils/{script}']
                if args:
                    cmd.append(args)
                
                result = subprocess.run(
                    cmd, 
                    capture_output=True, 
                    text=True, 
                    timeout=10
                )
                
                if result.returncode == 0:
                    working += 1
                    details.append(f'✅ {script}')
                else:
                    details.append(f'❌ {script}: {result.stderr[:100]}')
                    
            except subprocess.TimeoutExpired:
                details.append(f'⏱️ {script}: timeout')
            except Exception as e:
                details.append(f'❌ {script}: {e}')
        
        if working == total:
            self.results['core_functions']['status'] = '✅'
        elif working > 0:
            self.results['core_functions']['status'] = '⚠️'
        else:
            self.results['core_functions']['status'] = '❌'
        
        self.results['core_functions']['details'] = details
    
    def check_dependencies(self):
        """Verifica dependências críticas."""
        print("🔍 Verificando dependências...")
        
        critical_deps = ['psutil', 'keyboard']  # pyautogui removido por problemas no Linux
        optional_deps = ['pyautogui']
        missing = []
        working = []
        optional_missing = []
        
        for dep in critical_deps:
            try:
                __import__(dep)
                working.append(dep)
            except ImportError:
                missing.append(dep)
        
        for dep in optional_deps:
            try:
                __import__(dep)
                working.append(dep)
            except (ImportError, Exception):  # Captura erros de X11 também
                optional_missing.append(dep)
        
        if missing:
            self.results['dependencies']['status'] = '❌'
            self.results['dependencies']['details'] = [f'Faltando: {missing}']
        elif optional_missing:
            self.results['dependencies']['status'] = '⚠️'
            self.results['dependencies']['details'] = [
                f'{len(working)} dependências OK',
                f'Opcionais indisponíveis: {optional_missing} (normal em Linux/WSL)'
            ]
        else:
            self.results['dependencies']['status'] = '✅'
            self.results['dependencies']['details'] = [f'Todas as {len(working)} dependências OK']
    
    def run_all_checks(self):
        """Executa todos os checks."""
        print("🏥 HEALTH CHECK - PokeTibia Bot v4.0")
        print("=" * 50)
        
        self.check_logging_system()
        self.check_imports()
        self.check_config_integrity()
        self.check_core_functions()
        self.check_dependencies()
        
        return self.results
    
    def print_report(self):
        """Exibe relatório dos resultados."""
        print("\n📊 RELATÓRIO DE SAÚDE DO SISTEMA")
        print("=" * 50)
        
        overall_status = '✅'
        
        for category, result in self.results.items():
            status = result['status']
            details = result['details']
            
            print(f"\n{status} {category.upper().replace('_', ' ')}")
            for detail in details:
                print(f"   {detail}")
            
            if status == '❌':
                overall_status = '❌'
            elif status == '⚠️' and overall_status == '✅':
                overall_status = '⚠️'
        
        print(f"\n🎯 STATUS GERAL: {overall_status}")
        
        if overall_status == '✅':
            print("🎉 Sistema funcionando perfeitamente!")
        elif overall_status == '⚠️':
            print("⚠️ Sistema funcionando com avisos menores")
        else:
            print("🚨 Sistema com problemas críticos")
        
        return overall_status

if __name__ == "__main__":
    checker = HealthChecker()
    checker.run_all_checks()
    status = checker.print_report()
    
    # Exit code baseado no status
    sys.exit(0 if status == '✅' else 1)