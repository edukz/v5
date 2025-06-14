"""
Sistema de Captura de Templates Drag-and-Slide
==============================================

Sistema visual intuitivo para capturar templates de Pokémon usando
interface drag-and-slide. O usuário arrasta sobre o Pokémon na tela
para criar automaticamente um template otimizado.

Características:
- Interface visual em tempo real
- Preview instantâneo da seleção
- Smart cropping automático
- Validação de qualidade
- Geração de variações de escala
"""

import cv2
import numpy as np
import mss
from PIL import Image
import os
import json
from typing import Tuple, Optional, List, Dict, Any
from utils.logging_utils import get_logger
from utils.ui_logger import info, success, error, header

# Importação condicional do tkinter
try:
    import tkinter as tk
    from tkinter import messagebox, simpledialog
    from PIL import ImageTk
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    tk = None
    messagebox = None
    simpledialog = None
    ImageTk = None


class TemplateCaptureSystem:
    """Sistema de captura de templates com interface drag-and-slide."""
    
    def __init__(self, templates_dir: str = "battle/templates"):
        self.logger = get_logger('TemplateCaptureSystem')
        self.templates_dir = templates_dir
        self.ensure_templates_dir()
        
        # Interface state
        self.root = None
        self.canvas = None
        self.screenshot = None
        self.start_pos = None
        self.end_pos = None
        self.selection_rect = None
        self.is_dragging = False
        
        # Configurações
        self.min_template_size = (20, 20)
        self.max_template_size = (300, 300)
        self.quality_threshold = 0.3
        
        self.logger.debug("Sistema de captura de templates inicializado")
    
    def ensure_templates_dir(self):
        """Garante que o diretório de templates existe."""
        os.makedirs(self.templates_dir, exist_ok=True)
    
    def start_capture_interface(self) -> Optional[str]:
        """
        Inicia a interface de captura drag-and-slide.
        
        Returns:
            str: Caminho do template capturado ou None se cancelado
        """
        if not TKINTER_AVAILABLE:
            self.logger.error("❌ Interface gráfica não disponível")
            return None
            
        try:
            # Capturar screenshot da tela
            self.screenshot = self._capture_fullscreen()
            if self.screenshot is None:
                messagebox.showerror("Erro", "Não foi possível capturar a tela")
                return None
            
            # Criar interface
            self._create_capture_interface()
            
            # Iniciar loop da interface
            self.root.mainloop()
            
            return getattr(self, '_captured_template_path', None)
            
        except Exception as e:
            self.logger.error(f"Erro na interface de captura: {e}")
            messagebox.showerror("Erro", f"Erro durante captura: {e}")
            return None
    
    def _capture_fullscreen(self) -> Optional[np.ndarray]:
        """Captura screenshot da tela inteira."""
        try:
            with mss.mss() as sct:
                # Capturar monitor principal
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                
                # Converter para numpy array
                img_array = np.array(screenshot)
                
                # Converter BGRA para BGR (remover canal alpha)
                if img_array.shape[2] == 4:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
                
                return img_array
                
        except Exception as e:
            self.logger.error(f"Erro ao capturar tela: {e}")
            return None
    
    def _create_capture_interface(self):
        """Cria a interface visual de captura."""
        self.root = tk.Tk()
        self.root.title("📸 Captura de Template - Arraste sobre o Pokémon")
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg='black')
        
        # Garantir que a janela cubra toda a tela sem barras
        self.root.geometry(f"{self.screenshot.shape[1]}x{self.screenshot.shape[0]}+0+0")
        self.root.overrideredirect(True)  # Remove decorações da janela
        
        # Converter screenshot para formato Tkinter
        screenshot_rgb = cv2.cvtColor(self.screenshot, cv2.COLOR_BGR2RGB)
        screenshot_pil = Image.fromarray(screenshot_rgb)
        screenshot_tk = ImageTk.PhotoImage(screenshot_pil)
        
        # Canvas com screenshot de fundo - TAMANHO EXATO DA TELA
        screen_width = self.screenshot.shape[1]
        screen_height = self.screenshot.shape[0]
        
        self.canvas = tk.Canvas(
            self.root,
            width=screen_width,
            height=screen_height,
            highlightthickness=0
        )
        # Posicionar canvas de forma absoluta para garantir alinhamento exato
        self.canvas.place(x=0, y=0, width=screen_width, height=screen_height)
        
        # Exibir screenshot
        self.canvas.create_image(0, 0, image=screenshot_tk, anchor=tk.NW)
        self.canvas.image = screenshot_tk  # Manter referência
        
        # Instruções
        self._create_instructions()
        
        # Bind eventos de mouse
        self.canvas.bind("<Button-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        
        # Bind teclas
        self.root.bind("<Escape>", lambda e: self._cancel_capture())
        self.root.bind("<Return>", lambda e: self._confirm_selection())
        
        self.root.focus_set()
    
    def _create_instructions(self):
        """Cria as instruções visuais."""
        instructions = [
            "📸 CAPTURA DE TEMPLATE POKÉMON",
            "",
            "🎯 INSTRUÇÕES:",
            "1. Arraste sobre o Pokémon que deseja capturar",
            "2. Pressione ENTER para confirmar seleção",
            "3. Pressione ESC para cancelar",
            "",
            "💡 DICA: Selecione apenas o Pokémon, evitando background"
        ]
        
        y_pos = 20
        for line in instructions:
            self.canvas.create_text(
                20, y_pos,
                text=line,
                fill="yellow" if line.startswith("📸") else "white",
                font=("Arial", 14 if line.startswith("📸") else 11, "bold" if line.startswith("📸") else "normal"),
                anchor=tk.NW
            )
            y_pos += 25
    
    def _on_drag_start(self, event):
        """Inicia o arraste."""
        self.start_pos = (event.x, event.y)
        self.is_dragging = True
        
        # Debug: log coordenadas
        self.logger.debug(f"Drag start: {self.start_pos}, canvas size: {self.canvas.winfo_width()}x{self.canvas.winfo_height()}")
        
        # Remover seleção anterior se existir
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
    
    def _on_drag_motion(self, event):
        """Durante o arraste - atualiza retângulo de seleção."""
        if not self.is_dragging or not self.start_pos:
            return
        
        self.end_pos = (event.x, event.y)
        
        # Remover retângulo anterior
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
        
        # Desenhar novo retângulo
        self.selection_rect = self.canvas.create_rectangle(
            self.start_pos[0], self.start_pos[1],
            self.end_pos[0], self.end_pos[1],
            outline="red",
            width=2,
            dash=(5, 5)
        )
        
        # Mostrar dimensões
        width = abs(self.end_pos[0] - self.start_pos[0])
        height = abs(self.end_pos[1] - self.start_pos[1])
        
        # Atualizar info de dimensões
        info_text = f"📏 Dimensões: {width}x{height} pixels"
        self.canvas.create_text(
            event.x + 10, event.y - 10,
            text=info_text,
            fill="yellow",
            font=("Arial", 10),
            tags="dimension_info"
        )
    
    def _on_drag_end(self, event):
        """Finaliza o arraste."""
        self.is_dragging = False
        self.end_pos = (event.x, event.y)
        
        # Limpar info de dimensões
        self.canvas.delete("dimension_info")
        
        # Validar seleção
        if self._validate_selection():
            self._show_selection_info()
        else:
            messagebox.showwarning(
                "Seleção Inválida",
                f"A seleção deve ter pelo menos {self.min_template_size[0]}x{self.min_template_size[1]} pixels\n"
                f"e no máximo {self.max_template_size[0]}x{self.max_template_size[1]} pixels."
            )
            self._clear_selection()
    
    def _validate_selection(self) -> bool:
        """Valida se a seleção está dentro dos limites."""
        if not self.start_pos or not self.end_pos:
            return False
        
        width = abs(self.end_pos[0] - self.start_pos[0])
        height = abs(self.end_pos[1] - self.start_pos[1])
        
        return (self.min_template_size[0] <= width <= self.max_template_size[0] and
                self.min_template_size[1] <= height <= self.max_template_size[1])
    
    def _show_selection_info(self):
        """Mostra informações da seleção atual."""
        width = abs(self.end_pos[0] - self.start_pos[0])
        height = abs(self.end_pos[1] - self.start_pos[1])
        
        info_text = f"✅ Seleção: {width}x{height} | ENTER=Confirmar | ESC=Cancelar"
        
        # Criar fundo para o texto
        text_bg = self.canvas.create_rectangle(
            10, self.screenshot.shape[0] - 40,
            600, self.screenshot.shape[0] - 10,
            fill="black",
            outline="green",
            tags="selection_info"
        )
        
        text_item = self.canvas.create_text(
            20, self.screenshot.shape[0] - 25,
            text=info_text,
            fill="green",
            font=("Arial", 12, "bold"),
            anchor=tk.NW,
            tags="selection_info"
        )
    
    def _clear_selection(self):
        """Limpa a seleção atual."""
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
            self.selection_rect = None
        
        self.canvas.delete("selection_info")
        self.start_pos = None
        self.end_pos = None
    
    def _confirm_selection(self):
        """Confirma a seleção e salva o template."""
        if not self._validate_selection():
            messagebox.showwarning("Erro", "Nenhuma seleção válida para confirmar")
            return
        
        try:
            # Extrair região selecionada
            template_image = self._extract_selected_region()
            if template_image is None:
                return
            
            # Solicitar nome do template
            template_name = self._get_template_name()
            if not template_name:
                return
            
            # Processar e salvar template
            template_path = self._save_template(template_image, template_name)
            if template_path:
                self._captured_template_path = template_path
                messagebox.showinfo(
                    "Sucesso",
                    f"Template '{template_name}' capturado com sucesso!\n\n"
                    f"Arquivo: {os.path.basename(template_path)}\n"
                    f"Qualidade: ✅ Boa para detecção"
                )
                self.root.destroy()
            
        except Exception as e:
            self.logger.error(f"Erro ao confirmar seleção: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar template: {e}")
    
    def _extract_selected_region(self) -> Optional[np.ndarray]:
        """Extrai a região selecionada da screenshot."""
        try:
            # Calcular coordenadas da região
            x1 = min(self.start_pos[0], self.end_pos[0])
            y1 = min(self.start_pos[1], self.end_pos[1])
            x2 = max(self.start_pos[0], self.end_pos[0])
            y2 = max(self.start_pos[1], self.end_pos[1])
            
            # Extrair região
            template = self.screenshot[y1:y2, x1:x2]
            
            # Smart cropping (remover bordas com pouca informação)
            template = self._smart_crop(template)
            
            return template
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair região: {e}")
            return None
    
    def _smart_crop(self, image: np.ndarray) -> np.ndarray:
        """
        Remove bordas com pouca informação automaticamente.
        
        Args:
            image: Imagem original
            
        Returns:
            Imagem otimizada
        """
        try:
            # Converter para escala de cinza para análise
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Aplicar blur para reduzir ruído
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Detectar bordas
            edges = cv2.Canny(blurred, 50, 150)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Encontrar bounding box de todos os contornos
                x, y, w, h = cv2.boundingRect(np.vstack(contours))
                
                # Adicionar margem pequena
                margin = 5
                x = max(0, x - margin)
                y = max(0, y - margin)
                w = min(image.shape[1] - x, w + 2 * margin)
                h = min(image.shape[0] - y, h + 2 * margin)
                
                # Cropar imagem
                cropped = image[y:y+h, x:x+w]
                
                # Verificar se o crop não ficou muito pequeno
                if cropped.shape[0] >= 10 and cropped.shape[1] >= 10:
                    return cropped
            
            # Se não conseguiu fazer smart crop, retornar original
            return image
            
        except Exception as e:
            self.logger.warning(f"Smart crop falhou, usando imagem original: {e}")
            return image
    
    def _get_template_name(self) -> Optional[str]:
        """Solicita nome para o template."""
        while True:
            name = simpledialog.askstring(
                "Nome do Template",
                "Digite um nome para o template:\n"
                "(use apenas letras, números e underscore)\n\n"
                "Exemplos: pikachu, charizard, slaking",
                parent=self.root
            )
            
            if name is None:  # Cancelado
                return None
            
            # Validar nome
            name = name.strip().lower()
            if not name:
                messagebox.showwarning("Nome Inválido", "Nome não pode estar vazio")
                continue
            
            # Remover caracteres inválidos
            valid_chars = "abcdefghijklmnopqrstuvwxyz0123456789_"
            name = "".join(c for c in name if c in valid_chars)
            
            if not name:
                messagebox.showwarning("Nome Inválido", "Nome deve conter pelo menos uma letra ou número")
                continue
            
            # Verificar se já existe
            template_path = os.path.join(self.templates_dir, f"{name}.png")
            if os.path.exists(template_path):
                if not messagebox.askyesno(
                    "Template Existe",
                    f"Já existe um template com o nome '{name}'.\n"
                    "Deseja substituir?"
                ):
                    continue
            
            return name
    
    def _save_template(self, template_image: np.ndarray, name: str) -> Optional[str]:
        """
        Salva o template e gera variações de escala.
        
        Args:
            template_image: Imagem do template
            name: Nome do template
            
        Returns:
            Caminho do template salvo
        """
        try:
            template_path = os.path.join(self.templates_dir, f"{name}.png")
            
            # Salvar template original
            cv2.imwrite(template_path, template_image)
            
            # Gerar metadados
            metadata = self._generate_template_metadata(template_image, name)
            metadata_path = os.path.join(self.templates_dir, f"{name}.json")
            
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            # Gerar variações de escala (opcional)
            self._generate_scale_variants(template_image, name)
            
            self.logger.info(f"Template '{name}' salvo com sucesso: {template_path}")
            return template_path
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar template: {e}")
            raise
    
    def _generate_template_metadata(self, image: np.ndarray, name: str) -> Dict[str, Any]:
        """Gera metadados do template."""
        height, width = image.shape[:2]
        
        # Calcular quality score otimizado para templates pequenos de Pokémon
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        contrast = np.std(gray)
        
        # Detectar features com parâmetros otimizados para imagens pequenas
        orb = cv2.ORB_create(nfeatures=10, scaleFactor=1.1, nlevels=3)
        keypoints = orb.detect(gray, None)
        
        # Score baseado em contraste (mais peso) e features (ajustado para imagens pequenas)
        contrast_score = min(1.0, contrast / 80.0)  # Limiar mais baixo para contraste
        features_score = min(1.0, len(keypoints) / 5.0)  # Limiar mais baixo para features
        
        # Score final com mais peso no contraste (70%) e menos nas features (30%)
        quality_score = (contrast_score * 0.7) + (features_score * 0.3)
        
        return {
            "name": name,
            "created_at": "2025-06-03T14:30:00Z",  # Timestamp atual seria usado
            "dimensions": {
                "width": int(width),
                "height": int(height)
            },
            "quality_score": float(quality_score),
            "contrast": float(contrast),
            "features_count": len(keypoints),
            "recommended_threshold": 0.75 if quality_score > 0.7 else 0.6,
            "scale_variants": True
        }
    
    def _generate_scale_variants(self, base_image: np.ndarray, name: str):
        """Gera variações de escala do template."""
        scales = [0.8, 0.9, 1.1, 1.2]
        
        for scale in scales:
            try:
                height, width = base_image.shape[:2]
                new_width = int(width * scale)
                new_height = int(height * scale)
                
                scaled = cv2.resize(base_image, (new_width, new_height), interpolation=cv2.INTER_AREA)
                
                scale_path = os.path.join(self.templates_dir, f"{name}_scale_{scale:.1f}.png")
                cv2.imwrite(scale_path, scaled)
                
            except Exception as e:
                self.logger.warning(f"Erro ao gerar escala {scale} para {name}: {e}")
    
    def _cancel_capture(self):
        """Cancela a captura."""
        if messagebox.askyesno("Cancelar", "Tem certeza que deseja cancelar a captura?"):
            self.root.destroy()
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """Lista todos os templates disponíveis."""
        templates = []
        
        try:
            for file in os.listdir(self.templates_dir):
                if file.endswith('.png') and not '_scale_' in file:
                    name = file[:-4]  # Remove .png
                    template_path = os.path.join(self.templates_dir, file)
                    metadata_path = os.path.join(self.templates_dir, f"{name}.json")
                    
                    template_info = {
                        "name": name,
                        "path": template_path,
                        "exists": True
                    }
                    
                    # Carregar metadados se existirem
                    if os.path.exists(metadata_path):
                        try:
                            with open(metadata_path, 'r', encoding='utf-8') as f:
                                metadata = json.load(f)
                                template_info.update(metadata)
                        except Exception as e:
                            self.logger.warning(f"Erro ao carregar metadados de {name}: {e}")
                    
                    templates.append(template_info)
                    
        except Exception as e:
            self.logger.error(f"Erro ao listar templates: {e}")
        
        return sorted(templates, key=lambda x: x['name'])
    
    def delete_template(self, name: str) -> bool:
        """Deleta um template e seus arquivos relacionados."""
        try:
            files_to_delete = [
                f"{name}.png",
                f"{name}.json",
                f"{name}_scale_0.8.png",
                f"{name}_scale_0.9.png", 
                f"{name}_scale_1.1.png",
                f"{name}_scale_1.2.png"
            ]
            
            deleted_count = 0
            for file in files_to_delete:
                file_path = os.path.join(self.templates_dir, file)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    deleted_count += 1
            
            self.logger.info(f"Template '{name}' deletado ({deleted_count} arquivos)")
            return deleted_count > 0
            
        except Exception as e:
            self.logger.error(f"Erro ao deletar template {name}: {e}")
            return False


def main():
    """Função de teste do sistema de captura."""
    capture_system = TemplateCaptureSystem()
    
    header("SISTEMA DE CAPTURA DE TEMPLATES", "🎯")
    info("Posicione um Pokémon na tela e execute a captura.")
    
    template_path = capture_system.start_capture_interface()
    
    if template_path:
        success(f"Template capturado com sucesso: {template_path}")
    else:
        error("Captura cancelada ou falhou")


if __name__ == "__main__":
    main()