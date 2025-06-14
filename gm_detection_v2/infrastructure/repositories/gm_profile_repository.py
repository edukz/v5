"""
GM Profile Repository
=====================

Repositório para persistência de perfis de GM.
"""

import json
import logging
import time
from typing import Dict, List, Optional, Any
from pathlib import Path

from gm_detection_v2.core.entities.gm_profile import GMProfile
from gm_detection_v2.core.interfaces.repositories import IGMProfileRepository
from gm_detection_v2.utils.secure_paths import secure_paths


class JsonGMProfileRepository(IGMProfileRepository):
    """Repositório de perfis GM usando arquivos JSON."""
    
    def __init__(self, storage_filename: str = "gm_profiles.json"):
        self.logger = logging.getLogger(f"{__name__}.JsonGMProfileRepository")
        
        # Usar sistema de caminhos seguros
        self.storage_path = secure_paths.get_data_path(storage_filename)
        if self.storage_path is None:
            raise ValueError(f"Não foi possível obter caminho seguro para {storage_filename}")
        
        self.logger.info(f"JsonGMProfileRepository inicializado com: {self.storage_path}")
        
        # Cache em memória
        self._profiles_cache: Dict[str, GMProfile] = {}
        self._load_profiles()
    
    def _load_profiles(self) -> None:
        """Carrega perfis do arquivo JSON."""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for profile_data in data.get("profiles", []):
                    profile = GMProfile.from_dict(profile_data)
                    self._profiles_cache[profile.name] = profile
                
                self.logger.info(f"Loaded {len(self._profiles_cache)} GM profiles from {self.storage_path}")
            else:
                # Criar perfil padrão
                default_profile = GMProfile(name="default")
                self._profiles_cache["default"] = default_profile
                self.logger.info("No existing profiles file found, created default profile")
                self._save_profiles()
        
        except Exception as e:
            self.logger.error(f"Error loading GM profiles: {e}")
            # Criar perfil padrão em caso de erro
            default_profile = GMProfile(name="default")
            self._profiles_cache = {"default": default_profile}
    
    def _save_profiles(self) -> None:
        """Salva perfis no arquivo JSON."""
        try:
            data = {
                "profiles": [profile.to_dict() for profile in self._profiles_cache.values()],
                "metadata": {
                    "total_profiles": len(self._profiles_cache),
                    "last_updated": time.time()
                }
            }
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"Saved {len(self._profiles_cache)} profiles to {self.storage_path}")
        
        except Exception as e:
            self.logger.error(f"Error saving GM profiles: {e}")
    
    async def save_profile(self, profile: GMProfile) -> bool:
        """Salva um perfil de GM."""
        try:
            self._profiles_cache[profile.name] = profile
            self._save_profiles()
            self.logger.info(f"Saved GM profile: {profile.name}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving GM profile {profile.name}: {e}")
            return False
    
    async def get_profile(self, name: str) -> Optional[GMProfile]:
        """Recupera um perfil por nome."""
        return self._profiles_cache.get(name)
    
    async def get_all_profiles(self) -> List[GMProfile]:
        """Recupera todos os perfis."""
        return list(self._profiles_cache.values())
    
    async def delete_profile(self, name: str) -> bool:
        """Remove um perfil."""
        try:
            if name in self._profiles_cache and name != "default":  # Não permitir deletar o padrão
                del self._profiles_cache[name]
                self._save_profiles()
                self.logger.info(f"Deleted GM profile: {name}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error deleting GM profile {name}: {e}")
            return False
    
    async def profile_exists(self, name: str) -> bool:
        """Verifica se um perfil existe."""
        return name in self._profiles_cache
    
    async def get_default_profile(self) -> GMProfile:
        """Recupera o perfil padrão."""
        default = self._profiles_cache.get("default")
        if default is None:
            # Criar perfil padrão se não existir
            default = GMProfile(name="default")
            await self.save_profile(default)
        return default
    
    async def update_profile(self, name: str, updates: Dict[str, Any]) -> bool:
        """Atualiza um perfil existente."""
        try:
            if name not in self._profiles_cache:
                return False
            
            profile = self._profiles_cache[name]
            
            # Atualizar campos específicos
            if "keywords" in updates:
                profile.keywords.extend(updates["keywords"])
            
            if "chat_patterns" in updates:
                profile.chat_patterns.update(updates["chat_patterns"])
            
            if "color_patterns" in updates:
                profile.color_patterns.extend(updates["color_patterns"])
            
            # Salvar mudanças
            self._save_profiles()
            self.logger.info(f"Updated GM profile: {name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating GM profile {name}: {e}")
            return False