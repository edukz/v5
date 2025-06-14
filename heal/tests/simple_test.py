"""
Teste Simples do Sistema de Heal
================================

Teste básico que não depende de captura de tela.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np
from heal.ocr_reader import OCRReader
import json

def create_test_image():
    """Cria uma imagem de teste com HP."""
    # Criar imagem com fundo branco
    img = np.ones((30, 120, 3), dtype=np.uint8) * 255
    
    # Adicionar texto HP
    cv2.putText(img, "4075/4075", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    
    return img

def test_ocr_basic():
    """Teste básico do OCR."""
    print("🧪 TESTE BÁSICO DO OCR")
    print("-" * 30)
    
    # 1. Verificar configuração
    try:
        with open("config/heal_config.json", "r") as f:
            config = json.load(f)
        
        hp_region = config.get("hp_region")
        if hp_region:
            print(f"✅ Região configurada: {hp_region}")
        else:
            print("⚠️ Região não configurada (normal para teste)")
            
    except Exception as e:
        print(f"⚠️ Config não encontrada: {e}")
    
    # 2. Criar OCR Reader
    try:
        print("\n🔧 Inicializando OCR...")
        ocr = OCRReader()
        print("✅ OCR Reader criado")
        
    except Exception as e:
        print(f"❌ Erro ao criar OCR: {e}")
        return False
    
    # 3. Testar com imagem criada
    try:
        print("\n🖼️ Criando imagem de teste...")
        test_image = create_test_image()
        print("✅ Imagem criada")
        
        print("\n🔍 Testando OCR...")
        result = ocr.read_hp_from_region(test_image, debug=True)
        
        if result:
            current_hp, max_hp = result
            percentage = ocr.calculate_hp_percentage(current_hp, max_hp)
            
            print(f"\n🎉 SUCESSO!")
            print(f"   HP Detectado: {current_hp}/{max_hp}")
            print(f"   Porcentagem: {percentage*100:.1f}%")
            
            # Verificar thresholds
            for threshold in [0.2, 0.3, 0.5]:
                needs_heal = ocr.should_heal(current_hp, max_hp, threshold)
                heal_status = "SIM" if needs_heal else "NÃO"
                print(f"   Heal necessário ({threshold*100:.0f}%): {heal_status}")
            
            return True
            
        else:
            print("\n❌ OCR não detectou HP")
            print("💡 Problemas possíveis:")
            print("   - Tesseract não instalado")
            print("   - Configuração incorreta")
            return False
            
    except Exception as e:
        print(f"\n❌ Erro no teste: {e}")
        
        error_str = str(e).lower()
        if "tesseract" in error_str:
            print("\n🔧 SOLUÇÃO:")
            print("1. Execute: python heal/quick_tesseract_fix.py")
            print("2. Ou baixe: https://github.com/UB-Mannheim/tesseract/wiki")
        
        return False

def main():
    """Executa teste."""
    print("🏥 TESTE DO SISTEMA DE HEAL")
    print("=" * 40)
    
    success = test_ocr_basic()
    
    print("\n" + "=" * 40)
    if success:
        print("✅ TESTE PASSOU!")
        print("💡 O OCR está funcionando corretamente.")
        print("💡 No Windows, você pode usar a captura de tela completa.")
    else:
        print("❌ TESTE FALHOU!")
        print("💡 Instale o Tesseract primeiro:")
        print("   python heal/quick_tesseract_fix.py")
    
    print("\n" + "=" * 40)

if __name__ == "__main__":
    main()