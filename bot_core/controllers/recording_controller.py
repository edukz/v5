"""
Controller para gravação de caminhos.
Separa a lógica de gravação da interface do usuário.
"""
import os
import sys
import subprocess
from typing import Optional
from utils.unified_logging import get_logger
from config.constants import PATHS_DIR


class RecordingController:
    """Gerencia a gravação de novos caminhos."""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        self.ensure_paths_directory()
    
    def ensure_paths_directory(self):
        """Garante que o diretório de caminhos existe."""
        os.makedirs(PATHS_DIR, exist_ok=True)
        self.logger.debug(f"Diretório de caminhos verificado: {PATHS_DIR}")
    
    def start_recording(self, path_name: Optional[str] = None) -> bool:
        """
        Inicia a gravação de um novo caminho.
        
        Args:
            path_name: Nome opcional para o caminho
            
        Returns:
            True se a gravação foi iniciada com sucesso
        """
        try:
            self.logger.info("Iniciando gravação de novo caminho")
            
            # Preparar comando - usar o mesmo Python que está executando o bot
            cmd = [sys.executable, "utils/direct_recorder.py"]
            if path_name:
                cmd.extend(["--name", path_name])
            
            # Executar gravador
            self.logger.debug(f"Executando comando: {' '.join(cmd)}")
            result = subprocess.run(cmd)
            
            if result.returncode == 0:
                self.logger.info("Gravação concluída com sucesso")
                return True
            else:
                self.logger.info("Gravação cancelada ou sem dados")
                return False
                
        except FileNotFoundError:
            self.logger.error("Arquivo direct_recorder.py não encontrado")
            print("\n❌ Erro: Arquivo de gravação não encontrado!")
            print("   Verifique se 'utils/direct_recorder.py' existe.")
            return False
            
        except Exception as e:
            self.logger.error(f"Erro ao iniciar gravação: {e}", exc_info=True)
            print(f"\n❌ Erro ao iniciar gravação: {e}")
            return False
    
    def validate_path_name(self, name: str) -> tuple[bool, str]:
        """
        Valida o nome do caminho.
        
        Returns:
            (válido, mensagem de erro se inválido)
        """
        if not name:
            return False, "Nome não pode estar vazio"
        
        if len(name) > 50:
            return False, "Nome muito longo (máximo 50 caracteres)"
        
        # Verificar caracteres inválidos
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in invalid_chars:
            if char in name:
                return False, f"Nome contém caractere inválido: {char}"
        
        # Verificar se já existe
        if os.path.exists(os.path.join(PATHS_DIR, f"{name}.json")):
            return False, f"Já existe um caminho com o nome '{name}'"
        
        return True, ""
    
    def suggest_path_name(self) -> str:
        """Sugere um nome único para o caminho."""
        from datetime import datetime
        
        base_name = datetime.now().strftime("caminho_%Y%m%d_%H%M%S")
        path_file = os.path.join(PATHS_DIR, f"{base_name}.json")
        
        # Se já existir, adicionar contador
        counter = 1
        while os.path.exists(path_file):
            name = f"{base_name}_{counter}"
            path_file = os.path.join(PATHS_DIR, f"{name}.json")
            counter += 1
        
        return base_name if counter == 1 else f"{base_name}_{counter-1}"