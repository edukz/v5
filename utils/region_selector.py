"""
Utilitário para seleção de regiões na tela.
Usado para configurar áreas de detecção de HP, batalha, etc.
"""
import tkinter as tk
from tkinter import messagebox
from typing import Optional, List
import time


class RegionSelector:
    """Seletor de região para configuração de áreas na tela."""
    
    def __init__(self):
        self.start_x = 0
        self.start_y = 0
        self.end_x = 0
        self.end_y = 0
        self.selecting = False
        self.root = None
        self.canvas = None
        self.rect = None
        self.selected_region = None
    
    def select_region(self, title: str = "Selecione uma região") -> Optional[List[int]]:
        """
        Abre uma interface para seleção de região.
        
        Args:
            title: Título da janela
            
        Returns:
            Lista [x, y, width, height] ou None se cancelado
        """
        try:
            # Criar janela transparente em tela cheia
            self.root = tk.Tk()
            self.root.title(title)
            self.root.attributes('-fullscreen', True)
            self.root.attributes('-alpha', 0.3)  # Transparência
            self.root.configure(bg='black')
            
            # Criar canvas para desenho
            self.canvas = tk.Canvas(
                self.root,
                bg='black',
                highlightthickness=0
            )
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # Instruções
            self.canvas.create_text(
                self.root.winfo_screenwidth() // 2,
                50,
                text=f"{title}\nClique e arraste para selecionar a região\nPressione ENTER para confirmar ou ESC para cancelar",
                fill='white',
                font=('Arial', 16),
                justify=tk.CENTER
            )
            
            # Bind eventos
            self.canvas.bind('<Button-1>', self._on_click)
            self.canvas.bind('<B1-Motion>', self._on_drag)
            self.canvas.bind('<ButtonRelease-1>', self._on_release)
            self.root.bind('<Return>', self._on_confirm)
            self.root.bind('<Escape>', self._on_cancel)
            self.root.bind('<KeyPress>', self._on_key)
            
            # Focar na janela
            self.root.focus_set()
            self.canvas.focus_set()
            
            # Executar loop
            self.root.mainloop()
            
            return self.selected_region
            
        except Exception as e:
            print(f"Erro no seletor de região: {e}")
            return None
    
    def _on_click(self, event):
        """Início da seleção."""
        self.start_x = event.x
        self.start_y = event.y
        self.selecting = True
        
        # Remover retângulo anterior se existir
        if self.rect:
            self.canvas.delete(self.rect)
    
    def _on_drag(self, event):
        """Arraste da seleção."""
        if not self.selecting:
            return
        
        self.end_x = event.x
        self.end_y = event.y
        
        # Remover retângulo anterior
        if self.rect:
            self.canvas.delete(self.rect)
        
        # Desenhar novo retângulo
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y,
            self.end_x, self.end_y,
            outline='red',
            width=2,
            stipple='gray50'
        )
        
        # Mostrar dimensões
        width = abs(self.end_x - self.start_x)
        height = abs(self.end_y - self.start_y)
        
        # Atualizar texto de dimensões
        self.canvas.delete('dimensions')
        self.canvas.create_text(
            (self.start_x + self.end_x) // 2,
            (self.start_y + self.end_y) // 2,
            text=f"{width}x{height}",
            fill='yellow',
            font=('Arial', 12),
            tags='dimensions'
        )
    
    def _on_release(self, event):
        """Fim da seleção."""
        if not self.selecting:
            return
        
        self.end_x = event.x
        self.end_y = event.y
        self.selecting = False
        
        # Calcular região final
        x1 = min(self.start_x, self.end_x)
        y1 = min(self.start_y, self.end_y)
        x2 = max(self.start_x, self.end_x)
        y2 = max(self.start_y, self.end_y)
        
        width = x2 - x1
        height = y2 - y1
        
        # Validar seleção mínima
        if width < 10 or height < 10:
            messagebox.showwarning("Região muito pequena", "Selecione uma região maior (mínimo 10x10)")
            return
        
        # Armazenar região
        self.selected_region = [x1, y1, width, height]
        
        # Atualizar instruções
        self.canvas.delete('instructions')
        self.canvas.create_text(
            self.root.winfo_screenwidth() // 2,
            self.root.winfo_screenheight() - 50,
            text=f"Região selecionada: {width}x{height} em ({x1}, {y1})\nPressione ENTER para confirmar ou ESC para cancelar",
            fill='lime',
            font=('Arial', 14),
            justify=tk.CENTER,
            tags='instructions'
        )
    
    def _on_confirm(self, event):
        """Confirma a seleção."""
        if self.selected_region:
            self.root.quit()
            self.root.destroy()
        else:
            messagebox.showinfo("Nenhuma seleção", "Selecione uma região primeiro")
    
    def _on_cancel(self, event):
        """Cancela a seleção."""
        self.selected_region = None
        self.root.quit()
        self.root.destroy()
    
    def _on_key(self, event):
        """Manipulador de teclas."""
        if event.keysym == 'Return':
            self._on_confirm(event)
        elif event.keysym == 'Escape':
            self._on_cancel(event)


class SimpleRegionSelector:
    """Versão simplificada usando apenas console."""
    
    @staticmethod
    def select_region_console(title: str = "Configurar região") -> Optional[List[int]]:
        """
        Seleção de região via console (valores manuais).
        
        Returns:
            Lista [x, y, width, height] ou None se cancelado
        """
        print(f"\n{title}")
        print("Digite as coordenadas da região:")
        print("(Use ferramentas como ScreenRuler ou similar para medir)")
        
        try:
            x = int(input("X (posição horizontal): "))
            y = int(input("Y (posição vertical): "))
            width = int(input("Largura: "))
            height = int(input("Altura: "))
            
            if width <= 0 or height <= 0:
                print("❌ Largura e altura devem ser positivas")
                return None
            
            region = [x, y, width, height]
            print(f"\n✅ Região configurada: {width}x{height} em ({x}, {y})")
            return region
            
        except (ValueError, KeyboardInterrupt, EOFError):
            print("\n❌ Operação cancelada")
            return None


# Função de conveniência
def select_region(title: str = "Selecione uma região", use_gui: bool = True) -> Optional[List[int]]:
    """
    Seleciona uma região na tela.
    
    Args:
        title: Título da seleção
        use_gui: Se True, usa interface gráfica. Se False, usa console.
        
    Returns:
        Lista [x, y, width, height] ou None se cancelado
    """
    if use_gui:
        try:
            selector = RegionSelector()
            return selector.select_region(title)
        except Exception as e:
            print(f"Erro na interface gráfica: {e}")
            print("Usando modo console...")
            return SimpleRegionSelector.select_region_console(title)
    else:
        return SimpleRegionSelector.select_region_console(title)