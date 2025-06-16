"""
Sistema de Teste para Heal
==========================

Testa todos os componentes do sistema de heal.
"""

import threading
import time
from typing import Optional
import logging
from utils.unified_logging import setup_logger
from .heal_system import HealSystem
from .ocr_reader import OCRReader
from .hp_region_selector import HPRegionSelector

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

logger = setup_logger(__name__)

class HealTester:
    def __init__(self):
        """Inicializa o testador de heal."""
        self.heal_system = HealSystem()
        self.ocr_reader = OCRReader()
        self.region_selector = HPRegionSelector()
        
        # Estados de teste
        self.test_running = False
        self.test_results = []
        
        # Setup callbacks
        self.heal_system.set_callbacks(
            on_heal_start=self.on_heal_start,
            on_heal_complete=self.on_heal_complete,
            on_error=self.on_error
        )
    
    def create_gui(self):
        """Cria interface gráfica de teste."""
        if not TKINTER_AVAILABLE:
            logger.error("Tkinter não disponível. Interface gráfica não pode ser criada.")
            print("❌ Interface gráfica não disponível.")
            return None
            
        self.root = tk.Tk()
        self.root.title("Testador do Sistema de Heal")
        self.root.geometry("600x700")
        
        # Título
        title = tk.Label(
            self.root,
            text="Sistema de Teste - Heal Bot",
            font=("Arial", 16, "bold"),
            fg="blue"
        )
        title.pack(pady=10)
        
        # Seção 1: Configuração de Região
        self.create_region_section()
        
        # Seção 2: Teste de OCR
        self.create_ocr_section()
        
        # Seção 3: Sistema de Heal
        self.create_heal_section()
        
        # Seção 4: Monitoramento
        self.create_monitoring_section()
        
        # Seção 5: Log de Resultados
        self.create_results_section()
        
        return self.root
    
    def create_region_section(self):
        """Cria seção de configuração de região."""
        frame = tk.LabelFrame(self.root, text="1. Configuração de Região HP", font=("Arial", 12, "bold"))
        frame.pack(fill='x', padx=10, pady=5)
        
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        
        config_btn = tk.Button(
            btn_frame,
            text="Configurar Região HP",
            command=self.configure_region,
            bg="lightgreen",
            font=("Arial", 10)
        )
        config_btn.pack(side=tk.LEFT, padx=5)
        
        test_btn = tk.Button(
            btn_frame,
            text="Testar Região Atual",
            command=self.test_region,
            bg="lightblue",
            font=("Arial", 10)
        )
        test_btn.pack(side=tk.LEFT, padx=5)
        
        # Status da região
        self.region_status = tk.Label(frame, text="", fg="gray")
        self.region_status.pack(pady=5)
        self.update_region_status()
    
    def create_ocr_section(self):
        """Cria seção de teste OCR."""
        frame = tk.LabelFrame(self.root, text="2. Teste de OCR", font=("Arial", 12, "bold"))
        frame.pack(fill='x', padx=10, pady=5)
        
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ocr_btn = tk.Button(
            btn_frame,
            text="Teste OCR Único",
            command=self.test_ocr_once,
            bg="orange",
            font=("Arial", 10)
        )
        ocr_btn.pack(side=tk.LEFT, padx=5)
        
        continuous_btn = tk.Button(
            btn_frame,
            text="Teste OCR Contínuo",
            command=self.toggle_continuous_ocr,
            bg="yellow",
            font=("Arial", 10)
        )
        continuous_btn.pack(side=tk.LEFT, padx=5)
        
        # Resultado OCR
        self.ocr_result = tk.Label(frame, text="", fg="blue", font=("Arial", 10, "bold"))
        self.ocr_result.pack(pady=5)
        
        # Controle de threshold
        threshold_frame = tk.Frame(frame)
        threshold_frame.pack(pady=5)
        
        tk.Label(threshold_frame, text="Threshold de Heal:").pack(side=tk.LEFT)
        self.threshold_var = tk.DoubleVar(value=0.3)
        threshold_scale = tk.Scale(
            threshold_frame,
            from_=0.1, to=0.8,
            resolution=0.05,
            orient=tk.HORIZONTAL,
            variable=self.threshold_var,
            command=self.update_threshold
        )
        threshold_scale.pack(side=tk.LEFT, padx=5)
        
        self.threshold_label = tk.Label(threshold_frame, text="30%")
        self.threshold_label.pack(side=tk.LEFT)
    
    def create_heal_section(self):
        """Cria seção de sistema de heal."""
        frame = tk.LabelFrame(self.root, text="3. Sistema de Heal", font=("Arial", 12, "bold"))
        frame.pack(fill='x', padx=10, pady=5)
        
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        
        force_btn = tk.Button(
            btn_frame,
            text="Forçar Heal",
            command=self.force_heal,
            bg="red",
            fg="white",
            font=("Arial", 10)
        )
        force_btn.pack(side=tk.LEFT, padx=5)
        
        start_btn = tk.Button(
            btn_frame,
            text="Iniciar Monitoramento",
            command=self.start_monitoring,
            bg="green",
            fg="white",
            font=("Arial", 10)
        )
        start_btn.pack(side=tk.LEFT, padx=5)
        
        stop_btn = tk.Button(
            btn_frame,
            text="Parar Monitoramento",
            command=self.stop_monitoring,
            bg="gray",
            fg="white",
            font=("Arial", 10)
        )
        stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Status do heal
        self.heal_status = tk.Label(frame, text="", fg="blue", font=("Arial", 10, "bold"))
        self.heal_status.pack(pady=5)
    
    def create_monitoring_section(self):
        """Cria seção de monitoramento."""
        frame = tk.LabelFrame(self.root, text="4. Monitoramento", font=("Arial", 12, "bold"))
        frame.pack(fill='x', padx=10, pady=5)
        
        # Informações em tempo real
        info_frame = tk.Frame(frame)
        info_frame.pack(fill='x', pady=5)
        
        self.monitoring_info = tk.Text(info_frame, height=4, width=70, font=("Courier", 9))
        self.monitoring_info.pack(side=tk.LEFT, fill='both', expand=True)
        
        scroll = tk.Scrollbar(info_frame, command=self.monitoring_info.yview)
        scroll.pack(side=tk.RIGHT, fill='y')
        self.monitoring_info.config(yscrollcommand=scroll.set)
        
        # Iniciar atualização automática
        self.update_monitoring_display()
    
    def create_results_section(self):
        """Cria seção de resultados."""
        frame = tk.LabelFrame(self.root, text="5. Log de Testes", font=("Arial", 12, "bold"))
        frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Área de texto para resultados
        self.results_text = tk.Text(frame, height=8, font=("Courier", 9))
        self.results_text.pack(fill='both', expand=True, pady=5)
        
        # Scrollbar
        results_scroll = tk.Scrollbar(frame, command=self.results_text.yview)
        results_scroll.pack(side=tk.RIGHT, fill='y')
        self.results_text.config(yscrollcommand=results_scroll.set)
        
        # Botão para limpar log
        clear_btn = tk.Button(
            frame,
            text="Limpar Log",
            command=self.clear_results,
            font=("Arial", 9)
        )
        clear_btn.pack(pady=5)
    
    def configure_region(self):
        """Abre configuração de região."""
        self.region_selector.open_selector_gui(self.on_region_configured)
    
    def on_region_configured(self, region):
        """Callback quando região é configurada."""
        self.update_region_status()
        self.log_result(f"Região HP configurada: {region}")
    
    def update_region_status(self):
        """Atualiza status da região."""
        region = self.region_selector.get_hp_region()
        if region:
            x, y, w, h = region
            text = f"Região configurada: {w}x{h} em ({x}, {y})"
            color = "green"
        else:
            text = "Nenhuma região configurada"
            color = "red"
        
        self.region_status.config(text=text, fg=color)
    
    def test_region(self):
        """Testa região atual."""
        region = self.region_selector.get_hp_region()
        if not region:
            messagebox.showwarning("Aviso", "Configure a região HP primeiro")
            return
        
        try:
            hp_image = self.region_selector.capture_hp_region()
            if hp_image is None:
                self.log_result("ERRO: Não foi possível capturar região HP")
                return
            
            hp_values = self.ocr_reader.read_hp_from_region(hp_image, debug=True)
            if hp_values:
                current_hp, max_hp = hp_values
                percentage = self.ocr_reader.calculate_hp_percentage(current_hp, max_hp)
                self.log_result(f"SUCESSO: HP detectado {current_hp}/{max_hp} ({percentage*100:.1f}%)")
            else:
                self.log_result("ERRO: Não foi possível detectar HP na região")
        
        except Exception as e:
            self.log_result(f"ERRO no teste de região: {e}")
    
    def test_ocr_once(self):
        """Testa OCR uma vez."""
        try:
            hp_image = self.region_selector.capture_hp_region()
            if hp_image is None:
                self.ocr_result.config(text="Erro: Região não configurada", fg="red")
                return
            
            hp_values = self.ocr_reader.read_hp_from_region(hp_image)
            if hp_values:
                current_hp, max_hp = hp_values
                percentage = self.ocr_reader.calculate_hp_percentage(current_hp, max_hp)
                should_heal = self.ocr_reader.should_heal(current_hp, max_hp, self.threshold_var.get())
                
                text = f"HP: {current_hp}/{max_hp} ({percentage*100:.1f}%)"
                if should_heal:
                    text += " - HEAL NECESSÁRIO"
                    color = "red"
                else:
                    text += " - OK"
                    color = "green"
                
                self.ocr_result.config(text=text, fg=color)
            else:
                self.ocr_result.config(text="HP não detectado", fg="orange")
        
        except Exception as e:
            self.ocr_result.config(text=f"Erro: {e}", fg="red")
    
    def toggle_continuous_ocr(self):
        """Liga/desliga teste OCR contínuo."""
        if hasattr(self, 'continuous_ocr_running') and self.continuous_ocr_running:
            self.continuous_ocr_running = False
        else:
            self.continuous_ocr_running = True
            threading.Thread(target=self.continuous_ocr_test, daemon=True).start()
    
    def continuous_ocr_test(self):
        """Executa teste OCR contínuo."""
        while getattr(self, 'continuous_ocr_running', False):
            self.test_ocr_once()
            time.sleep(1.0)
    
    def update_threshold(self, value):
        """Atualiza threshold de heal."""
        threshold = float(value)
        self.threshold_label.config(text=f"{threshold*100:.0f}%")
        self.heal_system.update_settings(heal_threshold=threshold)
    
    def force_heal(self):
        """Força execução de heal."""
        self.heal_system.force_heal()
        self.log_result("Heal forçado pelo usuário")
    
    def start_monitoring(self):
        """Inicia monitoramento de HP."""
        if not self.region_selector.get_hp_region():
            messagebox.showwarning("Aviso", "Configure a região HP primeiro")
            return
        
        self.heal_system.start_monitoring()
        self.log_result("Monitoramento de HP iniciado")
        self.update_heal_status()
    
    def stop_monitoring(self):
        """Para monitoramento de HP."""
        self.heal_system.stop_monitoring()
        self.log_result("Monitoramento de HP parado")
        self.update_heal_status()
    
    def update_heal_status(self):
        """Atualiza status do heal."""
        status = self.heal_system.get_status()
        if status['is_running']:
            if status['is_healing']:
                text = "CURANDO..."
                color = "red"
            else:
                text = "MONITORANDO"
                color = "green"
        else:
            text = "PARADO"
            color = "gray"
        
        self.heal_status.config(text=text, fg=color)
    
    def update_monitoring_display(self):
        """Atualiza display de monitoramento."""
        try:
            status = self.heal_system.get_status()
            
            info = f"""Status: {'Rodando' if status['is_running'] else 'Parado'}
Curando: {'Sim' if status['is_healing'] else 'Não'}
Threshold: {status['heal_threshold']*100:.1f}%
Região: {'Configurada' if status['region_configured'] else 'Não configurada'}
Último heal: {time.ctime(status['last_heal_time']) if status['last_heal_time'] > 0 else 'Nunca'}"""
            
            self.monitoring_info.delete(1.0, tk.END)
            self.monitoring_info.insert(1.0, info)
            
            self.update_heal_status()
            
        except Exception as e:
            logger.error(f"Erro ao atualizar display: {e}")
        
        # Agendar próxima atualização
        self.root.after(1000, self.update_monitoring_display)
    
    def on_heal_start(self, current_hp, max_hp):
        """Callback quando heal inicia."""
        self.log_result(f"HEAL INICIADO: HP {current_hp}/{max_hp}")
    
    def on_heal_complete(self):
        """Callback quando heal completa."""
        self.log_result("HEAL COMPLETADO")
    
    def on_error(self, error_msg):
        """Callback para erros."""
        self.log_result(f"ERRO: {error_msg}")
    
    def log_result(self, message):
        """Adiciona mensagem ao log."""
        timestamp = time.strftime("%H:%M:%S")
        formatted_msg = f"[{timestamp}] {message}\n"
        
        self.results_text.insert(tk.END, formatted_msg)
        self.results_text.see(tk.END)
        
        logger.info(message)
    
    def clear_results(self):
        """Limpa log de resultados."""
        self.results_text.delete(1.0, tk.END)
    
    def run(self):
        """Executa o testador."""
        gui = self.create_gui()
        if gui is None:
            print("Sistema de teste não pode ser executado sem interface gráfica.")
            return
        self.log_result("Sistema de teste inicializado")
        gui.mainloop()

if __name__ == "__main__":
    # Executar testador diretamente
    tester = HealTester()
    tester.run()