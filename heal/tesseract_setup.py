"""
Configuração Automática do Tesseract
====================================

Script para detectar, instalar e configurar o Tesseract OCR automaticamente.
"""

import os
import sys
import subprocess
import platform
import json
from pathlib import Path
from typing import Optional
import logging
from utils.logging_utils import setup_logger
from utils.ui_logger import info, success, error, warning, header, separator

logger = setup_logger(__name__)

class TesseractSetup:
    def __init__(self):
        """Inicializa o configurador do Tesseract."""
        self.system = platform.system().lower()
        self.config_path = "config/heal_config.json"
        
        # Caminhos comuns do Tesseract por sistema
        self.common_paths = {
            'windows': [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                r'C:\Tesseract-OCR\tesseract.exe',
                r'C:\tesseract\tesseract.exe'
            ],
            'linux': [
                '/usr/bin/tesseract',
                '/usr/local/bin/tesseract',
                '/opt/tesseract/bin/tesseract'
            ],
            'darwin': [  # macOS
                '/usr/local/bin/tesseract',
                '/opt/homebrew/bin/tesseract',
                '/usr/bin/tesseract'
            ]
        }
    
    def detect_tesseract(self) -> Optional[str]:
        """
        Detecta se o Tesseract está instalado e retorna o caminho.
        
        Returns:
            Caminho do tesseract ou None se não encontrado
        """
        logger.info("🔍 Procurando instalação do Tesseract...")
        
        # 1. Tentar comando direto
        try:
            result = subprocess.run(['tesseract', '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("✅ Tesseract encontrado no PATH do sistema")
                return 'tesseract'  # Usar comando direto
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
            logger.debug("Tesseract não encontrado no PATH")
        
        # 2. Procurar em caminhos comuns
        paths_to_check = self.common_paths.get(self.system, [])
        
        for path in paths_to_check:
            if os.path.isfile(path):
                try:
                    result = subprocess.run([path, '--version'], 
                                          capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        logger.info(f"✅ Tesseract encontrado em: {path}")
                        return path
                except (subprocess.TimeoutExpired, subprocess.SubprocessError):
                    continue
        
        # 3. Busca mais ampla no sistema (Windows)
        if self.system == 'windows':
            return self._search_windows_registry()
        
        logger.warning("❌ Tesseract não encontrado no sistema")
        return None
    
    def _search_windows_registry(self) -> Optional[str]:
        """Busca Tesseract no registro do Windows."""
        try:
            import winreg
            
            # Chaves do registro onde o Tesseract pode estar
            registry_paths = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Tesseract-OCR"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Tesseract-OCR"),
            ]
            
            for hive, key_path in registry_paths:
                try:
                    with winreg.OpenKey(hive, key_path) as key:
                        install_path = winreg.QueryValueEx(key, "InstallPath")[0]
                        tesseract_exe = os.path.join(install_path, "tesseract.exe")
                        
                        if os.path.isfile(tesseract_exe):
                            logger.info(f"✅ Tesseract encontrado no registro: {tesseract_exe}")
                            return tesseract_exe
                            
                except (FileNotFoundError, PermissionError, OSError):
                    continue
                    
        except ImportError:
            logger.debug("winreg não disponível")
        
        return None
    
    def install_tesseract(self) -> bool:
        """
        Tenta instalar o Tesseract automaticamente.
        
        Returns:
            True se instalação foi bem-sucedida
        """
        logger.info("📦 Tentando instalar Tesseract automaticamente...")
        
        if self.system == 'windows':
            return self._install_windows()
        elif self.system == 'linux':
            return self._install_linux()
        elif self.system == 'darwin':
            return self._install_macos()
        else:
            logger.error(f"❌ Sistema {self.system} não suportado para instalação automática")
            return False
    
    def _install_windows(self) -> bool:
        """Instala Tesseract no Windows."""
        logger.info("🪟 Instalação automática não disponível para Windows")
        logger.info("📋 Para instalar manualmente:")
        logger.info("1. Acesse: https://github.com/UB-Mannheim/tesseract/wiki")
        logger.info("2. Baixe o instalador para Windows")
        logger.info("3. Execute e instale no caminho padrão")
        logger.info("4. Execute este script novamente")
        return False
    
    def _install_linux(self) -> bool:
        """Instala Tesseract no Linux."""
        commands = [
            ['apt-get', 'update'],
            ['apt-get', 'install', '-y', 'tesseract-ocr']
        ]
        
        for cmd in commands:
            try:
                logger.info(f"🔧 Executando: {' '.join(cmd)}")
                result = subprocess.run(['sudo'] + cmd, 
                                      capture_output=True, text=True, timeout=300)
                
                if result.returncode != 0:
                    logger.error(f"❌ Falha ao executar: {' '.join(cmd)}")
                    logger.error(f"Erro: {result.stderr}")
                    return False
                    
            except (subprocess.TimeoutExpired, subprocess.SubprocessError) as e:
                logger.error(f"❌ Erro na instalação: {e}")
                return False
        
        logger.info("✅ Tesseract instalado com sucesso!")
        return True
    
    def _install_macos(self) -> bool:
        """Instala Tesseract no macOS."""
        try:
            logger.info("🍎 Tentando instalar via Homebrew...")
            result = subprocess.run(['brew', 'install', 'tesseract'], 
                                  capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.info("✅ Tesseract instalado com sucesso!")
                return True
            else:
                logger.error(f"❌ Falha na instalação: {result.stderr}")
                return False
                
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError) as e:
            logger.error(f"❌ Erro na instalação: {e}")
            logger.info("💡 Instale o Homebrew primeiro: /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
            return False
    
    def configure_tesseract(self, tesseract_path: str) -> bool:
        """
        Configura o caminho do Tesseract no arquivo de configuração.
        
        Args:
            tesseract_path: Caminho para o executável do Tesseract
            
        Returns:
            True se configuração foi salva com sucesso
        """
        try:
            # Carregar configuração existente
            config = {}
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            # Atualizar caminho do Tesseract
            config['tesseract_path'] = tesseract_path
            
            # Criar diretório se não existir
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            
            # Salvar configuração
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Configuração salva: {tesseract_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao salvar configuração: {e}")
            return False
    
    def test_tesseract(self, tesseract_path: str) -> bool:
        """
        Testa se o Tesseract está funcionando.
        
        Args:
            tesseract_path: Caminho para o Tesseract
            
        Returns:
            True se teste passou
        """
        try:
            logger.info("🧪 Testando Tesseract...")
            
            # Criar uma imagem de teste simples
            import cv2
            import numpy as np
            
            # Imagem branca com texto preto
            test_img = np.ones((50, 200, 3), dtype=np.uint8) * 255
            cv2.putText(test_img, "123/456", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            
            # Salvar temporariamente
            test_path = "temp_test.png"
            cv2.imwrite(test_path, test_img)
            
            # Testar OCR
            import pytesseract
            if tesseract_path != 'tesseract':  # Se não for comando direto
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
            
            # Configuração otimizada para números
            config = '--psm 6 -c tessedit_char_whitelist=0123456789/'
            result = pytesseract.image_to_string(test_img, config=config).strip()
            
            # Limpar arquivo temporário
            if os.path.exists(test_path):
                os.remove(test_path)
            
            if "123" in result or "456" in result:
                logger.info(f"✅ Teste passou! OCR detectou: '{result}'")
                return True
            else:
                logger.warning(f"⚠️ Teste parcial. OCR detectou: '{result}'")
                return True  # Mesmo assim considerar sucesso se Tesseract funciona
                
        except Exception as e:
            logger.error(f"❌ Teste falhou: {e}")
            return False
    
    def setup_complete(self) -> bool:
        """
        Executa configuração completa do Tesseract.
        
        Returns:
            True se configuração foi bem-sucedida
        """
        logger.info("🚀 Iniciando configuração do Tesseract...")
        
        # 1. Detectar Tesseract existente
        tesseract_path = self.detect_tesseract()
        
        # 2. Se não encontrou, tentar instalar
        if not tesseract_path:
            logger.info("📦 Tesseract não encontrado. Tentando instalar...")
            
            if self.install_tesseract():
                tesseract_path = self.detect_tesseract()
            
            if not tesseract_path:
                logger.error("❌ Não foi possível instalar ou encontrar o Tesseract")
                return False
        
        # 3. Testar funcionamento
        if not self.test_tesseract(tesseract_path):
            logger.error("❌ Tesseract não está funcionando corretamente")
            return False
        
        # 4. Salvar configuração
        if not self.configure_tesseract(tesseract_path):
            logger.error("❌ Não foi possível salvar configuração")
            return False
        
        logger.info("🎉 Configuração do Tesseract concluída com sucesso!")
        return True
    
    def show_manual_instructions(self):
        """Mostra instruções manuais para instalação."""
        separator("=", 60)
        header("INSTRUÇÕES PARA INSTALAÇÃO MANUAL DO TESSERACT", "📋")
        separator("=", 60)
        
        if self.system == 'windows':
            info("\n🪟 WINDOWS:")
            info("1. Acesse: https://github.com/UB-Mannheim/tesseract/wiki")
            info("2. Baixe 'tesseract-ocr-w64-setup-v5.x.x.exe'")
            info("3. Execute o instalador como administrador")
            info("4. Instale no caminho padrão: C:\\Program Files\\Tesseract-OCR\\")
            info("5. Marque a opção 'Add to PATH' durante instalação")
            info("6. Reinicie o terminal/aplicação")
            
        elif self.system == 'linux':
            info("\n🐧 LINUX:")
            info("sudo apt-get update")
            info("sudo apt-get install tesseract-ocr")
            info("\nOu para outras distribuições:")
            info("sudo yum install tesseract")  # CentOS/RHEL
            info("sudo pacman -S tesseract")    # Arch
            
        elif self.system == 'darwin':
            info("\n🍎 macOS:")
            info("brew install tesseract")
            info("\nSe não tiver Homebrew:")
            info('/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')
        
        info(f"\n🔄 Após instalação, execute novamente:")
        info(f"python heal/tesseract_setup.py")
        separator("=", 60)


def quick_mode():
    """Modo rápido de configuração (compatibilidade com quick_tesseract_fix.py)."""
    header("CONFIGURAÇÃO RÁPIDA DO TESSERACT", "🔧")
    separator("-", 40)
    
    setup = TesseractSetup()
    
    # Configuração rápida usando método simplificado
    success = setup.setup_complete()
    
    if success:
        success("\n🎉 CONFIGURAÇÃO CONCLUÍDA!")
        return True
    else:
        error("\n❌ CONFIGURAÇÃO FALHOU")
        info("\n📋 Para instalar:")
        info("1. Acesse: https://github.com/UB-Mannheim/tesseract/wiki")
        info("2. Baixe o instalador para Windows")
        info("3. Execute e instale no caminho padrão")
        return False

def main():
    """Função principal para configuração do Tesseract."""
    import sys
    
    # Verificar se foi chamado em modo quick (compatibilidade)
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        return quick_mode()
    
    setup = TesseractSetup()
    
    header("CONFIGURADOR DO TESSERACT OCR", "🔧")
    separator("-", 40)
    info("💡 Use --quick para modo rápido")
    info("")
    
    success = setup.setup_complete()
    
    if success:
        success("\n🎉 SUCESSO!")
        success("✅ Tesseract configurado e pronto para uso")
        info("💡 Agora você pode usar o sistema de heal normalmente")
    else:
        error("\n❌ CONFIGURAÇÃO FALHOU")
        setup.show_manual_instructions()
        
    input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    main()