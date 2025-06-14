"""
Repository Interfaces
====================

Interfaces para persistência e recuperação de dados.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime
from ..entities.detection_area import DetectionRegion, AreaProfile
from ..entities.gm_profile import GMProfile
from ..entities.detection_result import DetectionResult, DetectionSession


class IAreaRepository(ABC):
    """Interface para repositório de áreas de detecção."""
    
    @abstractmethod
    async def save_region(self, region: DetectionRegion) -> None:
        """Salva região de detecção."""
        pass
    
    @abstractmethod
    async def get_region(self, region_id: str) -> Optional[DetectionRegion]:
        """Obtém região por ID."""
        pass
    
    @abstractmethod
    async def get_regions_by_type(self, area_type: str) -> List[DetectionRegion]:
        """Obtém regiões por tipo."""
        pass
    
    @abstractmethod
    async def get_all_regions(self) -> List[DetectionRegion]:
        """Obtém todas as regiões."""
        pass
    
    @abstractmethod
    async def delete_region(self, region_id: str) -> bool:
        """Remove região."""
        pass
    
    @abstractmethod
    async def save_profile(self, profile: AreaProfile) -> None:
        """Salva perfil de áreas."""
        pass
    
    @abstractmethod
    async def get_profile(self, profile_id: str) -> Optional[AreaProfile]:
        """Obtém perfil por ID."""
        pass
    
    @abstractmethod
    async def get_active_profile(self) -> Optional[AreaProfile]:
        """Obtém perfil ativo."""
        pass
    
    @abstractmethod
    async def set_active_profile(self, profile_id: str) -> bool:
        """Define perfil ativo."""
        pass
    
    @abstractmethod
    async def get_all_profiles(self) -> List[AreaProfile]:
        """Obtém todos os perfis."""
        pass


class IGMProfileRepository(ABC):
    """Interface para repositório de perfis de GM."""
    
    @abstractmethod
    async def save_profile(self, profile: GMProfile) -> None:
        """Salva perfil de GM."""
        pass
    
    @abstractmethod
    async def get_profile(self, profile_id: str) -> Optional[GMProfile]:
        """Obtém perfil por ID."""
        pass
    
    @abstractmethod
    async def get_all_profiles(self) -> List[GMProfile]:
        """Obtém todos os perfis."""
        pass
    
    @abstractmethod
    async def get_enabled_profiles(self) -> List[GMProfile]:
        """Obtém perfis habilitados."""
        pass
    
    @abstractmethod
    async def delete_profile(self, profile_id: str) -> bool:
        """Remove perfil."""
        pass
    
    @abstractmethod
    async def update_profile(self, profile: GMProfile) -> None:
        """Atualiza perfil existente."""
        pass


class IDetectionHistoryRepository(ABC):
    """Interface para repositório de histórico de detecções."""
    
    @abstractmethod
    async def save_result(self, result: DetectionResult) -> None:
        """Salva resultado de detecção."""
        pass
    
    @abstractmethod
    async def get_result(self, result_id: str) -> Optional[DetectionResult]:
        """Obtém resultado por ID."""
        pass
    
    @abstractmethod
    async def get_results_by_date_range(self, start_date: datetime, end_date: datetime) -> List[DetectionResult]:
        """Obtém resultados por período."""
        pass
    
    @abstractmethod
    async def get_recent_results(self, limit: int = 100) -> List[DetectionResult]:
        """Obtém resultados recentes."""
        pass
    
    @abstractmethod
    async def get_positive_detections(self, limit: int = 50) -> List[DetectionResult]:
        """Obtém apenas detecções positivas."""
        pass
    
    @abstractmethod
    async def delete_old_results(self, older_than: datetime) -> int:
        """Remove resultados antigos."""
        pass
    
    @abstractmethod
    async def save_session(self, session: DetectionSession) -> None:
        """Salva sessão de detecção."""
        pass
    
    @abstractmethod
    async def get_session(self, session_id: str) -> Optional[DetectionSession]:
        """Obtém sessão por ID."""
        pass
    
    @abstractmethod
    async def get_active_session(self) -> Optional[DetectionSession]:
        """Obtém sessão ativa."""
        pass


class IConfigRepository(ABC):
    """Interface para repositório de configurações."""
    
    @abstractmethod
    async def save_config(self, key: str, config: Dict[str, Any]) -> None:
        """Salva configuração."""
        pass
    
    @abstractmethod
    async def get_config(self, key: str) -> Optional[Dict[str, Any]]:
        """Obtém configuração por chave."""
        pass
    
    @abstractmethod
    async def get_all_configs(self) -> Dict[str, Dict[str, Any]]:
        """Obtém todas as configurações."""
        pass
    
    @abstractmethod
    async def delete_config(self, key: str) -> bool:
        """Remove configuração."""
        pass
    
    @abstractmethod
    async def backup_configs(self, backup_path: str) -> bool:
        """Faz backup das configurações."""
        pass
    
    @abstractmethod
    async def restore_configs(self, backup_path: str) -> bool:
        """Restaura configurações do backup."""
        pass


class ITemplateRepository(ABC):
    """Interface para repositório de templates."""
    
    @abstractmethod
    async def save_template(self, name: str, template_data: bytes, metadata: Dict[str, Any]) -> None:
        """Salva template."""
        pass
    
    @abstractmethod
    async def get_template(self, name: str) -> Optional[bytes]:
        """Obtém template por nome."""
        pass
    
    @abstractmethod
    async def get_template_metadata(self, name: str) -> Optional[Dict[str, Any]]:
        """Obtém metadados do template."""
        pass
    
    @abstractmethod
    async def get_all_templates(self) -> List[str]:
        """Obtém nomes de todos os templates."""
        pass
    
    @abstractmethod
    async def delete_template(self, name: str) -> bool:
        """Remove template."""
        pass
    
    @abstractmethod
    async def template_exists(self, name: str) -> bool:
        """Verifica se template existe."""
        pass
