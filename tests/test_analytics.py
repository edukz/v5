"""
Testes para o sistema de analytics do PokeTibia Bot.
"""
import sys
import os
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import json
import tempfile
from datetime import datetime, timedelta
import time
from unittest.mock import patch, MagicMock

from analytics.analytics_manager import AnalyticsManager
from analytics.metrics import PathMetric, SessionMetric, GlobalMetrics
from analytics.storage import AnalyticsStorage


class TestAnalyticsStorage:
    """Testes para o AnalyticsStorage."""
    
    @pytest.fixture
    def temp_data_dir(self):
        """Cria diretório temporário para dados."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def storage(self, temp_data_dir):
        """Cria instância de AnalyticsStorage para testes."""
        return AnalyticsStorage(temp_data_dir)
    
    def test_init_creates_files(self, storage, temp_data_dir):
        """Testa se arquivos são criados na inicialização."""
        assert os.path.exists(os.path.join(temp_data_dir, "sessions.json"))
        assert os.path.exists(os.path.join(temp_data_dir, "statistics.json"))
    
    def test_save_session(self, storage):
        """Testa salvamento de sessão."""
        session = SessionMetric(
            session_id="test-123",
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(minutes=30),
            paths_executed=["path1.json", "path2.json"],
            total_distance=500.0,
            total_actions=100,
            errors_count=2,
            cache_efficiency=0.75
        )
        
        storage.save_session(session)
        
        # Verificar se foi salvo
        sessions = storage.get_recent_sessions(1)
        assert len(sessions) == 1
        assert sessions[0]["session_id"] == "test-123"
        assert sessions[0]["paths_count"] == 2
        assert sessions[0]["cache_efficiency"] == 0.75
    
    def test_save_path_execution(self, storage):
        """Testa salvamento de execução de caminho."""
        metric = PathMetric(
            path_name="test_path.json",
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(seconds=45),
            success=True,
            actions_executed=50,
            total_actions=50,
            distance_traveled=250.5,
            obstacles_encountered=3,
            cache_hits=10,
            cache_misses=5
        )
        
        storage.save_path_execution(metric)
        
        # Verificar estatísticas
        stats = storage.get_path_statistics("test_path.json")
        assert stats["total_executions"] == 1
        assert stats["successful_executions"] == 1
        assert stats["total_distance"] == 250.5
        assert stats["success_rate"] == 1.0
    
    def test_path_statistics_aggregation(self, storage):
        """Testa agregação de estatísticas de caminho."""
        # Executar mesmo caminho 3 vezes
        for i in range(3):
            metric = PathMetric(
                path_name="repeated_path.json",
                start_time=datetime.now(),
                end_time=datetime.now() + timedelta(seconds=30 + i*10),
                success=(i != 1),  # Segunda execução falha
                error_message="Test error" if i == 1 else None,
                distance_traveled=100.0 + i*50
            )
            storage.save_path_execution(metric)
        
        stats = storage.get_path_statistics("repeated_path.json")
        assert stats["total_executions"] == 3
        assert stats["successful_executions"] == 2
        assert stats["success_rate"] == 2/3
        assert stats["total_distance"] == 450.0  # 100 + 150 + 200
        assert len(stats["errors"]) == 1
    
    def test_export_to_csv(self, storage, temp_data_dir):
        """Testa exportação para CSV."""
        # Adicionar alguns dados
        metric = PathMetric(
            path_name="export_test.json",
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(seconds=60),
            success=True,
            distance_traveled=300.0
        )
        storage.save_path_execution(metric)
        
        # Exportar
        csv_file = os.path.join(temp_data_dir, "test_export.csv")
        storage.export_to_csv(csv_file)
        
        assert os.path.exists(csv_file)
        
        # Verificar conteúdo
        with open(csv_file, 'r') as f:
            content = f.read()
            assert "export_test.json" in content
            assert "300" in content  # distância


class TestAnalyticsManager:
    """Testes para o AnalyticsManager."""
    
    @pytest.fixture
    def temp_analytics_dir(self):
        """Cria diretório temporário e configura analytics."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Criar nova instância com diretório temporário
            manager = AnalyticsManager()
            manager.storage = AnalyticsStorage(temp_dir)
            yield manager
    
    def test_singleton_pattern(self):
        """Testa se Analytics Manager é singleton."""
        manager1 = AnalyticsManager()
        manager2 = AnalyticsManager()
        assert manager1 is manager2
    
    def test_session_lifecycle(self, temp_analytics_dir):
        """Testa ciclo de vida de uma sessão."""
        manager = temp_analytics_dir
        
        # Iniciar sessão
        session_id = manager.start_session()
        assert session_id is not None
        assert manager.current_session is not None
        assert manager.current_session.session_id == session_id
        
        # Finalizar sessão
        manager.end_session()
        assert manager.current_session is None
        
        # Verificar se foi salva
        sessions = manager.storage.get_recent_sessions(1)
        assert len(sessions) == 1
        assert sessions[0]["session_id"] == session_id
    
    def test_track_path_execution_success(self, temp_analytics_dir):
        """Testa rastreamento de execução bem-sucedida."""
        manager = temp_analytics_dir
        
        with manager.track_path_execution("success_test.json", 100) as tracker:
            # Simular execução
            tracker.update(actions_executed=50, distance=150.0)
            tracker.add_obstacle()
            tracker.add_cache_hit()
            tracker.add_cache_hit()
            tracker.add_cache_miss()
        
        # Verificar estatísticas salvas
        stats = manager.storage.get_path_statistics("success_test.json")
        assert stats["total_executions"] == 1
        assert stats["successful_executions"] == 1
        assert stats["total_obstacles"] == 1
    
    def test_track_path_execution_failure(self, temp_analytics_dir):
        """Testa rastreamento de execução com falha."""
        manager = temp_analytics_dir
        
        try:
            with manager.track_path_execution("failure_test.json", 100) as tracker:
                tracker.update(actions_executed=25)
                raise Exception("Simulated error")
        except Exception:
            pass
        
        # Verificar que foi registrado como falha
        stats = manager.storage.get_path_statistics("failure_test.json")
        assert stats["total_executions"] == 1
        assert stats["successful_executions"] == 0
        assert stats["success_rate"] == 0.0
        assert len(stats["errors"]) == 1
    
    def test_record_error(self, temp_analytics_dir):
        """Testa registro de erros."""
        manager = temp_analytics_dir
        
        manager.start_session()
        manager.record_error("Test error message", "error_path.json")
        
        assert manager.current_session.errors_count == 1
        
        # Verificar que erro foi salvo no caminho
        stats = manager.storage.get_path_statistics("error_path.json")
        assert stats["total_executions"] == 1
        assert stats["successful_executions"] == 0
    
    def test_get_dashboard_data(self, temp_analytics_dir):
        """Testa obtenção de dados do dashboard."""
        manager = temp_analytics_dir
        
        # Adicionar alguns dados
        manager.start_session()
        
        with manager.track_path_execution("dashboard_test.json", 50) as tracker:
            tracker.update(actions_executed=50, distance=200.0)
        
        manager.end_session()
        
        # Obter dados do dashboard
        data = manager.get_dashboard_data()
        
        assert "global" in data
        assert "top_paths" in data
        assert "recent_sessions" in data
        
        # Verificar se tem dados
        assert len(data["recent_sessions"]) > 0
        assert data["global"]["total_paths"] == 1
    
    def test_export_analytics_csv(self, temp_analytics_dir, tmp_path):
        """Testa exportação para CSV."""
        manager = temp_analytics_dir
        
        # Adicionar dados
        with manager.track_path_execution("export_test.json", 10) as tracker:
            tracker.update(actions_executed=10)
        
        # Exportar
        output_file = str(tmp_path / "export.csv")
        result = manager.export_analytics("csv", output_file)
        
        assert os.path.exists(result)
        assert result == output_file
    
    def test_export_analytics_json(self, temp_analytics_dir, tmp_path):
        """Testa exportação para JSON."""
        manager = temp_analytics_dir
        
        # Adicionar dados
        manager.start_session()
        with manager.track_path_execution("json_test.json", 20) as tracker:
            tracker.update(actions_executed=20)
        manager.end_session()
        
        # Exportar
        output_file = str(tmp_path / "export.json")
        result = manager.export_analytics("json", output_file)
        
        assert os.path.exists(result)
        
        # Verificar conteúdo
        with open(result, 'r') as f:
            data = json.load(f)
            assert "export_date" in data
            assert "global_metrics" in data
            assert "path_statistics" in data
            assert "recent_sessions" in data


class TestPathMetric:
    """Testes para a classe PathMetric."""
    
    def test_duration_calculation(self):
        """Testa cálculo de duração."""
        start = datetime.now()
        end = start + timedelta(seconds=45.5)
        
        metric = PathMetric(
            path_name="test.json",
            start_time=start,
            end_time=end
        )
        
        assert metric.duration == 45.5
    
    def test_completion_rate(self):
        """Testa cálculo de taxa de conclusão."""
        metric = PathMetric(
            path_name="test.json",
            start_time=datetime.now(),
            actions_executed=75,
            total_actions=100
        )
        
        assert metric.completion_rate == 0.75
    
    def test_completion_rate_zero_actions(self):
        """Testa taxa de conclusão com zero ações."""
        metric = PathMetric(
            path_name="test.json",
            start_time=datetime.now(),
            total_actions=0
        )
        
        assert metric.completion_rate == 0.0


class TestSessionMetric:
    """Testes para a classe SessionMetric."""
    
    def test_duration_calculation(self):
        """Testa cálculo de duração da sessão."""
        start = datetime.now()
        end = start + timedelta(hours=1, minutes=30)
        
        session = SessionMetric(
            session_id="test-session",
            start_time=start,
            end_time=end
        )
        
        assert session.duration == 5400.0  # 90 minutos em segundos
    
    def test_paths_count(self):
        """Testa contagem de caminhos."""
        session = SessionMetric(
            session_id="test-session",
            start_time=datetime.now(),
            paths_executed=["path1.json", "path2.json", "path3.json"]
        )
        
        assert session.paths_count == 3


if __name__ == "__main__":
    # Permite executar os testes diretamente
    pytest.main([__file__, "-v"])