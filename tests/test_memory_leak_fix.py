"""
Testes para verificar que memory leaks do PathCache foram resolvidos.
"""

import pytest
import time
import threading
from unittest.mock import patch
import sys
import os
from utils.ui_logger import info, success, error, warning, header, separator

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from movement.pathfinding.cache_improved import PathCacheImproved


class TestMemoryLeakFixes:
    """Testes para verificar correção de memory leaks."""
    
    def test_automatic_garbage_collection(self):
        """Testa que garbage collection remove entradas expiradas automaticamente."""
        cache = PathCacheImproved(max_size=100, ttl=0.1, gc_interval=0.2)
        
        try:
            cache.start_garbage_collection()
            
            # Adicionar algumas entradas
            for i in range(10):
                cache.put((0, 0), (i, i), set(), [(0, 0), (i, i)])
            
            assert len(cache.cache) == 10
            
            # Esperar TTL expirar
            time.sleep(0.15)
            
            # Esperar GC rodar
            time.sleep(0.25)
            
            # Entradas devem ter sido removidas por GC
            assert len(cache.cache) == 0
            assert cache.stats.expired_removed > 0
            
        finally:
            cache.stop_garbage_collection()
    
    def test_memory_limit_enforcement(self):
        """Testa que cache respeita limite de memória."""
        # Set a very low memory limit to force cleanup
        cache = PathCacheImproved(max_size=1000, ttl=300.0, max_memory_mb=0.001)  # 1KB limit
        
        # Adicionar caminhos extremamente grandes
        # Cada coordenada ocupa ~56 bytes (tuple com 2 ints)
        large_path = [(i, j) for i in range(500) for j in range(20)]  # 10000 coordenadas
        
        # Add multiple large paths
        for i in range(10):
            obstacles = {(k, k) for k in range(100)}  # Large obstacle set too
            cache.put((i, 0), (i*100, i*100), obstacles, large_path)
        
        # Force garbage collection to trigger memory check
        gc_stats = cache.force_garbage_collection()
        
        # Get stats before checking
        stats = cache.get_detailed_stats()
        info(f"Debug - Memory usage: {stats['memory_usage_mb']:.4f} MB, Limit: {stats['max_memory_mb']:.4f} MB")
        info(f"Debug - Cache size: {stats['cache_size']}, LRU removed: {stats['lru_removed']}")
        info(f"Debug - GC removed: {gc_stats['entries_removed']}")
        
        # With such a low memory limit, cache should be almost empty
        assert stats['cache_size'] <= 1, f"Cache should have at most 1 entry with 1KB limit, has {stats['cache_size']}"
        assert gc_stats['entries_removed'] > 0, "GC should have removed entries due to memory limit"
    
    def test_proactive_expiry_cleanup(self):
        """Testa que entradas expiradas são removidas proativamente."""
        cache = PathCacheImproved(max_size=100, ttl=0.1)
        
        # Adicionar entradas
        for i in range(5):
            cache.put((0, 0), (i, i), set(), [(0, 0), (i, i)])
        
        assert len(cache.cache) == 5
        
        # Esperar expirar
        time.sleep(0.15)
        
        # Forçar GC
        gc_stats = cache.force_garbage_collection()
        
        # Entradas expiradas devem ter sido removidas
        assert len(cache.cache) == 0
        assert gc_stats['entries_removed'] == 5
    
    def test_memory_usage_tracking(self):
        """Testa monitoramento de uso de memória."""
        cache = PathCacheImproved(max_size=100, ttl=30.0)
        
        # Cache vazio deve ter uso mínimo
        stats = cache.get_detailed_stats()
        assert stats['memory_usage_mb'] == 0
        
        # Adicionar algumas entradas
        for i in range(10):
            path = [(j, j) for j in range(i + 1, i + 21)]  # 20 coordenadas cada
            cache.put((0, 0), (i, i), set(), path)
        
        # Deve reportar uso de memória
        stats = cache.get_detailed_stats()
        assert stats['memory_usage_mb'] > 0
        assert stats['cache_size'] == 10
    
    def test_thread_safety(self):
        """Testa que cache é thread-safe."""
        cache = PathCacheImproved(max_size=1000, ttl=10.0)
        errors = []
        
        def worker(thread_id):
            try:
                for i in range(100):
                    # Misturar operações
                    if i % 3 == 0:
                        cache.put((thread_id, i), (thread_id + 1, i + 1), 
                                set(), [(thread_id, i), (thread_id + 1, i + 1)])
                    elif i % 3 == 1:
                        cache.get((thread_id, i - 1), (thread_id + 1, i), set())
                    else:
                        cache.invalidate_region((thread_id, i), radius=2)
            except Exception as e:
                errors.append(e)
        
        # Executar múltiplas threads
        threads = []
        for t in range(5):
            thread = threading.Thread(target=worker, args=(t,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        assert len(errors) == 0, f"Thread safety errors: {errors}"
    
    def test_no_memory_growth_long_session(self):
        """Testa que memória não cresce indefinidamente em sessão longa."""
        cache = PathCacheImproved(max_size=50, ttl=0.5, gc_interval=0.3)
        
        try:
            cache.start_garbage_collection()
            
            initial_memory = 0
            max_memory = 0
            
            # Simular sessão longa com muitos caminhos
            for cycle in range(10):
                # Adicionar batch de caminhos
                for i in range(20):
                    unique_id = cycle * 20 + i
                    path = [(j, j) for j in range(unique_id, unique_id + 10)]
                    cache.put((0, 0), (unique_id, unique_id), set(), path)
                
                # Medir memória
                stats = cache.get_detailed_stats()
                current_memory = stats['memory_usage_mb']
                
                if cycle == 0:
                    initial_memory = current_memory
                
                max_memory = max(max_memory, current_memory)
                
                # Esperar um pouco para GC rodar
                time.sleep(0.4)
            
            # Memória não deve crescer indefinidamente
            final_stats = cache.get_detailed_stats()
            final_memory = final_stats['memory_usage_mb']
            
            # Com TTL de 0.5s e GC de 0.3s, a memória deve estar controlada
            assert final_memory < max_memory * 1.5, \
                f"Memory grew too much: {initial_memory} -> {final_memory} (max: {max_memory})"
            
            # Deve ter removido entradas expiradas
            assert cache.stats.expired_removed > 0
            
        finally:
            cache.stop_garbage_collection()
    
    def test_lru_eviction_working(self):
        """Testa que LRU eviction funciona corretamente."""
        cache = PathCacheImproved(max_size=3, ttl=30.0)
        
        # Adicionar 3 entradas (limite)
        cache.put((0, 0), (1, 1), set(), [(0, 0), (1, 1)])  # Será removida (LRU)
        cache.put((0, 0), (2, 2), set(), [(0, 0), (2, 2)])
        cache.put((0, 0), (3, 3), set(), [(0, 0), (3, 3)])
        
        assert len(cache.cache) == 3
        
        # Acessar uma para torná-la mais recente
        cache.get((0, 0), (2, 2), set())
        
        # Adicionar nova entrada (deve remover a LRU)
        cache.put((0, 0), (4, 4), set(), [(0, 0), (4, 4)])
        
        assert len(cache.cache) == 3
        
        # A primeira entrada deve ter sido removida
        assert cache.get((0, 0), (1, 1), set()) is None
        # A acessada deve ainda estar lá
        assert cache.get((0, 0), (2, 2), set()) is not None
    
    def test_regional_invalidation(self):
        """Testa invalidação por região."""
        cache = PathCacheImproved(max_size=100, ttl=30.0)
        
        # Adicionar caminhos que passam por diferentes regiões
        cache.put((0, 0), (10, 10), set(), [(0, 0), (5, 5), (10, 10)])  # Passa por (5,5)
        cache.put((0, 0), (20, 20), set(), [(0, 0), (15, 15), (20, 20)])  # Não passa por (5,5)
        
        assert len(cache.cache) == 2
        
        # Invalidar região ao redor de (5,5)
        removed = cache.invalidate_region((5, 5), radius=1)
        
        assert removed == 1
        assert len(cache.cache) == 1
        
        # O caminho que não passava pela região deve ainda estar lá
        assert cache.get((0, 0), (20, 20), set()) is not None
        assert cache.get((0, 0), (10, 10), set()) is None
    
    def test_gc_thread_cleanup(self):
        """Testa que GC thread é limpa corretamente."""
        cache = PathCacheImproved(max_size=100, ttl=30.0, gc_interval=1.0)
        
        # GC não deve estar rodando inicialmente
        assert not cache._gc_enabled
        assert cache._gc_thread is None
        
        # Iniciar GC
        cache.start_garbage_collection()
        assert cache._gc_enabled
        assert cache._gc_thread is not None
        assert cache._gc_thread.is_alive()
        
        # Parar GC
        cache.stop_garbage_collection()
        assert not cache._gc_enabled
        
        # Thread deve ter finalizado
        time.sleep(0.1)
        assert not cache._gc_thread.is_alive()
    
    def test_detailed_statistics(self):
        """Testa estatísticas detalhadas."""
        cache = PathCacheImproved(max_size=10, ttl=30.0)
        
        # Adicionar algumas entradas
        for i in range(5):
            cache.put((0, 0), (i, i), set(), [(0, 0), (i, i)])
        
        # Fazer alguns acessos
        cache.get((0, 0), (1, 1), set())  # hit
        cache.get((0, 0), (1, 1), set())  # hit
        cache.get((0, 0), (99, 99), set())  # miss
        
        stats = cache.get_detailed_stats()
        
        # Verificar estatísticas básicas
        assert stats['cache_size'] == 5
        assert stats['max_size'] == 10
        assert stats['hits'] == 2
        assert stats['misses'] == 1
        assert stats['total_requests'] == 3
        assert stats['hit_rate'] == 2/3 * 100
        
        # Verificar informações de memória
        assert 'memory_usage_mb' in stats
        assert 'memory_usage_percent' in stats
        assert stats['memory_usage_mb'] > 0


class TestBackwardCompatibility:
    """Testa compatibilidade com implementação anterior."""
    
    def test_same_interface(self):
        """Testa que interface permanece a mesma."""
        cache = PathCacheImproved(max_size=10, ttl=30.0)
        
        # Métodos básicos devem funcionar igual
        cache.put((0, 0), (1, 1), set(), [(0, 0), (1, 1)])
        path = cache.get((0, 0), (1, 1), set())
        assert path == [(0, 0), (1, 1)]
        
        cache.invalidate_region((0, 0), radius=1)
        cache.clear()
        
        stats = cache.get_stats()
        assert 'hits' in stats
        assert 'misses' in stats
        assert 'hit_rate' in stats
        
        cache.reset_stats()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])