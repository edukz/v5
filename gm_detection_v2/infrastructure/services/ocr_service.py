"""
OCR Service
===========

Serviço básico de OCR para leitura de texto em imagens.
"""

import logging
from typing import List, Tuple, Optional, Dict, Any
import numpy as np

from gm_detection_v2.core.interfaces.services import IOCRService


class BasicOCRService(IOCRService):
    """Implementação básica do serviço de OCR."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.BasicOCRService")
        self._tesseract_available = None
        self._check_tesseract()
    
    def _check_tesseract(self):
        """Verifica se Tesseract está disponível."""
        try:
            import pytesseract
            
            # Primeiro, tentar teste rápido
            try:
                pytesseract.get_tesseract_version()
                self._tesseract_available = True
                self.logger.info("Tesseract OCR disponível")
                return
            except Exception as e:
                self.logger.debug(f"Teste inicial falhou: {e}")
                
            # Se falhou, tentar configuração automática usando heal setup
            try:
                from heal.tesseract_setup import TesseractSetup
                setup = TesseractSetup()
                tesseract_path = setup.detect_tesseract()
                
                if tesseract_path and tesseract_path != 'tesseract':
                    # Configurar pytesseract com caminho correto
                    pytesseract.pytesseract.tesseract_cmd = tesseract_path
                    self.logger.info(f"Tesseract configurado automaticamente: {tesseract_path}")
                    
                    # Testar novamente
                    pytesseract.get_tesseract_version()
                    self._tesseract_available = True
                    self.logger.info("Tesseract OCR configurado e disponível")
                    return
                    
            except Exception as setup_error:
                self.logger.debug(f"Configuração automática falhou: {setup_error}")
            
            # Se chegou aqui, Tesseract não está disponível
            self._tesseract_available = False
            self.logger.warning("Tesseract não configurado corretamente")
            
        except ImportError:
            self.logger.warning("pytesseract não instalado - instale com: pip install pytesseract")
            self._tesseract_available = False
        except Exception as e:
            self.logger.warning(f"Erro na verificação do Tesseract: {e}")
            self._tesseract_available = False
    
    async def extract_text(self, image: np.ndarray, config: Optional[Dict[str, Any]] = None) -> str:
        """Extrai texto de imagem."""
        if not self._tesseract_available:
            return ""
        
        try:
            import pytesseract
            import cv2
            
            # Pré-processar imagem
            processed_image = self.preprocess_image(image, "chat")
            
            # Configuração para tesseract
            tesseract_config = config or {
                'lang': 'eng+por',
                'config': '--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789[]():.,!?/@# '
            }
            
            # Extrair texto
            text = pytesseract.image_to_string(
                processed_image,
                lang=tesseract_config.get('lang', 'eng'),
                config=tesseract_config.get('config', '--psm 6')
            )
            
            return text.strip()
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair texto: {e}")
            return ""
    
    async def extract_text_with_confidence(self, image: np.ndarray, 
                                          config: Optional[Dict[str, Any]] = None) -> List[Tuple[str, float]]:
        """Extrai texto com nível de confiança."""
        if not self._tesseract_available:
            return []
        
        try:
            import pytesseract
            
            # Pré-processar imagem
            processed_image = self.preprocess_image(image, "chat")
            
            # Obter dados detalhados
            data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT)
            
            results = []
            words = []
            confidences = []
            
            # Extrair palavras e confianças
            for i, conf in enumerate(data['conf']):
                if int(conf) > 0:  # Apenas palavras com confiança > 0
                    word = data['text'][i].strip()
                    if word:
                        words.append(word)
                        confidences.append(float(conf) / 100.0)  # Normalizar para 0-1
            
            # Combinar palavras em frases
            if words:
                full_text = ' '.join(words)
                avg_confidence = sum(confidences) / len(confidences)
                results.append((full_text, avg_confidence))
            
            return results
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair texto com confiança: {e}")
            return []
    
    async def find_text_regions(self, image: np.ndarray, target_text: str) -> List[any]:
        """Encontra regiões que contêm texto específico."""
        # Implementação básica - retorna lista vazia por enquanto
        return []
    
    def preprocess_image(self, image: np.ndarray, for_text_type: str = "default") -> np.ndarray:
        """Pré-processa imagem para melhor OCR."""
        try:
            import cv2
            
            # Converter para escala de cinza se necessário
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            if for_text_type == "chat":
                # Otimizações específicas para chat
                # Aumentar contraste
                gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=0)
                
                # Threshold para texto escuro em fundo claro
                _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Remover ruído
                kernel = np.ones((1, 1), np.uint8)
                thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
                
                return thresh
            
            elif for_text_type == "colored":
                # Para nomes coloridos - manter mais informação
                # Aplicar denoising
                denoised = cv2.fastNlMeansDenoising(gray)
                
                # Threshold adaptivo
                thresh = cv2.adaptiveThreshold(
                    denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
                )
                
                return thresh
            
            else:
                # Processamento padrão
                # Threshold básico
                _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
                return thresh
                
        except Exception as e:
            self.logger.error(f"Erro no pré-processamento: {e}")
            return image
    
    def is_available(self) -> bool:
        """Verifica se OCR está disponível."""
        return self._tesseract_available or False