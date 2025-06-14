"""
Area Repository
===============

Repositório para persistência de áreas de detecção.
"""

import json
import logging
import time
from typing import Dict, List, Optional, Any
from pathlib import Path

from gm_detection_v2.core.entities.detection_area import DetectionRegion
from gm_detection_v2.core.interfaces.repositories import IAreaRepository
from gm_detection_v2.utils.secure_paths import secure_paths


class JsonAreaRepository(IAreaRepository):
    """Repositório de áreas usando arquivos JSON."""
    
    def __init__(self, storage_filename: str = "areas.json"):
        self.logger = logging.getLogger(f"{__name__}.JsonAreaRepository")
        
        # Usar sistema de caminhos seguros
        self.storage_path = secure_paths.get_data_path(storage_filename)
        if self.storage_path is None:
            raise ValueError(f"Não foi possível obter caminho seguro para {storage_filename}")
        
        self.logger.info(f"JsonAreaRepository inicializado com: {self.storage_path}")
        
        # Cache em memória
        self._areas_cache: Dict[str, DetectionRegion] = {}
        self._load_areas()
    
    def _load_areas(self) -> None:
        """Carrega áreas do arquivo JSON."""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for area_data in data.get("areas", []):
                    area = DetectionRegion.from_dict(area_data)
                    self._areas_cache[area.name] = area
                
                self.logger.info(f"Loaded {len(self._areas_cache)} areas from {self.storage_path}")
            else:
                self.logger.info("No existing areas file found, starting with empty cache")
                self._save_areas()
        
        except Exception as e:
            self.logger.error(f"Error loading areas: {e}")
            self._areas_cache = {}
    
    def _save_areas(self) -> None:
        """Salva áreas no arquivo JSON."""
        try:
            data = {
                "areas": [area.to_dict() for area in self._areas_cache.values()],
                "metadata": {
                    "total_areas": len(self._areas_cache),
                    "last_updated": str(time.time())
                }
            }
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"Saved {len(self._areas_cache)} areas to {self.storage_path}")
        
        except Exception as e:
            self.logger.error(f"Error saving areas: {e}")
    
    async def save_area(self, area: DetectionRegion) -> bool:
        """Salva uma área de detecção."""
        try:
            self._areas_cache[area.name] = area
            self._save_areas()
            self.logger.info(f"Saved area: {area.name}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving area {area.name}: {e}")
            return False
    
    async def get_area(self, name: str) -> Optional[DetectionRegion]:
        """Recupera uma área por nome."""
        return self._areas_cache.get(name)
    
    async def get_all_areas(self) -> List[DetectionRegion]:
        """Recupera todas as áreas."""
        return list(self._areas_cache.values())
    
    async def delete_area(self, name: str) -> bool:
        """Remove uma área."""
        try:
            if name in self._areas_cache:
                del self._areas_cache[name]
                self._save_areas()
                self.logger.info(f"Deleted area: {name}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error deleting area {name}: {e}")
            return False
    
    async def area_exists(self, name: str) -> bool:
        """Verifica se uma área existe."""
        return name in self._areas_cache
    
    async def get_areas_by_type(self, area_type: str) -> List[DetectionRegion]:
        """Recupera áreas por tipo."""
        return [area for area in self._areas_cache.values() if area.type == area_type]