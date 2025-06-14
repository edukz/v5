#!/usr/bin/env python3
"""
Script de teste rápido para validações implementadas.
Demonstra o funcionamento do sistema de validação.
"""
import os
import sys

# Adicionar diretório raiz do projeto ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validation import Validator, ValidationError, ErrorHandler
from utils.logging_utils import get_logger
from utils.ui_logger import info, success, error, warning, header, separator

logger = get_logger(__name__)

separator()
header("TESTE DO SISTEMA DE VALIDAÇÃO")
separator()

# Testes de Validação de String
info("\n1️⃣ Teste de Validação de String:")
try:
    # Teste válido
    nome = Validator.validate_string("MeuCaminho", "Nome do caminho", min_length=3, max_length=20)
    success(f"String válida: '{nome}'")
    
    # Teste inválido - muito curto
    Validator.validate_string("AB", "Nome", min_length=3)
except ValidationError as e:
    result, msg = ErrorHandler.handle_validation_error(e, logger)
    error(msg)

# Testes de Validação de Inteiro
info("\n2️⃣ Teste de Validação de Inteiro:")
try:
    # Teste com hexadecimal
    addr = Validator.validate_integer("0x1234", "Endereço", min_value=0)
    success(f"Hexadecimal válido: 0x1234 = {addr}")
    
    # Teste com decimal
    num = Validator.validate_integer("100", "Número", min_value=0, max_value=1000)
    success(f"Decimal válido: {num}")
    
    # Teste inválido
    Validator.validate_integer("abc", "Valor")
except ValidationError as e:
    result, msg = ErrorHandler.handle_validation_error(e, logger)
    error(msg)

# Testes de Validação de Escolha
info("\n3️⃣ Teste de Validação de Escolha:")
try:
    # Teste válido
    escolha = Validator.validate_choice("2", "Opção do menu", ["1", "2", "3", "0"])
    success(f"Escolha válida: '{escolha}'")
    
    # Teste inválido
    Validator.validate_choice("9", "Opção", ["1", "2", "3"])
except ValidationError as e:
    result, msg = ErrorHandler.handle_validation_error(e, logger)
    error(msg)

# Testes de Validação de Nome de Caminho
info("\n4️⃣ Teste de Validação de Nome de Arquivo:")
try:
    # Teste válido
    path_name = Validator.validate_path_name("meu_caminho")
    success(f"Nome de arquivo válido: '{path_name}'")
    
    # Teste com caractere inválido
    Validator.validate_path_name("caminho/invalido")
except ValidationError as e:
    result, msg = ErrorHandler.handle_validation_error(e, logger)
    error(msg)

# Testes de Validação de Hotkey
info("\n5️⃣ Teste de Validação de Hotkey:")
try:
    # Testes válidos
    for hotkey in ["F1", "1", "a", "F12"]:
        valid = Validator.validate_hotkey(hotkey)
        success(f"Hotkey válida: '{valid}'")
    
    # Teste inválido
    Validator.validate_hotkey("@#$")
except ValidationError as e:
    result, msg = ErrorHandler.handle_validation_error(e, logger)
    error(msg)

# Demonstração de Tratamento de Erros
info("\n6️⃣ Demonstração de Tratamento de Erros:")

# Erro de arquivo
try:
    raise FileNotFoundError("arquivo.json")
except FileNotFoundError as e:
    result, msg = ErrorHandler.handle_file_error(e, "abrir arquivo", "arquivo.json", logger)
    error(msg)

# Erro inesperado
try:
    raise Exception("Erro simulado")
except Exception as e:
    result, msg = ErrorHandler.handle_unexpected_error(e, "operação de teste", logger)
    error(msg)

separator()
success("TESTE CONCLUÍDO!")
separator()