"""
Suite de testes para todos os controllers migrados.
Executa todos os testes dos controllers de uma só vez.
"""
import unittest
import sys
import os

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importa os módulos de teste
from tests.test_path_controller import TestPathController
from tests.test_favorites_controller import TestFavoritesController
from tests.test_analytics_controller import TestAnalyticsController
from tests.test_config_controller import TestConfigController


def create_test_suite():
    """Cria e retorna a suite completa de testes."""
    suite = unittest.TestSuite()
    
    # Adiciona testes do PathController
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPathController))
    
    # Adiciona testes do FavoritesController
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFavoritesController))
    
    # Adiciona testes do AnalyticsController
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestAnalyticsController))
    
    # Adiciona testes do ConfigController
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestConfigController))
    
    return suite


def run_all_tests():
    """Executa todos os testes e exibe relatório."""
    separator()
    header("EXECUTANDO TESTES DOS CONTROLLERS MIGRADOS")
    separator()
    info("")
    
    # Cria a suite de testes
    suite = create_test_suite()
    
    # Configura o runner com mais detalhes
    runner = unittest.TextTestRunner(verbosity=2)
    
    # Executa os testes
    result = runner.run(suite)
    
    # Exibe resumo
    separator()
    header("RESUMO DOS TESTES")
    separator()
    info(f"Testes executados: {result.testsRun}")
    success(f"Sucessos: {result.testsRun - len(result.failures) - len(result.errors)}")
    error(f"Falhas: {len(result.failures)}")
    error(f"Erros: {len(result.errors)}")
    
    if result.failures:
        error("\nFALHAS:")
        for test, traceback in result.failures:
            error(f"- {test}: {traceback.split(chr(10))[-2]}")
    
    if result.errors:
        error("\nERROS:")
        for test, traceback in result.errors:
            error(f"- {test}: {traceback.split(chr(10))[-2]}")
    
    separator()
    
    # Retorna código de saída apropriado
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    # Se argumentos específicos forem passados, usa o comportamento padrão
    if len(sys.argv) > 1:
        unittest.main()
    else:
        # Caso contrário, executa todos os testes com relatório customizado
        exit_code = run_all_tests()
        sys.exit(exit_code)