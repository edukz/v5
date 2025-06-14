"""
Testes para a implementação do PathCache
"""
import pytest
import time
import sys
import os

# Adicionar diretório raiz ao path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'movement'))

from movement.movement_utils_simple import PathCache, AStar


class TestPathCache:
    """Testes para a classe PathCache"""
    
    def test_cache_initialization(self):
        """Testa inicialização do cache"""
        cache = PathCache(max_size=50, ttl=10.0)
        assert cache.max_size == 50
        assert cache.ttl == 10.0
        assert cache.hits == 0
        assert cache.misses == 0
        assert len(cache.cache) == 0
    
    def test_cache_miss_and_put(self):
        """Testa cache miss e armazenamento"""
        cache = PathCache()
        start = (0, 0)
        goal = (5, 5)
        obstacles = {(2, 2), (3, 3)}
        
        # Primeira busca deve ser miss
        result = cache.get(start, goal, obstacles)
        assert result is None
        assert cache.misses == 1
        assert cache.hits == 0
        
        # Armazenar caminho
        path = [(1, 1), (2, 1), (3, 2), (4, 3), (5, 4), (5, 5)]
        cache.put(start, goal, obstacles, path)
        assert len(cache.cache) == 1
    
    def test_cache_hit(self):
        """Testa cache hit"""
        cache = PathCache()
        start = (0, 0)
        goal = (5, 5)
        obstacles = {(2, 2), (3, 3)}
        path = [(1, 1), (2, 1), (3, 2), (4, 3), (5, 4), (5, 5)]
        
        # Armazenar e buscar
        cache.put(start, goal, obstacles, path)
        result = cache.get(start, goal, obstacles)
        
        assert result == path
        assert cache.hits == 1
        assert cache.misses == 0
    
    def test_cache_expiration(self):
        """Testa expiração de entradas do cache"""
        cache = PathCache(ttl=0.1)  # 100ms TTL
        start = (0, 0)
        goal = (5, 5)
        obstacles = {(2, 2)}
        path = [(1, 1), (2, 1), (3, 2), (4, 3), (5, 5)]
        
        cache.put(start, goal, obstacles, path)
        
        # Busca imediata deve funcionar
        assert cache.get(start, goal, obstacles) == path
        
        # Após expiração, deve retornar None
        time.sleep(0.15)
        assert cache.get(start, goal, obstacles) is None
        assert len(cache.cache) == 0  # Entrada removida
    
    def test_cache_lru_eviction(self):
        """Testa evicção LRU quando cache está cheio"""
        cache = PathCache(max_size=3)
        
        # Adicionar 3 entradas
        for i in range(3):
            cache.put((0, 0), (i, i), set(), [(i, i)])
        
        assert len(cache.cache) == 3
        
        # Adicionar 4ª entrada deve remover a mais antiga
        cache.put((0, 0), (3, 3), set(), [(3, 3)])
        assert len(cache.cache) == 3
        
        # Primeira entrada deve ter sido removida
        assert cache.get((0, 0), (0, 0), set()) is None
    
    def test_invalidate_region(self):
        """Testa invalidação de região"""
        cache = PathCache()
        
        # Adicionar vários caminhos
        path1 = [(0, 0), (1, 1), (2, 2), (3, 3)]
        path2 = [(5, 5), (6, 6), (7, 7)]
        path3 = [(10, 10), (11, 11)]
        
        cache.put((0, 0), (3, 3), set(), path1)
        cache.put((5, 5), (7, 7), set(), path2)
        cache.put((10, 10), (11, 11), set(), path3)
        
        assert len(cache.cache) == 3
        
        # Invalidar região ao redor de (2, 2)
        cache.invalidate_region((2, 2), radius=2)
        
        # path1 deve ser removido, path2 e path3 devem permanecer
        assert cache.get((0, 0), (3, 3), set()) is None
        assert cache.get((5, 5), (7, 7), set()) == path2
        assert cache.get((10, 10), (11, 11), set()) == path3
    
    def test_cache_stats(self):
        """Testa estatísticas do cache"""
        cache = PathCache(max_size=10)
        
        # Gerar alguns hits e misses
        cache.put((0, 0), (1, 1), set(), [(1, 1)])
        cache.get((0, 0), (1, 1), set())  # hit
        cache.get((0, 0), (2, 2), set())  # miss
        cache.get((0, 0), (1, 1), set())  # hit
        
        stats = cache.get_stats()
        assert stats['hits'] == 2
        assert stats['misses'] == 1
        assert stats['total'] == 3
        assert stats['hit_rate'] == pytest.approx(66.67, rel=0.1)
        assert stats['size'] == 1
        assert stats['max_size'] == 10
    
    def test_different_obstacles_different_cache(self):
        """Testa que obstáculos diferentes geram entradas diferentes no cache"""
        cache = PathCache()
        start = (0, 0)
        goal = (5, 5)
        
        obstacles1 = {(2, 2)}
        obstacles2 = {(3, 3)}
        
        path1 = [(1, 1), (2, 1), (3, 2), (4, 3), (5, 5)]
        path2 = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]
        
        cache.put(start, goal, obstacles1, path1)
        cache.put(start, goal, obstacles2, path2)
        
        # Deve ter 2 entradas diferentes
        assert len(cache.cache) == 2
        assert cache.get(start, goal, obstacles1) == path1
        assert cache.get(start, goal, obstacles2) == path2
    
    def test_astar_with_cache(self):
        """Testa integração do AStar com cache"""
        cache = PathCache()
        start = (0, 0)
        goal = (5, 5)
        obstacles = {(2, 2), (3, 3)}
        
        # Primeira execução - deve calcular
        path1 = AStar.find_path(start, goal, obstacles, path_cache=cache)
        assert cache.misses == 1
        assert cache.hits == 0
        
        # Segunda execução - deve usar cache
        path2 = AStar.find_path(start, goal, obstacles, path_cache=cache)
        assert path1 == path2
        assert cache.hits == 1
        assert cache.misses == 1
    
    def test_cache_clear(self):
        """Testa limpeza do cache"""
        cache = PathCache()
        
        # Adicionar algumas entradas
        for i in range(5):
            cache.put((0, 0), (i, i), set(), [(i, i)])
        
        assert len(cache.cache) == 5
        
        cache.clear()
        assert len(cache.cache) == 0
        assert len(cache.access_order) == 0
    
    def test_reset_stats(self):
        """Testa reset de estatísticas"""
        cache = PathCache()
        
        # Gerar algumas estatísticas
        cache.get((0, 0), (1, 1), set())  # miss
        cache.put((0, 0), (1, 1), set(), [(1, 1)])
        cache.get((0, 0), (1, 1), set())  # hit
        
        assert cache.hits == 1
        assert cache.misses == 1
        
        cache.reset_stats()
        assert cache.hits == 0
        assert cache.misses == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])