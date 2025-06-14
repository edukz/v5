"""
Sistema de Captura de Templates de Verificação
==============================================

Interface drag-and-drop para capturar templates de setas/itens de verificação GM.
Baseado no sistema de template capture do battle system.
"""

import cv2
import numpy as np
import mss
from PIL import Image
import os
import json
from typing import Tuple, Optional, List, Dict, Any
from pathlib import Path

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

from utils.logging_utils import get_logger
from utils.ui_logger import info, success, error, header


class VerificationTemplateCaptureSystem:
    """Sistema de captura de templates de verificação com interface drag-and-slide."""
    
    def __init__(self, templates_dir: str = "gm_detection_v2/templates/verification"):
        self.logger = get_logger('VerificationTemplateCaptureSystem')
        self.templates_dir = Path(templates_dir)
        self.ensure_templates_dir()
        
        # Interface state
        self.root = None
        self.canvas = None
        self.screenshot = None
        self.start_x = 0
        self.start_y = 0
        self.rect_id = None
        self.selection_complete = False
        self.captured_region = None
        
        # Templates disponíveis
        self.template_types = {
            'arrow_verification': {
                'name': 'Seta de Verificação Principal',
                'description': 'Seta padrão sumonada pelo GM para verificação',
                'filename': 'arrow_verification.png'
            },
            'gm_summon_arrow': {
                'name': 'Seta GM Summon',
                'description': 'Seta específica de summon GM',
                'filename': 'gm_summon_arrow.png'
            },
            'item_verification': {
                'name': 'Item de Verificação',
                'description': 'Item (não-seta) usado para verificação',
                'filename': 'item_verification.png'
            },
            'special_marker': {
                'name': 'Marcador Especial',
                'description': 'Marcador especial de verificação',
                'filename': 'special_marker.png'
            },
            'verification_item': {
                'name': 'Item Genérico',
                'description': 'Item genérico de verificação',
                'filename': 'verification_item.png'
            }
        }
    
    def ensure_templates_dir(self):
        """Garante que o diretório de templates existe."""
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Diretório de templates: {self.templates_dir}")
    
    def start_capture_interface(self) -> bool:
        """
        Inicia a interface de captura de templates.
        
        Returns:
            True se interface foi iniciada com sucesso
        """
        if not TKINTER_AVAILABLE:
            error("❌ Tkinter não disponível. Interface visual não pode ser iniciada.")
            return False
        
        header("📸 Sistema de Captura de Templates de Verificação")
        info("🏹 Selecione o tipo de template para capturar:")
        
        # Mostrar opções disponíveis
        for i, (key, template_info) in enumerate(self.template_types.items(), 1):
            info(f"   {i}. {template_info['name']} - {template_info['description']}")
        
        try:
            choice = input("\n➤ Escolha o tipo de template (1-5) ou 0 para cancelar: ").strip()
            
            if choice == '0':
                info("Captura cancelada pelo usuário.")
                return False
            
            try:
                choice_idx = int(choice) - 1
                template_keys = list(self.template_types.keys())
                
                if 0 <= choice_idx < len(template_keys):
                    selected_type = template_keys[choice_idx]
                    template_info = self.template_types[selected_type]
                    
                    info(f"📋 Selecionado: {template_info['name']}")
                    info(f"📁 Arquivo: {template_info['filename']}")
                    
                    return self._start_drag_capture(selected_type, template_info)
                else:
                    error("❌ Opção inválida.")
                    return False
                    
            except ValueError:
                error("❌ Por favor, digite um número válido.")
                return False
                
        except (KeyboardInterrupt, EOFError):
            info("\nCaptura cancelada pelo usuário.")
            return False
    
    def _start_drag_capture(self, template_type: str, template_info: Dict[str, str]) -> bool:
        """Inicia o processo de captura drag-and-drop."""
        info(f"\n🎯 Capturando template: {template_info['name']}")
        info("📋 Instruções:")
        info("   1. Uma tela transparente será exibida")
        info("   2. Arraste o mouse sobre a seta/item GM")
        info("   3. Solte para capturar o template")
        info("   4. Pressione ESC para cancelar")
        
        input("\nPressione ENTER para continuar...")
        
        # Capturar screenshot
        self.screenshot = self._capture_fullscreen()
        if self.screenshot is None:
            error("❌ Falha ao capturar tela.")
            return False
        
        # Criar interface
        success = self._create_capture_interface(template_type, template_info)
        
        if success and self.captured_region is not None:
            return self._save_captured_template(template_type, template_info)
        
        return False
    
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
    
    def _create_capture_interface(self, template_type: str, template_info: Dict[str, str]) -> bool:
        """Cria a interface visual de captura."""
        try:
            self.root = tk.Tk()
            self.root.title(f"📸 Capturando: {template_info['name']}")
            self.root.attributes('-fullscreen', True)
            self.root.attributes('-topmost', True)
            self.root.configure(bg='black')
            
            # Configurar janela sem decorações
            screen_width = self.screenshot.shape[1]
            screen_height = self.screenshot.shape[0]
            self.root.geometry(f"{screen_width}x{screen_height}+0+0")
            self.root.overrideredirect(True)
            
            # Converter screenshot para Tkinter
            screenshot_rgb = cv2.cvtColor(self.screenshot, cv2.COLOR_BGR2RGB)
            screenshot_pil = Image.fromarray(screenshot_rgb)
            screenshot_tk = ImageTk.PhotoImage(screenshot_pil)
            
            # Canvas com screenshot de fundo
            self.canvas = tk.Canvas(
                self.root,
                width=screen_width,
                height=screen_height,
                highlightthickness=0
            )
            self.canvas.place(x=0, y=0, width=screen_width, height=screen_height)
            
            # Exibir screenshot
            self.canvas.create_image(0, 0, anchor=tk.NW, image=screenshot_tk)
            self.canvas.image = screenshot_tk  # Manter referência
            
            # Texto de instrução
            instruction_text = f"Arraste sobre: {template_info['name']} | ESC para cancelar"
            self.canvas.create_text(
                screen_width // 2, 30,
                text=instruction_text,
                fill='yellow',
                font=('Arial', 16, 'bold')
            )
            
            # Configurar eventos
            self.canvas.bind('<Button-1>', self._on_click)
            self.canvas.bind('<B1-Motion>', self._on_drag)
            self.canvas.bind('<ButtonRelease-1>', self._on_release)
            self.root.bind('<Escape>', self._on_escape)
            
            # Focar na janela
            self.root.focus_force()
            
            # Iniciar loop da interface
            self.root.mainloop()
            
            return self.selection_complete
            
        except Exception as e:
            self.logger.error(f"Erro ao criar interface: {e}")
            return False
    
    def _on_click(self, event):
        """Callback para início do arraste."""
        self.start_x = event.x
        self.start_y = event.y
        
        # Remover seleção anterior se existir
        if self.rect_id:
            self.canvas.delete(self.rect_id)
    
    def _on_drag(self, event):
        """Callback para arraste em andamento."""
        # Remover retângulo anterior
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        
        # Desenhar novo retângulo
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, event.x, event.y,
            outline='red', width=2, dash=(5, 5)
        )
    
    def _on_release(self, event):
        """Callback para fim do arraste."""
        end_x = event.x
        end_y = event.y
        
        # Calcular região selecionada
        x1 = min(self.start_x, end_x)
        y1 = min(self.start_y, end_y)
        x2 = max(self.start_x, end_x)
        y2 = max(self.start_y, end_y)
        
        # Validar seleção
        if abs(x2 - x1) < 10 or abs(y2 - y1) < 10:
            messagebox.showwarning("Seleção muito pequena", "Arraste uma área maior para capturar o template.")
            if self.rect_id:
                self.canvas.delete(self.rect_id)
            return
        
        # Extrair região da screenshot
        self.captured_region = self.screenshot[y1:y2, x1:x2]
        
        # Confirmar seleção
        result = messagebox.askyesno(
            "Confirmar Captura",
            f"Salvar template da região selecionada?\n"
            f"Tamanho: {x2-x1}x{y2-y1} pixels"
        )
        
        if result:
            self.selection_complete = True
            self.root.quit()
            self.root.destroy()
        else:
            if self.rect_id:
                self.canvas.delete(self.rect_id)
    
    def _on_escape(self, event):
        """Callback para cancelar captura."""
        self.selection_complete = False
        self.captured_region = None
        self.root.quit()
        self.root.destroy()
    
    def _save_captured_template(self, template_type: str, template_info: Dict[str, str]) -> bool:
        """Salva o template capturado."""
        try:
            filename = template_info['filename']
            filepath = self.templates_dir / filename
            
            # Converter BGR para RGB para salvar
            template_rgb = cv2.cvtColor(self.captured_region, cv2.COLOR_BGR2RGB)
            template_pil = Image.fromarray(template_rgb)
            
            # Salvar imagem
            template_pil.save(str(filepath))
            
            # Criar metadata do template
            metadata = {
                'type': template_type,
                'name': template_info['name'],
                'description': template_info['description'],
                'filename': filename,
                'size': {
                    'width': self.captured_region.shape[1],
                    'height': self.captured_region.shape[0]
                },
                'created_at': str(Path().cwd()),
                'capture_method': 'drag_and_drop'
            }
            
            # Salvar metadata
            metadata_file = self.templates_dir / f"{template_type}_metadata.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            success(f"✅ Template salvo: {filepath}")
            success(f"📋 Tamanho: {metadata['size']['width']}x{metadata['size']['height']} pixels")
            success(f"📄 Metadata: {metadata_file}")
            
            return True
            
        except Exception as e:
            error(f"❌ Erro ao salvar template: {e}")
            return False
    
    def list_captured_templates(self) -> List[str]:
        """Lista templates já capturados."""
        templates = []
        for template_file in self.templates_dir.glob("*.png"):
            templates.append(template_file.name)
        return templates
    
    def remove_template(self, template_name: str) -> bool:
        """Remove um template capturado."""
        try:
            template_path = self.templates_dir / template_name
            if template_path.exists():
                template_path.unlink()
                
                # Remover metadata se existir
                metadata_name = template_name.replace('.png', '_metadata.json')
                metadata_path = self.templates_dir / metadata_name
                if metadata_path.exists():
                    metadata_path.unlink()
                
                success(f"✅ Template removido: {template_name}")
                return True
            else:
                error(f"❌ Template não encontrado: {template_name}")
                return False
                
        except Exception as e:
            error(f"❌ Erro ao remover template: {e}")
            return False


def main():
    """Função principal para teste."""
    if not TKINTER_AVAILABLE:
        print("❌ Tkinter não disponível. Sistema de captura não pode ser executado.")
        return
    
    capture_system = VerificationTemplateCaptureSystem()
    
    while True:
        header("📸 Sistema de Captura de Templates de Verificação")
        info("\n1. 📸 Capturar novo template")
        info("2. 📋 Listar templates existentes")
        info("3. 🗑️ Remover template")
        info("0. ❌ Sair")
        
        choice = input("\n➤ Escolha uma opção: ").strip()
        
        if choice == '1':
            capture_system.start_capture_interface()
        elif choice == '2':
            templates = capture_system.list_captured_templates()
            if templates:
                info("\n📋 Templates capturados:")
                for template in templates:
                    info(f"   • {template}")
            else:
                info("\n📋 Nenhum template capturado ainda.")
        elif choice == '3':
            templates = capture_system.list_captured_templates()
            if templates:
                info("\n📋 Templates disponíveis:")
                for i, template in enumerate(templates, 1):
                    info(f"   {i}. {template}")
                
                try:
                    idx = int(input("\n➤ Número do template para remover: ")) - 1
                    if 0 <= idx < len(templates):
                        capture_system.remove_template(templates[idx])
                    else:
                        error("❌ Número inválido.")
                except ValueError:
                    error("❌ Digite um número válido.")
            else:
                info("\n📋 Nenhum template para remover.")
        elif choice == '0':
            info("\n👋 Saindo...")
            break
        else:
            error("❌ Opção inválida.")
        
        input("\nPressione ENTER para continuar...")


if __name__ == '__main__':
    main()