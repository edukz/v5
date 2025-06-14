"""
Sistema de entrada segura para o bot.
Validações e tratamento de entrada do usuário.
"""

import sys
from typing import Optional, List, Union


class SafeInput:
    """Classe com métodos estáticos para entrada segura de dados."""
    
    @staticmethod
    def get_memory_address(prompt: str) -> Optional[int]:
        """
        Obtém um endereço de memória do usuário.
        
        Args:
            prompt: Texto a ser exibido
            
        Returns:
            Endereço de memória ou None se cancelado
        """
        try:
            user_input = safe_input(f"{prompt} (hex ou decimal): ")
            if not user_input:
                return None
            
            # Tentar hexadecimal primeiro
            if user_input.startswith('0x') or user_input.startswith('0X'):
                return int(user_input, 16)
            else:
                # Tentar como decimal
                return int(user_input)
                
        except ValueError:
            print("❌ Endereço inválido! Use formato hexadecimal (0x1234) ou decimal (1234)")
            return None
    
    @staticmethod
    def get_float(prompt: str, min_value: float = None, max_value: float = None, default: float = None) -> Optional[float]:
        """
        Obtém um número decimal do usuário.
        
        Args:
            prompt: Texto a ser exibido
            min_value: Valor mínimo
            max_value: Valor máximo
            default: Valor padrão se Enter for pressionado
            
        Returns:
            Número decimal ou None se cancelado
        """
        full_prompt = f"{prompt}"
        if default is not None:
            full_prompt += f" [padrão: {default}]"
        if min_value is not None and max_value is not None:
            full_prompt += f" [{min_value}-{max_value}]"
        full_prompt += ": "
        
        user_input = safe_input(full_prompt)
        
        if not user_input and default is not None:
            return default
        elif not user_input:
            return None
        
        try:
            # Aceitar vírgula como separador decimal
            value = float(user_input.replace(',', '.'))
            
            if min_value is not None and value < min_value:
                print(f"❌ Valor deve ser pelo menos {min_value}")
                return None
            
            if max_value is not None and value > max_value:
                print(f"❌ Valor deve ser no máximo {max_value}")
                return None
            
            return value
            
        except ValueError:
            print("❌ Por favor, digite um número decimal válido")
            return None
    
    @staticmethod
    def get_int(prompt: str, min_value: int = None, max_value: int = None, default: int = None) -> Optional[int]:
        """
        Obtém um número inteiro do usuário.
        
        Args:
            prompt: Texto a ser exibido
            min_value: Valor mínimo
            max_value: Valor máximo
            default: Valor padrão se Enter for pressionado
            
        Returns:
            Número inteiro ou None se cancelado
        """
        full_prompt = f"{prompt}"
        if default is not None:
            full_prompt += f" [padrão: {default}]"
        if min_value is not None and max_value is not None:
            full_prompt += f" [{min_value}-{max_value}]"
        full_prompt += ": "
        
        user_input = safe_input(full_prompt)
        
        if not user_input and default is not None:
            return default
        elif not user_input:
            return None
        
        try:
            value = int(user_input)
            
            if min_value is not None and value < min_value:
                print(f"❌ Valor deve ser pelo menos {min_value}")
                return None
            
            if max_value is not None and value > max_value:
                print(f"❌ Valor deve ser no máximo {max_value}")
                return None
            
            return value
            
        except ValueError:
            print("❌ Por favor, digite um número inteiro válido")
            return None
    
    @staticmethod
    def get_hotkeys(prompt: str, context: str = "") -> Optional[List[str]]:
        """
        Obtém uma lista de hotkeys do usuário.
        
        Args:
            prompt: Texto a ser exibido
            context: Contexto para mensagens de erro
            
        Returns:
            Lista de hotkeys ou None se cancelado
        """
        user_input = safe_input(f"{prompt} (ex: f1,f2,f3): ")
        
        if not user_input:
            return None
        
        try:
            # Validação simples de hotkeys
            raw_hotkeys = [k.strip().lower() for k in user_input.split(',')]
            valid_keys = ['space', 'ctrl', 'alt', 'shift', 'enter', 'tab'] + [f'f{i}' for i in range(1, 13)] + list('abcdefghijklmnopqrstuvwxyz0123456789')
            
            hotkeys = []
            invalid_keys = []
            
            for key in raw_hotkeys:
                if key in valid_keys:
                    if key not in hotkeys:  # Evitar duplicatas
                        hotkeys.append(key)
                else:
                    invalid_keys.append(key)
            
            if invalid_keys:
                print(f"⚠️ Teclas inválidas ignoradas: {', '.join(invalid_keys)}")
            
            if not hotkeys:
                print(f"❌ Nenhuma hotkey válida encontrada para {context}")
                return None
            
            return hotkeys
            
        except Exception as e:
            print(f"❌ Erro ao processar hotkeys: {e}")
            return None
    
    @staticmethod
    def get_timing(prompt: str, min_time: float = 0.1, max_time: float = 10.0, default: float = None) -> Optional[float]:
        """
        Obtém um valor de timing do usuário.
        
        Args:
            prompt: Texto a ser exibido
            min_time: Tempo mínimo em segundos
            max_time: Tempo máximo em segundos
            default: Valor padrão
            
        Returns:
            Tempo em segundos ou None se cancelado
        """
        return SafeInput.get_float(f"{prompt} (segundos)", min_time, max_time, default)
    
    @staticmethod
    def get_path_name(prompt: str) -> Optional[str]:
        """
        Obtém um nome de caminho/arquivo do usuário.
        
        Args:
            prompt: Texto a ser exibido
            
        Returns:
            Nome válido ou None se cancelado
        """
        user_input = safe_input(f"{prompt}: ")
        
        if not user_input:
            return None
        
        # Validar caracteres inválidos
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        for char in invalid_chars:
            if char in user_input:
                print(f"❌ Nome contém caractere inválido: '{char}'")
                return None
        
        # Verificar nomes reservados no Windows
        reserved_names = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9', 'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9']
        if user_input.upper() in reserved_names:
            print(f"❌ '{user_input}' é um nome reservado do sistema")
            return None
        
        # Verificar se termina com espaço ou ponto
        if user_input.endswith(' ') or user_input.endswith('.'):
            print("❌ Nome não pode terminar com espaço ou ponto")
            return None
        
        # Verificar comprimento
        if len(user_input) > 100:
            print("❌ Nome muito longo (máximo 100 caracteres)")
            return None
        
        return user_input.strip()
    
    @staticmethod
    def confirm(prompt: str, default: bool = False) -> bool:
        """
        Confirma uma ação com o usuário.
        
        Args:
            prompt: Texto a ser exibido
            default: Valor padrão se Enter for pressionado
            
        Returns:
            True se confirmado, False caso contrário
        """
        default_text = "(S/n)" if default else "(s/N)"
        user_input = safe_input(f"{prompt} {default_text}: ").lower()
        
        if not user_input:
            return default
        
        return user_input in ['s', 'sim', 'y', 'yes', '1']


def safe_input(prompt: str = "", strip: bool = True) -> str:
    """
    Entrada segura com tratamento de erros.
    
    Args:
        prompt: Texto a ser exibido
        strip: Se deve remover espaços em branco
        
    Returns:
        String digitada pelo usuário
    """
    try:
        user_input = input(prompt)
        return user_input.strip() if strip else user_input
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrompido pelo usuário (Ctrl+C)")
        raise  # Re-raise para permitir saída limpa
    except EOFError:
        print("\n\n⚠️ Entrada finalizada.")
        return ""
    except Exception as e:
        print(f"\n❌ Erro na entrada: {e}")
        return ""


def safe_input_int(prompt: str = "", min_val: Optional[int] = None, max_val: Optional[int] = None) -> Optional[int]:
    """
    Entrada segura para números inteiros.
    
    Args:
        prompt: Texto a ser exibido
        min_val: Valor mínimo aceito
        max_val: Valor máximo aceito
        
    Returns:
        Número inteiro ou None se inválido
    """
    try:
        user_input = safe_input(prompt)
        
        if not user_input:
            return None
            
        value = int(user_input)
        
        if min_val is not None and value < min_val:
            print(f"❌ Valor deve ser maior ou igual a {min_val}")
            return None
            
        if max_val is not None and value > max_val:
            print(f"❌ Valor deve ser menor ou igual a {max_val}")
            return None
            
        return value
        
    except ValueError:
        print("❌ Por favor, digite um número válido.")
        return None


def safe_input_float(prompt: str = "", min_val: Optional[float] = None, max_val: Optional[float] = None) -> Optional[float]:
    """
    Entrada segura para números decimais.
    
    Args:
        prompt: Texto a ser exibido
        min_val: Valor mínimo aceito
        max_val: Valor máximo aceito
        
    Returns:
        Número decimal ou None se inválido
    """
    try:
        user_input = safe_input(prompt)
        
        if not user_input:
            return None
            
        value = float(user_input)
        
        if min_val is not None and value < min_val:
            print(f"❌ Valor deve ser maior ou igual a {min_val}")
            return None
            
        if max_val is not None and value > max_val:
            print(f"❌ Valor deve ser menor ou igual a {max_val}")
            return None
            
        return value
        
    except ValueError:
        print("❌ Por favor, digite um número decimal válido.")
        return None


def safe_input_choice(prompt: str, choices: List[Union[str, int]], case_sensitive: bool = False) -> Optional[Union[str, int]]:
    """
    Entrada segura com escolhas pré-definidas.
    
    Args:
        prompt: Texto a ser exibido
        choices: Lista de opções válidas
        case_sensitive: Se deve considerar maiúsculas/minúsculas
        
    Returns:
        Escolha válida ou None se inválida
    """
    user_input = safe_input(prompt)
    
    if not user_input:
        return None
    
    # Tentar como string primeiro
    for choice in choices:
        choice_str = str(choice)
        input_str = user_input if case_sensitive else user_input.lower()
        choice_str = choice_str if case_sensitive else choice_str.lower()
        
        if input_str == choice_str:
            return choice
    
    # Se não encontrou, tentar como número
    try:
        user_num = int(user_input)
        if user_num in choices:
            return user_num
    except ValueError:
        pass
    
    print(f"❌ Opção inválida. Escolhas válidas: {choices}")
    return None


def safe_input_yes_no(prompt: str = "Continuar? (s/n): ") -> bool:
    """
    Entrada segura para sim/não.
    
    Args:
        prompt: Texto a ser exibido
        
    Returns:
        True para sim, False para não
    """
    while True:
        user_input = safe_input(prompt).lower()
        
        if user_input in ['s', 'sim', 'y', 'yes', '1']:
            return True
        elif user_input in ['n', 'nao', 'não', 'no', '0']:
            return False
        elif user_input == '':
            return False
        else:
            print("❌ Digite 's' para sim ou 'n' para não.")


def safe_input_path(prompt: str = "Digite o caminho: ", must_exist: bool = False) -> Optional[str]:
    """
    Entrada segura para caminhos de arquivo.
    
    Args:
        prompt: Texto a ser exibido
        must_exist: Se o arquivo deve existir
        
    Returns:
        Caminho válido ou None se inválido
    """
    import os
    
    user_input = safe_input(prompt)
    
    if not user_input:
        return None
    
    # Remover aspas se existirem
    path = user_input.strip('"\'')
    
    if must_exist and not os.path.exists(path):
        print(f"❌ Arquivo não encontrado: {path}")
        return None
    
    return path


def wait_key(message: str = "Pressione Enter para continuar..."):
    """
    Pausa a execução aguardando o usuário pressionar Enter.
    
    Args:
        message: Mensagem a ser exibida
    """
    try:
        input(message)
    except KeyboardInterrupt:
        print("\n")
    except:
        pass


def clear_input_buffer():
    """
    Limpa o buffer de entrada.
    """
    try:
        if sys.stdin.isatty():
            # Para sistemas Unix/Linux
            import termios
            termios.tcflush(sys.stdin, termios.TCIOFLUSH)
    except:
        # Para Windows ou se não conseguir limpar
        pass


def get_menu_choice(options: List[str], prompt: str = "Escolha uma opção: ") -> Optional[int]:
    """
    Entrada segura para menus numerados.
    
    Args:
        options: Lista de opções do menu
        prompt: Texto a ser exibido
        
    Returns:
        Índice da opção escolhida (0-based) ou None se inválida
    """
    max_option = len(options)
    
    choice = safe_input_int(prompt, 0, max_option)
    
    if choice is not None and 0 <= choice <= max_option:
        return choice
    
    return None


def validate_hotkey(hotkey: str) -> bool:
    """
    Valida se uma tecla é válida para hotkey.
    
    Args:
        hotkey: Tecla a ser validada
        
    Returns:
        True se válida, False caso contrário
    """
    if not hotkey:
        return False
    
    # Teclas válidas básicas
    valid_keys = [
        'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
        'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
        '1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
        'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
        'space', 'enter', 'tab', 'shift', 'ctrl', 'alt',
        'up', 'down', 'left', 'right',
        'home', 'end', 'pageup', 'pagedown', 'insert', 'delete'
    ]
    
    return hotkey.lower() in valid_keys


def safe_input_hotkey(prompt: str = "Digite a tecla: ") -> Optional[str]:
    """
    Entrada segura para hotkeys.
    
    Args:
        prompt: Texto a ser exibido
        
    Returns:
        Hotkey válida ou None se inválida
    """
    user_input = safe_input(prompt)
    
    if not user_input:
        return None
    
    if validate_hotkey(user_input):
        return user_input.lower()
    else:
        print("❌ Tecla inválida. Use teclas como: a-z, 0-9, f1-f12, space, enter, etc.")
        return None


# Aliases para compatibilidade
input_safe = safe_input
get_int = safe_input_int
get_float = safe_input_float
get_choice = safe_input_choice
confirm = safe_input_yes_no