"""
Cache para armazenar caminhos calculados e evitar recálculos desnecessários.
Melhora significativamente a performance em rotas repetitivas.
THREAD-SAFE: Todas as operações são protegidas por locks.
"""
import time
import threading
from typing import Dict, List, Tuple, Optional, Set
from collections import deque
from utils.unified_logging import get_module_logger


class PathCache:
    """
    Cache para armazenar caminhos calculados e evitar recálculos desnecessários.
    Melhora significativamente a performance em rotas repetitivas.
    """
    def __init__(self, max_size: int = 100, ttl: float = 30.0):
        """
        Inicializa o cache de pathfinding thread-safe.
        
        Args:
            max_size: Número máximo de caminhos armazenados
            ttl: Time-to-live em segundos para cada entrada do cache
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.cache = {}  # {(start, goal, obstacles_hash): (path, timestamp)}
        self.max_size = max_size
        self.ttl = ttl
        self.hits = 0
        self.misses = 0
        self.access_order = deque()  # Para implementar LRU
        
        # Thread safety - usando RLock para permitir re-entrada
        self._lock = threading.RLock()
        
        self.logger.info(f"PathCache inicializado: max_size={max_size}, ttl={ttl}s")
        
    def _hash_obstacles(self, obstacles: Set[Tuple[int, int]]) -> int:
        """Cria hash dos obstáculos para usar como chave."""
        # Converter set para lista ordenada para hash consistente
        sorted_obstacles = sorted(list(obstacles))
        return hash(tuple(sorted_obstacles))
    
    def get(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]]) -> Optional[List[Tuple[int, int]]]:
        """
        Busca um caminho no cache de forma thread-safe.
        
        Returns:
            Caminho se encontrado e válido, None caso contrário
        """
        with self._lock:
            obstacles_hash = self._hash_obstacles(obstacles)
            key = (start, goal, obstacles_hash)
            
            if key in self.cache:
                path, timestamp = self.cache[key]
                # Verificar se ainda está válido (não expirou)
                if time.time() - timestamp < self.ttl:
                    self.hits += 1
                    # Atualizar ordem de acesso (LRU)
                    if key in self.access_order:
                        self.access_order.remove(key)
                    self.access_order.append(key)
                    self.logger.debug(f"Cache HIT: caminho de {start} para {goal} ({len(path)} passos)")
                    return path.copy()  # Retornar cópia para evitar modificações
                else:
                    # Entrada expirada, remover
                    del self.cache[key]
                    if key in self.access_order:
                        self.access_order.remove(key)
                    self.logger.debug(f"Cache EXPIRED: entrada de {start} para {goal} removida")
            
            self.misses += 1
            self.logger.debug(f"Cache MISS: caminho de {start} para {goal} não encontrado")
            return None
    
    def put(self, start: Tuple[int, int], goal: Tuple[int, int], 
            obstacles: Set[Tuple[int, int]], path: List[Tuple[int, int]]) -> None:
        """
        Armazena um caminho no cache de forma thread-safe.
        """
        with self._lock:
            obstacles_hash = self._hash_obstacles(obstacles)
            key = (start, goal, obstacles_hash)
            
            # Se o cache está cheio, remover entrada mais antiga (LRU)
            if len(self.cache) >= self.max_size and key not in self.cache:
                if self.access_order:
                    oldest_key = self.access_order.popleft()
                    # Verificar se a chave ainda existe antes de deletar
                    if oldest_key in self.cache:
                        del self.cache[oldest_key]
                        self.logger.debug(f"Cache EVICTION: entrada mais antiga removida (LRU)")
            
            # Armazenar novo caminho
            self.cache[key] = (path.copy(), time.time())
            if key in self.access_order:
                self.access_order.remove(key)
            self.access_order.append(key)
            self.logger.debug(f"Cache STORE: caminho de {start} para {goal} armazenado ({len(path)} passos)")
    
    def invalidate_region(self, center: Tuple[int, int], radius: int = 5) -> None:
        """
        Invalida caminhos que passam por uma região específica de forma thread-safe.
        Útil quando novos obstáculos são detectados.
        """
        with self._lock:
            keys_to_remove = []
            
            # Criar cópia das chaves para evitar modificação durante iteração
            cache_keys = list(self.cache.keys())
            
            for key in cache_keys:
                if key in self.cache:  # Verificar se ainda existe
                    start, goal, _ = key
                    path, _ = self.cache[key]
                    
                    # Verificar se algum ponto do caminho está na região
                    for pos in path:
                        if abs(pos[0] - center[0]) <= radius and abs(pos[1] - center[1]) <= radius:
                            keys_to_remove.append(key)
                            break
            
            # Remover caminhos invalidados
            if keys_to_remove:
                self.logger.debug(f"Cache INVALIDATION: {len(keys_to_remove)} caminhos invalidados "
                                f"por obstáculo em {center} (raio={radius})")
                for key in keys_to_remove:
                    if key in self.cache:
                        del self.cache[key]
                    if key in self.access_order:
                        self.access_order.remove(key)
    
    def clear(self) -> None:
        """Limpa todo o cache de forma thread-safe."""
        with self._lock:
            cache_size = len(self.cache)
            self.cache.clear()
            self.access_order.clear()
            self.logger.info(f"Cache limpo: {cache_size} entradas removidas")
            # Não resetar estatísticas aqui - usar reset_stats() se necessário
    
    def get_stats(self) -> Dict[str, float]:
        """
        Retorna estatísticas do cache.
        """
        with self._lock:
            total = self.hits + self.misses
            hit_rate = (self.hits / total * 100) if total > 0 else 0
            
            return {
                'hits': self.hits,
                'misses': self.misses,
                'total': total,
                'hit_rate': hit_rate,
                'size': len(self.cache),
                'max_size': self.max_size
            }
    
    def reset_stats(self) -> None:
        """Reseta as estatísticas de hits/misses."""
        with self._lock:
            self.hits = 0
            self.misses = 0