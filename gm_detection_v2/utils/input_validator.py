"""
Validação Segura de Inputs
==========================
Utilitários para validação e sanitização de entradas do usuário.
"""

import re
import logging
from typing import Optional, Tuple, Union


class InputValidator:
    """Validador seguro de inputs do usuário."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.InputValidator")
        
        # Padrões seguros
        self.SAFE_NAME_PATTERN = re.compile(r'^[a-zA-Z0-9\s\-_]{1,50}$')
        self.SAFE_RESOLUTION_PATTERN = re.compile(r'^(\d{3,4})x(\d{3,4})$')
        self.SAFE_FILENAME_PATTERN = re.compile(r'^[a-zA-Z0-9\-_\.]{1,100}$')
        
        # Limites seguros
        self.MAX_COORDINATE = 99999
        self.MIN_COORDINATE = 0
        self.MAX_DIMENSION = 10000
        self.MIN_DIMENSION = 1
        self.MAX_STRING_LENGTH = 200
    
    def validate_integer_input(self, 
                             input_str: str, 
                             min_val: int = None, 
                             max_val: int = None,
                             field_name: str = "valor") -> Optional[int]:
        """
        Valida entrada de inteiro com limites seguros.
        
        Args:
            input_str: String de entrada
            min_val: Valor mínimo permitido
            max_val: Valor máximo permitido
            field_name: Nome do campo para mensagens de erro
            
        Returns:
            Inteiro validado ou None se inválido
        """
        try:
            # Limpar e validar string
            cleaned = input_str.strip()
            if not cleaned:
                self.logger.warning(f"Campo {field_name} está vazio")
                return None
            
            # Verificar se contém apenas dígitos (e opcionalmente sinal negativo)
            if not re.match(r'^-?\d+$', cleaned):
                self.logger.warning(f"Campo {field_name} contém caracteres inválidos: {cleaned}")
                return None
            
            # Converter para inteiro
            value = int(cleaned)
            
            # Aplicar limites padrão se não especificados
            if min_val is None:
                min_val = self.MIN_COORDINATE if 'coordenada' in field_name.lower() else 0
            if max_val is None:
                max_val = self.MAX_COORDINATE if 'coordenada' in field_name.lower() else self.MAX_DIMENSION
            
            # Validar limites
            if value < min_val or value > max_val:
                self.logger.warning(f"Campo {field_name} fora dos limites ({min_val}-{max_val}): {value}")
                return None
                
            return value
            
        except ValueError:
            self.logger.warning(f"Erro ao converter {field_name} para inteiro: {input_str}")
            return None
        except Exception as e:
            self.logger.error(f"Erro inesperado ao validar {field_name}: {e}")
            return None
    
    def validate_coordinate(self, input_str: str, field_name: str = "coordenada") -> Optional[int]:
        """Valida coordenada de tela."""
        return self.validate_integer_input(
            input_str, 
            self.MIN_COORDINATE, 
            self.MAX_COORDINATE, 
            field_name
        )
    
    def validate_dimension(self, input_str: str, field_name: str = "dimensão") -> Optional[int]:
        """Valida dimensão (largura/altura)."""
        return self.validate_integer_input(
            input_str, 
            self.MIN_DIMENSION, 
            self.MAX_DIMENSION, 
            field_name
        )
    
    def validate_name(self, input_str: str, field_name: str = "nome") -> Optional[str]:
        """
        Valida nome de área/arquivo com sanitização.
        
        Args:
            input_str: String de entrada
            field_name: Nome do campo para mensagens
            
        Returns:
            String sanitizada ou None se inválida
        """
        try:
            # Limpar entrada
            cleaned = input_str.strip()
            
            if not cleaned:
                self.logger.warning(f"Campo {field_name} está vazio")
                return None
            
            # Verificar comprimento
            if len(cleaned) > self.MAX_STRING_LENGTH:
                self.logger.warning(f"Campo {field_name} muito longo (máx {self.MAX_STRING_LENGTH}): {len(cleaned)}")
                return None
            
            # Verificar padrão seguro
            if not self.SAFE_NAME_PATTERN.match(cleaned):
                self.logger.warning(f"Campo {field_name} contém caracteres inválidos: {cleaned}")
                return None
            
            return cleaned
            
        except Exception as e:
            self.logger.error(f"Erro ao validar {field_name}: {e}")
            return None
    
    def validate_resolution(self, input_str: str) -> Optional[Tuple[int, int]]:
        """
        Valida string de resolução (formato: 1920x1080).
        
        Args:
            input_str: String no formato "widthxheight"
            
        Returns:
            Tupla (width, height) ou None se inválida
        """
        try:
            cleaned = input_str.strip()
            
            # Verificar padrão
            match = self.SAFE_RESOLUTION_PATTERN.match(cleaned)
            if not match:
                self.logger.warning(f"Formato de resolução inválido: {cleaned}")
                return None
            
            width = int(match.group(1))
            height = int(match.group(2))
            
            # Validar limites razoáveis para resolução
            if width < 640 or width > 7680:  # Entre 640p e 8K
                self.logger.warning(f"Largura de resolução inválida: {width}")
                return None
                
            if height < 480 or height > 4320:  # Entre 480p e 8K
                self.logger.warning(f"Altura de resolução inválida: {height}")
                return None
            
            return (width, height)
            
        except Exception as e:
            self.logger.error(f"Erro ao validar resolução: {e}")
            return None
    
    def validate_filename(self, input_str: str) -> Optional[str]:
        """
        Valida nome de arquivo com sanitização.
        
        Args:
            input_str: Nome do arquivo
            
        Returns:
            Nome sanitizado ou None se inválido
        """
        try:
            cleaned = input_str.strip()
            
            if not cleaned:
                return None
            
            # Remover caracteres perigosos
            cleaned = re.sub(r'[<>:"/\\|?*]', '', cleaned)
            
            # Verificar padrão seguro
            if not self.SAFE_FILENAME_PATTERN.match(cleaned):
                self.logger.warning(f"Nome de arquivo inválido após sanitização: {cleaned}")
                return None
            
            return cleaned
            
        except Exception as e:
            self.logger.error(f"Erro ao validar nome de arquivo: {e}")
            return None
    
    def sanitize_text(self, input_str: str, max_length: int = None) -> str:
        """
        Sanitiza texto geral removendo caracteres perigosos.
        
        Args:
            input_str: Texto de entrada
            max_length: Comprimento máximo (opcional)
            
        Returns:
            Texto sanitizado
        """
        try:
            if not input_str:
                return ""
            
            # Remover caracteres de controle e caracteres perigosos
            sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', input_str)
            sanitized = re.sub(r'[<>&"\'\\]', '', sanitized)
            
            # Limitar comprimento se especificado
            if max_length and len(sanitized) > max_length:
                sanitized = sanitized[:max_length]
            
            return sanitized.strip()
            
        except Exception as e:
            self.logger.error(f"Erro ao sanitizar texto: {e}")
            return ""


# Instância global para uso fácil
validator = InputValidator()


def safe_int_input(prompt: str, 
                   min_val: int = None, 
                   max_val: int = None, 
                   field_name: str = "valor") -> Optional[int]:
    """
    Solicita entrada de inteiro com validação segura.
    
    Args:
        prompt: Mensagem para o usuário
        min_val: Valor mínimo
        max_val: Valor máximo
        field_name: Nome do campo
        
    Returns:
        Inteiro validado ou None se cancelado
    """
    from utils.safe_input import safe_input
    
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            user_input = safe_input(prompt)
            if user_input is None:  # Usuário cancelou
                return None
                
            result = validator.validate_integer_input(user_input, min_val, max_val, field_name)
            if result is not None:
                return result
                
            # Dar feedback sobre o erro
            if attempt < max_attempts - 1:
                from utils.unified_logging import get_ui_logger
                ui_error(f"Entrada inválida para {field_name}. Tente novamente.")
            
        except KeyboardInterrupt:
            return None
    
    from utils.unified_logging import get_ui_logger
    ui_error(f"Muitas tentativas inválidas para {field_name}")
    return None


def safe_name_input(prompt: str, field_name: str = "nome") -> Optional[str]:
    """
    Solicita entrada de nome com validação segura.
    
    Args:
        prompt: Mensagem para o usuário
        field_name: Nome do campo
        
    Returns:
        Nome validado ou None se cancelado
    """
    from utils.safe_input import safe_input
    
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            user_input = safe_input(prompt)
            if user_input is None:  # Usuário cancelou
                return None
                
            result = validator.validate_name(user_input, field_name)
            if result is not None:
                return result
                
            # Dar feedback sobre o erro
            if attempt < max_attempts - 1:
                from utils.unified_logging import get_ui_logger
                ui_error(f"Nome inválido para {field_name}. Use apenas letras, números, espaços, hífens e underscores.")
            
        except KeyboardInterrupt:
            return None
    
    from utils.unified_logging import get_ui_logger
    ui_error(f"Muitas tentativas inválidas para {field_name}")
    return None