"""
OCR Reader para detecção de HP
==============================

Sistema para ler valores de HP da tela usando OCR (Tesseract).
"""

import cv2
import numpy as np
import pytesseract
import re
import os
from typing import Optional, Tuple, Dict, Any, List
import logging
from utils.unified_logging import get_module_logger

class OCRReader:
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Inicializa o leitor OCR.
        
        Args:
            tesseract_path: Caminho para o executável do Tesseract (opcional)
        """
        self.logger = get_module_logger(__name__, self.__class__.__name__)
        
        # Configurar caminho do Tesseract
        self._setup_tesseract(tesseract_path)
        
        # Configurações OCR otimizadas para números
        self.ocr_config = '--psm 6 -c tessedit_char_whitelist=0123456789/'
        
        # Configurações alternativas para diferentes situações
        self.ocr_configs = [
            '--psm 6 -c tessedit_char_whitelist=0123456789/',  # Principal
            '--psm 8 -c tessedit_char_whitelist=0123456789/',   # Palavra única
            '--psm 7 -c tessedit_char_whitelist=0123456789/',   # Linha única
            '--psm 13 -c tessedit_char_whitelist=0123456789/',  # Linha bruta
            '--psm 6',  # Sem whitelist
            '--psm 8',  # Palavra única sem whitelist
        ]
        
        # Cache para estabilizar leituras
        self._last_valid_hp = None
        self._last_read_time = 0
        self._stable_reads_count = 0
        self._cache_timeout = 10.0  # Segundos para cache expirar
        
        # Initialize unified cache system
        self._init_unified_cache()
    
    def _init_unified_cache(self) -> None:
        """Initialize unified cache system for OCR stabilization."""
        try:
            from cache import get_cache_manager
            self.unified_cache = get_cache_manager()
            
            # Migrate existing data if any
            self._migrate_existing_data()
            
            # Flag to indicate unified cache is active
            self.unified_cache_active = True
            
            # Use optimized OCR configurations with cache
            self.ocr_configs = [
                '--psm 6 -c tessedit_char_whitelist=0123456789/',  # Principal
                '--psm 8 -c tessedit_char_whitelist=0123456789/',  # Backup
            ]
            
            self.logger.debug("Unified cache initialized for OCR - using 2 optimized configs")
            
        except ImportError:
            # Cache unificado não disponível, usar sistema antigo
            self.unified_cache = None
            self.unified_cache_active = False
            self.logger.info("Unified cache not available, using legacy OCR stabilization")
            
        except Exception as e:
            # Erro na inicialização, usar sistema antigo
            self.unified_cache = None
            self.unified_cache_active = False
            self.logger.warning(f"Failed to initialize unified cache for OCR: {e}")
    
    def _migrate_existing_data(self) -> None:
        """Migrate existing HP data to unified cache."""
        if self._last_valid_hp is not None:
            try:
                self.unified_cache.put_ocr('current_hp', self._last_valid_hp)
                self.logger.debug(f"Migrated existing HP data to unified cache: {self._last_valid_hp}")
            except Exception as e:
                self.logger.warning(f"Error migrating HP data: {e}")
    
    def _setup_tesseract(self, tesseract_path: Optional[str] = None):
        """Configura o caminho do Tesseract."""
        try:
            # 1. Usar caminho fornecido
            if tesseract_path:
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
                return
            
            # 2. Tentar carregar da configuração
            import json
            config_path = "config/heal_config.json"
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    saved_path = config.get('tesseract_path')
                    if saved_path and saved_path != 'tesseract':
                        pytesseract.pytesseract.tesseract_cmd = saved_path
                        return
            
            # 3. Detectar automaticamente
            self._auto_detect_tesseract()
            
        except Exception as e:
            self.logger.warning(f"Aviso na configuração do Tesseract: {e}")
    
    def _auto_detect_tesseract(self):
        """Detecta automaticamente o Tesseract."""
        import platform
        import subprocess
        
        system = platform.system().lower()
        
        # Caminhos comuns
        common_paths = {
            'windows': [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            ],
            'linux': ['/usr/bin/tesseract', '/usr/local/bin/tesseract'],
            'darwin': ['/usr/local/bin/tesseract', '/opt/homebrew/bin/tesseract']
        }
        
        # Tentar caminhos comuns
        for path in common_paths.get(system, []):
            if os.path.isfile(path):
                try:
                    result = subprocess.run([path, '--version'], 
                                          capture_output=True, timeout=5)
                    if result.returncode == 0:
                        pytesseract.pytesseract.tesseract_cmd = path
                        self.logger.debug(f"Tesseract detectado: {path}")
                        return
                except:
                    continue
        
    def preprocess_image(self, image: np.ndarray, enhanced: bool = True) -> np.ndarray:
        """
        Pré-processa a imagem para melhorar a acurácia do OCR.
        
        Args:
            image: Imagem da região do HP
            enhanced: Se deve usar processamento avançado
            
        Returns:
            Imagem pré-processada
        """
        # Converter para escala de cinza
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        if enhanced:
            return self._enhanced_preprocessing(gray)
        else:
            return self._basic_preprocessing(gray)
    
    def _basic_preprocessing(self, gray: np.ndarray) -> np.ndarray:
        """Pré-processamento básico."""
        # Redimensionar para melhorar OCR (4x maior)
        height, width = gray.shape
        resized = cv2.resize(gray, (width * 4, height * 4), interpolation=cv2.INTER_CUBIC)
        
        # Threshold simples
        _, thresh = cv2.threshold(resized, 127, 255, cv2.THRESH_BINARY)
        
        return thresh
    
    def _enhanced_preprocessing(self, gray: np.ndarray) -> np.ndarray:
        """Pré-processamento avançado otimizado para interface de jogo."""
        original_shape = gray.shape
        
        # 1. Redimensionar significativamente (5x)
        height, width = gray.shape
        scale_factor = 5
        resized = cv2.resize(gray, (width * scale_factor, height * scale_factor), 
                           interpolation=cv2.INTER_CUBIC)
        
        # 2. Melhorar contraste
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        enhanced = clahe.apply(resized)
        
        # 3. Reduzir ruído
        denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)
        
        # 4. Detectar se é texto claro em fundo escuro ou vice-versa
        mean_value = np.mean(denoised)
        
        if mean_value < 127:  # Fundo escuro, texto claro
            # Inverter para texto escuro em fundo claro
            denoised = cv2.bitwise_not(denoised)
        
        # 5. Binarização adaptativa
        binary = cv2.adaptiveThreshold(denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                     cv2.THRESH_BINARY, 11, 2)
        
        # 6. Operações morfológicas para limpeza
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # 7. Erosão leve para melhorar separação de caracteres
        kernel_erode = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
        final = cv2.erode(cleaned, kernel_erode, iterations=1)
        
        return final
    
    def extract_hp_values(self, text: str) -> Optional[Tuple[int, int]]:
        """
        Extrai valores de HP atual e máximo do texto OCR.
        
        Args:
            text: Texto extraído pelo OCR
            
        Returns:
            Tupla (HP atual, HP máximo) ou None se não encontrar
        """
        if not text or not text.strip():
            return None
        
        # Limpar texto
        cleaned_text = text.strip().replace('\n', ' ').replace('\r', ' ')
        
        # Padrões mais robustos para encontrar HP
        patterns = [
            r'(\d+)\s*[/|\\]\s*(\d+)',           # XXX/YYY, XXX|YYY, XXX\YYY
            r'(\d+)\s*[-–—]\s*(\d+)',             # XXX-YYY, XXX–YYY
            r'(\d+)\s+(\d+)',                     # XXX YYY (números separados por espaço)
            r'(\d{1,4})\D+(\d{1,4})',           # XXX qualquercoisa YYY
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, cleaned_text)
            for match in matches:
                try:
                    current_hp = int(match[0])
                    max_hp = int(match[1])
                    
                    # Validações mais específicas para interface de jogo
                    if self._validate_hp_values(current_hp, max_hp):
                        return (current_hp, max_hp)
                        
                except (ValueError, IndexError):
                    continue
        
        # Tentar apenas números se não encontrou padrões
        numbers = re.findall(r'\d+', cleaned_text)
        if len(numbers) >= 2:
            # Tentar diferentes combinações
            for i in range(len(numbers) - 1):
                for j in range(i + 1, len(numbers)):
                    try:
                        num1 = int(numbers[i])
                        num2 = int(numbers[j])
                        
                        # Testar ambas as ordens (num1/num2 e num2/num1)
                        for current, max_val in [(num1, num2), (num2, num1)]:
                            if self._validate_hp_values(current, max_val):
                                return (current, max_val)
                                
                    except ValueError:
                        continue
        
        return None
    
    def _validate_hp_values(self, current_hp: int, max_hp: int) -> bool:
        """
        Valida se os valores de HP fazem sentido com validação mais rigorosa.
        
        Args:
            current_hp: HP atual
            max_hp: HP máximo
            
        Returns:
            True se os valores são válidos
        """
        # Validações básicas
        if current_hp < 0 or max_hp <= 0:
            return False
        
        if current_hp > max_hp:
            return False
        
        # Validações específicas para jogos (mais rigorosas)
        if max_hp > 50000:  # HP muito alto improvável para personagem
            return False
        
        if max_hp < 100:  # HP muito baixo improvável para nível alto
            return False
        
        # Validação de padrões estranhos de OCR
        # Rejeitar se HP máximo for muito maior que atual (possível erro)
        ratio = max_hp / current_hp if current_hp > 0 else float('inf')
        if ratio > 5.0:  # HP max mais que 5x o atual é suspeito
            return False
        
        # Validação de números que são claramente erros de OCR
        # Ex: 3075/9516 (onde 9516 é provavelmente erro de 3075)
        hp_str = str(max_hp)
        current_str = str(current_hp)
        
        # Se o HP máximo tem mais de 4 dígitos e atual tem 4, suspeito
        if len(hp_str) > 4 and len(current_str) == 4:
            return False
        
        # Se os primeiros dígitos são muito diferentes, suspeito
        if len(current_str) >= 2 and len(hp_str) >= 2:
            current_prefix = current_str[:2]
            max_prefix = hp_str[:2]
            
            # Se começam com números muito diferentes, provavelmente erro
            try:
                current_num = int(current_prefix)
                max_num = int(max_prefix)
                diff_ratio = abs(current_num - max_num) / max(current_num, max_num)
                
                if diff_ratio > 0.5:  # Mais de 50% de diferença nos primeiros dígitos
                    return False
            except:
                pass
        
        return True
    
    def read_hp_from_region(self, image: np.ndarray, debug: bool = False) -> Optional[Tuple[int, int]]:
        """
        Lê valores de HP de uma região da tela com cache para estabilidade.
        
        Args:
            image: Imagem da região contendo o HP
            debug: Se True, salva imagens de debug
            
        Returns:
            Tupla (HP atual, HP máximo) ou None se falhar
        """
        try:
            timestamp = None
            debug_dir = None
            
            if debug:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                debug_dir = "heal/debug_images"
                os.makedirs(debug_dir, exist_ok=True)
                cv2.imwrite(f"{debug_dir}/hp_original_{timestamp}.png", image)
            
            # Coletar múltiplos resultados para estabilidade
            all_results = []
            
            # Tentar múltiplas abordagens de processamento
            processing_methods = [
                (True, "enhanced"),   # Processamento avançado
                (False, "basic"),     # Processamento básico
            ]
            
            for enhanced, method_name in processing_methods:
                self.logger.debug(f"Tentando método {method_name}")
                
                # Pré-processar imagem
                processed = self.preprocess_image(image, enhanced=enhanced)
                
                if debug:
                    cv2.imwrite(f"{debug_dir}/hp_processed_{method_name}_{timestamp}.png", processed)
                
                # Tentar múltiplas configurações OCR
                for i, config in enumerate(self.ocr_configs):
                    try:
                        text = pytesseract.image_to_string(processed, config=config)
                        text_clean = text.strip()
                        
                        if debug:
                            with open(f"{debug_dir}/result_{method_name}_config{i}_{timestamp}.txt", "w") as f:
                                f.write(f"Method: {method_name}\n")
                                f.write(f"Config: {config}\n") 
                                f.write(f"OCR Text: '{text_clean}'\n")
                        
                        self.logger.debug(f"OCR {method_name} config{i}: '{text_clean}'")
                        
                        # Extrair valores de HP
                        hp_values = self.extract_hp_values(text_clean)
                        
                        if hp_values:
                            all_results.append(hp_values)
                            self.logger.debug(f"Resultado válido ({method_name}): {hp_values}")
                        
                    except Exception as e:
                        self.logger.debug(f"Erro config {i}: {e}")
                        continue
            
            # Processar resultados para encontrar o mais consistente
            if all_results:
                best_result = self._find_most_consistent_result(all_results)
                if best_result:
                    # Aplicar cache/estabilização temporal
                    final_result = self._apply_temporal_stability(best_result)
                    
                    current_hp, max_hp = final_result
                    stability_info = ""
                    if self._stable_reads_count > 1:
                        stability_info = f" [estável x{self._stable_reads_count}]"
                    elif final_result != best_result:
                        stability_info = f" [filtrado: {best_result}→{final_result}]"
                    
                    self.logger.info(f"✅ HP detectado: {current_hp}/{max_hp}{stability_info}")
                    
                    if debug:
                        with open(f"{debug_dir}/FINAL_RESULT_{timestamp}.txt", "w") as f:
                            f.write(f"All results: {all_results}\n")
                            f.write(f"Best result: {best_result}\n")
                            f.write(f"Final result: {final_result}\n")
                            f.write(f"Cache info: last={self._last_valid_hp}, stable_count={self._stable_reads_count}\n")
                    
                    return final_result
            
            # Se não conseguiu detectar, tentar usar cache se ainda válido
            cached_result = self._try_use_cache()
            if cached_result:
                self.logger.info(f"✅ HP do cache (estável): {cached_result[0]}/{cached_result[1]}")
                return cached_result
            
            # Tentar métodos de fallback OCR como último recurso
            fallback_result = self._apply_ocr_fallback_methods(image)
            if fallback_result:
                self.logger.info(f"✅ HP via fallback: {fallback_result[0]}/{fallback_result[1]}")
                return fallback_result
            
            # Tentar detecção de emergência (visual/pixel-based)
            emergency_result = self._emergency_hp_detection(image)
            if emergency_result:
                self.logger.info(f"✅ HP via emergência: {emergency_result[0]}/{emergency_result[1]}")
                return emergency_result
            
            self.logger.warning("❌ Não foi possível detectar HP com nenhuma configuração")
            return None
                
        except Exception as e:
            self.logger.error(f"Erro ao ler HP: {e}")
            
            # Tentar recuperação em caso de erro crítico
            recovery_result = self._recover_from_ocr_failure(image)
            if recovery_result:
                self.logger.info(f"✅ HP via recuperação: {recovery_result[0]}/{recovery_result[1]}")
                return recovery_result
            
            return None
    
    def _find_most_consistent_result(self, results: list) -> Optional[Tuple[int, int]]:
        """
        Encontra o resultado mais consistente entre múltiplas leituras.
        
        Args:
            results: Lista de tuplas (current_hp, max_hp)
            
        Returns:
            Resultado mais consistente ou None
        """
        if not results:
            return None
        
        # Contar frequência de cada resultado
        from collections import Counter
        result_counts = Counter(results)
        
        # Se há um resultado que aparece mais vezes, usar esse
        most_common = result_counts.most_common(1)[0]
        if most_common[1] > 1:  # Apareceu mais de uma vez
            return most_common[0]
        
        # Se todos apareceram uma vez, usar validação por proximidade
        # Agrupar por HP máximo (que deve ser mais estável)
        max_hp_groups = {}
        for current_hp, max_hp in results:
            if max_hp not in max_hp_groups:
                max_hp_groups[max_hp] = []
            max_hp_groups[max_hp].append((current_hp, max_hp))
        
        # Usar o grupo com mais resultados
        if max_hp_groups:
            best_group = max(max_hp_groups.values(), key=len)
            
            # Se há múltiplos resultados com mesmo HP max, pegar o current_hp mais frequente
            if len(best_group) > 1:
                current_hps = [current for current, _ in best_group]
                current_hp_counts = Counter(current_hps)
                most_common_current = current_hp_counts.most_common(1)[0][0]
                return (most_common_current, best_group[0][1])
            else:
                return best_group[0]
        
        # Fallback: retornar o primeiro resultado válido
        return results[0]
    
    def _apply_temporal_stability(self, current_result: Tuple[int, int]) -> Tuple[int, int]:
        """
        Aplica estabilização temporal para evitar flutuações.
        
        Args:
            current_result: Resultado atual da leitura OCR
            
        Returns:
            Resultado estabilizado
        """
        # Use unified cache if available
        if self.unified_cache_active and self.unified_cache:
            return self._apply_unified_stability(current_result)
        else:
            return self._apply_legacy_stability(current_result)
    
    def _apply_unified_stability(self, current_result: Tuple[int, int]) -> Tuple[int, int]:
        """Apply stabilization using unified cache system."""
        # Store result in stability cache
        self.unified_cache.put_ocr('current_hp', current_result)
        
        # Get stable result if available
        stable_result = self.unified_cache.get_ocr('current_hp')
        
        if stable_result is not None:
            # Get stability info for logging
            stability_info = self.unified_cache.get_ocr_stability_info('current_hp')
            stable_count = stability_info.get('stability_count', 0)
            
            if stable_count > 1:
                self.logger.debug(f"Stable HP reading: {stable_result} (x{stable_count})")
            
            return stable_result
        else:
            # Not stable yet, return current result with debug
            self.logger.debug(f"HP reading not stable yet: {current_result}")
            return current_result
    
    def _apply_legacy_stability(self, current_result: Tuple[int, int]) -> Tuple[int, int]:
        """Apply legacy stabilization method."""
        import time
        current_time = time.time()
        
        # Se é a primeira leitura ou cache expirou
        if (self._last_valid_hp is None or 
            current_time - self._last_read_time > self._cache_timeout):
            self._last_valid_hp = current_result
            self._last_read_time = current_time
            self._stable_reads_count = 1
            return current_result
        
        # Se o resultado é igual ao anterior
        if current_result == self._last_valid_hp:
            self._stable_reads_count += 1
            self._last_read_time = current_time
            return current_result
        
        # Se o resultado é diferente, verificar se é uma mudança válida
        current_hp, current_max = current_result
        last_hp, last_max = self._last_valid_hp
        
        # HP máximo deve ser muito estável - se mudou muito, suspeito
        if last_max != current_max:
            max_diff_ratio = abs(current_max - last_max) / max(current_max, last_max)
            
            # Se HP máximo mudou mais de 10%, provavelmente erro de OCR
            if max_diff_ratio > 0.1:
                self.logger.debug(f"HP máximo mudou muito: {last_max} → {current_max}, mantendo anterior")
                self._last_read_time = current_time
                return self._last_valid_hp
        
        # HP atual pode mudar mais, mas deve ser razoável
        if last_hp != current_hp:
            hp_diff = abs(current_hp - last_hp)
            
            # Se mudou mais de 50% do HP máximo de uma vez, suspeito
            max_expected_change = current_max * 0.5
            if hp_diff > max_expected_change:
                self.logger.debug(f"HP atual mudou muito: {last_hp} → {current_hp}, mantendo anterior")
                self._last_read_time = current_time
                return self._last_valid_hp
        
        # Se chegou aqui, é uma mudança válida
        self._last_valid_hp = current_result
        self._last_read_time = current_time
        self._stable_reads_count = 1
        
        return current_result
    
    def _try_use_cache(self) -> Optional[Tuple[int, int]]:
        """
        Tenta usar valor do cache se ainda válido.
        
        Returns:
            Valor do cache ou None se inválido
        """
        if self.unified_cache_active and self.unified_cache:
            # Use unified cache
            stable_result = self.unified_cache.get_ocr('current_hp')
            if stable_result is not None:
                stability_info = self.unified_cache.get_ocr_stability_info('current_hp')
                if stability_info.get('is_stable', False):
                    return stable_result
            return None
        else:
            # Legacy cache method
            import time
            current_time = time.time()
            
            if (self._last_valid_hp is not None and 
                current_time - self._last_read_time < self._cache_timeout and
                self._stable_reads_count >= 2):
                return self._last_valid_hp
            
            return None
    
    def calculate_hp_percentage(self, current_hp: int, max_hp: int) -> float:
        """
        Calcula a porcentagem de HP.
        
        Args:
            current_hp: HP atual
            max_hp: HP máximo
            
        Returns:
            Porcentagem de HP (0.0 a 1.0)
        """
        if max_hp == 0:
            return 0.0
        return current_hp / max_hp
    
    def should_heal(self, current_hp: int, max_hp: int, threshold: float = 0.3) -> bool:
        """
        Determina se deve ativar o heal baseado no HP.
        
        Args:
            current_hp: HP atual
            max_hp: HP máximo
            threshold: Limite de HP para ativar heal (padrão: 30%)
            
        Returns:
            True se deve curar, False caso contrário
        """
        hp_percentage = self.calculate_hp_percentage(current_hp, max_hp)
        return hp_percentage <= threshold
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get OCR cache statistics."""
        if self.unified_cache_active and self.unified_cache:
            stats = self.unified_cache.get_cache_stats('ocr')
            
            # Add OCR-specific information
            stability_info = self.unified_cache.get_ocr_stability_info('current_hp')
            stats['ocr_specific'] = {
                'current_hp_stable': stability_info.get('is_stable', False),
                'stability_count': stability_info.get('stability_count', 0),
                'optimized_configs': len(self.ocr_configs),
                'unified_cache_active': True
            }
            
            return stats
        else:
            # Legacy stats
            return {
                'type': 'legacy',
                'current_hp': self._last_valid_hp,
                'stable_reads_count': self._stable_reads_count,
                'cache_timeout': self._cache_timeout,
                'total_configs': len(self.ocr_configs),
                'unified_cache_active': False
            }
    
    def get_stability_info(self) -> Dict[str, Any]:
        """Get detailed stability information."""
        if self.unified_cache_active and self.unified_cache:
            return self.unified_cache.get_ocr_stability_info('current_hp')
        else:
            import time
            return {
                'value': self._last_valid_hp,
                'stability_count': self._stable_reads_count,
                'is_stable': self._stable_reads_count >= 2,
                'age': time.time() - self._last_read_time if self._last_read_time > 0 else 0,
                'cache_type': 'legacy',
                'expires_in': max(0, self._cache_timeout - (time.time() - self._last_read_time)) if self._last_read_time > 0 else 0
            }
    
    def _apply_ocr_fallback_methods(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """
        Aplica métodos de fallback OCR quando métodos principais falham.
        
        Args:
            image: Imagem original para análise
            
        Returns:
            Tupla (HP atual, HP máximo) ou None se falhar
        """
        try:
            self.logger.info("Iniciando métodos de fallback OCR...")
            
            # Configurações de fallback mais agressivas
            fallback_configs = self._get_backup_tesseract_configs()
            
            # Métodos de processamento alternativos
            fallback_processing = [
                ('extreme_contrast', self._extreme_contrast_processing),
                ('edge_enhancement', self._edge_enhancement_processing),
                ('morphological', self._morphological_processing),
                ('bilateral_filter', self._bilateral_filter_processing),
                ('adaptive_threshold', self._adaptive_threshold_processing)
            ]
            
            all_fallback_results = []
            
            # Tentar cada método de processamento com cada configuração
            for method_name, processing_func in fallback_processing:
                try:
                    self.logger.debug(f"Tentando processamento fallback: {method_name}")
                    processed_image = processing_func(image)
                    
                    # Tentar cada configuração OCR
                    for config in fallback_configs:
                        try:
                            text = pytesseract.image_to_string(processed_image, config=config)
                            hp_values = self.extract_hp_values(text.strip())
                            
                            if hp_values and self._validate_hp_values(hp_values[0], hp_values[1]):
                                all_fallback_results.append(hp_values)
                                self.logger.debug(f"Resultado fallback válido ({method_name}): {hp_values}")
                                
                        except Exception as e:
                            self.logger.debug(f"Erro fallback config {config}: {e}")
                            continue
                            
                except Exception as e:
                    self.logger.debug(f"Erro processamento fallback {method_name}: {e}")
                    continue
            
            # Se encontrou resultados, retornar o mais consistente
            if all_fallback_results:
                best_result = self._find_most_consistent_result(all_fallback_results)
                if best_result:
                    self.logger.info(f"Fallback OCR sucesso: {best_result}")
                    return best_result
            
            self.logger.debug("Nenhum método de fallback OCR teve sucesso")
            return None
            
        except Exception as e:
            self.logger.error(f"Erro nos métodos de fallback OCR: {e}")
            return None
    
    def _get_backup_tesseract_configs(self) -> List[str]:
        """Retorna configurações de backup do Tesseract para casos difíceis."""
        return [
            '--psm 6 -c tessedit_char_whitelist=0123456789/ -c load_system_dawg=false',
            '--psm 7 -c tesseract_char_whitelist=0123456789/ -c load_freq_dawg=false',
            '--psm 8 -c tessedit_char_whitelist=0123456789/ -c load_unambig_dawg=false',
            '--psm 13 -c tessedit_char_whitelist=0123456789/',
            '--psm 6 -c tessedit_char_whitelist=0123456789',
            '--psm 10 -c tessedit_char_whitelist=0123456789/',  # Caracter único
            '--psm 6 --oem 3',  # OEM 3 (LSTM + legacy)
            '--psm 8 --oem 1',  # OEM 1 (legacy only)
            '--psm 6 -l eng+por',  # Multi-idioma
        ]
    
    def _extreme_contrast_processing(self, image: np.ndarray) -> np.ndarray:
        """Processamento com contraste extremo."""
        try:
            # Converter para escala de cinza
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Aplicar contraste extremo
            enhanced = cv2.convertScaleAbs(gray, alpha=3.0, beta=-100)
            
            # Threshold binário agressivo
            _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return thresh
            
        except Exception as e:
            self.logger.debug(f"Erro no processamento extremo: {e}")
            return image
    
    def _edge_enhancement_processing(self, image: np.ndarray) -> np.ndarray:
        """Processamento com realce de bordas."""
        try:
            # Converter para escala de cinza
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Aplicar filtro de aguçamento
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(gray, -1, kernel)
            
            # Threshold adaptivo
            thresh = cv2.adaptiveThreshold(
                sharpened, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            
            return thresh
            
        except Exception as e:
            self.logger.debug(f"Erro no realce de bordas: {e}")
            return image
    
    def _morphological_processing(self, image: np.ndarray) -> np.ndarray:
        """Processamento morfológico para limpeza."""
        try:
            # Converter para escala de cinza
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Threshold inicial
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Operações morfológicas para limpeza
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            
            # Fechamento para conectar caracteres
            closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Abertura para remover ruído
            opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel)
            
            return opened
            
        except Exception as e:
            self.logger.debug(f"Erro no processamento morfológico: {e}")
            return image
    
    def _bilateral_filter_processing(self, image: np.ndarray) -> np.ndarray:
        """Processamento com filtro bilateral para redução de ruído."""
        try:
            # Converter para escala de cinza
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Aplicar filtro bilateral
            filtered = cv2.bilateralFilter(gray, 9, 75, 75)
            
            # Threshold com Otsu
            _, thresh = cv2.threshold(filtered, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            return thresh
            
        except Exception as e:
            self.logger.debug(f"Erro no filtro bilateral: {e}")
            return image
    
    def _adaptive_threshold_processing(self, image: np.ndarray) -> np.ndarray:
        """Processamento com threshold adaptativo."""
        try:
            # Converter para escala de cinza
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()
            
            # Aplicar blur Gaussiano
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Threshold adaptativo com múltiplos parâmetros
            thresh1 = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 5
            )
            
            thresh2 = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 5
            )
            
            # Combinar resultados
            combined = cv2.bitwise_and(thresh1, thresh2)
            
            return combined
            
        except Exception as e:
            self.logger.debug(f"Erro no threshold adaptativo: {e}")
            return image
    
    def _emergency_hp_detection(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """
        Detecção de emergência usando análise visual quando OCR falha.
        
        Args:
            image: Imagem da região HP
            
        Returns:
            Estimativa de HP baseada em análise visual ou None
        """
        try:
            self.logger.info("Iniciando detecção de emergência (visual)...")
            
            # Tentar detecção baseada em barra de HP
            hp_bar_result = self._analyze_hp_bar_visual(image)
            if hp_bar_result:
                return hp_bar_result
            
            # Tentar detecção baseada em cores
            color_result = self._analyze_hp_colors(image)
            if color_result:
                return color_result
            
            # Tentar usar template matching para números
            template_result = self._template_match_numbers(image)
            if template_result:
                return template_result
            
            self.logger.debug("Detecção de emergência falhou")
            return None
            
        except Exception as e:
            self.logger.error(f"Erro na detecção de emergência: {e}")
            return None
    
    def _analyze_hp_bar_visual(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """Analisa visualmente a barra de HP para estimar valores."""
        try:
            # Se temos valores anteriores válidos, usar como base
            if self._last_valid_hp:
                last_current, last_max = self._last_valid_hp
                
                # Análise simples: se a imagem tem mais pixels vermelhos vs verdes
                # pode indicar HP baixo vs alto
                if len(image.shape) == 3:
                    # Análise de cores para estimar porcentagem
                    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
                    
                    # Detectar vermelho (HP baixo)
                    red_mask1 = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([10, 255, 255]))
                    red_mask2 = cv2.inRange(hsv, np.array([170, 50, 50]), np.array([180, 255, 255]))
                    red_mask = cv2.bitwise_or(red_mask1, red_mask2)
                    
                    # Detectar verde (HP alto)
                    green_mask = cv2.inRange(hsv, np.array([40, 50, 50]), np.array([80, 255, 255]))
                    
                    red_pixels = cv2.countNonZero(red_mask)
                    green_pixels = cv2.countNonZero(green_mask)
                    
                    if red_pixels > green_pixels:
                        # Mais vermelho = HP baixo, estimar 20-40%
                        estimated_current = int(last_max * 0.3)
                        return (estimated_current, last_max)
                    elif green_pixels > red_pixels:
                        # Mais verde = HP alto, estimar 70-90%
                        estimated_current = int(last_max * 0.8)
                        return (estimated_current, last_max)
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Erro na análise visual da barra HP: {e}")
            return None
    
    def _analyze_hp_colors(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """Analisa cores da imagem para inferir HP."""
        try:
            # Implementação básica baseada em análise de cores dominantes
            if len(image.shape) == 3 and self._last_valid_hp:
                _, last_max = self._last_valid_hp
                
                # Converter para HSV
                hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
                
                # Calcular histograma de cores
                hist = cv2.calcHist([hsv], [0], None, [180], [0, 180])
                
                # Encontrar cor dominante
                dominant_hue = np.argmax(hist)
                
                # Mapear cor para estimativa de HP
                if 0 <= dominant_hue <= 20 or 160 <= dominant_hue <= 180:  # Vermelho
                    estimated_current = int(last_max * 0.25)  # HP baixo
                elif 40 <= dominant_hue <= 80:  # Verde
                    estimated_current = int(last_max * 0.85)  # HP alto
                elif 20 <= dominant_hue <= 40:  # Amarelo
                    estimated_current = int(last_max * 0.55)  # HP médio
                else:
                    return None
                
                return (estimated_current, last_max)
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Erro na análise de cores: {e}")
            return None
    
    def _template_match_numbers(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """Tenta usar template matching para detectar números."""
        try:
            # Esta seria uma implementação mais complexa que requereria
            # templates de números salvos. Por agora, retorna None.
            self.logger.debug("Template matching não implementado")
            return None
            
        except Exception as e:
            self.logger.debug(f"Erro no template matching: {e}")
            return None
    
    def _recover_from_ocr_failure(self, image: np.ndarray) -> Optional[Tuple[int, int]]:
        """
        Recuperação em caso de falha crítica do OCR.
        
        Args:
            image: Imagem original
            
        Returns:
            Valor recuperado ou None
        """
        try:
            self.logger.info("Iniciando recuperação de falha crítica...")
            
            # 1. Tentar usar cache estendido (valores mais antigos)
            if self._last_valid_hp:
                import time
                current_time = time.time()
                age = current_time - self._last_read_time
                
                # Se o cache não é muito antigo (até 30 segundos), usar
                if age < 30.0:
                    self.logger.info(f"Usando cache estendido (idade: {age:.1f}s)")
                    return self._last_valid_hp
            
            # 2. Tentar estimativa baseada em padrões históricos
            historical_estimate = self._estimate_from_history()
            if historical_estimate:
                return historical_estimate
            
            # 3. Usar valores padrão seguros para evitar sistema travado
            default_hp = self._get_safe_default_hp()
            if default_hp:
                self.logger.warning(f"Usando HP padrão seguro: {default_hp}")
                return default_hp
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro na recuperação crítica: {e}")
            return None
    
    def _estimate_from_history(self) -> Optional[Tuple[int, int]]:
        """Estima HP baseado em histórico de leituras."""
        # Implementação futura poderia analisar tendências históricas
        # Por agora, retorna None
        return None
    
    def _get_safe_default_hp(self) -> Optional[Tuple[int, int]]:
        """Retorna valores de HP seguros para evitar travamento do sistema."""
        # Valores conservadores que não ativem heal desnecessário
        # nem deixem o sistema em estado indefinido
        return (1000, 1000)  # 100% HP para ser conservador