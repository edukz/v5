"""
Visual Area Selector com Drag-and-Drop
=====================================
Interface visual para delimitar áreas de detecção usando drag-and-drop.
"""

import sys
import logging
import time
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, simpledialog
    from PIL import Image, ImageTk
    import numpy as np
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    tk = None
    ttk = None
    messagebox = None
    Image = None
    ImageTk = None

from gm_detection_v2.core.entities.detection_area import DetectionRegion, AreaType, Bounds
from gm_detection_v2.ui.simple_area_selector import SimpleAreaSelector


@dataclass
class AreaSelection:
    """Representa uma seleção de área."""
    name: str
    area_type: AreaType
    bounds: Bounds
    color: str
    description: str = ""


class VisualAreaSelector:
    """Seletor visual de áreas com drag-and-drop."""
    
    def __init__(self, callback: Optional[Callable] = None):
        self.logger = logging.getLogger(f"{__name__}.VisualAreaSelector")
        self.callback = callback
        
        # Estado da seleção
        self.current_selections: Dict[str, AreaSelection] = {}
        self.is_selecting = False
        self.selection_start = None
        self.selection_end = None
        self.current_area_type = AreaType.CHAT
        
        # UI - inicializar como None, criar quando necessário
        self.root = None
        self.canvas = None
        self.screenshot = None
        self.photo = None
        self.scale_factor = 1.0
        self.area_type_var = None
        self.status_var = None
        self.areas_listbox = None
        
        # Cores para diferentes tipos de área
        self.area_colors = {
            AreaType.CHAT: "#FF6B6B",           # Vermelho
            AreaType.VISUAL: "#4ECDC4",         # Azul-verde
            AreaType.PLAYER_LIST: "#45B7D1",   # Azul
            AreaType.INVENTORY: "#96CEB4",      # Verde
            AreaType.GAME_AREA: "#FFEAA7",      # Amarelo
            AreaType.MINIMAP: "#FF9F43",        # Laranja
            AreaType.STATUS_BAR: "#A55EEA"      # Roxo
        }
        
        # Verificar disponibilidade
        if not TKINTER_AVAILABLE:
            self.logger.error("Tkinter não disponível - interface visual não funcionará")
            
    def is_available(self) -> bool:
        """Verifica se o seletor visual está disponível."""
        return TKINTER_AVAILABLE
    
    def capture_screenshot(self) -> bool:
        """Captura screenshot da tela."""
        try:
            # Tentar usar diferentes métodos de captura
            screenshot_data = None
            
            # Método 1: PIL
            try:
                from PIL import ImageGrab
                screenshot_data = ImageGrab.grab()
                self.logger.info("Screenshot capturado com PIL")
            except Exception as e:
                self.logger.warning(f"PIL screenshot falhou: {e}")
            
            # Método 2: OpenCV (fallback)
            if screenshot_data is None:
                try:
                    import cv2
                    import numpy as np
                    import pyautogui
                    
                    screenshot_array = pyautogui.screenshot()
                    screenshot_data = screenshot_array
                    self.logger.info("Screenshot capturado com pyautogui")
                except Exception as e:
                    self.logger.warning(f"pyautogui screenshot falhou: {e}")
            
            # Método 3: Usar serviço do sistema
            if screenshot_data is None:
                try:
                    from gm_detection_v2.infrastructure.services.screen_capture_service import BasicScreenCaptureService
                    capture_service = BasicScreenCaptureService()
                    if capture_service.is_available():
                        # Capturar tela inteira
                        screen_array = capture_service.capture_screen()
                        if screen_array is not None:
                            # Converter array para PIL Image
                            import cv2
                            screenshot_data = Image.fromarray(cv2.cvtColor(screen_array, cv2.COLOR_BGR2RGB))
                            self.logger.info("Screenshot capturado com serviço do sistema")
                except Exception as e:
                    self.logger.warning(f"Serviço de captura falhou: {e}")
            
            if screenshot_data is None:
                self.logger.error("Falha em todos os métodos de captura de tela")
                return False
            
            self.screenshot = screenshot_data
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao capturar screenshot: {e}")
            return False
    
    def create_window(self):
        """Cria janela principal do seletor."""
        if not TKINTER_AVAILABLE:
            self.logger.error("Tkinter não disponível")
            return False
            
        try:
            self.root = tk.Tk()
            self.root.title("Delimitar Áreas de Detecção - GM Detection v2")
            self.root.geometry("1200x800")
            self.root.configure(bg='#2C3E50')
            
            # Tornar janela responsiva
            self.root.grid_rowconfigure(1, weight=1)
            self.root.grid_columnconfigure(1, weight=1)
            
            self.create_ui_elements()
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao criar janela: {e}")
            return False
    
    def create_ui_elements(self):
        """Cria elementos da interface."""
        try:
            # Frame superior - controles
            control_frame = ttk.Frame(self.root)
            control_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
            
            # Título
            title_label = ttk.Label(control_frame, text="🎯 Delimitar Áreas de Detecção", 
                                  font=("Arial", 16, "bold"))
            title_label.grid(row=0, column=0, columnspan=3, pady=5)
            
            # Instruções
            instructions = ttk.Label(control_frame, 
                                   text="1. Escolha o tipo de área  2. Clique e arraste para delimitar  3. Digite o nome da área",
                                   font=("Arial", 10))
            instructions.grid(row=1, column=0, columnspan=3, pady=2)
            
            # Seletor de tipo de área
            ttk.Label(control_frame, text="Tipo de Área:").grid(row=2, column=0, padx=5, pady=5)
            
            self.area_type_var = tk.StringVar(value="Chat")
            area_types = ["Chat", "Visual", "Lista de Jogadores", "Inventário", "Área do Jogo", "Minimapa", "Barra de Status"]
            area_combo = ttk.Combobox(control_frame, textvariable=self.area_type_var, 
                                    values=area_types, state="readonly", width=20)
            area_combo.grid(row=2, column=1, padx=5, pady=5)
            area_combo.bind("<<ComboboxSelected>>", self.on_area_type_changed)
            
            # Botões de ação
            button_frame = ttk.Frame(control_frame)
            button_frame.grid(row=2, column=2, padx=20, pady=5)
            
            ttk.Button(button_frame, text="📷 Nova Captura", 
                      command=self.refresh_screenshot).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="💾 Salvar Áreas", 
                      command=self.save_areas).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="🗑️ Limpar Tudo", 
                      command=self.clear_all).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="❌ Fechar", 
                      command=self.close_window).pack(side=tk.LEFT, padx=2)
            
            # Frame lateral - lista de áreas
            sidebar_frame = ttk.LabelFrame(self.root, text="🎯 Áreas Delimitadas", padding=10)
            sidebar_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
            
            # Configurar scrollbar para a lista
            self.areas_listbox = tk.Listbox(sidebar_frame, height=15, width=30)
            scrollbar = ttk.Scrollbar(sidebar_frame, orient=tk.VERTICAL, command=self.areas_listbox.yview)
            self.areas_listbox.configure(yscrollcommand=scrollbar.set)
            
            self.areas_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Botões da sidebar
            sidebar_buttons = ttk.Frame(sidebar_frame)
            sidebar_buttons.pack(fill=tk.X, pady=5)
            
            ttk.Button(sidebar_buttons, text="✏️ Editar", 
                      command=self.edit_selected_area).pack(fill=tk.X, pady=1)
            ttk.Button(sidebar_buttons, text="🗑️ Deletar", 
                      command=self.delete_selected_area).pack(fill=tk.X, pady=1)
            ttk.Button(sidebar_buttons, text="👁️ Mostrar/Ocultar", 
                      command=self.toggle_area_visibility).pack(fill=tk.X, pady=1)
            
            # Canvas principal - área de desenho
            canvas_frame = ttk.LabelFrame(self.root, text="🖼️ Captura de Tela - Clique e Arraste para Delimitar", padding=5)
            canvas_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
            
            # Canvas com scrollbars
            self.canvas = tk.Canvas(canvas_frame, bg='black', cursor="crosshair")
            
            # Scrollbars para o canvas
            h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
            v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
            
            self.canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
            
            self.canvas.grid(row=0, column=0, sticky="nsew")
            h_scrollbar.grid(row=1, column=0, sticky="ew")
            v_scrollbar.grid(row=0, column=1, sticky="ns")
            
            canvas_frame.grid_rowconfigure(0, weight=1)
            canvas_frame.grid_columnconfigure(0, weight=1)
            
            # Eventos do canvas
            self.canvas.bind("<Button-1>", self.on_canvas_click)
            self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
            self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
            self.canvas.bind("<Motion>", self.on_canvas_motion)
            
            # Status bar
            self.status_var = tk.StringVar(value="Capturando screenshot...")
            status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
            status_bar.grid(row=2, column=0, columnspan=2, sticky="ew", padx=5, pady=2)
            
        except Exception as e:
            self.logger.error(f"Erro ao criar elementos UI: {e}")
    
    def on_area_type_changed(self, event=None):
        """Callback quando tipo de área muda."""
        type_map = {
            "Chat": AreaType.CHAT,
            "Visual": AreaType.VISUAL,
            "Lista de Jogadores": AreaType.PLAYER_LIST,
            "Inventário": AreaType.INVENTORY,
            "Área do Jogo": AreaType.GAME_AREA,
            "Minimapa": AreaType.MINIMAP,
            "Barra de Status": AreaType.STATUS_BAR
        }
        
        selected = self.area_type_var.get()
        self.current_area_type = type_map.get(selected, AreaType.CHAT)
        
        # Atualizar cursor
        color = self.area_colors.get(self.current_area_type, "#FFFFFF")
        if self.status_var:
            self.status_var.set(f"Modo: {selected} | Cor: {color} | Clique e arraste para delimitar área")
    
    def load_screenshot_to_canvas(self):
        """Carrega screenshot no canvas."""
        try:
            if not self.screenshot:
                return False
            
            # Calcular fator de escala para caber na tela
            screen_width = self.root.winfo_screenwidth() - 400  # Espaço para sidebar
            screen_height = self.root.winfo_screenheight() - 200  # Espaço para controles
            
            img_width, img_height = self.screenshot.size
            
            scale_w = screen_width / img_width
            scale_h = screen_height / img_height
            self.scale_factor = min(scale_w, scale_h, 1.0)  # Não ampliar
            
            # Redimensionar imagem
            new_width = int(img_width * self.scale_factor)
            new_height = int(img_height * self.scale_factor)
            
            resized_image = self.screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(resized_image)
            
            # Configurar canvas
            self.canvas.configure(scrollregion=(0, 0, new_width, new_height))
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
            
            if self.status_var:
                self.status_var.set(f"Screenshot carregado ({img_width}x{img_height}) - Escala: {self.scale_factor:.2f}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar screenshot: {e}")
            if self.status_var:
                self.status_var.set(f"Erro ao carregar screenshot: {e}")
            return False
    
    def on_canvas_click(self, event):
        """Inicia seleção de área."""
        try:
            # Converter coordenadas do canvas para coordenadas da imagem
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            
            self.selection_start = (canvas_x, canvas_y)
            self.is_selecting = True
            
            # Limpar seleção anterior se existir
            self.canvas.delete("selection_rect")
            
            if self.status_var:
                self.status_var.set("Arrastando... Solte para finalizar área")
            
        except Exception as e:
            self.logger.error(f"Erro no clique: {e}")
    
    def on_canvas_drag(self, event):
        """Atualiza retângulo de seleção durante drag."""
        try:
            if not self.is_selecting or not self.selection_start:
                return
            
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            
            # Limpar retângulo anterior
            self.canvas.delete("selection_rect")
            
            # Desenhar novo retângulo
            color = self.area_colors.get(self.current_area_type, "#FFFFFF")
            self.canvas.create_rectangle(
                self.selection_start[0], self.selection_start[1],
                canvas_x, canvas_y,
                outline=color, width=2, tags="selection_rect"
            )
            
            # Mostrar dimensões
            width = abs(canvas_x - self.selection_start[0])
            height = abs(canvas_y - self.selection_start[1])
            if self.status_var:
                self.status_var.set(f"Selecionando: {int(width)}x{int(height)} pixels")
            
        except Exception as e:
            self.logger.error(f"Erro no drag: {e}")
    
    def on_canvas_release(self, event):
        """Finaliza seleção de área."""
        try:
            if not self.is_selecting or not self.selection_start:
                return
            
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            
            self.selection_end = (canvas_x, canvas_y)
            self.is_selecting = False
            
            # Calcular dimensões
            x1, y1 = self.selection_start
            x2, y2 = self.selection_end
            
            # Normalizar coordenadas (garantir que x1,y1 seja canto superior esquerdo)
            min_x = min(x1, x2)
            max_x = max(x1, x2)
            min_y = min(y1, y2)
            max_y = max(y1, y2)
            
            width = max_x - min_x
            height = max_y - min_y
            
            # Verificar se área é válida (pelo menos 10x10 pixels)
            if width < 10 or height < 10:
                if self.status_var:
                    self.status_var.set("Área muito pequena! Mínimo 10x10 pixels")
                self.canvas.delete("selection_rect")
                return
            
            # Converter coordenadas de volta para escala original
            original_x = int(min_x / self.scale_factor)
            original_y = int(min_y / self.scale_factor)
            original_width = int(width / self.scale_factor)
            original_height = int(height / self.scale_factor)
            
            # Solicitar nome da área
            area_name = self.prompt_area_name()
            if not area_name:
                self.canvas.delete("selection_rect")
                if self.status_var:
                    self.status_var.set("Seleção cancelada")
                return
            
            # Criar seleção
            area_selection = AreaSelection(
                name=area_name,
                area_type=self.current_area_type,
                bounds=Bounds(
                    x=original_x,
                    y=original_y,
                    width=original_width,
                    height=original_height
                ),
                color=self.area_colors.get(self.current_area_type, "#FFFFFF"),
                description=f"Área delimitada visualmente ({original_width}x{original_height})"
            )
            
            # Adicionar à lista
            self.current_selections[area_name] = area_selection
            self.update_areas_list()
            
            # Redesenhar retângulo permanente
            self.draw_permanent_area(area_selection)
            
            if self.status_var:
                self.status_var.set(f"Área '{area_name}' criada: {original_width}x{original_height} em ({original_x}, {original_y})")
            
        except Exception as e:
            self.logger.error(f"Erro ao finalizar seleção: {e}")
            if self.status_var:
                self.status_var.set(f"Erro: {e}")
    
    def on_canvas_motion(self, event):
        """Atualiza informações do mouse."""
        try:
            if not self.is_selecting:
                canvas_x = self.canvas.canvasx(event.x)
                canvas_y = self.canvas.canvasy(event.y)
                
                # Converter para coordenadas originais
                original_x = int(canvas_x / self.scale_factor)
                original_y = int(canvas_y / self.scale_factor)
                
                if self.area_type_var and self.status_var:
                    area_type_name = self.area_type_var.get()
                    self.status_var.set(f"Modo: {area_type_name} | Posição: ({original_x}, {original_y}) | Clique e arraste para delimitar")
                
        except Exception as e:
            pass  # Ignorar erros de movimento do mouse
    
    def prompt_area_name(self) -> Optional[str]:
        """Solicita nome da área."""
        try:
            # Sugerir nome baseado no tipo
            type_suggestions = {
                AreaType.CHAT: "Chat Principal",
                AreaType.VISUAL: "Área Visual",
                AreaType.PLAYER_LIST: "Lista de Jogadores",
                AreaType.INVENTORY: "Inventário",
                AreaType.GAME_AREA: "Área do Jogo",
                AreaType.MINIMAP: "Minimapa",
                AreaType.STATUS_BAR: "Barra de Status"
            }
            
            default_name = type_suggestions.get(self.current_area_type, "Nova Área")
            
            # Verificar se nome já existe
            counter = 1
            original_name = default_name
            while default_name in self.current_selections:
                default_name = f"{original_name} {counter}"
                counter += 1
            
            name = simpledialog.askstring(
                "Nome da Área",
                f"Digite o nome para esta área de {self.area_type_var.get()}:",
                initialvalue=default_name
            )
            
            if name and name.strip():
                return name.strip()
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao solicitar nome: {e}")
            return None
    
    def draw_permanent_area(self, area_selection: AreaSelection):
        """Desenha área permanente no canvas."""
        try:
            # Converter coordenadas para escala do canvas
            x = area_selection.bounds.x * self.scale_factor
            y = area_selection.bounds.y * self.scale_factor
            width = area_selection.bounds.width * self.scale_factor
            height = area_selection.bounds.height * self.scale_factor
            
            # Desenhar retângulo
            rect_id = self.canvas.create_rectangle(
                x, y, x + width, y + height,
                outline=area_selection.color,
                width=2,
                tags=f"area_{area_selection.name}"
            )
            
            # Desenhar label
            label_id = self.canvas.create_text(
                x + 5, y + 5,
                text=area_selection.name,
                fill=area_selection.color,
                font=("Arial", 10, "bold"),
                anchor=tk.NW,
                tags=f"area_{area_selection.name}"
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao desenhar área: {e}")
    
    def update_areas_list(self):
        """Atualiza lista de áreas na sidebar."""
        try:
            self.areas_listbox.delete(0, tk.END)
            
            for name, area in self.current_selections.items():
                display_text = f"{name} ({area.area_type.value}) - {area.bounds.width}x{area.bounds.height}"
                self.areas_listbox.insert(tk.END, display_text)
                
        except Exception as e:
            self.logger.error(f"Erro ao atualizar lista: {e}")
    
    def edit_selected_area(self):
        """Edita área selecionada."""
        try:
            selection = self.areas_listbox.curselection()
            if not selection:
                messagebox.showwarning("Seleção", "Selecione uma área para editar")
                return
            
            # Implementar edição
            messagebox.showinfo("Em Desenvolvimento", "Função de edição será implementada em breve")
            
        except Exception as e:
            self.logger.error(f"Erro ao editar área: {e}")
    
    def delete_selected_area(self):
        """Deleta área selecionada."""
        try:
            selection = self.areas_listbox.curselection()
            if not selection:
                messagebox.showwarning("Seleção", "Selecione uma área para deletar")
                return
            
            index = selection[0]
            area_names = list(self.current_selections.keys())
            area_name = area_names[index]
            
            # Confirmar deleção
            if messagebox.askyesno("Confirmar", f"Deletar área '{area_name}'?"):
                # Remover do canvas
                self.canvas.delete(f"area_{area_name}")
                
                # Remover da lista
                del self.current_selections[area_name]
                self.update_areas_list()
                
                if self.status_var:
                    self.status_var.set(f"Área '{area_name}' deletada")
                
        except Exception as e:
            self.logger.error(f"Erro ao deletar área: {e}")
    
    def toggle_area_visibility(self):
        """Alterna visibilidade de área."""
        try:
            selection = self.areas_listbox.curselection()
            if not selection:
                messagebox.showwarning("Seleção", "Selecione uma área")
                return
            
            index = selection[0]
            area_names = list(self.current_selections.keys())
            area_name = area_names[index]
            
            # Alternar visibilidade
            items = self.canvas.find_withtag(f"area_{area_name}")
            if items:
                current_state = self.canvas.itemcget(items[0], "state")
                new_state = "hidden" if current_state != "hidden" else "normal"
                
                for item in items:
                    self.canvas.itemconfig(item, state=new_state)
                
                status = "oculta" if new_state == "hidden" else "visível"
                if self.status_var:
                    self.status_var.set(f"Área '{area_name}' agora está {status}")
                
        except Exception as e:
            self.logger.error(f"Erro ao alternar visibilidade: {e}")
    
    def refresh_screenshot(self):
        """Captura nova screenshot."""
        try:
            if self.status_var:
                self.status_var.set("Capturando nova screenshot...")
            self.root.withdraw()  # Minimizar janela
            
            time.sleep(0.5)  # Dar tempo para janela sumir
            
            if self.capture_screenshot():
                self.load_screenshot_to_canvas()
                if self.status_var:
                    self.status_var.set("Nova screenshot capturada")
            else:
                if self.status_var:
                    self.status_var.set("Erro ao capturar screenshot")
            
            self.root.deiconify()  # Restaurar janela
            
        except Exception as e:
            self.logger.error(f"Erro ao atualizar screenshot: {e}")
            if self.status_var:
                self.status_var.set(f"Erro: {e}")
    
    def clear_all(self):
        """Limpa todas as áreas."""
        try:
            if messagebox.askyesno("Confirmar", "Limpar todas as áreas delimitadas?"):
                # Limpar canvas
                for area_name in self.current_selections.keys():
                    self.canvas.delete(f"area_{area_name}")
                
                # Limpar listas
                self.current_selections.clear()
                self.update_areas_list()
                
                if self.status_var:
                    self.status_var.set("Todas as áreas foram removidas")
                
        except Exception as e:
            self.logger.error(f"Erro ao limpar áreas: {e}")
    
    def save_areas(self):
        """Salva áreas delimitadas."""
        try:
            if not self.current_selections:
                messagebox.showwarning("Nenhuma Área", "Delimite pelo menos uma área antes de salvar")
                return
            
            # Integrar com SimpleAreaSelector para salvar
            simple_selector = SimpleAreaSelector()
            
            saved_count = 0
            for name, area_selection in self.current_selections.items():
                try:
                    # Criar DetectionRegion
                    region = DetectionRegion(
                        id=f"visual_{name.lower().replace(' ', '_')}",
                        name=name,
                        area_type=area_selection.area_type,
                        bounds=area_selection.bounds,
                        enabled=True,
                        priority=1
                    )
                    
                    # Adicionar à configuração REAL
                    if simple_selector.save_custom_area(region):
                        saved_count += 1
                        self.logger.info(f"Área '{name}' salva no sistema")
                    else:
                        self.logger.error(f"Falha ao salvar área '{name}'")
                    
                except Exception as e:
                    self.logger.error(f"Erro ao salvar área '{name}': {e}")
            
            if saved_count > 0:
                messagebox.showinfo("Sucesso", f"{saved_count} áreas salvas com sucesso!")
                if self.status_var:
                    self.status_var.set(f"{saved_count} áreas salvas")
                
                # Chamar callback se definido
                if self.callback:
                    self.callback(self.current_selections)
            else:
                messagebox.showerror("Erro", "Nenhuma área foi salva")
                
        except Exception as e:
            self.logger.error(f"Erro ao salvar áreas: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")
    
    def close_window(self):
        """Fecha janela."""
        try:
            if self.root:
                self.root.destroy()
                self.root = None
                
        except Exception as e:
            self.logger.error(f"Erro ao fechar janela: {e}")
    
    def run(self) -> Dict[str, AreaSelection]:
        """Executa seletor visual."""
        try:
            if not self.is_available():
                self.logger.error("Interface visual não disponível")
                return {}
            
            # Capturar screenshot ANTES de criar a interface
            if not self.capture_screenshot():
                self.logger.error("Falha ao capturar screenshot")
                return {}
            
            # Criar interface (isso criará as variáveis Tkinter)
            if not self.create_window():
                self.logger.error("Falha ao criar interface")
                return {}
            
            # Carregar screenshot no canvas
            if not self.load_screenshot_to_canvas():
                self.logger.error("Falha ao carregar screenshot")
                return {}
            
            # Configurar tipo inicial (agora que as variáveis existem)
            self.on_area_type_changed()
            
            # Executar interface
            self.root.mainloop()
            
            return self.current_selections
            
        except Exception as e:
            self.logger.error(f"Erro ao executar seletor visual: {e}")
            return {}


def test_visual_selector():
    """Teste do seletor visual."""
    print("🎯 Testando Visual Area Selector...")
    
    def on_areas_saved(areas):
        print(f"✅ Callback recebido: {len(areas)} áreas delimitadas")
        for name, area in areas.items():
            print(f"   • {name}: {area.bounds.width}x{area.bounds.height} em ({area.bounds.x}, {area.bounds.y})")
    
    selector = VisualAreaSelector(callback=on_areas_saved)
    
    if not selector.is_available():
        print("❌ Interface visual não disponível")
        return
    
    print("✅ Abrindo interface visual...")
    areas = selector.run()
    
    print(f"✅ Seletor finalizado com {len(areas)} áreas delimitadas")
    return areas


if __name__ == "__main__":
    test_visual_selector()