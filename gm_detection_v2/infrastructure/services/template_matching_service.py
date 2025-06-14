"""
Template Matching Service
=========================

Serviço para matching de templates visuais em imagens.
"""

import logging
import os
import json
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from pathlib import Path

from gm_detection_v2.core.interfaces.services import ITemplateMatchingService


class BasicTemplateMatchingService(ITemplateMatchingService):
    """Implementação básica do serviço de template matching."""
    
    def __init__(self, templates_dir: str = None):
        self.logger = logging.getLogger(f"{__name__}.BasicTemplateMatchingService")
        self._opencv_available = None
        self._check_opencv()
        
        # Diretório de templates
        if templates_dir is None:
            # Usar caminho relativo baseado na localização deste arquivo
            current_dir = Path(__file__).parent.parent.parent  # gm_detection_v2 root
            templates_dir = current_dir / "templates"
        
        self.templates_dir = Path(templates_dir)
        
        # Criar diretório se não existir
        try:
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            self.logger.debug(f"Diretório de templates: {self.templates_dir}")
        except PermissionError:
            self.logger.warning(f"Sem permissão para criar diretório: {self.templates_dir}")
            # Usar diretório temporário se falhar
            import tempfile
            temp_dir = Path(tempfile.mkdtemp())
            self.templates_dir = temp_dir / "gm_templates"
            self.templates_dir.mkdir(exist_ok=True)
            self.logger.info(f"Usando diretório temporário para templates: {self.templates_dir}")
        except Exception as e:
            self.logger.warning(f"Erro ao criar diretório de templates: {e}")
            # Usar diretório temporário como fallback
            import tempfile
            temp_dir = Path(tempfile.mkdtemp())
            self.templates_dir = temp_dir / "gm_templates"
            try:
                self.templates_dir.mkdir(exist_ok=True)
                self.logger.info(f"Usando diretório temporário: {self.templates_dir}")
            except Exception as temp_error:
                self.logger.error(f"Falha total ao criar diretório de templates: {temp_error}")
                # Como último recurso, apenas definir um caminho que não será usado
                self.templates_dir = Path("/tmp/gm_templates_fallback")
        
        # Cache de templates carregados
        self._template_cache = {}
        self._load_templates()
    
    def _check_opencv(self):
        """Verifica se OpenCV está disponível."""
        try:
            import cv2
            self._opencv_available = True
            self.logger.info("OpenCV disponível para template matching")
        except ImportError:
            self.logger.warning("OpenCV não instalado - instale com: pip install opencv-python")
            self._opencv_available = False
    
    def _load_templates(self):
        """Carrega todos os templates do diretório."""
        if not self._opencv_available:
            self.logger.debug("OpenCV não disponível - skipping template loading")
            return
        
        try:
            import cv2
            
            # Verificar se diretório existe e é acessível
            if not self.templates_dir.exists():
                self.logger.info(f"Diretório de templates não existe: {self.templates_dir}")
                self.logger.info("Sistema funcionará sem templates - detecção visual limitada")
                return
            
            if not self.templates_dir.is_dir():
                self.logger.warning(f"Caminho de templates não é um diretório: {self.templates_dir}")
                return
            
            # Tentar listar arquivos de template
            try:
                template_files = list(self.templates_dir.glob("*.png")) + list(self.templates_dir.glob("*.jpg"))
            except PermissionError:
                self.logger.warning(f"Sem permissão para acessar diretório: {self.templates_dir}")
                return
            except Exception as e:
                self.logger.warning(f"Erro ao listar templates: {e}")
                return
            
            if not template_files:
                self.logger.info(f"Nenhum template encontrado em: {self.templates_dir}")
                self.logger.info("Para usar detecção visual, adicione arquivos .png ou .jpg no diretório de templates")
                return
            
            for template_file in template_files:
                template_name = template_file.stem
                
                try:
                    # Carregar imagem
                    template_img = cv2.imread(str(template_file))
                    if template_img is None:
                        continue
                    
                    # Verificar se existe arquivo JSON de configuração
                    config_file = template_file.with_suffix('.json')
                    config = {}
                    if config_file.exists():
                        with open(config_file, 'r') as f:
                            config = json.load(f)
                    
                    # Armazenar template
                    self._template_cache[template_name] = {
                        "image": template_img,
                        "config": config,
                        "path": str(template_file)
                    }
                    
                    self.logger.debug(f"Template carregado: {template_name}")
                    
                except Exception as e:
                    self.logger.error(f"Erro ao carregar template {template_file}: {e}")
            
            self.logger.info(f"Templates carregados: {len(self._template_cache)}")
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar templates: {e}")
    
    async def match_template(self, image: np.ndarray, template_name: str, 
                           threshold: float = 0.8, method: str = "cv2.TM_CCOEFF_NORMED") -> List[Dict[str, Any]]:
        """Encontra matches de um template específico na imagem."""
        if not self._opencv_available:
            self.logger.debug("OpenCV não disponível para template matching")
            return []
        
        if template_name not in self._template_cache:
            self.logger.debug(f"Template não encontrado: {template_name} (total cached: {len(self._template_cache)})")
            return []
        
        try:
            import cv2
            
            template_data = self._template_cache[template_name]
            template = template_data["image"]
            config = template_data.get("config", {})
            
            # Usar threshold do config se disponível
            threshold = config.get("threshold", threshold)
            
            # Converter método de string para constante OpenCV
            method_map = {
                "cv2.TM_CCOEFF": cv2.TM_CCOEFF,
                "cv2.TM_CCOEFF_NORMED": cv2.TM_CCOEFF_NORMED,
                "cv2.TM_CCORR": cv2.TM_CCORR,
                "cv2.TM_CCORR_NORMED": cv2.TM_CCORR_NORMED,
                "cv2.TM_SQDIFF": cv2.TM_SQDIFF,
                "cv2.TM_SQDIFF_NORMED": cv2.TM_SQDIFF_NORMED
            }
            
            cv_method = method_map.get(method, cv2.TM_CCOEFF_NORMED)
            
            # Realizar template matching
            result = cv2.matchTemplate(image, template, cv_method)
            
            # Encontrar localizações acima do threshold
            locations = np.where(result >= threshold)
            
            matches = []
            h, w = template.shape[:2]
            
            # Verificar múltiplas escalas se configurado
            scales = config.get("scales", [1.0])
            
            for scale in scales:
                if scale != 1.0:
                    # Redimensionar template
                    scaled_w = int(w * scale)
                    scaled_h = int(h * scale)
                    scaled_template = cv2.resize(template, (scaled_w, scaled_h))
                    
                    # Template matching com escala
                    scaled_result = cv2.matchTemplate(image, scaled_template, cv_method)
                    scaled_locations = np.where(scaled_result >= threshold)
                    
                    # Adicionar matches escalonados
                    for pt in zip(*scaled_locations[::-1]):
                        confidence = scaled_result[pt[1], pt[0]]
                        matches.append({
                            "template_name": template_name,
                            "confidence": float(confidence),
                            "location": {"x": int(pt[0]), "y": int(pt[1])},
                            "size": {"width": scaled_w, "height": scaled_h},
                            "scale": scale,
                            "method": method
                        })
                else:
                    # Matches na escala original
                    for pt in zip(*locations[::-1]):
                        confidence = result[pt[1], pt[0]]
                        matches.append({
                            "template_name": template_name,
                            "confidence": float(confidence),
                            "location": {"x": int(pt[0]), "y": int(pt[1])},
                            "size": {"width": w, "height": h},
                            "scale": 1.0,
                            "method": method
                        })
            
            # Filtrar matches sobrepostos
            matches = self._filter_overlapping_matches(matches)
            
            # Ordenar por confiança
            matches.sort(key=lambda m: m["confidence"], reverse=True)
            
            return matches
            
        except Exception as e:
            self.logger.error(f"Erro no template matching: {e}")
            return []
    
    async def match_all_templates(self, image: np.ndarray, threshold: float = 0.8) -> Dict[str, List[Dict[str, Any]]]:
        """Executa matching de todos os templates carregados."""
        results = {}
        
        for template_name in self._template_cache.keys():
            matches = await self.match_template(image, template_name, threshold)
            if matches:
                results[template_name] = matches
        
        return results
    
    async def find_gm_interface_elements(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Encontra elementos de interface específicos de GM."""
        gm_templates = [
            "gm_panel", "admin_icon", "gm_cursor", "teleport_interface", 
            "invisible_icon", "god_mode_icon", "ban_interface"
        ]
        
        all_matches = []
        
        for template_name in gm_templates:
            if template_name in self._template_cache:
                matches = await self.match_template(image, template_name, threshold=0.7)
                all_matches.extend(matches)
        
        return all_matches
    
    def _filter_overlapping_matches(self, matches: List[Dict[str, Any]], overlap_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Remove matches sobrepostos."""
        if len(matches) <= 1:
            return matches
        
        # Ordenar por confiança (decrescente)
        sorted_matches = sorted(matches, key=lambda m: m["confidence"], reverse=True)
        filtered = []
        
        for match in sorted_matches:
            x1, y1 = match["location"]["x"], match["location"]["y"]
            w1, h1 = match["size"]["width"], match["size"]["height"]
            
            # Verificar sobreposição com matches já aceitos
            is_overlapping = False
            
            for accepted_match in filtered:
                x2, y2 = accepted_match["location"]["x"], accepted_match["location"]["y"]
                w2, h2 = accepted_match["size"]["width"], accepted_match["size"]["height"]
                
                # Calcular sobreposição
                overlap_area = max(0, min(x1 + w1, x2 + w2) - max(x1, x2)) * max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
                total_area = min(w1 * h1, w2 * h2)
                
                if total_area > 0 and overlap_area / total_area > overlap_threshold:
                    is_overlapping = True
                    break
            
            if not is_overlapping:
                filtered.append(match)
        
        return filtered
    
    async def save_template(self, image: np.ndarray, template_name: str, config: Dict[str, Any] = None) -> bool:
        """Salva uma nova template."""
        if not self._opencv_available:
            return False
        
        try:
            import cv2
            
            # Salvar imagem
            template_path = self.templates_dir / f"{template_name}.png"
            success = cv2.imwrite(str(template_path), image)
            
            if not success:
                return False
            
            # Salvar configuração se fornecida
            if config:
                config_path = self.templates_dir / f"{template_name}.json"
                with open(config_path, 'w') as f:
                    json.dump(config, f, indent=2)
            
            # Atualizar cache
            self._template_cache[template_name] = {
                "image": image.copy(),
                "config": config or {},
                "path": str(template_path)
            }
            
            self.logger.info(f"Template salvo: {template_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar template {template_name}: {e}")
            return False
    
    def get_available_templates(self) -> List[str]:
        """Retorna lista de templates disponíveis."""
        return list(self._template_cache.keys())
    
    def remove_template(self, template_name: str) -> bool:
        """Remove um template."""
        if template_name not in self._template_cache:
            return False
        
        try:
            # Remover arquivos
            template_data = self._template_cache[template_name]
            template_path = Path(template_data["path"])
            
            if template_path.exists():
                template_path.unlink()
            
            config_path = template_path.with_suffix('.json')
            if config_path.exists():
                config_path.unlink()
            
            # Remover do cache
            del self._template_cache[template_name]
            
            self.logger.info(f"Template removido: {template_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao remover template {template_name}: {e}")
            return False
    
    async def match_multiple_templates(self, image: np.ndarray, templates: Dict[str, np.ndarray], 
                                      threshold: float = 0.8) -> Dict[str, List[Tuple[int, int, float]]]:
        """Executa matching de múltiplos templates fornecidos."""
        if not self._opencv_available:
            return {}
        
        results = {}
        
        try:
            import cv2
            
            for template_name, template_img in templates.items():
                # Template matching
                result = cv2.matchTemplate(image, template_img, cv2.TM_CCOEFF_NORMED)
                
                # Encontrar localizações acima do threshold
                locations = np.where(result >= threshold)
                
                matches = []
                for pt in zip(*locations[::-1]):
                    confidence = result[pt[1], pt[0]]
                    matches.append((pt[0], pt[1], float(confidence)))
                
                if matches:
                    # Filtrar matches sobrepostos
                    matches = self._filter_overlapping_tuples(matches, template_img.shape[:2])
                    results[template_name] = matches
            
            return results
            
        except Exception as e:
            self.logger.error(f"Erro no matching de múltiplos templates: {e}")
            return {}
    
    def _filter_overlapping_tuples(self, matches: List[Tuple[int, int, float]], template_size: Tuple[int, int]) -> List[Tuple[int, int, float]]:
        """Filtra matches sobrepostos para tuples."""
        if len(matches) <= 1:
            return matches
        
        h, w = template_size
        sorted_matches = sorted(matches, key=lambda m: m[2], reverse=True)  # Ordenar por confiança
        filtered = []
        
        for x1, y1, conf in sorted_matches:
            # Verificar sobreposição com matches já aceitos
            is_overlapping = False
            
            for x2, y2, _ in filtered:
                # Calcular sobreposição
                overlap_area = max(0, min(x1 + w, x2 + w) - max(x1, x2)) * max(0, min(y1 + h, y2 + h) - max(y1, y2))
                total_area = w * h
                
                if total_area > 0 and overlap_area / total_area > 0.5:
                    is_overlapping = True
                    break
            
            if not is_overlapping:
                filtered.append((x1, y1, conf))
        
        return filtered
    
    def preprocess_template(self, template: np.ndarray) -> np.ndarray:
        """Pré-processa template para melhor matching."""
        if not self._opencv_available:
            return template
        
        try:
            import cv2
            
            # Converter para cinza se necessário
            if len(template.shape) == 3:
                gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            else:
                gray = template.copy()
            
            # Aplicar filtro Gaussian para suavizar
            processed = cv2.GaussianBlur(gray, (3, 3), 0)
            
            # Normalizar contraste
            processed = cv2.equalizeHist(processed)
            
            # Converter de volta para BGR se template original era colorido
            if len(template.shape) == 3:
                processed = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
            
            return processed
            
        except Exception as e:
            self.logger.error(f"Erro no pré-processamento do template: {e}")
            return template
    
    def create_multi_scale_templates(self, base_template: np.ndarray, scales: List[float]) -> List[np.ndarray]:
        """Cria templates em múltiplas escalas."""
        if not self._opencv_available:
            return [base_template]
        
        try:
            import cv2
            templates = []
            
            for scale in scales:
                if scale <= 0:
                    continue
                    
                # Calcular novo tamanho
                height, width = base_template.shape[:2]
                new_width = int(width * scale)
                new_height = int(height * scale)
                
                # Redimensionar template
                if new_width > 0 and new_height > 0:
                    scaled_template = cv2.resize(base_template, (new_width, new_height), interpolation=cv2.INTER_AREA)
                    templates.append(scaled_template)
            
            return templates if templates else [base_template]
            
        except Exception as e:
            self.logger.error(f"Erro ao criar templates multi-escala: {e}")
            return [base_template]
    
    def match_with_scale(self, image: np.ndarray, template: np.ndarray, threshold: float = 0.8) -> List[Dict[str, Any]]:
        """Faz matching com suporte a diferentes escalas."""
        if not self._opencv_available:
            return []
        
        try:
            import cv2
            
            # Escalas padrão para teste
            scales = [0.8, 0.9, 1.0, 1.1, 1.2]
            all_matches = []
            
            # Criar templates em diferentes escalas
            multi_scale_templates = self.create_multi_scale_templates(template, scales)
            
            for i, scaled_template in enumerate(multi_scale_templates):
                scale = scales[i] if i < len(scales) else 1.0
                
                # Template matching
                result = cv2.matchTemplate(image, scaled_template, cv2.TM_CCOEFF_NORMED)
                
                # Encontrar matches acima do threshold
                locations = np.where(result >= threshold)
                h, w = scaled_template.shape[:2]
                
                for pt in zip(*locations[::-1]):
                    confidence = result[pt[1], pt[0]]
                    
                    match = {
                        "location": {"x": int(pt[0]), "y": int(pt[1])},
                        "size": {"width": w, "height": h},
                        "confidence": float(confidence),
                        "scale": scale,
                        "method": "multi_scale_matching"
                    }
                    all_matches.append(match)
            
            # Filtrar matches sobrepostos
            filtered_matches = self._filter_overlapping_matches(all_matches, overlap_threshold=0.3)
            
            return filtered_matches
            
        except Exception as e:
            self.logger.error(f"Erro no matching multi-escala: {e}")
            return []
    
    def is_available(self) -> bool:
        """Verifica se serviço está disponível."""
        return self._opencv_available
    
    def has_templates(self) -> bool:
        """Verifica se há templates carregados."""
        return len(self._template_cache) > 0
    
    def get_template_count(self) -> int:
        """Retorna número de templates carregados."""
        return len(self._template_cache)
    
    def get_service_status(self) -> Dict[str, Any]:
        """Retorna status completo do serviço."""
        return {
            "opencv_available": self._opencv_available,
            "templates_directory": str(self.templates_dir),
            "templates_directory_exists": self.templates_dir.exists() if self.templates_dir else False,
            "templates_loaded": len(self._template_cache),
            "available_templates": list(self._template_cache.keys()),
            "service_functional": self._opencv_available and self.templates_dir.exists()
        }