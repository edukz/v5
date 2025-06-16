"""
Sistema V4: Reprodução Simples e Delegada
==========================================
Sistema focado APENAS em reprodução de caminhos.
TODAS as decisões de navegação são delegadas ao MovementManager.
Mantém simplicidade máxima e responsabilidade única.
"""
import json
import time
import threading
import keyboard
import mouse
import os
import sys
import glob
from datetime import datetime
from typing import Dict, List, Any

# Adicionar diretório principal ao PYTHONPATH
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

# IMPORTANTE: Instalar filtro de saída ANTES de qualquer coisa
# Verificar se deve usar clean output
if os.environ.get('POKEBOT_CLEAN_OUTPUT', '0') == '1':
    # Configurar logging
    from utils.unified_logging import get_logger

# Importar módulos utilitários centralizados
from config.constants import SAVED_STATES_DIR
from config.config_utils import get_config
from utils.unified_logging import get_logger
# Já importado acima
from memory.memory_manager import get_memory_manager
from movement.movement_utils_simple import SimpleMovementManager, get_coordinates_from_memory

# Importar analytics se disponível
try:
    from analytics.analytics_manager import analytics_manager
    from analytics.integration import PathPlayerAnalyticsHook
    ANALYTICS_AVAILABLE = True
except ImportError:
    ANALYTICS_AVAILABLE = False

# Sistema de batalha integrado
try:
    from utils.battle_integration import BattleIntegration
    BATTLE_AVAILABLE = True
except ImportError:
    BATTLE_AVAILABLE = False


# Definir tipos de ação (correspondendo aos do recorder)
ACTION_MOVE = "move"
ACTION_CLICK = "click"
ACTION_WAIT = "wait"
ACTION_MARK = "mark"
ACTION_STAIRS = "stairs"

class PathPlayer:
    """
    Reproduz um caminho gravado, movendo o personagem automaticamente.
    Responsabilidade ÚNICA: reproduzir sequência de ações.
    TODAS as decisões de navegação são delegadas ao MovementManager.
    """
    def __init__(self, config_path: str = "config/config.json", path_data: List[Dict[str, Any]] = None, path_file: str = None, dry_run: bool = False):
        """
        Inicializa o reprodutor de caminho.
        
        Args:
            config_path: Caminho para arquivo de configuração
            path_data: Dados do caminho (se já carregados)
            path_file: Arquivo do caminho para carregar
            dry_run: Se True, simula execução sem enviar comandos reais
        
        Args:
            config_path: Caminho para o arquivo de configuração
            path_data: Lista de ações do caminho a seguir
            path_file: Caminho para o arquivo de origem (para referência)
        """
        self._stopped = False
        self._shutting_down = False

        # Configuração e logging
        self.config = get_config(config_path)
        self.logger = get_logger(__name__)
        
        # Sistema V4: Identificação
        self.logger.info("Sistema V4: Reprodução Simples e Delegada ativado")
        
        # 🆕 Log das configurações de escada
        stairs_config = self.config.get("stairs", {})
        if stairs_config.get("cooldown_enabled", True):
            cooldown_time = stairs_config.get("stair_cooldown_seconds", 3.0)
            self.logger.info(f"🪜 Proteção anti-loop de escadas ativada (cooldown: {cooldown_time}s)")
        else:
            self.logger.info("🪜 Proteção anti-loop de escadas desabilitada")
        
        if stairs_config.get("validate_floor_change", True):
            self.logger.info("✅ Validação de mudança de andar ativada")
        else:
            self.logger.info("❌ Validação de mudança de andar desabilitada")
        
        # Caminho a seguir
        self.path = path_data if path_data else []
        
        # Armazenar o arquivo de origem para referência
        self.path_file = path_file
        
        # Verificar se o caminho tem informações de tipo
        # Compatibilidade com caminhos antigos (somente movimentos)
        self._check_and_convert_path()
        
        # Modo dry-run
        self.dry_run = dry_run
        
        if not self.dry_run:
            # Inicializar gerenciador de memória
            self.mem = get_memory_manager(self.config.get_module_name(), simple=True)
            self.logger.info(f"Conectado ao processo {self.config.get_module_name()}")
            
            # Usar movimento tradicional (background input removido)
            self.movement = SimpleMovementManager(self.mem, config_path)
            # Marcar como modo reprodução para otimizar timing
            if hasattr(self.movement, 'reproduction_mode'):
                self.movement.reproduction_mode = True
        else:
            self.logger.info("🔧 MODO DRY-RUN: Simulando execução sem comandos reais")
            # Criar mocks para dry-run
            try:
                from utils.offline_tester import MockMemoryManager
            except ImportError:
                try:
                    from scripts.offline_tester import MockMemoryManager
                except ImportError:
                    # Fallback: criar MockMemoryManager simples
                    class MockMemoryManager:
                        def __init__(self, pos):
                            self.current_position = pos
                        def read_memory(self, addr, dtype):
                            if addr == 0x1000: return self.current_position['x']
                            elif addr == 0x1004: return self.current_position['y'] 
                            elif addr == 0x1008: return self.current_position.get('z', 0)
                            return 0
                        def update_position(self, pos):
                            self.current_position = pos.copy()
                        def cleanup(self):
                            pass
                            
            self.mem = MockMemoryManager({'x': 0, 'y': 0, 'z': 0})
            self.movement = None  # Não precisa de movimento real
        
        # Configurações de mouse
        self.mouse_click_delay = self.config.get("mouse_click_delay", 0.2)
        
        # Sistema de Pausa/Retomada
        self.paused = False
        self.pause_event = threading.Event()
        self.pause_event.set()  # Inicialmente não pausado
        self.pause_key = self.config.get_hotkey('pause_resume', 'F9')
        
        # Configurações de playback
        self.normal_playback_delay = self.config.get("playback_delay", 0.2)
        
        # Sistema de logging detalhado para waypoints
        self._waypoint_logger = self._setup_waypoint_logger()
        self._execution_start_time = None
        self._last_position = None
        
        
        # Analytics hook
        self.analytics_hook = None
        if ANALYTICS_AVAILABLE and self.path_file and not self.dry_run:
            try:
                path_name = os.path.basename(self.path_file) if self.path_file else "unknown.json"
                total_actions = len(self.path)
                self.analytics_hook = PathPlayerAnalyticsHook(path_name, total_actions)
                self.logger.info(f"Analytics ativado para {path_name}")
            except Exception as e:
                self.logger.warning(f"Erro ao inicializar analytics: {e}")
        
        # Battle integration
        self.battle_integration = None
        if BATTLE_AVAILABLE and not self.dry_run:
            try:
                self.battle_integration = BattleIntegration()
                self.logger.info("⚔️ Sistema de batalha criado")
            except Exception as e:
                self.logger.warning(f"Erro ao criar sistema de batalha: {e}")
        
        
    def _check_and_convert_path(self):
        """
        Verifica se o caminho está no formato novo (com tipos de ação)
        e converte se necessário para compatibilidade.
        """
        if not self.path:
            return
            
        # Verificar se já tem informações de tipo
        has_types = all('type' in action for action in self.path)
        
        # Se não tiver, converter para formato com tipo "move"
        if not has_types:
            self.logger.info("Convertendo caminho antigo para novo formato (adicionando tipos de ação)")
            converted_path = []
            
            for point in self.path:
                action = {'type': ACTION_MOVE}
                action.update(point)  # Copiar x, y, z
                converted_path.append(action)
                
            self.path = converted_path
            self.logger.info(f"Conversão concluída: {len(self.path)} ações de movimento")
        
    def start(self) -> None:
        """
        Inicia a reprodução do caminho.
        Segue cada ponto sequencialmente, delegando TODAS as decisões ao MovementManager.
        """
        if not self.path or len(self.path) < 1:
            self.logger.warning("Caminho vazio ou com apenas um ponto. Nada a fazer.")
            return
            
        # Contar tipos de ações para log
        moves = sum(1 for item in self.path if item.get('type') == ACTION_MOVE)
        clicks = sum(1 for item in self.path if item.get('type') == ACTION_CLICK)
        
        # Inicializar o índice de ação atual (pode ser atualizado se carregar um estado salvo)
        if not hasattr(self, 'current_action_index'):
            self.current_action_index = 0
        
        # Verificar se tem um estado salvo para carregar
        last_state = self._find_most_recent_state_file()
        try:
            if last_state:
                # Perguntar se quer carregar o estado salvo
                self.logger.info(f"Estado salvo encontrado: {last_state}")
                print(f"Estado salvo encontrado: {os.path.basename(last_state)}")
                print("Pressione 'S' para carregar este estado ou qualquer outra tecla para iniciar do zero.")
                
                # Esperar input por 5 segundos
                start_time = time.time()
                load_state = False
                
                while time.time() - start_time < 5:
                    if keyboard.is_pressed('s'):
                        load_state = True
                        break
                    time.sleep(0.1)
                
                if load_state:
                    self._load_state_from_file(last_state)
                    self.logger.info(f"Continuando do estado salvo, índice {self.current_action_index}")
                else:
                    self.logger.info("Iniciando novo percurso do zero.")
        except Exception as e:
            self.logger.error(f"Erro ao verificar estados salvos: {e}")
        
        # Resumo compacto
        print(f"\n[Arquivo] {os.path.basename(self.path_file) if self.path_file else 'Nao especificado'}")
        print(f"[Total] {len(self.path)} acoes ({moves} movimentos, {clicks} cliques)")
        
        # Verificação rápida de integridade
        if moves > 0:
            move_actions = [a for a in self.path if a.get('type') == ACTION_MOVE]
            large_jumps = 0
            for i in range(1, len(move_actions)):
                prev = move_actions[i-1]
                curr = move_actions[i]
                dist = abs(curr['x'] - prev['x']) + abs(curr['y'] - prev['y'])
                if dist > 1:
                    large_jumps += 1
            
            if large_jumps > 0:
                print(f"[!] Caminho com {large_jumps} saltos grandes")
        
        # Atualizar a posição atual
        if not self.dry_run:
            try:
                # Obter coordenadas do personagem
                self.current_pos = get_coordinates_from_memory(self.mem, self.config.config_path)
                print(f"\n[Posicao inicial] ({self.current_pos['x']}, {self.current_pos['y']})")
            except Exception as e:
                self.logger.error(f"Falha ao ler posição inicial: {e}")
                self._shutdown()
                return
        else:
            # Em dry-run, usar primeira posição do caminho
            if self.path and self.path[0].get('type') == ACTION_MOVE:
                self.current_pos = {'x': self.path[0]['x'], 'y': self.path[0]['y'], 'z': self.path[0].get('z', 0)}
                self.mem.update_position(self.current_pos)
            else:
                self.current_pos = {'x': 0, 'y': 0, 'z': 0}
            self.logger.info(f"[DRY-RUN] Posição inicial simulada: ({self.current_pos['x']}, {self.current_pos['y']})")
            
        # Configurar hotkeys (pular em dry-run para evitar problemas de permissão)
        if not self.dry_run:
            try:
                keyboard.add_hotkey('esc', self.stop)
                keyboard.add_hotkey(self.pause_key, self.toggle_pause)
                keyboard.add_hotkey('F7', self.toggle_turbo_mode)
                print("\n[Controles] ESC=parar | F9=pausar | F7=turbo")
            except Exception as e:
                self.logger.warning(f"Hotkeys não disponíveis: {e}")
                print("\n[Controles] Hotkeys não disponíveis (sem permissões)")
        else:
            print("\n[DRY-RUN] Hotkeys desabilitadas em modo de simulação")
        
        
        # Modo turbo DESABILITADO por padrão para reprodução fiel e consistente
        # Use F7 para ativar se necessário
        if not self.dry_run and hasattr(self.movement, 'set_turbo_mode'):
            self.movement.set_turbo_mode(False)
        
        # Iniciar analytics
        if self.analytics_hook:
            self.analytics_hook.on_start()
        
        # Iniciar sistema de batalha
        if self.battle_integration:
            try:
                # Passar o movimento manager para integração
                self.battle_integration.start(movement_manager=self.movement)
                self.logger.info("⚔️ Monitoramento de batalhas iniciado")
            except Exception as e:
                self.logger.warning(f"Sistema de batalha não pôde ser inicializado: {e}")
        
        
        # Loop principal de reprodução
        try:
            self._execute_path()
            
            # Analytics: sucesso
            if self.analytics_hook:
                self.analytics_hook.on_complete(success=True)
                
        except Exception as e:
            # Analytics: erro
            if self.analytics_hook:
                self.analytics_hook.on_error(e)
                self.analytics_hook.on_complete(success=False)
            raise
            
        # Log final sobre pathfinding apenas se houver obstáculos significativos
        if hasattr(self.movement, 'obstacle_tracker'):
            obstacles = self.movement.obstacle_tracker.get_all_obstacles()
            if len(obstacles) > 5:  # Só logar se muitos obstáculos
                self.logger.info(f"Total de obstáculos detectados: {len(obstacles)}")
                
        # Finalização
        self._shutdown()
        
    def toggle_pause(self) -> None:
        """
        Alterna entre pausar e retomar a execução do bot.
        """
        if self.paused:
            # Retomar execução
            self.paused = False
            self.pause_event.set()  # Liberar threads que estão aguardando
            self.logger.info("Bot retomado. Continuando execução...")
        else:
            # Pausar execução
            self.paused = True
            self.pause_event.clear()  # Sinaliza para threads aguardarem
            
            # Salvar o estado atual
            self._save_state_to_file()
            self.logger.info(f"Bot pausado. Estado salvo. Pressione {self.pause_key} novamente para retomar.")
            
    def toggle_turbo_mode(self) -> None:
        """
        Alterna o modo turbo para reação ultra-rápida a obstáculos.
        """
        if hasattr(self.movement, 'set_turbo_mode'):
            current_state = getattr(self.movement, 'turbo_mode', False)
            self.movement.set_turbo_mode(not current_state)
            
    def _save_state_to_file(self) -> None:
        """
        Salva o estado atual do bot para um arquivo JSON na pasta 'saved_states'.
        """
        try:
            # Criar pasta para estados se não existir
            state_dir = SAVED_STATES_DIR
            if not os.path.exists(state_dir):
                try:
                    os.makedirs(state_dir)
                    self.logger.info(f"Pasta '{state_dir}' criada para armazenar estados")
                except Exception as e:
                    self.logger.error(f"Erro ao criar pasta '{state_dir}': {e}")
                    # Usar diretório atual como fallback
                    state_dir = "."
            
            # Gerar nome de arquivo com timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(state_dir, f"state_{timestamp}.json")
            
            # Coletar estado atual
            current_state = {
                "timestamp": timestamp,
                "current_position": self.current_pos,
                "current_index": self.current_action_index if hasattr(self, 'current_action_index') else 0,
                "path_length": len(self.path),
                "config_path": self.config.config_path,
                "path_file": self.path_file,
                "obstacles_detected": len(self.movement.obstacle_tracker.get_all_obstacles()) if hasattr(self.movement, 'obstacle_tracker') else 0
            }
            
            # Salvar estado para arquivo
            with open(filepath, 'w') as f:
                json.dump(current_state, f, indent=2)
                
            # Armazenar caminho do arquivo para referência
            self.saved_state_path = filepath
            
            self.logger.info(f"Estado salvo em {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar estado: {e}")
            return None
    
    def _load_state_from_file(self, filepath: str = None) -> bool:
        """
        Carrega o estado do bot de um arquivo JSON.
        
        Args:
            filepath: Caminho para o arquivo de estado. Se None, usa o último salvo.
            
        Returns:
            True se conseguiu carregar o estado, False caso contrário
        """
        try:
            # Se não foi especificado, usar o último estado salvo
            if not filepath and hasattr(self, 'saved_state_path'):
                filepath = self.saved_state_path
                
            # Se ainda não foi definido, procurar na pasta de estados
            if not filepath:
                filepath = self._find_most_recent_state_file()
                if filepath:
                    self.logger.info(f"Usando estado mais recente: {filepath}")
            
            if not filepath or not os.path.exists(filepath):
                self.logger.warning("Arquivo de estado não encontrado!")
                return False
                
            # Carregar estado do arquivo
            with open(filepath, 'r') as f:
                state = json.load(f)
                
            # Restaurar valores
            if 'current_index' in state and state['current_index'] < len(self.path):
                # Atualizar índice atual (começará a partir deste ponto)
                if not hasattr(self, 'current_action_index'):
                    self.current_action_index = state['current_index']
                else:
                    self.current_action_index = state['current_index']
                
            # Verificar se o caminho armazenado corresponde ao caminho atual
            if 'path_file' in state and state['path_file']:
                if self.path_file != state['path_file']:
                    self.logger.warning(f"O estado foi salvo para o caminho '{state['path_file']}' mas está sendo carregado para '{self.path_file}'")
            
            self.logger.info(f"Estado carregado de {filepath}")
            self.logger.info(f"Retomando execução do índice {self.current_action_index} de {len(self.path)} ações")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar estado: {e}")
            return False
    
    def _find_most_recent_state_file(self) -> str:
        """
        Busca o arquivo de estado mais recente na pasta saved_states.
        
        Returns:
            Caminho para o arquivo mais recente ou None se não encontrar
        """
        state_dir = SAVED_STATES_DIR
        if not os.path.exists(state_dir):
            return None
            
        state_files = glob.glob(os.path.join(state_dir, "state_*.json"))
        if not state_files:
            return None
            
        # Ordenar por data de modificação (mais recente primeiro)
        state_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        return state_files[0]
    
    def _setup_waypoint_logger(self):
        """Configura logger detalhado para waypoints."""
        import logging
        from datetime import datetime
        
        # Criar logger específico para waypoints
        waypoint_logger = logging.getLogger('waypoint_execution')
        waypoint_logger.setLevel(logging.DEBUG)
        
        # Criar handler para arquivo específico
        log_dir = "logs/waypoint_debug"
        os.makedirs(log_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(log_dir, f"waypoint_execution_{timestamp}.log")
        
        # Handler para arquivo
        file_handler = logging.FileHandler(log_file, mode='w', encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Handler para console (apenas erros críticos)
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(logging.ERROR)
        
        # Formato detalhado
        formatter = logging.Formatter(
            '%(asctime)s.%(msecs)03d | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Limpar handlers anteriores e adicionar novos
        waypoint_logger.handlers.clear()
        waypoint_logger.addHandler(file_handler)
        waypoint_logger.addHandler(console_handler)
        
        waypoint_logger.info("=" * 80)
        waypoint_logger.info("WAYPOINT EXECUTION LOG - SISTEMA DE DEBUG ATIVO")
        waypoint_logger.info("=" * 80)
        
        print(f"📝 Log detalhado de waypoints ativado: {log_file}")
        
        return waypoint_logger
    
    def _log_waypoint_execution(self, action_index: int, action: dict, status: str, details: str = ""):
        """Log detalhado da execução de waypoints."""
        if not self._waypoint_logger:
            return
            
        # Obter posição atual
        try:
            if not self.dry_run:
                current_pos = get_coordinates_from_memory(self.mem, self.config.config_path)
            else:
                current_pos = getattr(self, 'current_pos', {'x': 0, 'y': 0, 'z': 0})
        except:
            current_pos = {'x': '?', 'y': '?', 'z': '?'}
        
        # Calcular tempo desde início
        if self._execution_start_time:
            elapsed = time.time() - self._execution_start_time
            time_str = f"{elapsed:.1f}s"
        else:
            time_str = "0.0s"
        
        # Identificar tipo de ação
        action_type = action.get('type', 'unknown')
        target_pos = f"({action.get('x', '?')}, {action.get('y', '?')}, {action.get('z', '?')})"
        
        # Detectar mudança de posição
        position_change = ""
        if self._last_position and current_pos != self._last_position:
            position_change = f" [MOVED: {self._last_position} → {current_pos}]"
        
        # Criar mensagem de log
        log_msg = (
            f"[{time_str}] #{action_index:03d}/{len(self.path):03d} | "
            f"{status:12s} | {action_type:8s} | "
            f"Target: {target_pos} | Current: {current_pos}{position_change}"
        )
        
        if details:
            log_msg += f" | {details}"
        
        # Log com nível apropriado
        if status == "ERROR":
            self._waypoint_logger.error(log_msg)
        elif status == "WARNING":
            self._waypoint_logger.warning(log_msg)
        else:
            self._waypoint_logger.info(log_msg)
        
        # Atualizar última posição
        self._last_position = current_pos.copy() if isinstance(current_pos, dict) else current_pos
    
    

    def _check_pause(self) -> None:
        """
        Verifica se o bot está pausado e aguarda retomada se necessário.
        """
        if self.paused:
            self.logger.debug("Execução pausada. Aguardando retomada...")
            self.pause_event.wait()  # Aguardar até que o evento seja setado
    
    def _execute_path(self) -> None:
        """
        Loop principal de execução do caminho.
        RESPONSABILIDADE ÚNICA: reproduzir sequência de ações.
        TODAS as decisões de navegação são delegadas ao MovementManager.
        """
        # Inicializar logging detalhado
        self._execution_start_time = time.time()
        
        # Usar o current_action_index para retomar de onde parou
        i = self.current_action_index if hasattr(self, 'current_action_index') else 0
        self.logger.info(f"Iniciando execução do índice {i} de {len(self.path)}")
        
        # Log inicial do sistema
        self._waypoint_logger.info(f"PATH EXECUTION STARTED - Total waypoints: {len(self.path)}")
        self._waypoint_logger.info(f"Starting from index: {i}")
        
        while i < len(self.path) and not self._stopped and not self._shutting_down:
            # Verificar se está pausado
            self._check_pause()
            
            # Obter a ação atual
            action = self.path[i]
            action_type = action.get('type', ACTION_MOVE)  # Compatibilidade com caminhos antigos
            
            # Log da ação atual
            self._log_waypoint_execution(i, action, "STARTING")
            
            # Executar a ação baseada no tipo
            if action_type == ACTION_MOVE and not self._shutting_down:
                success = self._execute_move_action(action, i)
                status = "SUCCESS" if success else "FAILED"
                self._log_waypoint_execution(i, action, status)
                
                if not success:
                    # Movimento falhou - continuar sem logar sempre
                    pass
                # Analytics
                if self.analytics_hook:
                    self.analytics_hook.on_action_executed(action_type, success)
                    
            elif action_type == ACTION_CLICK and not self._shutting_down:
                self._execute_click_action(action)
                self._log_waypoint_execution(i, action, "CLICKED")
                # Analytics
                if self.analytics_hook:
                    self.analytics_hook.on_action_executed(action_type, True)
                
            elif action_type == ACTION_WAIT and not self._shutting_down:
                wait_time = action.get('duration', 0.5)
                self._execute_wait_action(action)
                self._log_waypoint_execution(i, action, "WAITED", f"Duration: {wait_time}s")
                # Analytics
                if self.analytics_hook:
                    self.analytics_hook.on_action_executed(action_type, True)
                
            elif action_type == ACTION_MARK and not self._shutting_down:
                # Marcador - apenas logar e continuar
                description = action.get('description', 'Sem descrição')
                self.logger.info(f"📍 Marcador: {description}")
                self._log_waypoint_execution(i, action, "MARKED", f"Description: {description}")
                # Analytics
                if self.analytics_hook:
                    self.analytics_hook.on_action_executed(action_type, True)
                    
            elif action_type == ACTION_STAIRS and not self._shutting_down:
                # Marcação de escada - apenas logar e continuar
                direction = action.get('direction', 'desconhecida')
                arrows = {"north": "⬆️", "south": "⬇️", "east": "➡️", "west": "⬅️"}
                arrow = arrows.get(direction, "🪜")
                self.logger.info(f"{arrow} Escada marcada ao {direction.upper()} - próximo waypoint deve ser a posição da escada")
                self._log_waypoint_execution(i, action, "STAIRS_MARK", f"Direction: {direction}")
                # Analytics
                if self.analytics_hook:
                    self.analytics_hook.on_action_executed(action_type, True)
                
            else:
                # Tipo de ação desconhecido - logar e pular
                if not self._shutting_down:
                    self.logger.warning(f"Tipo de ação desconhecido: {action_type}. Pulando.")
            
            # Avançar para a próxima ação
            i += 1
            self.current_action_index = i  # Atualizar índice para persistência
    
    def _execute_move_action(self, action: Dict[str, Any], index: int) -> bool:
        """
        Executa uma ação de movimento DELEGANDO ao MovementManager.
        Inclui proteções anti-loop para escadas.
        
        Args:
            action: Ação de movimento {x, y, [z], type}
            index: Índice da ação no caminho
            
        Returns:
            True se movimento foi bem-sucedido, False caso contrário
        """
        target = {'x': action['x'], 'y': action['y']}
        if 'z' in action:
            target['z'] = action['z']
        
        # 🆕 VERIFICAR PROTEÇÕES DE ESCADA
        is_stair_move = action.get('stairs_cooldown_required', False)
        expects_floor_change = action.get('expected_floor_change', False)
        stairs_direction = action.get('stairs_direction', '')
        
        # 🆕 COMPATIBILIDADE RETROATIVA: Se é SQM de escada mas não tem expected_floor_change, 
        # assumir que deve ter (para caminhos gravados com versão antiga)
        if is_stair_move and not expects_floor_change and stairs_direction:
            expects_floor_change = True
            self.logger.debug(f"🔄 Compatibilidade: SQM de escada {stairs_direction} assumindo expected_floor_change=true")
        
        # Detectar se é mudança de andar e guardar Z atual se esperamos mudança
        current_z = None
        target_z = target.get('z')
        is_floor_change = False
        before_z = None
        
        if not self.dry_run and target_z is not None:
            try:
                current = get_coordinates_from_memory(self.mem, self.config.config_path)
                current_z = current.get('z')
                before_z = current_z  # Guardar para validação posterior
                is_floor_change = current_z is not None and current_z != target_z
            except:
                pass
        
        # Log de progresso com posição a cada movimento
        if index % 10 == 0 or index == 0:  # Log a cada 10 ações (menos frequente)
            total_actions = len(self.path)
            progress = (index / total_actions) * 100
            # Obter posição atual
            try:
                if not self.dry_run:
                    current = get_coordinates_from_memory(self.mem, self.config.config_path)
                    # Adicionar indicador de mudança de andar se aplicável
                    floor_indicator = ""
                    if is_floor_change:
                        floor_indicator = f" [Z:{current_z}→{target_z}]"
                    # Usar sys.stderr para bypass dos filtros e garantir que apareça
                    sys.stderr.write(f"\r  ▶ {progress:.0f}% | SQM: ({current['x']}, {current['y']}) -> ({target['x']}, {target['y']}){floor_indicator}")
                    sys.stderr.flush()
                else:
                    current = self.current_pos
                    sys.stderr.write(f"\r  ▶ {progress:.0f}% | SQM: ({current['x']}, {current['y']}) -> ({target['x']}, {target['y']})")
                    sys.stderr.flush()
            except:
                sys.stderr.write(f"\r  ▶ {progress:.0f}%")
                sys.stderr.flush()
        
        if self.dry_run:
            # Em dry-run, apenas simular movimento
            self.logger.debug(f"[DRY-RUN] Movendo para ({target['x']}, {target['y']})")
            self.mem.update_position(target)
            
            # 🆕 SIMULAR PROTEÇÕES DE ESCADA EM DRY-RUN
            if is_stair_move:
                stairs_config = self.config.get("stairs", {})
                cooldown_enabled = stairs_config.get("cooldown_enabled", True)
                stair_cooldown = stairs_config.get("stair_cooldown_seconds", 3.0)
                validate_floor_change = stairs_config.get("validate_floor_change", True)
                
                arrows = {"north": "⬆️", "south": "⬇️", "east": "➡️", "west": "⬅️"}
                arrow = arrows.get(stairs_direction, "🪜")
                
                print(f"\n[DRY-RUN] {arrow} SQM de escada detectado!")
                if cooldown_enabled:
                    print(f"[DRY-RUN] Simulando cooldown anti-loop de {stair_cooldown}s...")
                self.logger.debug(f"[DRY-RUN] Movimento de escada simulado: {stairs_direction}")
                
                # Simulação mais rápida em dry-run
                time.sleep(0.1)
                
                if validate_floor_change and expects_floor_change:
                    print(f"[DRY-RUN] ✅ Simulando mudança de andar")
                    # Simular mudança de Z
                    if 'z' in target:
                        new_z = target['z'] + 1 if stairs_direction in ['north', 'east'] else target['z'] - 1
                        target['z'] = new_z
                        self.mem.update_position(target)
                        print(f"[DRY-RUN] Z simulado: {before_z or 0}→{new_z}")
                
                print("")
            else:
                time.sleep(0.05)  # Simulação rápida normal
            
            return True
        
        # Delegar ao MovementManager com pathfinding habilitado
        max_retries = 3
        retry_count = 0
        
        # Analytics: posição inicial para cálculo de distância
        start_pos = self.current_pos.copy() if hasattr(self, 'current_pos') else None
        
        while retry_count < max_retries:
            success = self.movement.move_to(target)
            
            # Atualizar posição atual sempre (sucesso ou falha)
            if not self.dry_run:
                try:
                    self.current_pos = get_coordinates_from_memory(self.mem, self.config.config_path)
                except:
                    self.current_pos = target.copy()
            else:
                self.current_pos = target.copy()
            
            # 🆕 APLICAR PROTEÇÕES DE ESCADA (independente de sucesso/falha)
            if is_stair_move:
                # Para escadas, verificar se houve mudança de Z (mais importante que posição exata)
                if not self.dry_run and before_z is not None:
                    try:
                        current = get_coordinates_from_memory(self.mem, self.config.config_path)
                        current_z = current.get('z')
                        if current_z != before_z:
                            # Mudança de andar detectada = escada funcionou
                            success = True
                            self.logger.info(f"🪜 Escada detectada: mudança Z:{before_z}→{current_z} (correção de sucesso)")
                    except:
                        pass
            
            if success:
                # 🆕 APLICAR PROTEÇÕES DE ESCADA
                if is_stair_move:
                    # Obter configurações de escada
                    stairs_config = self.config.get("stairs", {})
                    cooldown_enabled = stairs_config.get("cooldown_enabled", True)
                    stair_cooldown = stairs_config.get("stair_cooldown_seconds", 3.0)
                    validate_floor_change = stairs_config.get("validate_floor_change", True)
                    
                    # Direção da escada para logs
                    arrows = {"north": "⬆️", "south": "⬇️", "east": "➡️", "west": "⬅️"}
                    arrow = arrows.get(stairs_direction, "🪜")
                    
                    print(f"\n{arrow} SQM de escada detectado!")
                    self.logger.info(f"Movimento de escada executado: {stairs_direction} em ({target['x']}, {target['y']})")
                    
                    # Aplicar cooldown se habilitado
                    if cooldown_enabled and stair_cooldown > 0:
                        print(f"⏳ Aplicando cooldown anti-loop de {stair_cooldown}s...")
                        time.sleep(stair_cooldown)
                    else:
                        # Pausa mínima para estabilização mesmo se cooldown desabilitado
                        time.sleep(0.5)
                    
                    # 🆕 VALIDAR MUDANÇA DE ANDAR
                    if validate_floor_change and expects_floor_change and before_z is not None and not self.dry_run:
                        try:
                            # Ler posição após cooldown para verificar mudança
                            after_pos = get_coordinates_from_memory(self.mem, self.config.config_path)
                            after_z = after_pos.get('z')
                            
                            if before_z == after_z:
                                # Escada não funcionou
                                self.logger.warning(f"⚠️ ESCADA NÃO FUNCIONOU! Z permaneceu: {before_z}")
                                self.logger.warning(f"   Posição: ({after_pos.get('x')}, {after_pos.get('y')}, {after_z})")
                                print(f"⚠️ Aviso: Escada pode não ter funcionado (Z: {before_z})")
                            else:
                                # Escada funcionou corretamente
                                self.logger.info(f"✅ Escada funcionou corretamente: Z:{before_z}→{after_z}")
                                print(f"✅ Mudança de andar confirmada: Z:{before_z}→{after_z}")
                                
                                # Atualizar posição atual com novo Z
                                self.current_pos = after_pos
                        except Exception as e:
                            self.logger.warning(f"Erro ao validar mudança de andar: {e}")
                    
                    print("")  # Linha em branco para separar logs
                
                # Analytics: movimento bem-sucedido
                if self.analytics_hook and start_pos:
                    self.analytics_hook.on_move(
                        (start_pos['x'], start_pos['y']), 
                        (target['x'], target['y'])
                    )
                return True
            else:
                retry_count += 1
                if retry_count < max_retries:
                    # Analytics: obstáculo detectado
                    if self.analytics_hook:
                        self.analytics_hook.on_obstacle_detected()
                    # Pequena pausa antes de tentar novamente
                    time.sleep(0.3)
                else:
                    # Falha persistente - pular este ponto
                    if hasattr(self.movement, 'movement_count') and self.movement.movement_count % 10 == 0:  # Log apenas ocasionalmente
                        self.logger.warning(f"Obstáculo persistente em ({target['x']}, {target['y']}). Continuando...")
                    return False
        
        return False
    
    
    def _execute_click_action(self, action: Dict[str, Any]) -> None:
        """
        Executa um clique de mouse nas coordenadas especificadas.
        
        Args:
            action: Dicionário com informações do clique (screen_x, screen_y, button)
        """
        if self._shutting_down:
            return
            
        # Compatibilidade: tentar screen_x/y primeiro, depois mouse_x/y
        screen_x = action.get('screen_x', action.get('mouse_x', 0))
        screen_y = action.get('screen_y', action.get('mouse_y', 0))
        button = action.get('button', 'left')
        
        self.logger.info(f"Executando clique: botão {button} na posição ({screen_x}, {screen_y})")
        
        if self.dry_run:
            # Em dry-run, apenas simular clique
            self.logger.debug(f"[DRY-RUN] Clique simulado: {button} em ({screen_x}, {screen_y})")
            time.sleep(0.1)
            return
        
        try:
            # Usar clique tradicional (background input removido)
            # Mover o cursor para a posição
            mouse.move(screen_x, screen_y)
            
            # Pequena pausa para garantir que o cursor chegou
            time.sleep(0.1)
            
            # Executar o clique
            if button == 'left':
                mouse.click()
            elif button == 'right':
                mouse.right_click()
            elif button == 'middle':
                mouse.click(button='middle')
            else:
                self.logger.warning(f"Botão de mouse desconhecido: {button}. Usando clique esquerdo.")
                mouse.click()
                
        except Exception as e:
            if not self._shutting_down:
                self.logger.error(f"Erro ao executar clique de mouse: {e}")
        
        # Pausar após o clique para dar tempo de processamento ao jogo
        time.sleep(self.mouse_click_delay)
    
    def _execute_wait_action(self, action: Dict[str, Any]) -> None:
        """
        Executa uma ação de espera.
        
        Args:
            action: Dicionário com informações da espera (seconds)
        """
        wait_seconds = action.get('seconds', 1.0)
        self.logger.info(f"Executando espera de {wait_seconds:.1f} segundos")
        
        # Dividir a espera em intervalos menores para permitir interrupção
        wait_start = time.time()
        while time.time() - wait_start < wait_seconds and not self._stopped and not self._shutting_down:
            time.sleep(min(0.5, wait_seconds))  # Intervalo máximo de 0.5s
    
    def stop(self) -> None:
        """
        Para a reprodução em andamento.
        """
        self._stopped = True
        self._shutting_down = True
        self.logger.info("Parando reprodução...")
    
    def pause(self) -> None:
        """
        Pausa a reprodução do caminho.
        """
        if not self.paused:
            self.paused = True
            self.pause_event.clear()
            self.logger.info("⏸️ Reprodução pausada")
            
    def resume(self) -> None:
        """
        Retoma a reprodução do caminho.
        """
        if self.paused:
            self.paused = False
            self.pause_event.set()
            self.logger.info("▶️ Reprodução retomada")
    
    def _shutdown(self) -> None:
        """
        Finaliza a reprodução e libera recursos.
        """
        # Flag para indicar que o processo de shutdown já iniciou
        if self._shutting_down:
            return
            
        self._shutting_down = True
        self._stopped = True
        
        try:
            # Dar um tempo para as threads perceberem as flags
            time.sleep(0.5)
            
            # Parar sistema de batalha
            if self.battle_integration:
                self.battle_integration.stop()
                self.logger.info("⚔️ Sistema de batalha parado")
            
                
            # Remover hotkeys
            keyboard.unhook_all()
            
            # Só fechar a conexão com o processo após todas as threads terem terminado
            if hasattr(self, 'mem'):
                self.mem.cleanup()
                
        except Exception as e:
            self.logger.warning(f"Erro ao finalizar: {e}")
            
        # Resumo compacto
        print("\n[OK] EXECUCAO CONCLUIDA")
        if hasattr(self, 'current_action_index'):
            completion = (self.current_action_index / len(self.path)) * 100
            print(f"   Progresso: {completion:.0f}%")
            
        if hasattr(self, 'movement') and hasattr(self.movement, 'obstacle_tracker'):
            obstacles = len(self.movement.obstacle_tracker.get_all_obstacles())
            if obstacles > 0:
                print(f"   Obstaculos: {obstacles}")
        print("")


def main() -> None:
    """
    Função principal do reprodutor de caminhos.
    """
    import argparse
    
    # Limpar console imediatamente
    import os
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Configurar parser de argumentos
    parser = argparse.ArgumentParser(description="Reprodutor de caminhos para PokeTibia")
    parser.add_argument('path_file', help="Arquivo JSON gerado pelo gravador")
    parser.add_argument('-c', '--config', default='config/config.json', help="Arquivo de configuração")
    parser.add_argument('-d', '--debug', action='store_true', help="Ativar modo de debug")
    parser.add_argument('--no-mouse', action='store_true', help="Ignorar eventos de mouse no caminho")
    parser.add_argument('--dry-run', action='store_true', help="Simular execução sem comandos reais")
    args = parser.parse_args()
    
    try:
        # Configurar modo de debug se necessário
        if args.debug:
            config = get_config(args.config)
            config.set("debug", True)
            config.save_config()
        
        # Logging já configurado no início do arquivo
        logger = get_logger(__name__)
        
        print("\n>>> INICIANDO BOT")
        print("=" * 40)
        
        # Verificar se o arquivo de caminho existe
        path_file = args.path_file
        if not os.path.exists(path_file):
            # Tentar procurar na pasta paths
            paths_dir = "paths"
            alternative_path = os.path.join(paths_dir, os.path.basename(path_file))
            if os.path.exists(alternative_path):
                path_file = alternative_path
                logger.info(f"Usando caminho de arquivo alternativo: {path_file}")
            else:
                logger.error(f"Arquivo de caminho não encontrado: {path_file}")
                return 1

        # Carregar arquivo de caminho
        try:
            with open(path_file, 'r') as f:
                data = json.load(f)
                
                # Verificar formato do arquivo
                if isinstance(data, list):
                    # Formato antigo: lista direta
                    path_data = data
                else:
                    # Formato novo: objeto com path e metadata
                    path_data = data.get('path', [])
                    
                logger.info(f"Carregado caminho com {len(path_data)} ações de {path_file}")
                
                # Remover eventos de mouse se solicitado
                if args.no_mouse:
                    path_data = [action for action in path_data if action.get('type') != ACTION_CLICK]
                    logger.info(f"Eventos de mouse ignorados. Caminho atualizado com {len(path_data)} ações.")
                    
                # DEBUG: Imprimir as primeiras ações do caminho para verificação
                if len(path_data) > 0:
                    logger.debug(f"Primeiras ações: {path_data[0:3]}")
        except Exception as e:
            logger.error(f"Erro ao carregar arquivo de caminho: {e}")
            return 1
            
        # Iniciar reprodução
        player = PathPlayer(args.config, path_data, path_file, dry_run=args.dry_run)
        
            
        player.start()
            
    except Exception as e:
        logger = get_logger(__name__)
        logger.critical(f"Erro fatal: {e}", exc_info=True)
        return 1
        
    return 0


if __name__ == '__main__':
    sys.exit(main())