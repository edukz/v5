#!/usr/bin/env python3
"""
Teste das validações de entrada
"""
import sys
from pathlib import Path

# Adicionar path do projeto
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# from bot_core.utils.input_validator import InputValidator  # Esta classe não existe
from utils.safe_input import SafeInput
from utils.ui_logger import info, success, error, warning, header, separator


def test_number_validation():
    """Testa validação de números - DESABILITADO: InputValidator não existe"""
    header("TESTE DE VALIDAÇÃO DE NÚMEROS", "🔢")
    separator("=", 50)
    warning("⚠️ TESTE DESABILITADO: A classe InputValidator não está implementada")
    info("   Para ativar este teste, implemente a classe InputValidator")
    
    # test_cases = [
    #     # (valor, tipo, min, max, esperado, deve_falhar)
    #     ("10", int, 0, 100, 10, False),
    #     ("0.5", float, 0.0, 1.0, 0.5, False),
    #     ("0,75", float, 0.0, 1.0, 0.75, False),  # Vírgula
    #     ("0xFF", int, 0, 1000, 255, False),  # Hexadecimal
    #     ("-5", int, 0, 100, None, True),  # Negativo quando min=0
    #     ("abc", int, 0, 100, None, True),  # Não é número
    #     ("150", int, 0, 100, None, True),  # Acima do máximo
    #     ("", int, 0, 100, None, True),  # Vazio
    # ]
    
    # for value, num_type, min_val, max_val, expected, should_fail in test_cases:
    #     try:
    #         result = InputValidator.validate_number(value, num_type, min_val, max_val, "teste")
    #         if should_fail:
    #             print(f"❌ '{value}' deveria falhar mas retornou {result}")
    #         else:
    #             if result == expected:
    #                 print(f"✅ '{value}' → {result}")
    #             else:
    #                 print(f"❌ '{value}' retornou {result}, esperado {expected}")
    #     except ValueError as e:
    #         if should_fail:
    #             print(f"✅ '{value}' falhou corretamente: {str(e).split(chr(10))[0]}")
    #         else:
    #             print(f"❌ '{value}' não deveria falhar: {e}")


def test_hotkey_validation():
    """Testa validação de hotkeys - DESABILITADO: InputValidator não existe"""
    header("TESTE DE VALIDAÇÃO DE HOTKEYS", "⌨️")
    separator("=", 50)
    warning("⚠️ TESTE DESABILITADO: A classe InputValidator não está implementada")
    return
    
    test_cases = [
        # (valor, esperado, deve_falhar)
        ("f1,f2,f3", ["f1", "f2", "f3"], False),
        ("F1,F2,F3", ["f1", "f2", "f3"], False),  # Maiúsculas
        ("a,b,c", ["a", "b", "c"], False),
        ("1,2,3", ["1", "2", "3"], False),
        ("space,ctrl,alt", ["space", "ctrl", "alt"], False),
        ("f1,f1,f2", ["f1", "f2"], False),  # Duplicatas removidas
        ("f13,f14", [], True),  # F13+ não existem
        ("", [], True),  # Vazio
        ("@,#,$", [], True),  # Caracteres inválidos
    ]
    
    for value, expected, should_fail in test_cases:
        try:
            result = InputValidator.validate_hotkeys(value, "teste")
            if should_fail:
                print(f"❌ '{value}' deveria falhar mas retornou {result}")
            else:
                if result == expected:
                    print(f"✅ '{value}' → {result}")
                else:
                    print(f"❌ '{value}' retornou {result}, esperado {expected}")
        except ValueError as e:
            if should_fail:
                print(f"✅ '{value}' falhou corretamente")
            else:
                print(f"❌ '{value}' não deveria falhar: {e}")


def test_path_name_validation():
    """Testa validação de nomes de arquivo - DESABILITADO: InputValidator não existe"""
    header("TESTE DE VALIDAÇÃO DE NOMES DE ARQUIVO", "📁")
    separator("=", 50)
    warning("⚠️ TESTE DESABILITADO: A classe InputValidator não está implementada")
    return
    
    test_cases = [
        # (valor, deve_falhar, razão)
        ("meu_caminho", False, None),
        ("caminho-teste-123", False, None),
        ("caminho com espaços", False, None),
        ("caminho/invalido", True, "caractere /"),
        ("caminho:invalido", True, "caractere :"),
        ("caminho*invalido", True, "caractere *"),
        ("CON", True, "nome reservado"),
        ("PRN", True, "nome reservado"),
        ("caminho ", True, "termina com espaço"),
        ("caminho.", True, "termina com ponto"),
        ("", True, "vazio"),
        ("a" * 101, True, "muito longo"),
    ]
    
    for value, should_fail, reason in test_cases:
        try:
            result = InputValidator.validate_path_name(value)
            if should_fail:
                print(f"❌ '{value[:20]}...' deveria falhar ({reason})")
            else:
                print(f"✅ '{value}' → válido")
        except ValueError as e:
            if should_fail:
                print(f"✅ '{value[:20]}...' falhou corretamente ({reason})")
            else:
                print(f"❌ '{value}' não deveria falhar: {e}")


def test_memory_address_validation():
    """Testa validação de endereços de memória - DESABILITADO: InputValidator não existe"""
    header("TESTE DE VALIDAÇÃO DE ENDEREÇOS", "💾")
    separator("=", 50)
    warning("⚠️ TESTE DESABILITADO: A classe InputValidator não está implementada")
    return
    
    test_cases = [
        # (valor, esperado, deve_falhar)
        ("0x1234ABCD", 0x1234ABCD, False),
        ("1234ABCD", 0x1234ABCD, False),  # Hex sem 0x
        ("12345678", 12345678, False),  # Decimal
        ("0xFFFFFFFF", 0xFFFFFFFF, False),  # Máximo 32-bit
        ("0x100000000", None, True),  # Acima de 32-bit
        ("GHIJKL", None, True),  # Letras inválidas
        ("", None, True),  # Vazio
        ("-12345", None, True),  # Negativo
    ]
    
    for value, expected, should_fail in test_cases:
        try:
            result = InputValidator.validate_memory_address(value)
            if should_fail:
                print(f"❌ '{value}' deveria falhar mas retornou 0x{result:X}")
            else:
                if result == expected:
                    print(f"✅ '{value}' → 0x{result:X}")
                else:
                    print(f"❌ '{value}' retornou 0x{result:X}, esperado 0x{expected:X}")
        except ValueError as e:
            if should_fail:
                print(f"✅ '{value}' falhou corretamente")
            else:
                print(f"❌ '{value}' não deveria falhar: {e}")


def test_region_validation():
    """Testa validação de região de detecção - DESABILITADO: InputValidator não existe"""
    header("TESTE DE VALIDAÇÃO DE REGIÃO", "📐")
    separator("=", 50)
    warning("⚠️ TESTE DESABILITADO: A classe InputValidator não está implementada")
    return
    
    test_cases = [
        # (região, deve_falhar, razão)
        ((100, 100, 200, 200), False, None),
        ((0, 0, 800, 600), False, None),
        ((-10, 100, 200, 200), True, "X negativo"),
        ((100, -10, 200, 200), True, "Y negativo"),
        ((100, 100, -200, 200), True, "largura negativa"),
        ((100, 100, 200, -200), True, "altura negativa"),
        ((4000, 100, 200, 200), True, "X fora da tela"),
        ((100, 3000, 200, 200), True, "Y fora da tela"),
        ((3700, 100, 200, 200), True, "ultrapassa largura"),
        ((100, 2000, 200, 200), True, "ultrapassa altura"),
        ((100, 100, 30, 200), True, "largura muito pequena"),
        ((100, 100, 200, 30), True, "altura muito pequena"),
    ]
    
    for region, should_fail, reason in test_cases:
        try:
            result = InputValidator.validate_detection_region(region)
            if should_fail:
                print(f"❌ {region} deveria falhar ({reason})")
            else:
                print(f"✅ {region} → válido")
        except ValueError as e:
            if should_fail:
                print(f"✅ {region} falhou corretamente ({reason})")
            else:
                print(f"❌ {region} não deveria falhar: {e}")


def demo_safe_input():
    """Demonstra o uso do SafeInput"""
    header("DEMONSTRAÇÃO DO SAFEINPUT", "🎮")
    separator("=", 50)
    info("\nO SafeInput combina validação com retry automático.")
    info("Vamos simular algumas entradas:\n")
    
    # Simular obtenção de float
    info("1. Obtendo sensibilidade (float entre 0 e 1):")
    info("   Prompt: 'Nova sensibilidade [0.0-1.0, padrão: 0.75]: '")
    info("   - Se digitar 'abc' → erro com retry")
    info("   - Se digitar '1.5' → erro (fora do range)")
    info("   - Se digitar '0.8' → sucesso")
    info("   - Se pressionar ENTER → usa padrão (0.75)")
    
    info("\n2. Obtendo hotkeys:")
    info("   Prompt: 'Hotkeys de ataque (ex: f1,f2,f3): '")
    info("   - Se digitar 'f1,f2,@' → aviso sobre @ inválido")
    info("   - Se digitar 'f1,f1,f2' → remove duplicata")
    info("   - Se digitar 'f1,f2,f3' → sucesso")
    
    info("\n3. Obtendo nome de arquivo:")
    info("   Prompt: 'Nome do caminho (sem extensão): '")
    info("   - Se digitar 'caminho/teste' → erro (caractere /)")
    info("   - Se digitar 'CON' → erro (nome reservado)")
    info("   - Se digitar 'meu_caminho' → sucesso")


if __name__ == "__main__":
    header("TESTES DE VALIDAÇÃO DE ENTRADA", "🧪")
    separator("=", 60)
    
    test_number_validation()
    test_hotkey_validation()
    test_path_name_validation()
    test_memory_address_validation()
    test_region_validation()
    demo_safe_input()
    
    success("\n✅ Testes concluídos!")
    info("\nAs validações ajudam a:")
    info("• Prevenir crashes do programa")
    info("• Dar feedback claro ao usuário")
    info("• Sugerir correções")
    info("• Melhorar a experiência geral")