"""
Security Validator
=================

Sistema robusto de validação para entradas críticas de segurança,
incluindo endereços de memória, permissões de processo e comandos.
"""

import re
import os
import threading
import time
from typing import Any, List, Dict, Optional, Tuple, Union
from dataclasses import dataclass
from utils.unified_logging import get_logger


@dataclass
class ValidationResult:
    """Resultado de uma validação."""
    is_valid: bool
    value: Any = None
    error_message: str = ""
    sanitized_value: Any = None


class SecurityValidator:
    """
    Validador de segurança para entradas críticas do sistema.
    
    Implementa validações robustas seguindo princípios de segurança:
    - Whitelist ao invés de blacklist
    - Validação de limites (bounds checking)
    - Sanitização de entradas
    - Rate limiting para prevenção de ataques
    """
    
    def __init__(self):
        self.logger = get_logger('SecurityValidator')
        
        # Rate limiting para validação
        self._validation_attempts = {}
        self._rate_limit_lock = threading.Lock()
        # Aumentado para suportar leituras frequentes durante gravação
        # (10 leituras por segundo = 600 por minuto)
        self.max_attempts_per_minute = 1000
        
        # Configurações de validação
        self.memory_address_bounds = {
            'min': 0x10000,      # Acima de área null pointer
            'max': 0x7FFFFFFFFFFFFFFF  # Máximo para 64-bit
        }
        
        # Whitelist de teclas permitidas
        self.allowed_keys = {
            # Letras
            'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
            'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
            # Números
            '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
            # Teclas funcionais
            'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
            # Teclas especiais permitidas
            'space', 'enter', 'tab', 'shift', 'ctrl', 'alt',
            'up', 'down', 'left', 'right',
            'home', 'end', 'pageup', 'pagedown',
            'insert', 'delete', 'backspace',
            # Teclas numéricas
            'num0', 'num1', 'num2', 'num3', 'num4', 'num5', 'num6', 'num7', 'num8', 'num9',
            'numlock', 'numplus', 'numminus', 'nummultiply', 'numdivide', 'numdecimal'
        }
        
        # Blacklist de combinações perigosas
        self.dangerous_key_combinations = {
            ('ctrl', 'alt', 'delete'),
            ('alt', 'f4'),
            ('win', 'r'),
            ('ctrl', 'shift', 'esc')
        }
    
    def validate_memory_address(self, address: Union[int, str, hex]) -> ValidationResult:
        """
        Valida endereço de memória com bounds checking.
        
        Args:
            address: Endereço a ser validado
            
        Returns:
            ValidationResult com resultado da validação
        """
        if not self._check_rate_limit('memory_address'):
            return ValidationResult(
                is_valid=False, 
                error_message="Rate limit exceeded for memory address validation"
            )
        
        try:
            # Converter para inteiro se necessário
            if isinstance(address, str):
                if address.startswith('0x') or address.startswith('0X'):
                    addr_int = int(address, 16)
                else:
                    addr_int = int(address)
            elif isinstance(address, int):
                addr_int = address
            else:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Invalid address type: {type(address)}"
                )
            
            # Validar limites
            if addr_int < self.memory_address_bounds['min']:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Address too low: {hex(addr_int)} < {hex(self.memory_address_bounds['min'])}"
                )
            
            if addr_int > self.memory_address_bounds['max']:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Address too high: {hex(addr_int)} > {hex(self.memory_address_bounds['max'])}"
                )
            
            # Verificar alinhamento (opcional - endereços devem ser múltiplos de 4)
            if addr_int % 4 != 0:
                self.logger.warning(f"Unaligned memory address: {hex(addr_int)}")
            
            return ValidationResult(
                is_valid=True,
                value=addr_int,
                sanitized_value=addr_int
            )
            
        except ValueError as e:
            return ValidationResult(
                is_valid=False,
                error_message=f"Invalid address format: {e}"
            )
        except Exception as e:
            self.logger.error(f"Unexpected error validating memory address: {e}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Validation error: {e}"
            )
    
    def validate_key_input(self, key: str) -> ValidationResult:
        """
        Valida entrada de tecla usando whitelist.
        
        Args:
            key: Tecla a ser validada
            
        Returns:
            ValidationResult com resultado da validação
        """
        if not self._check_rate_limit('key_input'):
            return ValidationResult(
                is_valid=False,
                error_message="Rate limit exceeded for key input validation"
            )
        
        try:
            # Normalizar entrada
            normalized_key = key.lower().strip()
            
            # Verificar whitelist
            if normalized_key not in self.allowed_keys:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Key not in whitelist: {key}"
                )
            
            return ValidationResult(
                is_valid=True,
                value=key,
                sanitized_value=normalized_key
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error validating key input: {e}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Validation error: {e}"
            )
    
    def validate_key_sequence(self, keys: List[str]) -> ValidationResult:
        """
        Valida sequência de teclas, verificando combinações perigosas.
        
        Args:
            keys: Lista de teclas na sequência
            
        Returns:
            ValidationResult com resultado da validação
        """
        if not self._check_rate_limit('key_sequence'):
            return ValidationResult(
                is_valid=False,
                error_message="Rate limit exceeded for key sequence validation"
            )
        
        try:
            # Validar cada tecla individualmente
            sanitized_keys = []
            for key in keys:
                key_result = self.validate_key_input(key)
                if not key_result.is_valid:
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Invalid key in sequence: {key_result.error_message}"
                    )
                sanitized_keys.append(key_result.sanitized_value)
            
            # Verificar combinações perigosas
            key_set = set(sanitized_keys)
            for dangerous_combo in self.dangerous_key_combinations:
                if set(dangerous_combo).issubset(key_set):
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Dangerous key combination detected: {dangerous_combo}"
                    )
            
            # Verificar tamanho da sequência
            if len(sanitized_keys) > 10:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Key sequence too long: {len(sanitized_keys)} > 10"
                )
            
            return ValidationResult(
                is_valid=True,
                value=keys,
                sanitized_value=sanitized_keys
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error validating key sequence: {e}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Validation error: {e}"
            )
    
    def validate_file_path(self, path: str, must_exist: bool = True, 
                          allowed_extensions: Optional[List[str]] = None) -> ValidationResult:
        """
        Valida caminho de arquivo com verificações de segurança.
        
        Args:
            path: Caminho a ser validado
            must_exist: Se o arquivo deve existir
            allowed_extensions: Lista de extensões permitidas
            
        Returns:
            ValidationResult com resultado da validação
        """
        if not self._check_rate_limit('file_path'):
            return ValidationResult(
                is_valid=False,
                error_message="Rate limit exceeded for file path validation"
            )
        
        try:
            # Sanitizar caminho
            sanitized_path = os.path.normpath(path).replace('\\', '/')
            
            # Verificar path traversal
            if '..' in sanitized_path or sanitized_path.startswith('/'):
                return ValidationResult(
                    is_valid=False,
                    error_message="Path traversal detected"
                )
            
            # Verificar caracteres perigosos
            dangerous_chars = ['<', '>', '|', '*', '?', '"']
            for char in dangerous_chars:
                if char in sanitized_path:
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Dangerous character in path: {char}"
                    )
            
            # Verificar extensão
            if allowed_extensions:
                _, ext = os.path.splitext(sanitized_path)
                if ext.lower() not in [e.lower() for e in allowed_extensions]:
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"File extension not allowed: {ext}"
                    )
            
            # Verificar existência se necessário
            if must_exist and not os.path.exists(sanitized_path):
                return ValidationResult(
                    is_valid=False,
                    error_message=f"File does not exist: {sanitized_path}"
                )
            
            return ValidationResult(
                is_valid=True,
                value=path,
                sanitized_value=sanitized_path
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error validating file path: {e}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Validation error: {e}"
            )
    
    def validate_coordinates(self, x: int, y: int, z: int = 0, 
                           bounds: Optional[Dict[str, Tuple[int, int]]] = None) -> ValidationResult:
        """
        Valida coordenadas com verificação de limites.
        
        Args:
            x, y, z: Coordenadas a serem validadas
            bounds: Dicionário com limites para cada eixo
            
        Returns:
            ValidationResult com resultado da validação
        """
        if not self._check_rate_limit('coordinates'):
            return ValidationResult(
                is_valid=False,
                error_message="Rate limit exceeded for coordinates validation"
            )
        
        try:
            # Limites padrão
            default_bounds = {
                'x': (-100000, 100000),
                'y': (-100000, 100000),
                'z': (-1000, 1000)
            }
            
            # Usar limites fornecidos ou padrão
            validation_bounds = bounds or default_bounds
            
            # Validar cada coordenada
            coords = {'x': x, 'y': y, 'z': z}
            for axis, value in coords.items():
                if axis in validation_bounds:
                    min_val, max_val = validation_bounds[axis]
                    if not (min_val <= value <= max_val):
                        return ValidationResult(
                            is_valid=False,
                            error_message=f"Coordinate {axis} out of bounds: {value} not in [{min_val}, {max_val}]"
                        )
            
            return ValidationResult(
                is_valid=True,
                value=(x, y, z),
                sanitized_value=(x, y, z)
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error validating coordinates: {e}")
            return ValidationResult(
                is_valid=False,
                error_message=f"Validation error: {e}"
            )
    
    def _check_rate_limit(self, validation_type: str) -> bool:
        """
        Verifica rate limiting para tipo de validação.
        
        Args:
            validation_type: Tipo de validação sendo feita
            
        Returns:
            True se dentro do limite, False se excedeu
        """
        with self._rate_limit_lock:
            current_time = time.time()
            minute_ago = current_time - 60
            
            # Limpar tentativas antigas
            if validation_type in self._validation_attempts:
                self._validation_attempts[validation_type] = [
                    timestamp for timestamp in self._validation_attempts[validation_type]
                    if timestamp > minute_ago
                ]
            else:
                self._validation_attempts[validation_type] = []
            
            # Verificar limite
            if len(self._validation_attempts[validation_type]) >= self.max_attempts_per_minute:
                self.logger.warning(f"Rate limit exceeded for {validation_type}")
                return False
            
            # Registrar tentativa
            self._validation_attempts[validation_type].append(current_time)
            return True
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de validação."""
        with self._rate_limit_lock:
            current_time = time.time()
            minute_ago = current_time - 60
            
            stats = {}
            for validation_type, attempts in self._validation_attempts.items():
                recent_attempts = [t for t in attempts if t > minute_ago]
                stats[validation_type] = {
                    'attempts_last_minute': len(recent_attempts),
                    'rate_limit': self.max_attempts_per_minute
                }
            
            return stats


# Instância global do validador
_security_validator = SecurityValidator()


def validate_memory_address(address: Union[int, str, hex]) -> ValidationResult:
    """Função de conveniência para validação de endereço de memória."""
    return _security_validator.validate_memory_address(address)


def validate_key_input(key: str) -> ValidationResult:
    """Função de conveniência para validação de tecla."""
    return _security_validator.validate_key_input(key)


def validate_key_sequence(keys: List[str]) -> ValidationResult:
    """Função de conveniência para validação de sequência de teclas."""
    return _security_validator.validate_key_sequence(keys)


def validate_file_path(path: str, must_exist: bool = True, 
                      allowed_extensions: Optional[List[str]] = None) -> ValidationResult:
    """Função de conveniência para validação de caminho de arquivo."""
    return _security_validator.validate_file_path(path, must_exist, allowed_extensions)


def validate_coordinates(x: int, y: int, z: int = 0, 
                        bounds: Optional[Dict[str, Tuple[int, int]]] = None) -> ValidationResult:
    """Função de conveniência para validação de coordenadas."""
    return _security_validator.validate_coordinates(x, y, z, bounds)


def get_validation_stats() -> Dict[str, Any]:
    """Função de conveniência para obter estatísticas de validação."""
    return _security_validator.get_validation_stats()