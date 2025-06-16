"""
PokeTibia Bot - Memory Management Module
Enhanced memory access system with better error handling, caching, 
and robustness for the PokeTibia Bot.

Refactored to eliminate code duplication using BaseMemoryManager.
"""
import ctypes
import psutil
import time
import logging
import threading
import json
from pathlib import Path
from typing import Dict, List, Tuple, Any, Union, Optional, Type
from ctypes import wintypes
from utils.security_validator import validate_memory_address, ValidationResult
from utils.robust_exceptions import robust_operation, register_cleanup_handler, robust_method
from utils.unified_logging import get_module_logger

# Core memory access functionality


# Constants for memory access - using minimal required permissions
PROCESS_VM_READ = 0x0010  # Required for ReadProcessMemory
PROCESS_QUERY_INFORMATION = 0x0400  # Required for process information
PROCESS_VM_OPERATION = 0x0008  # Required for VirtualQueryEx

# Use minimal permissions following principle of least privilege
REQUIRED_PROCESS_ACCESS = PROCESS_VM_READ | PROCESS_QUERY_INFORMATION | PROCESS_VM_OPERATION

# Legacy constant for backward compatibility (deprecated)
PROCESS_ALL_ACCESS = 0x1F0FFF




class ProcessError(Exception):
    """Base exception for process-related errors."""
    pass


class ProcessNotFoundError(ProcessError):
    """Exception raised when a process is not found."""
    pass


class MemoryAccessError(ProcessError):
    """Exception raised when memory access fails."""
    pass


class BaseMemoryManager:
    """
    Base class with common functionality shared between MemoryManager and SimpleMemoryManager.
    Contains utility methods that were previously duplicated.
    """
    
    def __init__(self, module_name: str):
        """Initialize base functionality."""
        self.module_name = module_name
        self.pid = None
        self.handle = None
        
        # Initialize kernel32 DLL
        self.kernel32 = ctypes.windll.kernel32
        
        # Setup unified logging
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.logger.info(f"Inicializando {self.__class__.__name__} para módulo: {module_name}")
        
        # Address configuration system (Tibialyzer-inspired)
        self.address_config = None
        self._load_address_config()
    
    def _find_process_pid(self) -> Optional[int]:
        """
        Find the process ID by name.
        
        Returns:
            Process ID or None if not found
        """
        self.logger.debug(f"Procurando processo: {self.module_name}")
        
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proc.info['name'] and proc.info['name'].lower() == self.module_name.lower():
                    pid = proc.info['pid']
                    self.logger.info(f"Processo encontrado: {self.module_name} (PID: {pid})")
                    return pid
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess) as e:
                self.logger.debug(f"Erro ao acessar processo: {e}")
                continue
        
        self.logger.warning(f"Processo não encontrado: {self.module_name}")
        return None
    
    def _load_address_config(self) -> None:
        """Load address configuration file based on client version (Tibialyzer pattern)."""
        import json
        import os
        
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'addresses')
        config_file = os.path.join(config_dir, 'pokealliance_v1.0.json')
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    self.address_config = json.load(f)
                    version = self.address_config.get('version', 'unknown')
                    self.logger.info(f"Configuração de endereços carregada para versão: {version}")
                    self.logger.debug(f"Endereços disponíveis: {list(self.address_config.get('addresses', {}).keys())}")
            else:
                self.logger.warning(f"Arquivo de configuração não encontrado: {config_file}")
                self.logger.warning(f"Address config file not found: {config_file}")
                self.address_config = None
        except Exception as e:
            self.logger.error(f"Failed to load address config: {e}")
            self.address_config = None
    
    def get_address(self, address_name: str) -> Optional[int]:
        """Get memory address by name from configuration (Tibialyzer pattern with pointer chains)."""
        if not self.address_config:
            return None
        
        # Try pointer chains first (dynamic addresses)
        if self.address_config.get('use_pointer_chains', False):
            pointer_chains = self.address_config.get('pointer_chains', {})
            chain_str = pointer_chains.get(address_name)
            
            if chain_str:
                try:
                    result = self._resolve_pointer_chain(chain_str)
                    if result is not None:
                        return result
                except Exception as e:
                    self.logger.debug(f"Pointer chain failed for {address_name}: {e}")
        
        # Fallback to static addresses
        if self.address_config.get('fallback_to_static', False):
            static_addresses = self.address_config.get('static_addresses', {})
            address_str = static_addresses.get(address_name)
            
            if address_str:
                try:
                    return int(address_str, 16) if address_str.startswith('0x') else int(address_str)
                except ValueError:
                    self.logger.error(f"Invalid static address format for {address_name}: {address_str}")
        
        return None
    
    def _resolve_pointer_chain(self, chain_str: str) -> Optional[int]:
        """Resolve a pointer chain string (Tibialyzer format: moduleName+offset>jump1>jump2)."""
        try:
            # Parse chain format: "PokeAlliance_dx.exe+0x12345>0x10>0x4"
            if '+' not in chain_str:
                return None
            
            # Split module and chain
            parts = chain_str.split('+')
            if len(parts) != 2:
                return None
            
            module_name = parts[0].strip()
            chain_part = parts[1]
            
            # Get module base address
            module_base = self._get_module_base_address(module_name)
            if module_base is None:
                return None
            
            # Parse chain: offset>jump1>jump2...
            chain_elements = chain_part.split('>')
            if not chain_elements:
                return None
            
            # Start with module base + initial offset
            initial_offset_str = chain_elements[0]
            try:
                initial_offset = int(initial_offset_str, 16) if initial_offset_str.startswith('0x') else int(initial_offset_str)
            except ValueError:
                return None
            
            current_address = module_base + initial_offset
            
            # Follow the pointer chain
            for jump_str in chain_elements[1:]:
                try:
                    # Read pointer at current address
                    pointer_value = self.read_memory(current_address, ctypes.c_uint32)
                    
                    # Add jump offset
                    jump_offset = int(jump_str, 16) if jump_str.startswith('0x') else int(jump_str)
                    current_address = pointer_value + jump_offset
                    
                except Exception as e:
                    self.logger.debug(f"Failed to follow pointer chain at {hex(current_address)}: {e}")
                    return None
            
            return current_address
            
        except Exception as e:
            self.logger.debug(f"Error resolving pointer chain '{chain_str}': {e}")
            return None
    
    def _get_module_base_address(self, module_name: str) -> Optional[int]:
        """Get base address of a module in the target process."""
        try:
            import psutil
            if not hasattr(self, 'pid') or self.pid is None:
                return None
            
            process = psutil.Process(self.pid)
            
            # Look through memory maps for the module
            for memory_map in process.memory_maps():
                if module_name.lower() in memory_map.path.lower():
                    # Parse address from format like "7ff6c0000000-7ff6c0001000"
                    addr_range = memory_map.addr.split('-')
                    if len(addr_range) >= 1:
                        try:
                            base_addr = int(addr_range[0], 16)
                            self.logger.debug(f"Found module {module_name} at base {hex(base_addr)}")
                            return base_addr
                        except ValueError:
                            continue
            
            # Fallback: try to get main module base
            if hasattr(process, 'exe'):
                main_exe = process.exe()
                if module_name.lower() in main_exe.lower():
                    # For main executable, often starts at standard base
                    return 0x400000  # Common base for executables
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Error getting module base for {module_name}: {e}")
            return None
    
    def read_memory(self, address: int, data_type: Type = ctypes.c_int32) -> Any:
        """Read memory - needs to be implemented in child classes."""
        raise NotImplementedError("read_memory must be implemented in child classes")
    
    def _open_process(self, pid: int) -> int:
        """
        Open a handle to the process.
        
        Args:
            pid: Process ID
            
        Returns:
            Process handle
            
        Raises:
            MemoryAccessError: If opening the process fails
        """
        handle = self.kernel32.OpenProcess(REQUIRED_PROCESS_ACCESS, False, pid)
        if not handle:
            error_code = ctypes.get_last_error()
            raise MemoryAccessError(f"Failed to open process (Error {error_code}): {ctypes.WinError(error_code)}")
        
        return handle
    
    def _close_handle(self) -> None:
        """Close the process handle safely."""
        if hasattr(self, 'handle') and self.handle:
            try:
                self.kernel32.CloseHandle(self.handle)
                self.logger.debug("Process handle closed")
            except Exception as e:
                self.logger.warning(f"Error closing handle: {e}")
            
            self.handle = None
    
    def is_process_running(self) -> bool:
        """
        Check if the target process is running.
        
        Returns:
            True if process is running, False otherwise
        """
        if self.pid is None:
            return False
        
        try:
            process = psutil.Process(self.pid)
            return process.is_running() and process.name().lower() == self.module_name.lower()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            return False


class MemoryManager(BaseMemoryManager):
    """
    Enhanced memory manager with robust error handling, caching, and reconnection.
    Implements the MemoryProvider interface from the architecture.
    """
    def __init__(self, module_name: str, auto_reconnect: bool = True, cache_enabled: bool = True):
        """
        Initialize the memory manager.
        
        Args:
            module_name: Name of the process executable
            auto_reconnect: Whether to automatically attempt reconnection
            cache_enabled: Whether to enable memory read caching
        """
        # Initialize base functionality
        super().__init__(module_name)
        
        self.auto_reconnect = auto_reconnect
        self.cache_enabled = cache_enabled
        
        # Override logger for this specific class
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.logger.info(f"Inicializando MemoryManager avançado para {module_name}")
        self.logger.info(f"Configurações: auto_reconnect={auto_reconnect}, cache_enabled={cache_enabled}")
        
        # Thread safety locks
        self._cache_lock = threading.RLock()  # For cache operations
        self._connection_lock = threading.RLock()  # For connection state
        self._monitor_lock = threading.Lock()  # For monitor thread
        
        # Legacy cache variables removed - using unified cache system
        
        # Connection state (protected by _connection_lock)
        self.connected = False
        # pid and handle inherited from BaseMemoryManager
        self.base_addr = None
        self.module_size = None
        self.is_wow64 = False
        self.ptr_type = None
        self.last_connect_attempt = 0
        self.reconnect_interval = 5.0  # 5 seconds between reconnection attempts
        
        # Blocked regions to avoid reading from
        self.blocked_regions = []
        
        # Reconnection monitoring
        self.monitor_thread = None
        self.stop_monitoring = False
        
        # Initialize additional DLLs
        self._init_dlls()
        
        # Initialize unified cache system
        self._init_unified_cache()
        
        # Registrar cleanup handler
        register_cleanup_handler(f"memory_manager_{id(self)}", self.cleanup)
        
        # Attempt initial connection
        self.initialize()
    
    def _init_dlls(self) -> None:
        """Initialize additional Windows DLLs for enhanced memory access."""
        try:
            # kernel32 already initialized in BaseMemoryManager
            self.psapi = ctypes.WinDLL("Psapi.dll", use_last_error=True)
        except Exception as e:
            self.logger.error(f"Failed to load required DLLs: {e}")
            raise RuntimeError(f"Failed to load required DLLs: {e}")
    
    def _init_unified_cache(self) -> None:
        """Initialize unified cache system."""
        try:
            from cache import get_cache_manager
            self.unified_cache = get_cache_manager()
            
            # Migrar cache existente se houver
            self._migrate_existing_cache()
            
            # Flag para indicar que cache unificado está ativo
            self.unified_cache_active = True
            
            self.logger.debug("Unified cache system initialized successfully")
            
        except ImportError:
            # Cache unificado não disponível, usar sistema antigo
            self.unified_cache = None
            self.unified_cache_active = False
            self.logger.info("Unified cache not available, using legacy cache system")
            
        except Exception as e:
            # Erro na inicialização, usar sistema antigo
            self.unified_cache = None
            self.unified_cache_active = False
            self.logger.warning(f"Failed to initialize unified cache: {e}")
    
    def _migrate_existing_cache(self) -> None:
        """Migration no longer needed - legacy cache removed."""
        pass
    
    def initialize(self) -> bool:
        """
        Initialize the memory manager and connect to the process.
        
        Returns:
            bool: True if initialization was successful
        """
        try:
            # Connect to the process
            self._connect()
            
            # Start reconnection monitoring if enabled
            with self._monitor_lock:
                if self.auto_reconnect and not self.monitor_thread:
                    self.stop_monitoring = False
                    self.monitor_thread = threading.Thread(target=self._reconnection_monitor, daemon=True)
                    self.monitor_thread.start()
                    self.logger.debug("Reconnection monitoring started")
            
            with self._connection_lock:
                return self.connected
        except Exception as e:
            self.logger.error(f"Initialization error: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up resources used by the memory manager."""
        # Stop reconnection monitoring
        with self._monitor_lock:
            if self.monitor_thread:
                self.stop_monitoring = True
                self.monitor_thread.join(timeout=1.0)
                self.monitor_thread = None
        
        # Close handle
        self._close_handle()
        
        # Clear unified cache
        if hasattr(self, 'unified_cache') and self.unified_cache:
            self.unified_cache.clear('memory')
    
    @robust_method("memory_read", cleanup_on_error=False, attempt_recovery=True)
    def read_memory(self, address: int, data_type: Type = ctypes.c_int32, 
                   retries: int = 3, delay: float = 0.01, 
                   use_cache: bool = True) -> Any:
        """
        Read a value from memory at the specified address.
        
        Args:
            address: Memory address to read from
            data_type: Type of data to read
            retries: Number of retry attempts
            delay: Delay between retries in seconds
            use_cache: Whether to use cache for this read
            
        Returns:
            The value read from memory
            
        Raises:
            MemoryAccessError: If reading fails after all retries
        """
        # Validate memory address
        validation_result = validate_memory_address(address)
        if not validation_result.is_valid:
            raise ValueError(f"Invalid memory address: {validation_result.error_message}")
        
        # Use validated address
        validated_address = validation_result.sanitized_value
        
        # Check if connected
        with self._connection_lock:
            if not self.connected:
                if self.auto_reconnect:
                    self._try_reconnect()
                    if not self.connected:
                        raise MemoryAccessError(f"Not connected to process {self.module_name}")
                else:
                    raise MemoryAccessError(f"Not connected to process {self.module_name}")
        
        # Check if address is in a blocked region
        for start, end in self.blocked_regions:
            if start <= validated_address <= end:
                raise MemoryAccessError(f"Address {hex(validated_address)} is in a blocked region")
        
        # Check cache if enabled
        if self.cache_enabled and use_cache:
            # Try unified cache first
            if self.unified_cache_active and self.unified_cache:
                unified_key = f"mem_{validated_address:x}_{str(data_type)}"
                cached_value = self.unified_cache.get_memory(unified_key)
                if cached_value is not None:
                    return cached_value
            # No fallback to legacy cache - unified cache only
        
        # Address validation already done above, removing redundant check
        
        # Attempt to read with retries
        last_error = None
        for i in range(retries):
            try:
                # Create buffer for the data
                buffer = data_type()
                read = ctypes.c_size_t()
                
                # Read the memory
                with self._connection_lock:
                    handle = self.handle
                
                result = self.kernel32.ReadProcessMemory(
                    handle, 
                    ctypes.c_void_p(validated_address), 
                    ctypes.byref(buffer), 
                    ctypes.sizeof(buffer), 
                    ctypes.byref(read)
                )
                
                error_code = ctypes.get_last_error()
                
                # Special handling for specific error codes
                if error_code == 0 and not result:
                    # ERROR_SUCCESS but ReadProcessMemory returned FALSE
                    # This usually means partial read completed successfully
                    if read.value > 0:
                        self.logger.debug(f"Partial read completed: {read.value} bytes at {hex(validated_address)}")
                        # Continue to process the partial data
                    else:
                        raise MemoryAccessError(f"Read failed with ERROR_SUCCESS but no data at {hex(validated_address)}")
                
                elif error_code == 299:
                    # ERROR_PARTIAL_COPY - partial read
                    if read.value > 0:
                        self.logger.debug(f"Partial read (ERROR_PARTIAL_COPY): {read.value} bytes at {hex(validated_address)}")
                        # Continue to process the partial data
                    else:
                        raise MemoryAccessError(f"ERROR_PARTIAL_COPY with no data at {hex(validated_address)}")
                
                # Check if read was successful
                elif not result and error_code != 0:
                    raise MemoryAccessError(f"Read failed (Error {error_code}): {ctypes.WinError(error_code)}")
                
                # Verify we read the right amount of data
                if read.value == 0:
                    raise MemoryAccessError(f"No data read at {hex(validated_address)}")
                elif read.value != ctypes.sizeof(buffer):
                    # Partial read - this can happen at page boundaries or with protected memory
                    # Log as debug, not error
                    self.logger.debug(f"Partial read: {read.value}/{ctypes.sizeof(buffer)} bytes at {hex(validated_address)}")
                    # For partial reads, we might still have valid data for smaller types
                    if data_type in [DataType.BYTE, DataType.SHORT] and read.value >= ctypes.sizeof(buffer):
                        # We have enough data for the requested type
                        pass
                    else:
                        raise MemoryAccessError(f"Partial read: {read.value}/{ctypes.sizeof(buffer)} bytes at {hex(validated_address)}")
                
                # Cache the result if enabled
                if self.cache_enabled and use_cache:
                    if self.unified_cache_active and self.unified_cache:
                        # Use unified cache
                        unified_key = f"mem_{validated_address:x}_{str(data_type)}"
                        self.unified_cache.put_memory(unified_key, buffer.value)
                    # No fallback to legacy cache - unified cache only
                
                return buffer.value
            
            except Exception as e:
                last_error = e
                if i < retries - 1:  # Not the last retry
                    self.logger.debug(f"Read attempt {i+1}/{retries} failed for {hex(validated_address)}: {e}")
                    time.sleep(delay)
                    
                    # Check if we need to reconnect
                    if isinstance(e, MemoryAccessError) and "Handle is invalid" in str(e):
                        self._try_reconnect()
                        with self._connection_lock:
                            if not self.connected:
                                break  # No point retrying if reconnection failed
        
        # If we get here, all attempts failed
        self.logger.debug(f"🎮 Não foi possível conectar ao jogo após {retries} tentativas")
        if last_error:
            raise last_error
        else:
            raise MemoryAccessError(f"Failed to read memory at {hex(validated_address)}")
    
    def resolve_pointer_chain(self, base_address: int, offsets: List[int]) -> int:
        """
        Resolve a pointer chain starting from the base address.
        
        Args:
            base_address: Base address to start from
            offsets: List of offsets to follow
            
        Returns:
            Final resolved address
            
        Raises:
            MemoryAccessError: If resolving fails
        """
        # Start with the base address
        addr = self.base_addr + base_address if self.base_addr is not None else base_address
        self.logger.debug(f"Resolving pointer chain starting at {hex(addr)}")
        
        # Follow each offset in the chain
        for i, offset in enumerate(offsets):
            # Read the pointer value
            try:
                ptr = self.read_memory(addr, self.ptr_type)
            except MemoryAccessError as e:
                raise MemoryAccessError(f"Failed to resolve pointer at step {i+1}: {e}")
            
            # Apply the offset
            addr = ptr + offset
            self.logger.debug(f"  Step {i+1}: {hex(ptr)} + {hex(offset)} = {hex(addr)}")
            
            # Verify address is reasonable
            if not (0 <= addr < (2**48)):  # 48-bit is typical virtual address space
                raise ValueError(f"Pointer {hex(addr)} seems invalid (out of bounds)")
        
        return addr
    
    def is_process_running(self) -> bool:
        """
        Check if the target process is running.
        
        Returns:
            True if process is running, False otherwise
        """
        with self._connection_lock:
            if self.pid is None:
                return False
            
            try:
                # Check if process still exists
                process = psutil.Process(self.pid)
                return process.is_running() and process.name().lower() == self.module_name.lower()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                return False
    
    def clear_cache(self) -> None:
        """Clear the memory read cache."""
        # Clear unified cache if active
        if self.unified_cache_active and self.unified_cache:
            self.unified_cache.clear('memory')
            self.logger.debug("Unified memory cache cleared")
        
        # Legacy cache removed - only unified cache used
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get detailed cache statistics."""
        if self.unified_cache_active and self.unified_cache:
            return self.unified_cache.get_cache_stats('memory')
        else:
            # Unified cache not available
            return {
                'type': 'unified_cache_unavailable',
                'enabled': False,
                'error': 'Unified cache system not initialized'
            }
    
    def get_cache_hit_rate(self) -> float:
        """Get cache hit rate (0.0 to 1.0)."""
        if self.unified_cache_active and self.unified_cache:
            stats = self.unified_cache.get_cache_stats('memory')
            return stats['stats']['hit_rate']
        else:
            return 0.0  # Legacy cache doesn't track hit rate
    
    def _connect(self) -> None:
        """
        Connect to the process and initialize memory access.
        
        Raises:
            ProcessNotFoundError: If process is not found
            MemoryAccessError: If connection fails
        """
        with self._connection_lock:
            try:
                # Record attempt time
                self.last_connect_attempt = time.time()
                
                # Find process
                self.pid = self._find_process_pid()
                if not self.pid:
                    self.connected = False
                    raise ProcessNotFoundError(f"Process '{self.module_name}' not found")
                
                # Open process handle
                self.handle = self._open_process(self.pid)
                
                # Detect architecture
                self.is_wow64 = self._detect_wow64(self.handle)
                self.ptr_type = ctypes.c_uint32 if self.is_wow64 else ctypes.c_uint64
                
                # Get module information
                module_info = self._get_module_info(self.handle, self.module_name)
                if module_info:
                    self.base_addr, self.module_size = module_info
                    self.logger.info(f"Connected to {self.module_name} (PID: {self.pid})" +
                                   f", Base address: {hex(self.base_addr)}, Size: {self.module_size}")
                else:
                    self.logger.warning(f"Connected to {self.module_name} (PID: {self.pid}) but couldn't get module info")
                
                # Clear cache on new connection
                self.clear_cache()
                
                self.connected = True
            
            except ProcessNotFoundError:
                self.connected = False
                raise
            
            except Exception as e:
                self._close_handle()
                self.connected = False
                raise MemoryAccessError(f"Failed to connect to process: {e}")
    
    # _find_process_pid and _open_process methods inherited from BaseMemoryManager
    
    def _detect_wow64(self, handle: int) -> bool:
        """
        Detect if process is 32-bit running on 64-bit system.
        
        Args:
            handle: Process handle
            
        Returns:
            True if process is 32-bit on 64-bit system
        """
        is_wow = wintypes.BOOL()
        self.kernel32.IsWow64Process(handle, ctypes.byref(is_wow))
        return bool(is_wow.value)
    
    def _get_module_info(self, handle: int, module_name: str) -> Optional[Tuple[int, int]]:
        """
        Get information about a module in the process.
        
        Args:
            handle: Process handle
            module_name: Module name
            
        Returns:
            Tuple of (base_address, module_size) or None if not found
            
        Raises:
            MemoryAccessError: If getting module information fails
        """
        try:
            # Define MODULEINFO structure
            class MODULEINFO(ctypes.Structure):
                _fields_ = [
                    ("lpBaseOfDll", wintypes.LPVOID),
                    ("SizeOfImage", wintypes.DWORD),
                    ("EntryPoint", wintypes.LPVOID),
                ]
            
            # Enumerate modules
            hMods = (wintypes.HMODULE * 1024)()
            needed = wintypes.DWORD()
            if not self.psapi.EnumProcessModules(
                handle, ctypes.byref(hMods), ctypes.sizeof(hMods), ctypes.byref(needed)
            ):
                error_code = ctypes.get_last_error()
                raise MemoryAccessError(f"Failed to enumerate modules (Error {error_code}): {ctypes.WinError(error_code)}")
            
            # Find the target module
            count = needed.value // ctypes.sizeof(wintypes.HMODULE)
            for i in range(count):
                mod = hMods[i]
                name_buf = ctypes.create_unicode_buffer(256)
                
                self.psapi.GetModuleBaseNameW(handle, mod, name_buf, ctypes.sizeof(name_buf))
                
                if name_buf.value.lower() == module_name.lower():
                    # Get module information
                    mi = MODULEINFO()
                    self.psapi.GetModuleInformation(handle, mod, ctypes.byref(mi), ctypes.sizeof(mi))
                    return mi.lpBaseOfDll, mi.SizeOfImage
            
            # Module not found
            return None
        
        except Exception as e:
            if isinstance(e, MemoryAccessError):
                raise
            raise MemoryAccessError(f"Failed to get module information: {e}")
    
    # _close_handle method inherited from BaseMemoryManager
    
    def _try_reconnect(self) -> bool:
        """
        Attempt to reconnect to the process.
        
        Returns:
            True if reconnection was successful
        """
        with self._connection_lock:
            # Check if we tried reconnecting recently
            current_time = time.time()
            if current_time - self.last_connect_attempt < self.reconnect_interval:
                return False
        
        # Close existing handle if any
        self._close_handle()
        
        try:
            self._connect()
            with self._connection_lock:
                return self.connected
        except Exception as e:
            self.logger.warning(f"Reconnection attempt failed: {e}")
            return False
    
    def _reconnection_monitor(self) -> None:
        """Background thread for monitoring connection and reconnecting as needed."""
        while not self.stop_monitoring:
            try:
                with self._connection_lock:
                    connected = self.connected
                
                # Check if process is still running
                if connected and not self.is_process_running():
                    self.logger.warning(f"Process {self.module_name} is no longer running")
                    with self._connection_lock:
                        self.connected = False
                    self._close_handle()
                
                # Try to reconnect if disconnected
                elif not connected:
                    if self._try_reconnect():
                        self.logger.info(f"Successfully reconnected to {self.module_name}")
            
            except Exception as e:
                self.logger.error(f"Error in reconnection monitor: {e}")
            
            # Sleep for a while
            for _ in range(10):  # Check stop flag more frequently
                if self.stop_monitoring:
                    break
                time.sleep(0.1)
    
    def _clear_old_cache_entries(self, current_time: float) -> None:
        """
        Clear old cache entries - handled by unified cache system.
        
        Args:
            current_time: Current time for comparison
        """
        # Cache cleanup is handled automatically by unified cache
        pass
    
    # Métodos específicos para leitura de diferentes tipos de dados
    def read_uint16(self, address: int) -> int:
        """Lê um valor uint16 (2 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_uint16)
    
    def read_uint32(self, address: int) -> int:
        """Lê um valor uint32 (4 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_uint32)
    
    def read_int32(self, address: int) -> int:
        """Lê um valor int32 (4 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_int32)
    
    def read_uint64(self, address: int) -> int:
        """Lê um valor uint64 (8 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_uint64)
    
    def read_float(self, address: int) -> float:
        """Lê um valor float (4 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_float)
    
    def read_double(self, address: int) -> float:
        """Lê um valor double (8 bytes) do endereço especificado."""
        return self.read_memory(address, ctypes.c_double)
    
    def read_bytes(self, address: int, size: int, chunk_size: int = 4096) -> bytes:
        """
        Lê uma sequência de bytes do endereço especificado usando leitura fragmentada.
        
        Args:
            address: Endereço de memória
            size: Número de bytes para ler
            chunk_size: Tamanho dos fragmentos (padrão: 4KB para evitar WinError 299)
            
        Returns:
            Bytes lidos da memória
        """
        if size <= chunk_size:
            # Read small amounts directly
            buffer = ctypes.create_string_buffer(size)
            bytes_read = ctypes.c_size_t()
            
            with self._connection_lock:
                handle = self.handle
            
            if not self.kernel32.ReadProcessMemory(
                handle,
                ctypes.c_void_p(address),
                buffer,
                size,
                ctypes.byref(bytes_read)
            ):
                error_code = ctypes.get_last_error()
                raise MemoryAccessError(f"Failed to read {size} bytes at {hex(address)}: {ctypes.WinError(error_code)}")
            
            return buffer.raw[:bytes_read.value]
        
        # Read large amounts in chunks to avoid WinError 299
        result = bytearray()
        remaining = size
        current_addr = address
        
        while remaining > 0:
            current_chunk_size = min(remaining, chunk_size)
            
            try:
                buffer = ctypes.create_string_buffer(current_chunk_size)
                bytes_read = ctypes.c_size_t()
                
                with self._connection_lock:
                    handle = self.handle
                
                if not self.kernel32.ReadProcessMemory(
                    handle,
                    ctypes.c_void_p(current_addr),
                    buffer,
                    current_chunk_size,
                    ctypes.byref(bytes_read)
                ):
                    error_code = ctypes.get_last_error()
                    if error_code == 299:  # Partial read error
                        # Try with smaller chunk size
                        if current_chunk_size > 512:
                            smaller_chunk = current_chunk_size // 2
                            self.logger.debug(f"Retrying with smaller chunk: {smaller_chunk} bytes at {hex(current_addr)}")
                            continue
                    raise MemoryAccessError(f"Failed to read {current_chunk_size} bytes at {hex(current_addr)}: {ctypes.WinError(error_code)}")
                
                chunk_data = buffer.raw[:bytes_read.value]
                result.extend(chunk_data)
                
                remaining -= bytes_read.value
                current_addr += bytes_read.value
                
                # If we didn't read the full chunk, we've hit the end of readable memory
                if bytes_read.value < current_chunk_size:
                    break
                    
            except MemoryAccessError as e:
                if "299" in str(e) and current_chunk_size > 512:
                    # Try with even smaller chunks for problematic regions
                    current_chunk_size = current_chunk_size // 2
                    self.logger.debug(f"Reducing chunk size to {current_chunk_size} due to: {e}")
                    continue
                else:
                    raise
        
        return bytes(result)
    
    @property
    def process_handle(self) -> int:
        """Retorna o handle do processo para uso direto."""
        with self._connection_lock:
            return self.handle


class SimpleMemoryManager(BaseMemoryManager):
    """
    Simplified memory manager for basic memory access.
    Useful for minimal implementations with reduced overhead.
    """
    def __init__(self, module_name: str):
        """
        Initialize the simple memory manager.
        
        Args:
            module_name: Name of the process executable
        """
        # Initialize base functionality
        super().__init__(module_name)
        
        # Override logger name for this class
        self.logger = logging.getLogger(__name__)
        
        # Configuration
        self.address_config = None
        self.config_file = Path("config/addresses/pokealliance_v1.0.json")
        
        # handle already initialized in BaseMemoryManager
        
        # Initialize
        self.initialize()
        
        # Load address configuration
        self._load_address_config()
    
    def initialize(self) -> bool:
        """
        Initialize the memory manager and connect to the process.
        
        Returns:
            bool: True if initialization was successful
        """
        try:
            # Find process ID
            self.pid = self._find_process_pid()
            if not self.pid:
                raise ProcessNotFoundError(f"Process '{self.module_name}' not found")
            
            # Open process handle
            self.handle = self._open_process(self.pid)
            
            self.logger.info(f"Connected to {self.module_name} (PID: {self.pid})")
            return True
        
        except Exception as e:
            self.logger.error(f"Initialization error: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up resources used by the memory manager."""
        self._close_handle()
    
    def read_memory(self, address: int, data_type: Type = ctypes.c_int32) -> Any:
        """
        Read a value from memory at the specified address.
        
        Args:
            address: Memory address to read from
            data_type: Type of data to read
            
        Returns:
            The value read from memory
            
        Raises:
            MemoryAccessError: If reading fails
        """
        try:
            # Create buffer for the data
            buffer = data_type()
            read = ctypes.c_size_t()
            
            # Read the memory
            if not self.kernel32.ReadProcessMemory(
                self.handle, 
                ctypes.c_void_p(address), 
                ctypes.byref(buffer), 
                ctypes.sizeof(buffer), 
                ctypes.byref(read)
            ):
                error_code = ctypes.get_last_error()
                raise MemoryAccessError(f"Read failed (Error {error_code}): {ctypes.WinError(error_code)}")
            
            return buffer.value
        
        except Exception as e:
            # Mensagem mais amigável para o usuário
            if "Error 299" in str(e) or "ReadProcessMemory" in str(e):
                self.logger.debug(f"🎮 Aguardando conexão com o jogo... (PokeTibia não está rodando)")
            else:
                self.logger.error(f"Erro ao acessar memória do jogo: {e}")
            
            if isinstance(e, MemoryAccessError):
                raise
            raise MemoryAccessError(f"Failed to read memory at {hex(address)}: {e}")
    
    def resolve_pointer_chain(self, base_address: int, offsets: List[int]) -> int:
        """
        Resolve a pointer chain starting from the base address.
        
        Args:
            base_address: Base address to start from
            offsets: List of offsets to follow
            
        Returns:
            Final resolved address
            
        Raises:
            MemoryAccessError: If resolving fails
        """
        # Simple implementation without extra features
        addr = base_address
        
        # Follow each offset in the chain
        for i, offset in enumerate(offsets):
            try:
                # Use c_uint32 as default pointer type
                ptr = self.read_memory(addr, ctypes.c_uint32)
                addr = ptr + offset
            except MemoryAccessError as e:
                raise MemoryAccessError(f"Failed to resolve pointer at step {i+1}: {e}")
        
        return addr
    
    
    # All utility methods inherited from BaseMemoryManager:
    # - is_process_running()
    # - _find_process_pid()
    # - _open_process() 
    # - _close_handle()


# Factory function for creating memory managers
def get_memory_manager(module_name: str, simple: bool = False, 
                       auto_reconnect: bool = True, cache_enabled: bool = True):
    """
    Create and initialize a memory manager for the specified process.
    
    Args:
        module_name: Name of the process executable
        simple: Whether to use SimpleMemoryManager (less features but smaller overhead)
        auto_reconnect: Whether to enable auto reconnection (ignored for SimpleMemoryManager)
        cache_enabled: Whether to enable memory cache (ignored for SimpleMemoryManager)
        
    Returns:
        MemoryProvider: Initialized memory manager
        
    Raises:
        ProcessNotFoundError: If process is not found
        MemoryAccessError: If connection fails
    """
    if simple:
        return SimpleMemoryManager(module_name)
    else:
        return MemoryManager(module_name, auto_reconnect, cache_enabled)


