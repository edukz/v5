"""
Sistema de validação e tratamento de erros consolidado.
"""
import os
from typing import Any, Dict, Optional, Tuple
from utils.unified_logging import get_logger


class ValidationError(Exception):
    """Exceção personalizada para erros de validação."""
    
    def __init__(self, message: str, field: str = None, value: Any = None):
        self.message = message
        self.field = field
        self.value = value
        super().__init__(self.message)


class Validator:
    """Classe para validações comuns."""
    
    @staticmethod
    def validate_string(value: str, field_name: str, min_length: int = 0, max_length: int = None) -> str:
        """
        Valida uma string.
        
        Args:
            value: Valor a ser validado
            field_name: Nome do campo para mensagens de erro
            min_length: Comprimento mínimo
            max_length: Comprimento máximo
            
        Returns:
            String validada
            
        Raises:
            ValidationError: Se inválida
        """
        if not isinstance(value, str):
            raise ValidationError(f"{field_name} deve ser uma string", field_name, value)
        
        if len(value) < min_length:
            raise ValidationError(f"{field_name} deve ter pelo menos {min_length} caracteres", field_name, value)
        
        if max_length is not None and len(value) > max_length:
            raise ValidationError(f"{field_name} deve ter no máximo {max_length} caracteres", field_name, value)
        
        return value
    
    @staticmethod
    def validate_integer(value, field_name: str, min_value: int = None, max_value: int = None) -> int:
        """
        Valida um inteiro.
        
        Args:
            value: Valor a ser validado
            field_name: Nome do campo para mensagens de erro
            min_value: Valor mínimo
            max_value: Valor máximo
            
        Returns:
            Inteiro validado
            
        Raises:
            ValidationError: Se inválido
        """
        if isinstance(value, str):
            # Tentar converter de string
            if value.startswith('0x') or value.startswith('0X'):
                # Hexadecimal
                try:
                    value = int(value, 16)
                except ValueError:
                    raise ValidationError(f"{field_name} deve ser um número válido", field_name, value)
            else:
                try:
                    value = int(value)
                except ValueError:
                    raise ValidationError(f"{field_name} deve ser um número válido", field_name, value)
        elif not isinstance(value, int):
            raise ValidationError(f"{field_name} deve ser um número inteiro", field_name, value)
        
        if min_value is not None and value < min_value:
            raise ValidationError(f"{field_name} deve ser pelo menos {min_value}", field_name, value)
        
        if max_value is not None and value > max_value:
            raise ValidationError(f"{field_name} deve ser no máximo {max_value}", field_name, value)
        
        return value
    
    @staticmethod
    def validate_choice(value: str, field_name: str, valid_choices: list) -> str:
        """
        Valida uma escolha dentro de opções válidas.
        
        Args:
            value: Valor a ser validado
            field_name: Nome do campo para mensagens de erro
            valid_choices: Lista de escolhas válidas
            
        Returns:
            Escolha validada
            
        Raises:
            ValidationError: Se inválida
        """
        if value not in valid_choices:
            raise ValidationError(f"{field_name} deve ser uma das opções: {', '.join(valid_choices)}", field_name, value)
        
        return value
    
    @staticmethod
    def validate_path_name(name: str) -> str:
        """
        Valida um nome de arquivo/caminho.
        
        Args:
            name: Nome a ser validado
            
        Returns:
            Nome validado
            
        Raises:
            ValidationError: Se inválido
        """
        if not name or not name.strip():
            raise ValidationError("Nome não pode estar vazio", "name", name)
        
        # Caracteres inválidos para nomes de arquivo
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in invalid_chars:
            if char in name:
                raise ValidationError(f"Nome contém caractere inválido: '{char}'", "name", name)
        
        return name.strip()
    
    @staticmethod
    def validate_hotkey(hotkey: str) -> str:
        """
        Valida uma hotkey.
        
        Args:
            hotkey: Hotkey a ser validada
            
        Returns:
            Hotkey validada
            
        Raises:
            ValidationError: Se inválida
        """
        if not hotkey:
            raise ValidationError("Hotkey não pode estar vazia", "hotkey", hotkey)
        
        # Teclas válidas
        valid_keys = [
            'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
            'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
            '1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
            'space', 'enter', 'tab', 'shift', 'ctrl', 'alt',
            'up', 'down', 'left', 'right', 'home', 'end', 'insert', 'delete'
        ] + [f'f{i}' for i in range(1, 13)]
        
        hotkey_lower = hotkey.lower()
        if hotkey_lower not in valid_keys:
            raise ValidationError(f"Hotkey inválida: '{hotkey}'. Use teclas como: a-z, 0-9, f1-f12, space, enter, etc.", "hotkey", hotkey)
        
        return hotkey_lower
    
    @staticmethod
    def validate_json_file(filepath: str) -> dict:
        """
        Valida e carrega um arquivo JSON.
        
        Args:
            filepath: Caminho do arquivo JSON
            
        Returns:
            Dados carregados do JSON
            
        Raises:
            ValidationError: Se inválido
        """
        Validator.validate_file(filepath, ['.json'])
        
        try:
            import json
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValidationError(f"Arquivo JSON inválido: {e}", "json", filepath)
        except Exception as e:
            raise ValidationError(f"Erro ao ler arquivo JSON: {e}", "file", filepath)
    
    @staticmethod
    def validate_path(path: str, must_exist: bool = True) -> bool:
        """
        Valida se um caminho é válido.
        
        Args:
            path: Caminho a ser validado
            must_exist: Se o caminho deve existir
            
        Returns:
            True se válido
            
        Raises:
            ValidationError: Se inválido
        """
        if not path or not isinstance(path, str):
            raise ValidationError("Caminho deve ser uma string não vazia", "path", path)
        
        if must_exist and not os.path.exists(path):
            raise ValidationError(f"Caminho não encontrado: {path}", "path", path)
        
        return True
    
    @staticmethod
    def validate_file(filepath: str, extensions: list = None) -> bool:
        """
        Valida se um arquivo é válido.
        
        Args:
            filepath: Caminho do arquivo
            extensions: Extensões permitidas
            
        Returns:
            True se válido
            
        Raises:
            ValidationError: Se inválido
        """
        Validator.validate_path(filepath, must_exist=True)
        
        if not os.path.isfile(filepath):
            raise ValidationError(f"Não é um arquivo: {filepath}", "filepath", filepath)
        
        if extensions:
            file_ext = os.path.splitext(filepath)[1].lower()
            if file_ext not in extensions:
                raise ValidationError(
                    f"Extensão inválida. Esperado: {extensions}, encontrado: {file_ext}",
                    "extension", file_ext
                )
        
        return True
    
    @staticmethod
    def validate_directory(dirpath: str, create_if_missing: bool = False) -> bool:
        """
        Valida se um diretório é válido.
        
        Args:
            dirpath: Caminho do diretório
            create_if_missing: Se deve criar se não existir
            
        Returns:
            True se válido
            
        Raises:
            ValidationError: Se inválido
        """
        if not dirpath or not isinstance(dirpath, str):
            raise ValidationError("Diretório deve ser uma string não vazia", "dirpath", dirpath)
        
        if not os.path.exists(dirpath):
            if create_if_missing:
                try:
                    os.makedirs(dirpath, exist_ok=True)
                except OSError as e:
                    raise ValidationError(f"Não foi possível criar diretório: {e}", "dirpath", dirpath)
            else:
                raise ValidationError(f"Diretório não encontrado: {dirpath}", "dirpath", dirpath)
        
        if not os.path.isdir(dirpath):
            raise ValidationError(f"Não é um diretório: {dirpath}", "dirpath", dirpath)
        
        return True


class ErrorHandler:
    """Classe para tratamento centralizado de erros."""
    
    @staticmethod
    def handle_validation_error(error: ValidationError, logger=None) -> Tuple[bool, str]:
        """
        Trata erros de validação.
        
        Args:
            error: Erro de validação
            logger: Logger opcional
            
        Returns:
            Tupla (sucesso, mensagem)
        """
        if logger:
            logger.warning(f"Erro de validação: {error.message}")
        
        return False, f"❌ {error.message}"
    
    @staticmethod
    def handle_file_error(error: Exception, operation: str, filepath: str, logger=None) -> Tuple[bool, str]:
        """
        Trata erros de arquivo.
        
        Args:
            error: Exceção ocorrida
            operation: Operação que estava sendo realizada
            filepath: Caminho do arquivo
            logger: Logger opcional
            
        Returns:
            Tupla (sucesso, mensagem)
        """
        message = f"❌ Erro ao {operation} arquivo '{filepath}': {str(error)}"
        
        if logger:
            logger.error(message)
        
        return False, message
    
    @staticmethod
    def handle_unexpected_error(error: Exception, operation: str, logger=None) -> Tuple[bool, str]:
        """
        Trata erros inesperados.
        
        Args:
            error: Exceção ocorrida
            operation: Operação que estava sendo realizada
            logger: Logger opcional
            
        Returns:
            Tupla (sucesso, mensagem)
        """
        message = f"❌ Erro inesperado ao {operation}: {str(error)}"
        
        if logger:
            logger.error(message, exc_info=True)
        
        return False, message
    
    @staticmethod
    def handle_success(message: str = "Operação realizada com sucesso", data: Any = None) -> Dict[str, Any]:
        """
        Cria resposta de sucesso padronizada.
        
        Args:
            message: Mensagem de sucesso
            data: Dados opcionais
            
        Returns:
            Dicionário com informações de sucesso
        """
        result = {
            "success": True,
            "message": message
        }
        
        if data is not None:
            result["data"] = data
        
        return result