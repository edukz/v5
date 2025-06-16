"""
Gerenciador central de shutdown para threads e recursos.
"""

import threading
import time
import signal
import atexit
import os
from typing import List, Set, Callable
from utils.unified_logging import get_logger


class ShutdownManager:
    """
    Gerenciador centralizado de shutdown para coordenar
    parada limpa de todos os threads e recursos.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self.logger = get_logger('ShutdownManager')
        
        # Event global de shutdown
        self.shutdown_event = threading.Event()
        
        # Registry de threads e recursos para cleanup
        self.registered_threads: Set[threading.Thread] = set()
        self.cleanup_callbacks: List[Callable] = []
        
        # Estado
        self.shutdown_initiated = False
        self._cleanup_lock = threading.Lock()
        
        # Controle de duplo Ctrl+C
        self.last_sigint_time = 0
        self.sigint_count = 0
        self.emergency_timer = None
        self.emergency_cancelled = False
        
        # Configurar handlers de sinal
        self._setup_signal_handlers()
        
        # Registrar cleanup no exit
        atexit.register(self.cleanup_all)
        
        self._initialized = True
        self.logger.info("ShutdownManager inicializado")
    
    def _setup_signal_handlers(self):
        """Configura handlers para sinais de sistema."""
        try:
            # SIGINT (Ctrl+C)
            signal.signal(signal.SIGINT, self._signal_handler)
            
            # SIGTERM (kill)
            if hasattr(signal, 'SIGTERM'):
                signal.signal(signal.SIGTERM, self._signal_handler)
                
            # Windows: CTRL_C_EVENT, CTRL_BREAK_EVENT
            if hasattr(signal, 'CTRL_C_EVENT'):
                signal.signal(signal.CTRL_C_EVENT, self._signal_handler)
            if hasattr(signal, 'CTRL_BREAK_EVENT'):
                signal.signal(signal.CTRL_BREAK_EVENT, self._signal_handler)
                
        except Exception as e:
            self.logger.warning(f"Erro ao configurar signal handlers: {e}")
    
    def _signal_handler(self, signum, frame):
        """Handler chamado quando sinal é recebido."""
        signal_names = {
            signal.SIGINT: "SIGINT (Ctrl+C)",
            getattr(signal, 'SIGTERM', None): "SIGTERM",
            getattr(signal, 'CTRL_C_EVENT', None): "CTRL_C_EVENT",
            getattr(signal, 'CTRL_BREAK_EVENT', None): "CTRL_BREAK_EVENT"
        }
        
        signal_name = signal_names.get(signum, f"Signal {signum}")
        
        # Detectar duplo Ctrl+C para saída imediata (apenas se já em processo de shutdown)
        current_time = time.time()
        if signum == signal.SIGINT:
            if current_time - self.last_sigint_time < 3.0:  # Aumentado para 3 segundos
                self.sigint_count += 1
                # DESABILITADO: Duplo Ctrl+C com shutdown iniciado
                # if self.sigint_count >= 2 and self.shutdown_initiated:
                #     print(f"\n\n🚨 DUPLO CTRL+C DETECTADO! Saída imediata...")
                #     os._exit(1)
            else:
                self.sigint_count = 1
            self.last_sigint_time = current_time
        
        # Só mostrar mensagem de shutdown se realmente for iniciar
        if signum != signal.SIGINT or self.sigint_count >= 2:
            print(f"\n\n🛑 {signal_name} recebido. Iniciando shutdown limpo...")
        else:
            print(f"\n\n🛑 {signal_name} recebido.")
        
        # Para Ctrl+C, só iniciar timer se for duplo Ctrl+C
        if signum == signal.SIGINT:
            self.emergency_cancelled = False
            
            # Sistema simplificado: só forçar saída com muitos Ctrl+C consecutivos
            if self.sigint_count >= 5:  # Requer 5 Ctrl+C para forçar saída
                print("\n⚠️ MÚLTIPLOS CTRL+C - SAÍDA FORÇADA!")
                os._exit(1)
            elif self.sigint_count >= 2:
                print("💡 Pressione Ctrl+C mais vezes para forçar saída")
                # Iniciar shutdown normal apenas com duplo Ctrl+C
                self.initiate_shutdown()
            else:
                # Primeiro Ctrl+C: NÃO iniciar shutdown
                # Deixar que o menu trate localmente
                print("💡 Pressione Ctrl+C novamente para sair do bot")
                print("🔄 Aguardando tratamento local do menu...")
        else:
            # Para outros sinais (SIGTERM, etc), iniciar shutdown imediatamente
            self.initiate_shutdown()
    
    def register_thread(self, thread: threading.Thread):
        """
        Registra thread para monitoramento e cleanup.
        
        Args:
            thread: Thread para registrar
        """
        with self._cleanup_lock:
            self.registered_threads.add(thread)
            self.logger.debug(f"Thread registrada: {thread.name}")
    
    def unregister_thread(self, thread: threading.Thread):
        """
        Remove thread do registro.
        
        Args:
            thread: Thread para remover
        """
        with self._cleanup_lock:
            self.registered_threads.discard(thread)
            self.logger.debug(f"Thread removida: {thread.name}")
    
    def register_cleanup_callback(self, callback: Callable):
        """
        Registra callback para ser chamado durante shutdown.
        
        Args:
            callback: Função para chamar durante cleanup
        """
        self.cleanup_callbacks.append(callback)
        self.logger.debug(f"Callback registrado: {callback.__name__}")
    
    def initiate_shutdown(self):
        """Inicia processo de shutdown limpo."""
        if self.shutdown_initiated:
            return
            
        self.shutdown_initiated = True
        self.logger.info("🛑 Iniciando shutdown limpo...")
        
        # Sinalizar para todos os threads
        self.shutdown_event.set()
        
        # Executar cleanup
        self.cleanup_all()
        
        self.logger.info("✅ Shutdown concluído")
        
    def cancel_emergency_exit(self):
        """Cancela timer de emergência (usado quando Ctrl+C é tratado localmente)."""
        self.emergency_cancelled = True
        self.shutdown_initiated = False
        self.shutdown_event.clear()
        # Reset completo do estado de SIGINT
        self.sigint_count = 0
        self.last_sigint_time = 0
        
        # Tentar parar timer de emergência se estiver rodando
        if hasattr(self, 'emergency_timer') and self.emergency_timer:
            try:
                # Timer está em thread daemon, então só marcar como cancelado
                self.emergency_timer = None
            except:
                pass
                
        self.logger.debug("🚫 Timer de emergência cancelado - Ctrl+C tratado localmente")
        print("🚫 Shutdown cancelado - retornando ao menu")
    
    def cleanup_all(self):
        """Executa cleanup completo de todos os recursos."""
        if not self.shutdown_initiated:
            self.shutdown_initiated = True
            self.shutdown_event.set()
        
        # Usar timeout no lock para evitar deadlock
        lock_acquired = False
        try:
            lock_acquired = self._cleanup_lock.acquire(timeout=2.0)
            if not lock_acquired:
                self.logger.warning("⚠️ Timeout no lock de cleanup, forçando saída")
                return
                
            # 1. Executar callbacks de cleanup com timeout individual
            self.logger.info("Executando callbacks de cleanup...")
            for callback in self.cleanup_callbacks[:]:  # Cópia para evitar modificação durante iteração
                try:
                    # Executar callback diretamente (SIGALRM não funciona no Windows)
                    import threading
                    import time
                    
                    result = []
                    exception = []
                    
                    def run_callback():
                        try:
                            callback()
                            result.append(True)
                        except Exception as e:
                            exception.append(e)
                    
                    thread = threading.Thread(target=run_callback)
                    thread.daemon = True
                    thread.start()
                    thread.join(timeout=1.0)  # 1 segundo timeout
                    
                    if thread.is_alive():
                        raise TimeoutError("Callback timeout")
                    elif exception:
                        raise exception[0]
                        
                except TimeoutError:
                    self.logger.error(f"Timeout no callback {getattr(callback, '__name__', 'unknown')}")
                except Exception as e:
                    self.logger.error(f"Erro no callback {getattr(callback, '__name__', 'unknown')}: {e}")
            
            # 2. Aguardar threads finalizarem (com timeout reduzido)
            self._wait_for_threads()
            
            # 3. Forçar finalização de threads que não terminaram
            self._force_thread_cleanup()
            
        except Exception as e:
            self.logger.error(f"Erro durante cleanup: {e}")
        finally:
            if lock_acquired:
                self._cleanup_lock.release()
    
    def _wait_for_threads(self, timeout: float = 0.8):
        """Aguarda threads finalizarem graciosamente."""
        alive_threads = [t for t in self.registered_threads if t.is_alive()]
        if not alive_threads:
            return
            
        self.logger.info(f"Aguardando {len(alive_threads)} threads finalizarem...")
        
        start_time = time.time()
        
        for thread in alive_threads:
            remaining_time = timeout - (time.time() - start_time)
            if remaining_time <= 0:
                break
                
            try:
                thread.join(timeout=min(remaining_time, 0.3))
                if not thread.is_alive():
                    self.logger.debug(f"Thread finalizada: {thread.name}")
            except Exception as e:
                self.logger.warning(f"Erro ao aguardar thread {thread.name}: {e}")
    
    def _force_thread_cleanup(self):
        """Força cleanup de threads que não terminaram."""
        alive_threads = [t for t in self.registered_threads if t.is_alive()]
        
        if alive_threads:
            self.logger.warning(f"{len(alive_threads)} threads ainda ativas após timeout")
            for thread in alive_threads:
                self.logger.warning(f"Thread ativa: {thread.name}")
    
    def is_shutdown_requested(self) -> bool:
        """Verifica se shutdown foi solicitado."""
        return self.shutdown_event.is_set()
    
    def wait_for_shutdown(self, timeout: float = None) -> bool:
        """
        Aguarda sinal de shutdown.
        
        Args:
            timeout: Timeout em segundos (None = aguardar indefinidamente)
        
        Returns:
            True se shutdown foi solicitado
        """
        return self.shutdown_event.wait(timeout)
    
    def create_interruptible_sleep(self, duration: float) -> bool:
        """
        Sleep que pode ser interrompido por shutdown.
        
        Args:
            duration: Duração do sleep em segundos
        
        Returns:
            True se foi interrompido por shutdown
        """
        return self.shutdown_event.wait(duration)
    
    def get_status(self) -> dict:
        """Retorna status do shutdown manager."""
        return {
            'shutdown_initiated': self.shutdown_initiated,
            'shutdown_requested': self.is_shutdown_requested(),
            'registered_threads': len(self.registered_threads),
            'active_threads': len([t for t in self.registered_threads if t.is_alive()]),
            'cleanup_callbacks': len(self.cleanup_callbacks)
        }


# Instância global singleton
shutdown_manager = ShutdownManager()


def register_thread(thread: threading.Thread):
    """Função conveniente para registrar thread."""
    shutdown_manager.register_thread(thread)


def unregister_thread(thread: threading.Thread):
    """Função conveniente para remover thread."""
    shutdown_manager.unregister_thread(thread)


def register_cleanup(callback: Callable):
    """Função conveniente para registrar callback de cleanup."""
    shutdown_manager.register_cleanup_callback(callback)


def is_shutdown_requested() -> bool:
    """Função conveniente para verificar se shutdown foi solicitado."""
    return shutdown_manager.is_shutdown_requested()


def wait_for_shutdown(timeout: float = None) -> bool:
    """Função conveniente para aguardar shutdown."""
    return shutdown_manager.wait_for_shutdown(timeout)


def interruptible_sleep(duration: float) -> bool:
    """Função conveniente para sleep interrompível."""
    return shutdown_manager.create_interruptible_sleep(duration)


def initiate_shutdown():
    """Função conveniente para iniciar shutdown."""
    shutdown_manager.initiate_shutdown()


def force_exit():
    """Força saída imediata em casos extremos."""
    print("\n🚨 SAÍDA FORÇADA!")
    os._exit(1)


def cancel_emergency_exit():
    """Cancela timer de emergência para Ctrl+C local."""
    shutdown_manager.cancel_emergency_exit()