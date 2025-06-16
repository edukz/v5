"""
Sistema de Detecção Visual de Batalha
====================================

Detecta Pokémon na tela usando template matching com OpenCV.
Utiliza templates capturados pelo sistema drag-and-slide para
identificar quando há Pokémon suficientes para iniciar batalha.

Características:
- Template matching multi-escala
- Cache otimizado de templates
- Região de detecção configurável
- Threshold de confiança ajustável
- Detecção assíncrona para performance
"""

import cv2
import numpy as np
import mss
import os
import json
import threading
import time
import logging
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from utils.unified_logging import get_module_logger
from utils.error_handler import StandardErrorHandler, log_errors, log_operation


@dataclass
class DetectionResult:
    """Resultado de uma detecção."""
    pokemon_count: int
    detections: List[Dict[str, Any]]
    confidence_avg: float
    processing_time: float
    region_used: Tuple[int, int, int, int]


@dataclass
class Template:
    """Template de Pokémon para detecção."""
    name: str
    image: np.ndarray
    threshold: float
    scale: float
    metadata: Dict[str, Any]


class TemplateCache(StandardErrorHandler):
    """Cache otimizado de templates usando cache unificado."""
    
    def __init__(self, templates_dir: str):
        self.templates_dir = templates_dir
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Inicializar cache unificado
        self._init_unified_cache()
        
        # Cache local apenas para metadados de arquivo
        self.last_modified: Dict[str, float] = {}
    
    @log_errors("init_unified_cache", reraise=False)
    def _init_unified_cache(self) -> None:
        """Inicializa sistema de cache unificado."""
        try:
            from cache import get_cache_manager
            self.unified_cache = get_cache_manager()
            self.use_unified_cache = True
            self.handle_success(
                "init_unified_cache",
                "Cache unificado inicializado para templates",
                level=logging.DEBUG
            )
        except ImportError:
            self.unified_cache = None
            self.use_unified_cache = False
            self.handle_warning(
                "init_unified_cache",
                "Cache unificado não disponível, usando fallback"
            )
        except Exception as e:
            self.unified_cache = None
            self.use_unified_cache = False
            self.handle_error(
                "init_unified_cache",
                e,
                {"templates_dir": self.templates_dir}
            )
        
    def load_templates(self) -> List[Template]:
        """Carrega todos os templates disponíveis."""
        templates = []
        
        try:
            if not os.path.exists(self.templates_dir):
                self.logger.warning(f"Diretório de templates não encontrado: {self.templates_dir}")
                return templates
            
            for file in os.listdir(self.templates_dir):
                if file.endswith('.png') and not '_scale_' in file:
                    template = self._load_single_template(file)
                    if template:
                        templates.append(template)
                        
                        # Carregar variações de escala
                        scale_templates = self._load_scale_variants(file)
                        templates.extend(scale_templates)
            
            self.logger.info(f"Carregados {len(templates)} templates (incluindo variações)")
            return templates
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar templates: {e}")
            return []
    
    def _load_single_template(self, filename: str) -> Optional[Template]:
        """Carrega um template individual."""
        try:
            template_path = os.path.join(self.templates_dir, filename)
            name = filename[:-4]  # Remove .png
            
            # Verificar cache unificado
            file_mtime = os.path.getmtime(template_path)
            cache_key = f"template_{name}"
            
            if self.use_unified_cache and self.unified_cache:
                # Verificar se arquivo não foi modificado
                if self.last_modified.get(name, 0) >= file_mtime:
                    cached_template = self.unified_cache.get_template(cache_key)
                    if cached_template:
                        return cached_template
            
            # Carregar imagem
            image = cv2.imread(template_path)
            if image is None:
                self.logger.warning(f"Não foi possível carregar template: {filename}")
                return None
            
            # Carregar metadados
            metadata_path = os.path.join(self.templates_dir, f"{name}.json")
            metadata = {}
            threshold = 0.75  # Padrão
            
            if os.path.exists(metadata_path):
                try:
                    with open(metadata_path, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                        threshold = metadata.get('recommended_threshold', 0.75)
                except Exception as e:
                    self.logger.warning(f"Erro ao carregar metadados de {name}: {e}")
            
            # Criar template
            template = Template(
                name=name,
                image=image,
                threshold=threshold,
                scale=1.0,
                metadata=metadata
            )
            
            # Adicionar ao cache unificado
            if self.use_unified_cache and self.unified_cache:
                self.unified_cache.put_template(cache_key, template)
            
            self.last_modified[name] = file_mtime
            
            return template
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar template {filename}: {e}")
            return None
    
    def _load_scale_variants(self, base_filename: str) -> List[Template]:
        """Carrega variações de escala de um template."""
        variants = []
        base_name = base_filename[:-4]  # Remove .png
        scales = [0.8, 0.9, 1.1, 1.2]
        
        for scale in scales:
            scale_filename = f"{base_name}_scale_{scale:.1f}.png"
            scale_path = os.path.join(self.templates_dir, scale_filename)
            
            if os.path.exists(scale_path):
                try:
                    image = cv2.imread(scale_path)
                    if image is not None:
                        # Carregar metadados do template base
                        metadata_path = os.path.join(self.templates_dir, f"{base_name}.json")
                        metadata = {}
                        threshold = 0.75
                        
                        if os.path.exists(metadata_path):
                            try:
                                with open(metadata_path, 'r', encoding='utf-8') as f:
                                    metadata = json.load(f)
                                    # Ajustar threshold para variações de escala
                                    base_threshold = metadata.get('recommended_threshold', 0.75)
                                    threshold = max(0.6, base_threshold - 0.05)
                            except Exception:
                                pass
                        
                        variant = Template(
                            name=f"{base_name}_scale_{scale:.1f}",
                            image=image,
                            threshold=threshold,
                            scale=scale,
                            metadata=metadata
                        )
                        variants.append(variant)
                        
                except Exception as e:
                    self.logger.warning(f"Erro ao carregar variação de escala {scale_filename}: {e}")
        
        return variants


class VisualBattleDetector(StandardErrorHandler):
    """Detector visual de batalha usando template matching."""
    
    def __init__(self, templates_dir: str = "battle/templates"):
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        self.templates_dir = templates_dir
        
        # Cache de templates
        self.template_cache = TemplateCache(templates_dir)
        self.templates: List[Template] = []
        
        # Configurações de detecção
        self.detection_region: Optional[Tuple[int, int, int, int]] = None
        self.min_pokemon_threshold = 8
        self.max_pokemon_threshold = 20
        self.detection_interval = 0.5
        
        # Estado de detecção
        self.is_detecting = False
        self.detection_thread: Optional[threading.Thread] = None
        self.last_detection_result: Optional[DetectionResult] = None
        self.detection_callbacks: List[callable] = []
        
        # Estatísticas
        self.total_detections = 0
        self.successful_detections = 0
        self.avg_processing_time = 0.0
        
        # Inicialização
        self.reload_templates()
        self.logger.debug("Detector visual de batalha inicializado")
    
    def reload_templates(self, retry_count: int = 3):
        """Recarrega todos os templates com retry automático."""
        for attempt in range(retry_count):
            self.templates = self.template_cache.load_templates()
            
            if len(self.templates) > 0:
                self.logger.info(f"Templates recarregados: {len(self.templates)} disponíveis")
                return True
            
            if attempt < retry_count - 1:
                self.logger.warning(f"Nenhum template carregado, tentativa {attempt + 1}/{retry_count}")
                time.sleep(1)  # Aguardar antes de tentar novamente
        
        self.logger.error(f"Falha ao carregar templates após {retry_count} tentativas")
        return False
    
    def set_detection_region(self, region: Tuple[int, int, int, int]):
        """
        Define a região de detecção na tela.
        
        Args:
            region: (x, y, width, height)
        """
        self.detection_region = region
        self.logger.debug(f"Região de detecção definida: {region}")
    
    def set_pokemon_thresholds(self, min_threshold: int, max_threshold: int = None):
        """
        Define os thresholds de quantidade de Pokémon.
        
        Args:
            min_threshold: Mínimo para iniciar batalha
            max_threshold: Máximo para considerar (opcional)
        """
        self.min_pokemon_threshold = min_threshold
        if max_threshold:
            self.max_pokemon_threshold = max_threshold
        
        self.logger.debug(f"Thresholds definidos: mín={min_threshold}, máx={self.max_pokemon_threshold}")
    
    def add_detection_callback(self, callback: callable):
        """Adiciona callback para ser chamado quando detecção for feita."""
        self.detection_callbacks.append(callback)
    
    def capture_screen_region(self) -> Optional[np.ndarray]:
        """Captura a região definida da tela."""
        if not self.detection_region:
            self.logger.warning("Região de detecção não definida")
            return None
        
        try:
            x, y, width, height = self.detection_region
            
            with mss.mss() as sct:
                # Definir região para captura
                region = {
                    "top": y,
                    "left": x,
                    "width": width,
                    "height": height
                }
                
                # Capturar região
                screenshot = sct.grab(region)
                
                # Converter para numpy array
                img_array = np.array(screenshot)
                
                # Converter BGRA para BGR
                if img_array.shape[2] == 4:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
                
                return img_array
                
        except Exception as e:
            self.logger.error(f"Erro ao capturar região da tela: {e}")
            return None
    
    def detect_pokemon_in_image(self, image: np.ndarray) -> DetectionResult:
        """
        Detecta Pokémon em uma imagem usando template matching.
        
        Args:
            image: Imagem onde detectar Pokémon
            
        Returns:
            DetectionResult com contagem e detalhes
        """
        start_time = time.time()
        detections = []
        
        try:
            if len(self.templates) == 0:
                self.logger.warning("Nenhum template carregado, tentando recarregar...")
                if self.reload_templates(retry_count=2):
                    self.logger.info("Templates recarregados com sucesso")
                else:
                    self.logger.error("Falha ao recarregar templates")
                    return DetectionResult(0, [], 0.0, 0.0, self.detection_region or (0, 0, 0, 0))
            
            # Converter imagem para escala de cinza (mais eficiente)
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detectar com cada template
            for template in self.templates:
                template_detections = self._match_template(gray_image, template)
                detections.extend(template_detections)
            
            # Aplicar Non-Maximum Suppression para remover detecções duplicadas
            filtered_detections = self._apply_nms(detections)
            
            # Calcular estatísticas
            pokemon_count = len(filtered_detections)
            confidence_avg = np.mean([d['confidence'] for d in filtered_detections]) if filtered_detections else 0.0
            processing_time = time.time() - start_time
            
            # Atualizar estatísticas
            self.total_detections += 1
            if pokemon_count > 0:
                self.successful_detections += 1
            
            self.avg_processing_time = (
                (self.avg_processing_time * (self.total_detections - 1) + processing_time) 
                / self.total_detections
            )
            
            result = DetectionResult(
                pokemon_count=pokemon_count,
                detections=filtered_detections,
                confidence_avg=confidence_avg,
                processing_time=processing_time,
                region_used=self.detection_region or (0, 0, image.shape[1], image.shape[0])
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro durante detecção: {e}")
            return DetectionResult(0, [], 0.0, time.time() - start_time, self.detection_region or (0, 0, 0, 0))
    
    def _match_template(self, image: np.ndarray, template: Template) -> List[Dict[str, Any]]:
        """Executa template matching para um template específico."""
        detections = []
        
        try:
            # Converter template para escala de cinza
            gray_template = cv2.cvtColor(template.image, cv2.COLOR_BGR2GRAY)
            
            # Executar template matching
            result = cv2.matchTemplate(image, gray_template, cv2.TM_CCOEFF_NORMED)
            
            # Encontrar localizações onde confiança >= threshold
            locations = np.where(result >= template.threshold)
            
            # Converter para lista de detecções
            for y, x in zip(locations[0], locations[1]):
                confidence = result[y, x]
                
                detection = {
                    'template_name': template.name,
                    'confidence': float(confidence),
                    'position': (int(x), int(y)),
                    'size': (gray_template.shape[1], gray_template.shape[0]),
                    'scale': template.scale,
                    'threshold_used': template.threshold
                }
                
                detections.append(detection)
                
        except Exception as e:
            self.logger.warning(f"Erro ao processar template {template.name}: {e}")
        
        return detections
    
    def _apply_nms(self, detections: List[Dict[str, Any]], overlap_threshold: float = 0.3) -> List[Dict[str, Any]]:
        """
        Aplica Non-Maximum Suppression para remover detecções sobrepostas.
        
        Args:
            detections: Lista de detecções
            overlap_threshold: Threshold de sobreposição (0.0 - 1.0)
            
        Returns:
            Lista filtrada de detecções
        """
        if len(detections) == 0:
            return []
        
        # Converter para formato adequado para NMS
        boxes = []
        scores = []
        
        for detection in detections:
            x, y = detection['position']
            w, h = detection['size']
            
            boxes.append([x, y, x + w, y + h])
            scores.append(detection['confidence'])
        
        boxes = np.array(boxes, dtype=np.float32)
        scores = np.array(scores, dtype=np.float32)
        
        # Aplicar NMS do OpenCV
        indices = cv2.dnn.NMSBoxes(
            boxes.tolist(),
            scores.tolist(),
            score_threshold=0.5,
            nms_threshold=overlap_threshold
        )
        
        # Filtrar detecções
        filtered_detections = []
        if len(indices) > 0:
            indices = indices.flatten()
            for i in indices:
                filtered_detections.append(detections[i])
        
        return filtered_detections
    
    def start_continuous_detection(self):
        """Inicia detecção contínua em thread separada."""
        if self.is_detecting:
            self.logger.warning("Detecção já está ativa")
            return
        
        self.is_detecting = True
        self.detection_thread = threading.Thread(target=self._detection_loop, daemon=True)
        self.detection_thread.start()
        
        self.logger.info("Detecção contínua iniciada")
    
    def stop_continuous_detection(self):
        """Para a detecção contínua."""
        if not self.is_detecting:
            return
        
        self.is_detecting = False
        
        if self.detection_thread and self.detection_thread.is_alive():
            self.detection_thread.join(timeout=2.0)
        
        self.logger.info("Detecção contínua parada")
    
    def _detection_loop(self):
        """Loop principal de detecção contínua."""
        while self.is_detecting:
            try:
                # Capturar tela
                image = self.capture_screen_region()
                if image is None:
                    time.sleep(self.detection_interval)
                    continue
                
                # Executar detecção
                result = self.detect_pokemon_in_image(image)
                self.last_detection_result = result
                
                # Notificar callbacks
                for callback in self.detection_callbacks:
                    try:
                        callback(result)
                    except Exception as e:
                        self.logger.error(f"Erro em callback de detecção: {e}")
                
                # Log periódico (a cada 10 detecções)
                if self.total_detections % 10 == 0:
                    self.logger.debug(
                        f"Detecção #{self.total_detections}: "
                        f"{result.pokemon_count} Pokémon encontrados "
                        f"(confiança média: {result.confidence_avg:.2f})"
                    )
                
                # Aguardar próximo ciclo
                time.sleep(self.detection_interval)
                
            except Exception as e:
                self.logger.error(f"Erro no loop de detecção: {e}")
                time.sleep(self.detection_interval)
    
    def get_detection_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de detecção."""
        success_rate = (self.successful_detections / self.total_detections * 100) if self.total_detections > 0 else 0
        
        return {
            "total_detections": self.total_detections,
            "successful_detections": self.successful_detections,
            "success_rate": success_rate,
            "avg_processing_time": self.avg_processing_time,
            "templates_loaded": len(self.templates),
            "is_detecting": self.is_detecting,
            "last_result": self.last_detection_result.__dict__ if self.last_detection_result else None
        }
    
    def should_start_battle(self) -> bool:
        """Verifica se deve iniciar batalha baseado na última detecção."""
        if not self.last_detection_result:
            return False
        
        return self.last_detection_result.pokemon_count >= self.min_pokemon_threshold
    
    def should_stop_battle(self) -> bool:
        """Verifica se deve parar batalha baseado na última detecção."""
        if not self.last_detection_result:
            return True
        
        # Para quando quantidade cai abaixo do threshold mínimo
        return self.last_detection_result.pokemon_count < self.min_pokemon_threshold


def main():
    """Função de teste do detector."""
    detector = VisualBattleDetector()
    
    print("🎯 Testando detector visual de batalha...")
    
    # Definir região de teste (você pode ajustar)
    detector.set_detection_region((100, 100, 400, 400))
    
    # Capturar e testar
    image = detector.capture_screen_region()
    if image is not None:
        result = detector.detect_pokemon_in_image(image)
        print(f"✅ Detecção concluída:")
        print(f"   Pokémon encontrados: {result.pokemon_count}")
        print(f"   Confiança média: {result.confidence_avg:.2f}")
        print(f"   Tempo de processamento: {result.processing_time:.3f}s")
    else:
        print("❌ Erro ao capturar tela")


if __name__ == "__main__":
    main()