"""
Cache Integration
================

Integração com o sistema de cache unificado.
"""

import logging
from typing import Any, Optional, Dict

from gm_detection_v2.core.interfaces.services import ICacheService


class UnifiedCacheAdapter(ICacheService):
    """Adaptador para o sistema de cache unificado."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.UnifiedCacheAdapter")
        self._cache_manager = None
        self._initialize_cache()
    
    def _initialize_cache(self) -> None:
        """Inicializa conexão com o cache unificado."""
        try:
            # Importar o gerenciador de cache unificado
            from cache.unified_manager import UnifiedCacheManager
            from cache import get_cache_manager
            
            # Tentar obter instância existente ou criar nova
            try:
                self._cache_manager = get_cache_manager()
                self.logger.info("Connected to existing cache manager")
            except:
                # Criar nova instância se não existir
                self._cache_manager = UnifiedCacheManager()
                self.logger.info("Created new cache manager instance")
                
        except ImportError as e:
            self.logger.error(f"Failed to import cache system: {e}")
            self._cache_manager = None
        except Exception as e:
            self.logger.error(f"Error initializing cache: {e}")
            self._cache_manager = None
    
    async def get(self, cache_name: str, key: str) -> Optional[Any]:
        """Obtém valor do cache."""
        if not self.is_available():
            return None
        
        try:
            return self._cache_manager.get(cache_name, key)
        except Exception as e:
            self.logger.error(f"Error getting cache value: {e}")
            return None
    
    async def put(self, cache_name: str, key: str, value: Any) -> None:
        """Armazena valor no cache."""
        if not self.is_available():
            return
        
        try:
            self._cache_manager.put(cache_name, key, value)
        except Exception as e:
            self.logger.error(f"Error putting cache value: {e}")
    
    async def invalidate(self, cache_name: str, key: str) -> bool:
        """Invalida entrada do cache."""
        if not self.is_available():
            return False
        
        try:
            # Usar o novo método invalidate do UnifiedCacheManager
            return self._cache_manager.invalidate(cache_name, key)
        except Exception as e:
            self.logger.error(f"Error invalidating cache: {e}")
            return False
    
    async def clear_cache(self, cache_name: str) -> None:
        """Limpa cache específico."""
        if not self.is_available():
            return
        
        try:
            self._cache_manager.clear(cache_name)
        except Exception as e:
            self.logger.error(f"Error clearing cache: {e}")
    
    def get_cache_stats(self, cache_name: str) -> Dict[str, Any]:
        """Obtém estatísticas do cache."""
        if not self.is_available():
            return {}
        
        try:
            return self._cache_manager.get_cache_stats(cache_name)
        except Exception as e:
            self.logger.error(f"Error getting cache stats: {e}")
            return {}
    
    def is_available(self) -> bool:
        """Verifica se cache está disponível."""
        return self._cache_manager is not None
    
    def get_global_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas globais do cache."""
        if not self.is_available():
            return {}
        
        try:
            return self._cache_manager.get_global_stats()
        except Exception as e:
            self.logger.error(f"Error getting global stats: {e}")
            return {}


class GMDetectionCacheHelper:
    """Helper para operações de cache específicas do GM Detection."""
    
    def __init__(self, cache_adapter: UnifiedCacheAdapter):
        self.cache = cache_adapter
        self.logger = logging.getLogger(f"{__name__}.GMDetectionCacheHelper")
    
    async def cache_screenshot(self, region_key: str, image_data: Any) -> None:
        """Armazena screenshot em cache."""
        cache_key = f"gm_screenshot_{region_key}"
        await self.cache.put("screenshots", cache_key, image_data)
    
    async def get_cached_screenshot(self, region_key: str) -> Optional[Any]:
        """Obtém screenshot do cache."""
        cache_key = f"gm_screenshot_{region_key}"
        return await self.cache.get("screenshots", cache_key)
    
    async def cache_detection_result(self, detector_name: str, region_key: str, result: Dict[str, Any]) -> None:
        """Armazena resultado de detecção em cache."""
        cache_key = f"gm_detection_{detector_name}_{region_key}"
        await self.cache.put("gm_detection", cache_key, result)
    
    async def get_cached_detection_result(self, detector_name: str, region_key: str) -> Optional[Dict[str, Any]]:
        """Obtém resultado de detecção do cache."""
        cache_key = f"gm_detection_{detector_name}_{region_key}"
        return await self.cache.get("gm_detection", cache_key)
    
    async def cache_template(self, template_name: str, template_data: Any) -> None:
        """Armazena template em cache de longa duração."""
        await self.cache.put("templates", template_name, template_data)
    
    async def get_cached_template(self, template_name: str) -> Optional[Any]:
        """Obtém template do cache."""
        return await self.cache.get("templates", template_name)
    
    async def cache_ocr_result(self, image_hash: str, text_result: str) -> None:
        """Armazena resultado de OCR com estabilização."""
        await self.cache.put("ocr", image_hash, text_result)
    
    async def get_cached_ocr_result(self, image_hash: str) -> Optional[str]:
        """Obtém resultado de OCR do cache estabilizado."""
        return await self.cache.get("ocr", image_hash)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Obtém resumo de performance do cache para GM Detection."""
        if not self.cache.is_available():
            return {"cache_available": False}
        
        summary = {"cache_available": True}
        
        # Estatísticas por tipo de cache usado pelo GM Detection
        for cache_type in ["gm_detection", "screenshots", "templates", "ocr"]:
            stats = self.cache.get_cache_stats(cache_type)
            if stats:
                summary[cache_type] = {
                    "hit_rate": stats.get("stats", {}).get("hit_rate", 0),
                    "size": stats.get("size", 0),
                    "avg_get_time_ms": stats.get("performance", {}).get("avg_get_time_ms", 0)
                }
        
        return summary
    
    async def clear_gm_detection_cache(self) -> None:
        """Limpa todos os caches relacionados ao GM Detection."""
        if not self.cache.is_available():
            return
        
        try:
            # Limpar caches específicos do GM Detection
            await self.cache.clear_cache("gm_detection")
            await self.cache.clear_cache("screenshots")
            self.logger.info("GM Detection cache cleared")
        except Exception as e:
            self.logger.error(f"Error clearing GM Detection cache: {e}")
    
    async def warm_up_cache(self) -> None:
        """Aquece o cache com dados comuns."""
        self.logger.info("Warming up GM Detection cache...")
        
        # Aqui poderíamos pré-carregar templates comuns, 
        # configurações, etc.
        # Por enquanto, apenas log
        
        self.logger.info("GM Detection cache warm-up completed")


def create_cache_integration() -> tuple[UnifiedCacheAdapter, GMDetectionCacheHelper]:
    """Factory para criar integração completa de cache."""
    cache_adapter = UnifiedCacheAdapter()
    cache_helper = GMDetectionCacheHelper(cache_adapter)
    return cache_adapter, cache_helper
