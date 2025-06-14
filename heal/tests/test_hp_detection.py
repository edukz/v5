"""
Teste Rápido de Detecção de HP
==============================

Script para testar se o sistema está detectando HP corretamente.
"""

import sys
import os

# Adicionar o diretório raiz do projeto ao path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root_dir)

try:
    import cv2
    import numpy as np
    from heal.ocr_reader import OCRReader
    from heal.hp_region_selector import HPRegionSelector
    import json
except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    print("💡 Execute este teste a partir do diretório raiz do projeto:")
    print("   python heal/test_hp_detection.py")
    sys.exit(1)

def test_hp_detection():
    """Testa detecção de HP com a região configurada."""
    print("🧪 TESTE DE DETECÇÃO DE HP")
    print("-" * 40)
    
    # 1. Verificar configuração
    try:
        with open("config/heal_config.json", "r") as f:
            config = json.load(f)
        
        hp_region = config.get("hp_region")
        if not hp_region:
            print("❌ Região HP não configurada")
            return False
            
        print(f"✅ Região configurada: {hp_region}")
        x, y, w, h = hp_region
        
    except Exception as e:
        print(f"❌ Erro ao carregar configuração: {e}")
        return False
    
    # 2. Criar sistema de captura
    try:
        region_selector = HPRegionSelector()
        ocr_reader = OCRReader()
        
        print("\n🔄 Capturando região HP...")
        
        # Capturar região atual
        hp_image = region_selector.capture_hp_region()
        if hp_image is None:
            print("❌ Erro ao capturar região")
            return False
            
        print(f"✅ Região capturada: {hp_image.shape}")
        
    except Exception as e:
        print(f"❌ Erro na captura: {e}")
        return False
    
    # 3. Testar OCR
    try:
        print("\n🔍 Testando OCR...")
        
        # Testar com debug ativado
        hp_values = ocr_reader.read_hp_from_region(hp_image, debug=True)
        
        if hp_values:
            current_hp, max_hp = hp_values
            percentage = ocr_reader.calculate_hp_percentage(current_hp, max_hp)
            
            print(f"\n🎉 SUCESSO!")
            print(f"   HP Detectado: {current_hp}/{max_hp}")
            print(f"   Porcentagem: {percentage*100:.1f}%")
            
            # Verificar se precisa heal
            needs_heal = ocr_reader.should_heal(current_hp, max_hp, 0.3)
            heal_status = "SIM" if needs_heal else "NÃO"
            print(f"   Precisa heal (30%): {heal_status}")
            
            return True
            
        else:
            print("\n❌ OCR não conseguiu detectar HP")
            print("💡 Imagens de debug salvas em: heal/debug_images/")
            print("💡 Verifique:")
            print("   - Se o Tesseract está instalado")
            print("   - Se a região está correta")
            print("   - Se o HP está bem visível")
            return False
            
    except Exception as e:
        print(f"❌ Erro no OCR: {e}")
        
        # Verificar se é problema do Tesseract
        if "tesseract" in str(e).lower():
            print("\n🔧 SOLUÇÃO:")
            print("1. Execute: python heal/quick_tesseract_fix.py")
            print("2. Ou instale Tesseract manualmente")
            
        return False

def main():
    """Executa teste completo."""
    success = test_hp_detection()
    
    print("\n" + "=" * 40)
    if success:
        print("✅ TESTE PASSOU! Sistema de heal funcionando.")
        print("💡 Agora você pode:")
        print("   - Menu → 7 → 2 (Iniciar Monitoramento)")
        print("   - Usar o sistema durante cave hunting")
    else:
        print("❌ TESTE FALHOU! Verifique os problemas acima.")
        print("💡 Execute: python heal/quick_tesseract_fix.py")
    
    input("\nPressione Enter para sair...")

if __name__ == "__main__":
    main()