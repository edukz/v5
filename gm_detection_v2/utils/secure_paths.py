"""
Gerenciamento Seguro de Caminhos
===============================
Sistema seguro para gerenciar caminhos de arquivos e diretórios.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Union, Dict


class SecurePaths:
    """Gerenciador seguro de caminhos para o sistema."""
    
    def __init__(self, base_path: Optional[Union[str, Path]] = None):
        self.logger = logging.getLogger(f"{__name__}.SecurePaths")
        
        # Definir base path seguro
        if base_path:
            self.base_path = Path(base_path).resolve()
        else:
            # Usar diretório do projeto como base
            self.base_path = Path(__file__).parent.parent.parent.resolve()
        
        # Definir diretórios seguros
        self.safe_directories = {
            'config': self.base_path / 'config',
            'data': self.base_path / 'gm_detection_v2' / 'data',
            'cache': self.base_path / 'cache',
            'logs': self.base_path / 'logs',
            'temp': self.base_path / 'temp'
        }
        
        # Criar diretórios se não existirem
        self._ensure_directories()
        
        self.logger.info(f"SecurePaths inicializado com base: {self.base_path}")
    
    def _ensure_directories(self):
        """Cria diretórios necessários se não existirem."""
        try:
            for dir_name, dir_path in self.safe_directories.items():
                if not dir_path.exists():
                    dir_path.mkdir(parents=True, exist_ok=True)
                    self.logger.info(f"Diretório criado: {dir_path}")
        except Exception as e:
            self.logger.error(f"Erro ao criar diretórios: {e}")
    
    def get_safe_path(self, 
                      directory: str, 
                      filename: str, 
                      create_dir: bool = True) -> Optional[Path]:
        """
        Obtém caminho seguro dentro dos diretórios permitidos.
        
        Args:
            directory: Nome do diretório ('config', 'data', 'cache', 'logs', 'temp')
            filename: Nome do arquivo
            create_dir: Se deve criar o diretório se não existir
            
        Returns:
            Path seguro ou None se inválido
        """
        try:
            # Validar diretório
            if directory not in self.safe_directories:
                self.logger.error(f"Diretório não permitido: {directory}")
                return None
            
            # Validar nome do arquivo
            safe_filename = self._sanitize_filename(filename)
            if not safe_filename:
                self.logger.error(f"Nome de arquivo inválido: {filename}")
                return None
            
            # Construir caminho
            dir_path = self.safe_directories[directory]
            file_path = dir_path / safe_filename
            
            # Verificar se está dentro do diretório permitido (evitar path traversal)
            try:
                file_path.resolve().relative_to(dir_path.resolve())
            except ValueError:
                self.logger.error(f"Tentativa de path traversal detectada: {filename}")
                return None
            
            # Criar diretório se necessário
            if create_dir and not dir_path.exists():
                dir_path.mkdir(parents=True, exist_ok=True)
            
            return file_path
            
        except Exception as e:
            self.logger.error(f"Erro ao obter caminho seguro: {e}")
            return None
    
    def _sanitize_filename(self, filename: str) -> Optional[str]:
        """
        Sanitiza nome de arquivo removendo caracteres perigosos.
        
        Args:
            filename: Nome do arquivo original
            
        Returns:
            Nome sanitizado ou None se inválido
        """
        try:
            if not filename or not isinstance(filename, str):
                return None
            
            # Remover caracteres perigosos
            unsafe_chars = '<>:"/\\|?*'
            sanitized = filename
            for char in unsafe_chars:
                sanitized = sanitized.replace(char, '_')
            
            # Remover múltiplos underscores consecutivos
            while '__' in sanitized:
                sanitized = sanitized.replace('__', '_')
            
            # Remover underscores no início e fim
            sanitized = sanitized.strip('_')
            
            # Verificar comprimento
            if len(sanitized) > 200:
                sanitized = sanitized[:200]
            
            # Verificar se não está vazio após sanitização
            if not sanitized:
                return None
            
            # Evitar nomes reservados do Windows
            reserved_names = {
                'CON', 'PRN', 'AUX', 'NUL',
                'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
                'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
            }
            
            if sanitized.upper() in reserved_names:
                sanitized = f"{sanitized}_file"
            
            return sanitized
            
        except Exception as e:
            self.logger.error(f"Erro ao sanitizar nome de arquivo: {e}")
            return None
    
    def get_config_path(self, filename: str) -> Optional[Path]:
        """Obtém caminho seguro para arquivo de configuração."""
        return self.get_safe_path('config', filename)
    
    def get_data_path(self, filename: str) -> Optional[Path]:
        """Obtém caminho seguro para arquivo de dados."""
        return self.get_safe_path('data', filename)
    
    def get_cache_path(self, filename: str) -> Optional[Path]:
        """Obtém caminho seguro para arquivo de cache."""
        return self.get_safe_path('cache', filename)
    
    def get_log_path(self, filename: str) -> Optional[Path]:
        """Obtém caminho seguro para arquivo de log."""
        return self.get_safe_path('logs', filename)
    
    def get_temp_path(self, filename: str) -> Optional[Path]:
        """Obtém caminho seguro para arquivo temporário."""
        return self.get_safe_path('temp', filename)
    
    def is_safe_path(self, file_path: Union[str, Path]) -> bool:
        """
        Verifica se um caminho é seguro (dentro dos diretórios permitidos).
        
        Args:
            file_path: Caminho a verificar
            
        Returns:
            True se seguro, False caso contrário
        """
        try:
            path = Path(file_path).resolve()
            
            # Verificar se está dentro de algum diretório seguro
            for safe_dir in self.safe_directories.values():
                try:
                    path.relative_to(safe_dir.resolve())
                    return True
                except ValueError:
                    continue
            
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar segurança do caminho: {e}")
            return False
    
    def safe_read_file(self, 
                       directory: str, 
                       filename: str, 
                       encoding: str = 'utf-8') -> Optional[str]:
        """
        Lê arquivo de forma segura.
        
        Args:
            directory: Diretório seguro
            filename: Nome do arquivo
            encoding: Codificação do arquivo
            
        Returns:
            Conteúdo do arquivo ou None se erro
        """
        try:
            file_path = self.get_safe_path(directory, filename, create_dir=False)
            if not file_path or not file_path.exists():
                return None
            
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
                
        except Exception as e:
            self.logger.error(f"Erro ao ler arquivo {filename}: {e}")
            return None
    
    def safe_write_file(self, 
                        directory: str, 
                        filename: str, 
                        content: str, 
                        encoding: str = 'utf-8') -> bool:
        """
        Escreve arquivo de forma segura.
        
        Args:
            directory: Diretório seguro
            filename: Nome do arquivo
            content: Conteúdo a escrever
            encoding: Codificação do arquivo
            
        Returns:
            True se sucesso, False se erro
        """
        try:
            file_path = self.get_safe_path(directory, filename, create_dir=True)
            if not file_path:
                return False
            
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(content)
            
            self.logger.info(f"Arquivo escrito com sucesso: {file_path}")
            return True
                
        except Exception as e:
            self.logger.error(f"Erro ao escrever arquivo {filename}: {e}")
            return False
    
    def cleanup_temp_files(self, max_age_hours: int = 24):
        """
        Limpa arquivos temporários antigos.
        
        Args:
            max_age_hours: Idade máxima em horas para manter arquivos
        """
        try:
            import time
            
            temp_dir = self.safe_directories['temp']
            if not temp_dir.exists():
                return
            
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600
            
            for file_path in temp_dir.iterdir():
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        try:
                            file_path.unlink()
                            self.logger.info(f"Arquivo temporário removido: {file_path}")
                        except Exception as e:
                            self.logger.error(f"Erro ao remover arquivo temporário {file_path}: {e}")
                            
        except Exception as e:
            self.logger.error(f"Erro na limpeza de arquivos temporários: {e}")


# Instância global para uso fácil
secure_paths = SecurePaths()


def get_secure_config_path(filename: str) -> Optional[Path]:
    """Helper para obter caminho de configuração seguro."""
    return secure_paths.get_config_path(filename)


def get_secure_data_path(filename: str) -> Optional[Path]:
    """Helper para obter caminho de dados seguro."""
    return secure_paths.get_data_path(filename)