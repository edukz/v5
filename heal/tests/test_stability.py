"""
Teste de Estabilidade do OCR
============================

Testa se as melhorias de estabilidade estão funcionando.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np
from heal.ocr_reader import OCRReader
import time

def create_test_images():
    """Cria imagens de teste com diferentes valores de HP."""
    images = []
    
    # Imagem 1: HP cheio
    img1 = np.ones((30, 120, 3), dtype=np.uint8) * 255
    cv2.putText(img1, "3075/3075", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    images.append(("HP Cheio", img1))
    
    # Imagem 2: HP levemente danificado
    img2 = np.ones((30, 120, 3), dtype=np.uint8) * 255
    cv2.putText(img2, "3014/3075", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    images.append(("HP Danificado", img2))
    
    # Imagem 3: Simulação de erro OCR (valor impossível)
    img3 = np.ones((30, 120, 3), dtype=np.uint8) * 255
    cv2.putText(img3, "3075/9516", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    images.append(("Erro OCR", img3))
    
    # Imagem 4: HP baixo
    img4 = np.ones((30, 120, 3), dtype=np.uint8) * 255
    cv2.putText(img4, "920/3075", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    images.append(("HP Baixo", img4))
    
    return images

def test_stability():
    """Testa estabilidade do OCR."""
    print("🧪 TESTE DE ESTABILIDADE DO OCR")
    print("=" * 40)
    
    # Criar OCR reader
    try:
        ocr = OCRReader()
        print("✅ OCR Reader criado")
    except Exception as e:
        print(f"❌ Erro ao criar OCR: {e}")
        return False
    
    # Criar imagens de teste
    test_images = create_test_images()
    
    print(f"\n🖼️ Testando {len(test_images)} imagens diferentes...")
    
    results = []
    
    # Testar cada imagem várias vezes para simular leituras consecutivas
    for name, image in test_images:
        print(f"\n📋 Testando: {name}")
        
        # Fazer múltiplas leituras da mesma imagem
        for i in range(3):
            try:
                result = ocr.read_hp_from_region(image, debug=False)
                
                if result:
                    current_hp, max_hp = result
                    percentage = ocr.calculate_hp_percentage(current_hp, max_hp)
                    print(f"   Leitura {i+1}: {current_hp}/{max_hp} ({percentage*100:.1f}%)")
                    results.append((name, i+1, result))
                else:
                    print(f"   Leitura {i+1}: ❌ Não detectado")
                
                # Pequeno delay entre leituras
                time.sleep(0.5)
                
            except Exception as e:
                print(f"   Leitura {i+1}: ❌ Erro: {e}")
    
    # Analisar resultados
    print(f"\n📊 ANÁLISE DOS RESULTADOS:")
    print("-" * 30)
    
    success_count = len([r for r in results if r[2] is not None])
    total_tests = len(test_images) * 3
    
    print(f"✅ Leituras bem-sucedidas: {success_count}/{total_tests}")
    
    # Verificar se rejeitou valores incorretos
    error_image_results = [r for r in results if "Erro OCR" in r[0] and r[2] is not None]
    if error_image_results:
        print("⚠️ PROBLEMA: OCR aceitou valores incorretos!")
        for result in error_image_results:
            print(f"   {result[0]} - Leitura {result[1]}: {result[2]}")
    else:
        print("✅ OCR rejeitou corretamente valores incorretos")
    
    # Verificar consistência nas leituras válidas
    valid_results = [r for r in results if "Erro OCR" not in r[0] and r[2] is not None]
    
    if valid_results:
        print(f"\n🔍 Verificando consistência em {len(valid_results)} leituras válidas...")
        
        # Agrupar por imagem
        by_image = {}
        for result in valid_results:
            image_name = result[0]
            if image_name not in by_image:
                by_image[image_name] = []
            by_image[image_name].append(result[2])
        
        consistent = True
        for image_name, readings in by_image.items():
            unique_readings = set(readings)
            if len(unique_readings) > 1:
                print(f"   ⚠️ {image_name}: Leituras inconsistentes - {unique_readings}")
                consistent = False
            else:
                print(f"   ✅ {image_name}: Leituras consistentes - {list(unique_readings)[0]}")
        
        if consistent:
            print("✅ Todas as leituras foram consistentes!")
        else:
            print("⚠️ Algumas leituras foram inconsistentes")
    
    print(f"\n{'='*40}")
    
    if success_count >= total_tests * 0.7:  # 70% de sucesso
        print("🎉 TESTE PASSOU!")
        print("💡 Sistema de estabilidade funcionando bem")
        return True
    else:
        print("❌ TESTE FALHOU!")
        print("💡 Sistema precisa de ajustes")
        return False

def main():
    """Executa teste de estabilidade."""
    success = test_stability()
    
    if not success:
        print("\n💡 DICAS PARA MELHORAR:")
        print("- Certifique-se que o Tesseract está instalado")
        print("- Verifique se a região HP está bem configurada")
        print("- Teste com diferentes resoluções de tela")
    
    print("\n" + "="*40)

if __name__ == "__main__":
    main()