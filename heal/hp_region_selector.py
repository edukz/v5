"""
HP Region Selector
==================

Interface gráfica para seleção da região do HP na tela.
Sistema "slide and select" para definir onde o HP está localizado.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Callable
import json
import os
import logging
from utils.unified_logging import setup_logger
from utils.unified_logging import get_ui_logger

# Importação condicional do tkinter
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    tk = None
    ttk = None
    messagebox = None

# Importação condicional do pyautogui
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except (ImportError, Exception) as e:
    PYAUTOGUI_AVAILABLE = False
    pyautogui = None

logger = setup_logger(__name__)

class HPRegionSelector:
    def __init__(self, config_path: str = "config/heal_config.json"):
        """
        Inicializa o seletor de região HP.
        
        Args:
            config_path: Caminho para o arquivo de configuração
        """
        self.config_path = config_path
        self.selected_region = None
        self.screenshot = None
        self.callback = None
        
        # Carregar configuração existente
        self.load_config()
    
    def load_config(self):
        """Carrega configuração salva."""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    self.selected_region = config.get('hp_region')
                    logger.info(f"Configuração HP carregada: {self.selected_region}")
        except Exception as e:
            logger.warning(f"Erro ao carregar configuração HP: {e}")
            self.selected_region = None
    
    def save_config(self):
        """Salva configuração atual."""
        try:
            config = {}
            
            # Carregar configuração existente
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
            
            # Atualizar região HP
            config['hp_region'] = self.selected_region
            
            # Criar diretório se não existir
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            
            # Salvar
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            logger.info(f"Configuração HP salva: {self.selected_region}")
        except Exception as e:
            logger.error(f"Erro ao salvar configuração HP: {e}")
    
    def take_screenshot(self) -> np.ndarray:
        """
        Captura screenshot da tela completa.
        
        Returns:
            Screenshot como array numpy
        """
        if not PYAUTOGUI_AVAILABLE:
            logger.error("PyAutoGUI não disponível para captura de tela")
            return None
            
        try:
            screenshot = pyautogui.screenshot()
            return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        except Exception as e:
            logger.error(f"Erro ao capturar screenshot: {e}")
            return None
    
    def open_selector_gui(self, callback: Optional[Callable] = None):
        """
        Abre interface gráfica para seleção de região.
        
        Args:
            callback: Função para chamar quando região for selecionada
        """
        if not TKINTER_AVAILABLE:
            logger.error("Tkinter não disponível. Interface gráfica não pode ser aberta.")
            error("❌ Interface gráfica não disponível.")
            info("💡 Configure a região manualmente no arquivo config/heal_config.json")
            info("   Formato: \"hp_region\": [x, y, width, height]")
            return
            
        self.callback = callback
        
        # Verificar se estamos na thread principal
        import threading
        if threading.current_thread() != threading.main_thread():
            logger.warning("Interface gráfica deve ser executada na thread principal")
            error("⚠️ Interface gráfica não pode ser aberta de uma thread secundária.")
            info("💡 Execute o configurador a partir do menu principal.")
            return
        
        # Capturar screenshot
        self.screenshot = self.take_screenshot()
        if self.screenshot is None:
            if TKINTER_AVAILABLE:
                messagebox.showerror("Erro", "Não foi possível capturar a tela")
            return
        
        # Criar janela principal
        self.root = tk.Tk()
        self.root.title("Seletor de Região HP")
        self.root.geometry("400x300")
        
        # Configurar protocolo para fechar janela adequadamente
        self.root.protocol("WM_DELETE_WINDOW", self._safe_close)
        
        # Instruções
        instructions = tk.Label(
            self.root,
            text="Clique em 'Selecionar Região' e arraste para selecionar onde está o HP",
            wraplength=350,
            justify='center'
        )
        instructions.pack(pady=10)
        
        # Botões
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        select_btn = tk.Button(
            btn_frame,
            text="Selecionar Região",
            command=self.start_selection,
            bg="lightgreen",
            font=("Arial", 12)
        )
        select_btn.pack(side=tk.LEFT, padx=5)
        
        test_btn = tk.Button(
            btn_frame,
            text="Testar Região Atual",
            command=self.test_current_region,
            bg="lightblue",
            font=("Arial", 12)
        )
        test_btn.pack(side=tk.LEFT, padx=5)
        
        # Mostrar região atual
        if self.selected_region:
            current_label = tk.Label(
                self.root,
                text=f"Região Atual: x={self.selected_region[0]}, y={self.selected_region[1]}, "
                     f"w={self.selected_region[2]}, h={self.selected_region[3]}",
                fg="blue"
            )
            current_label.pack(pady=5)
        
        # Frame para resultado do teste
        self.result_frame = tk.Frame(self.root)
        self.result_frame.pack(pady=10, fill='x', padx=20)
        
        # Botões finais
        final_frame = tk.Frame(self.root)
        final_frame.pack(side=tk.BOTTOM, pady=10)
        
        save_btn = tk.Button(
            final_frame,
            text="Salvar Configuração",
            command=self.save_and_close,
            bg="lightcoral",
            font=("Arial", 12)
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(
            final_frame,
            text="Cancelar",
            command=self._safe_close,
            font=("Arial", 12)
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        try:
            self.root.mainloop()
        except Exception as e:
            logger.error(f"Erro no mainloop: {e}")
        finally:
            self._cleanup_tkinter()
    
    def start_selection(self):
        """Inicia o processo de seleção de região."""
        self.root.withdraw()  # Esconder janela principal
        
        # Criar janela de seleção em tela cheia
        self.selection_window = tk.Toplevel()
        self.selection_window.attributes('-fullscreen', True)
        self.selection_window.attributes('-alpha', 0.3)
        self.selection_window.configure(bg='red')
        
        # Variáveis para seleção
        self.start_x = 0
        self.start_y = 0
        self.end_x = 0
        self.end_y = 0
        self.selecting = False
        
        # Canvas para desenhar seleção
        self.canvas = tk.Canvas(
            self.selection_window,
            highlightthickness=0,
            bg='red'
        )
        self.canvas.pack(fill='both', expand=True)
        
        # Bind eventos do mouse
        self.canvas.bind('<Button-1>', self.start_select)
        self.canvas.bind('<B1-Motion>', self.update_select)
        self.canvas.bind('<ButtonRelease-1>', self.end_select)
        
        # Bind ESC para cancelar
        self.selection_window.bind('<Escape>', self.cancel_selection)
        self.selection_window.focus_set()
        
        # Instrução
        instruction = tk.Label(
            self.selection_window,
            text="Arraste para selecionar a região do HP - ESC para cancelar",
            bg='yellow',
            font=("Arial", 16)
        )
        instruction.place(x=10, y=10)
    
    def start_select(self, event):
        """Inicia seleção com clique do mouse."""
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.selecting = True
        
        # Limpar seleção anterior
        self.canvas.delete("selection")
    
    def update_select(self, event):
        """Atualiza seleção durante arraste."""
        if self.selecting:
            self.end_x = event.x_root
            self.end_y = event.y_root
            
            # Desenhar retângulo de seleção
            self.canvas.delete("selection")
            
            # Converter coordenadas globais para canvas
            x1 = min(self.start_x, self.end_x)
            y1 = min(self.start_y, self.end_y)
            x2 = max(self.start_x, self.end_x)
            y2 = max(self.start_y, self.end_y)
            
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline='blue',
                width=3,
                tags="selection"
            )
    
    def end_select(self, event):
        """Finaliza seleção."""
        if self.selecting:
            self.end_x = event.x_root
            self.end_y = event.y_root
            self.selecting = False
            
            # Calcular região selecionada
            x = min(self.start_x, self.end_x)
            y = min(self.start_y, self.end_y)
            w = abs(self.end_x - self.start_x)
            h = abs(self.end_y - self.start_y)
            
            if w > 10 and h > 10:  # Região válida
                self.selected_region = (x, y, w, h)
                logger.info(f"Região HP selecionada: {self.selected_region}")
                messagebox.showinfo("Sucesso", f"Região selecionada: {w}x{h} em ({x}, {y})")
            else:
                messagebox.showwarning("Aviso", "Região muito pequena. Tente novamente.")
            
            self.finish_selection()
    
    def cancel_selection(self, event=None):
        """Cancela seleção."""
        self.finish_selection()
    
    def finish_selection(self):
        """Finaliza processo de seleção."""
        self.selection_window.destroy()
        self.root.deiconify()  # Mostrar janela principal novamente
    
    def test_current_region(self):
        """Testa a região atualmente selecionada."""
        if not self.selected_region:
            messagebox.showwarning("Aviso", "Nenhuma região selecionada")
            return
        
        # Limpar resultados anteriores
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        
        try:
            # Capturar região
            x, y, w, h = self.selected_region
            region_image = self.screenshot[y:y+h, x:x+w]
            
            # Testar OCR
            from .ocr_reader import OCRReader
            ocr = OCRReader()
            hp_values = ocr.read_hp_from_region(region_image, debug=True)
            
            if hp_values:
                current_hp, max_hp = hp_values
                percentage = ocr.calculate_hp_percentage(current_hp, max_hp)
                
                result_text = f"HP Detectado: {current_hp}/{max_hp} ({percentage*100:.1f}%)"
                color = "green"
            else:
                result_text = "Não foi possível detectar HP nesta região"
                color = "red"
            
            result_label = tk.Label(
                self.result_frame,
                text=result_text,
                fg=color,
                font=("Arial", 12, "bold")
            )
            result_label.pack()
            
        except Exception as e:
            error_label = tk.Label(
                self.result_frame,
                text=f"Erro no teste: {e}",
                fg="red",
                font=("Arial", 10)
            )
            error_label.pack()
    
    def save_and_close(self):
        """Salva configuração e fecha interface."""
        if self.selected_region:
            self.save_config()
            if self.callback:
                self.callback(self.selected_region)
            messagebox.showinfo("Sucesso", "Configuração salva com sucesso!")
        else:
            messagebox.showwarning("Aviso", "Nenhuma região selecionada para salvar")
        
        self._safe_close()
    
    def _safe_close(self):
        """Fecha a janela de forma segura."""
        try:
            if hasattr(self, 'root') and self.root:
                self.root.quit()
                self.root.destroy()
        except Exception as e:
            logger.error(f"Erro ao fechar janela: {e}")
        finally:
            self._cleanup_tkinter()
    
    def _cleanup_tkinter(self):
        """Limpa recursos do tkinter."""
        try:
            if hasattr(self, 'root'):
                self.root = None
            if hasattr(self, 'selection_window'):
                self.selection_window = None
        except Exception as e:
            logger.error(f"Erro na limpeza: {e}")
    
    def get_hp_region(self) -> Optional[Tuple[int, int, int, int]]:
        """
        Retorna a região HP configurada.
        
        Returns:
            Tupla (x, y, width, height) ou None se não configurado
        """
        return self.selected_region
    
    def capture_hp_region(self) -> Optional[np.ndarray]:
        """
        Captura a região do HP da tela atual.
        
        Returns:
            Imagem da região HP ou None se não configurado
        """
        if not self.selected_region:
            logger.warning("Região HP não configurada")
            return None
        
        try:
            screenshot = self.take_screenshot()
            if screenshot is None:
                return None
            
            x, y, w, h = self.selected_region
            return screenshot[y:y+h, x:x+w]
        except Exception as e:
            logger.error(f"Erro ao capturar região HP: {e}")
            return None