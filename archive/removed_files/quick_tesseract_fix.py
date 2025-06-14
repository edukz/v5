"""
Fix Rápido para Tesseract
========================

Script simples para configurar o Tesseract rapidamente.
"""

import os
import json
import subprocess
import platform

def find_tesseract():
    """Encontra o Tesseract no sistema."""
    print("🔍 Procurando Tesseract...")
    
    # Caminhos comuns no Windows
    common_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Tesseract-OCR\tesseract.exe',
    ]
    
    # Testar comando direto primeiro
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, timeout=5)
        if result.returncode == 0:
            print("✅ Tesseract encontrado no PATH")
            return 'tesseract'
    except:
        pass
    
    # Testar caminhos comuns
    for path in common_paths:
        if os.path.isfile(path):
            try:
                result = subprocess.run([path, '--version'], 
                                      capture_output=True, timeout=5)
                if result.returncode == 0:
                    print(f"✅ Tesseract encontrado: {path}")
                    return path
            except:
                continue
    
    return None

def configure_tesseract(tesseract_path):
    """Configura o Tesseract no arquivo de configuração."""
    config_path = "config/heal_config.json"
    
    try:
        # Carregar config existente
        config = {}
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
        
        # Atualizar caminho
        config['tesseract_path'] = tesseract_path
        
        # Salvar
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"✅ Configuração salva: {tesseract_path}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao salvar: {e}")
        return False

def test_ocr():
    """Testa o OCR rapidamente."""
    try:
        from heal.ocr_reader import OCRReader
        import numpy as np
        import cv2
        
        # Criar imagem de teste
        test_img = np.ones((30, 100, 3), dtype=np.uint8) * 255
        cv2.putText(test_img, "4075/4075", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        
        # Testar OCR
        ocr = OCRReader()
        result = ocr.read_hp_from_region(test_img, debug=True)
        
        if result:
            current, max_hp = result
            print(f"✅ Teste OCR passou: {current}/{max_hp}")
            return True
        else:
            print("❌ Teste OCR falhou")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def main():
    print("🔧 CONFIGURAÇÃO RÁPIDA DO TESSERACT")
    print("-" * 40)
    
    # 1. Encontrar Tesseract
    tesseract_path = find_tesseract()
    
    if not tesseract_path:
        print("\n❌ TESSERACT NÃO ENCONTRADO")
        print("\n📋 Para instalar:")
        print("1. Acesse: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Baixe o instalador para Windows")
        print("3. Execute e instale no caminho padrão")
        print("4. Execute este script novamente")
        input("\nPressione Enter para sair...")
        return
    
    # 2. Configurar
    if configure_tesseract(tesseract_path):
        print("\n🧪 Testando OCR...")
        
        # 3. Testar
        if test_ocr():
            print("\n🎉 SUCESSO!")
            print("✅ Tesseract configurado e funcionando")
            print("💡 Agora você pode usar o sistema de heal normalmente")
        else:
            print("\n⚠️ Tesseract configurado mas teste falhou")
            print("💡 Tente usar o sistema mesmo assim")
    
    input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    main()