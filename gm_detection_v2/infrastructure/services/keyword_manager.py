"""
Gerenciador de Palavras-chave para Detecção de Chat
==================================================

Serviço para gerenciar palavras-chave personalizadas de detecção de GM.
"""

import json
import logging
import os
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class KeywordConfig:
    """Configuração de uma palavra-chave."""
    keyword: str
    category: str
    confidence: float
    enabled: bool = True
    case_sensitive: bool = False
    match_whole_word: bool = True
    description: str = ""
    added_date: str = ""
    last_triggered: Optional[str] = None
    trigger_count: int = 0


class KeywordManager:
    """Gerenciador de palavras-chave para detecção de chat."""
    
    def __init__(self, config_file: str = "config/gm_detection.json"):
        self.config_file = config_file
        self.logger = logging.getLogger(f"{__name__}.KeywordManager")
        
        # Categorias de palavras-chave
        self.categories = {
            "gm_commands": "Comandos de GM",
            "gm_keywords": "Palavras-chave de GM", 
            "bot_questions": "Perguntas sobre bot",
            "suspicious_activity": "Atividade suspeita",
            "admin_actions": "Ações administrativas",
            "custom": "Personalizado"
        }
        
        # Palavras-chave padrão
        self.default_keywords = self._get_default_keywords()
        
        # Keywords ativas (carregadas do arquivo)
        self.keywords: Dict[str, KeywordConfig] = {}
        
        # Cache para performance
        self._keyword_cache: Dict[str, List[KeywordConfig]] = {}
        self._cache_dirty = True
        
        # Carregar configuração
        self.load_keywords()
    
    def _get_default_keywords(self) -> List[KeywordConfig]:
        """Retorna palavras-chave padrão do sistema."""
        defaults = [
            # Comandos de GM
            KeywordConfig("!goto", "gm_commands", 0.95, True, False, True, "Comando de teleporte"),
            KeywordConfig("/teleport", "gm_commands", 0.95, True, False, True, "Comando de teleporte"),
            KeywordConfig("/tp", "gm_commands", 0.90, True, False, True, "Comando de teleporte curto"),
            KeywordConfig("/kick", "gm_commands", 0.90, True, False, True, "Comando de expulsão"),
            KeywordConfig("/ban", "gm_commands", 0.95, True, False, True, "Comando de banimento"),
            KeywordConfig("/mute", "gm_commands", 0.85, True, False, True, "Comando de silenciar"),
            KeywordConfig("/invisible", "gm_commands", 0.90, True, False, True, "Comando de invisibilidade"),
            KeywordConfig("/god", "gm_commands", 0.85, True, False, True, "Modo divindade"),
            KeywordConfig("/vanish", "gm_commands", 0.90, True, False, True, "Comando de sumir"),
            
            # Palavras-chave de GM
            KeywordConfig("gamemaster", "gm_keywords", 0.95, True, False, False, "Gamemaster"),
            KeywordConfig("gm online", "gm_keywords", 0.90, True, False, False, "GM online"),
            KeywordConfig("staff", "gm_keywords", 0.70, True, False, False, "Equipe administrativa"),
            KeywordConfig("moderador", "gm_keywords", 0.80, True, False, False, "Moderador"),
            KeywordConfig("administrador", "gm_keywords", 0.85, True, False, False, "Administrador"),
            
            # Perguntas sobre bot
            KeywordConfig("você é bot", "bot_questions", 0.85, True, False, False, "Pergunta direta sobre bot"),
            KeywordConfig("está botando", "bot_questions", 0.80, True, False, False, "Pergunta sobre uso de bot"),
            KeywordConfig("usando macro", "bot_questions", 0.80, True, False, False, "Pergunta sobre macro"),
            KeywordConfig("bot?", "bot_questions", 0.75, True, False, False, "Pergunta simples sobre bot"),
            KeywordConfig("responde aí", "bot_questions", 0.70, True, False, False, "Teste de responsividade"),
            KeywordConfig("está aí", "bot_questions", 0.65, True, False, False, "Teste de presença"),
            KeywordConfig("ta botando", "bot_questions", 0.75, True, False, False, "Pergunta informal sobre bot"),
            
            # Atividade suspeita
            KeywordConfig("reportar", "suspicious_activity", 0.70, True, False, False, "Menciona reportar"),
            KeywordConfig("denunciar", "suspicious_activity", 0.70, True, False, False, "Menciona denunciar"),
            KeywordConfig("ilegal", "suspicious_activity", 0.65, True, False, False, "Atividade ilegal"),
            KeywordConfig("contra regras", "suspicious_activity", 0.70, True, False, False, "Violação de regras"),
            
            # Ações administrativas
            KeywordConfig("investigação", "admin_actions", 0.75, True, False, False, "Investigação em andamento"),
            KeywordConfig("verificação", "admin_actions", 0.70, True, False, False, "Verificação administrativa"),
            KeywordConfig("auditoria", "admin_actions", 0.80, True, False, False, "Auditoria do sistema")
        ]
        
        # Adicionar data de criação
        current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for keyword in defaults:
            keyword.added_date = current_date
        
        return defaults
    
    def load_keywords(self) -> bool:
        """Carrega palavras-chave do arquivo de configuração."""
        try:
            # Verificar se arquivo existe
            if not os.path.exists(self.config_file):
                self.logger.info(f"Config file {self.config_file} not found, creating with defaults")
                self._create_default_config()
                return True
            
            # Carregar arquivo
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Extrair keywords da configuração
            keywords_data = config.get('chat_detector', {}).get('keywords', [])
            
            # Converter para objetos KeywordConfig
            self.keywords.clear()
            for kw_data in keywords_data:
                try:
                    keyword_config = KeywordConfig(**kw_data)
                    self.keywords[keyword_config.keyword.lower()] = keyword_config
                except Exception as e:
                    self.logger.warning(f"Error loading keyword {kw_data.get('keyword', 'unknown')}: {e}")
            
            # Se não há keywords, usar padrões
            if not self.keywords:
                self.logger.info("No keywords found, loading defaults")
                self._load_default_keywords()
            
            self._cache_dirty = True
            self.logger.info(f"Loaded {len(self.keywords)} keywords from {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading keywords: {e}")
            self.logger.info("Loading default keywords as fallback")
            self._load_default_keywords()
            return False
    
    def save_keywords(self) -> bool:
        """Salva palavras-chave no arquivo de configuração."""
        try:
            # Carregar configuração existente ou criar nova
            config = {}
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            # Preparar dados das keywords
            keywords_data = [asdict(kw) for kw in self.keywords.values()]
            
            # Atualizar configuração
            if 'chat_detector' not in config:
                config['chat_detector'] = {}
            config['chat_detector']['keywords'] = keywords_data
            
            # Criar diretório se necessário
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            # Salvar arquivo
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved {len(self.keywords)} keywords to {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving keywords: {e}")
            return False
    
    def _create_default_config(self) -> None:
        """Cria arquivo de configuração padrão."""
        self._load_default_keywords()
        self.save_keywords()
    
    def _load_default_keywords(self) -> None:
        """Carrega palavras-chave padrão."""
        self.keywords.clear()
        for keyword in self.default_keywords:
            self.keywords[keyword.keyword.lower()] = keyword
        self._cache_dirty = True
    
    def add_keyword(self, keyword: str, category: str, confidence: float = 0.75,
                   case_sensitive: bool = False, match_whole_word: bool = True,
                   description: str = "") -> bool:
        """
        Adiciona nova palavra-chave.
        
        Args:
            keyword: A palavra-chave a ser adicionada
            category: Categoria da palavra-chave
            confidence: Nível de confiança (0.0 a 1.0)
            case_sensitive: Se deve considerar maiúsculas/minúsculas
            match_whole_word: Se deve corresponder palavra completa
            description: Descrição da palavra-chave
        
        Returns:
            True se adicionada com sucesso
        """
        try:
            # Validar parâmetros
            if not keyword or not keyword.strip():
                return False
            
            keyword = keyword.strip()
            key = keyword.lower()
            
            if key in self.keywords:
                return False  # Já existe
            
            if category not in self.categories:
                category = "custom"
            
            confidence = max(0.0, min(1.0, confidence))
            
            # Criar configuração
            config = KeywordConfig(
                keyword=keyword,
                category=category,
                confidence=confidence,
                enabled=True,
                case_sensitive=case_sensitive,
                match_whole_word=match_whole_word,
                description=description,
                added_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                trigger_count=0
            )
            
            # Adicionar
            self.keywords[key] = config
            self._cache_dirty = True
            
            self.logger.info(f"Added keyword: {keyword} (category: {category})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding keyword '{keyword}': {e}")
            return False
    
    def remove_keyword(self, keyword: str) -> bool:
        """Remove uma palavra-chave."""
        try:
            key = keyword.lower()
            if key in self.keywords:
                removed = self.keywords.pop(key)
                self._cache_dirty = True
                self.logger.info(f"Removed keyword: {removed.keyword}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error removing keyword '{keyword}': {e}")
            return False
    
    def update_keyword(self, keyword: str, **updates) -> bool:
        """Atualiza configuração de uma palavra-chave."""
        try:
            key = keyword.lower()
            if key not in self.keywords:
                return False
            
            config = self.keywords[key]
            
            # Aplicar atualizações
            for field, value in updates.items():
                if hasattr(config, field):
                    setattr(config, field, value)
            
            self._cache_dirty = True
            self.logger.info(f"Updated keyword: {keyword}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating keyword '{keyword}': {e}")
            return False
    
    def toggle_keyword(self, keyword: str) -> bool:
        """Liga/desliga uma palavra-chave."""
        try:
            key = keyword.lower()
            if key in self.keywords:
                config = self.keywords[key]
                config.enabled = not config.enabled
                self._cache_dirty = True
                status = "enabled" if config.enabled else "disabled"
                self.logger.info(f"Keyword {config.keyword} {status}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error toggling keyword '{keyword}': {e}")
            return False
    
    def get_keywords_by_category(self, category: str) -> List[KeywordConfig]:
        """Retorna palavras-chave por categoria."""
        return [kw for kw in self.keywords.values() if kw.category == category and kw.enabled]
    
    def get_all_keywords(self) -> List[KeywordConfig]:
        """Retorna todas as palavras-chave."""
        return list(self.keywords.values())
    
    def get_enabled_keywords(self) -> List[KeywordConfig]:
        """Retorna apenas palavras-chave ativas."""
        return [kw for kw in self.keywords.values() if kw.enabled]
    
    def search_keywords(self, query: str) -> List[KeywordConfig]:
        """Busca palavras-chave que contenham o termo."""
        query_lower = query.lower()
        return [
            kw for kw in self.keywords.values()
            if query_lower in kw.keyword.lower() or query_lower in kw.description.lower()
        ]
    
    def check_text_for_keywords(self, text: str) -> Dict[str, Any]:
        """
        Verifica texto contra todas as palavras-chave ativas.
        
        Returns:
            Dict com matches encontrados e análise
        """
        if self._cache_dirty:
            self._rebuild_cache()
        
        matches = []
        text_lower = text.lower()
        
        for keyword_config in self.get_enabled_keywords():
            # Preparar texto de busca
            search_text = text if keyword_config.case_sensitive else text_lower
            search_keyword = keyword_config.keyword if keyword_config.case_sensitive else keyword_config.keyword.lower()
            
            # Verificar match
            found = False
            if keyword_config.match_whole_word:
                # Match palavra completa
                import re
                pattern = r'\b' + re.escape(search_keyword) + r'\b'
                found = bool(re.search(pattern, search_text))
            else:
                # Match substring
                found = search_keyword in search_text
            
            if found:
                # Registrar trigger
                keyword_config.trigger_count += 1
                keyword_config.last_triggered = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                matches.append({
                    'keyword': keyword_config.keyword,
                    'category': keyword_config.category,
                    'confidence': keyword_config.confidence,
                    'description': keyword_config.description
                })
        
        # Calcular confiança geral
        if matches:
            max_confidence = max(m['confidence'] for m in matches)
            avg_confidence = sum(m['confidence'] for m in matches) / len(matches)
        else:
            max_confidence = avg_confidence = 0.0
        
        return {
            'matches': matches,
            'total_matches': len(matches),
            'max_confidence': max_confidence,
            'avg_confidence': avg_confidence,
            'categories': list(set(m['category'] for m in matches))
        }
    
    def _rebuild_cache(self) -> None:
        """Reconstrói cache de palavras-chave por categoria."""
        self._keyword_cache.clear()
        for category in self.categories:
            self._keyword_cache[category] = self.get_keywords_by_category(category)
        self._cache_dirty = False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas das palavras-chave."""
        all_keywords = self.get_all_keywords()
        enabled_keywords = self.get_enabled_keywords()
        
        stats = {
            'total_keywords': len(all_keywords),
            'enabled_keywords': len(enabled_keywords),
            'disabled_keywords': len(all_keywords) - len(enabled_keywords),
            'by_category': {},
            'most_triggered': [],
            'recently_added': []
        }
        
        # Estatísticas por categoria
        for category in self.categories:
            category_keywords = [kw for kw in all_keywords if kw.category == category]
            enabled_count = len([kw for kw in category_keywords if kw.enabled])
            
            stats['by_category'][category] = {
                'total': len(category_keywords),
                'enabled': enabled_count,
                'disabled': len(category_keywords) - enabled_count
            }
        
        # Mais triggeradas
        triggered = sorted(all_keywords, key=lambda x: x.trigger_count, reverse=True)
        stats['most_triggered'] = [
            {'keyword': kw.keyword, 'count': kw.trigger_count, 'last_triggered': kw.last_triggered}
            for kw in triggered[:5] if kw.trigger_count > 0
        ]
        
        # Adicionadas recentemente
        recent = sorted(all_keywords, key=lambda x: x.added_date, reverse=True)
        stats['recently_added'] = [
            {'keyword': kw.keyword, 'added_date': kw.added_date, 'category': kw.category}
            for kw in recent[:5]
        ]
        
        return stats
    
    def reset_statistics(self) -> None:
        """Reseta estatísticas de trigger."""
        for keyword_config in self.keywords.values():
            keyword_config.trigger_count = 0
            keyword_config.last_triggered = None
        self.logger.info("Reset all keyword statistics")
    
    def export_keywords(self, file_path: str) -> bool:
        """Exporta palavras-chave para arquivo JSON."""
        try:
            data = {
                'export_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'keywords': [asdict(kw) for kw in self.keywords.values()],
                'categories': self.categories
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Exported {len(self.keywords)} keywords to {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting keywords: {e}")
            return False
    
    def import_keywords(self, file_path: str, merge: bool = True) -> bool:
        """Importa palavras-chave de arquivo JSON."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            imported_keywords = data.get('keywords', [])
            
            if not merge:
                self.keywords.clear()
            
            imported_count = 0
            for kw_data in imported_keywords:
                try:
                    keyword_config = KeywordConfig(**kw_data)
                    key = keyword_config.keyword.lower()
                    
                    # Se não merge, ou se não existe, adicionar
                    if not merge or key not in self.keywords:
                        self.keywords[key] = keyword_config
                        imported_count += 1
                        
                except Exception as e:
                    self.logger.warning(f"Error importing keyword {kw_data.get('keyword', 'unknown')}: {e}")
            
            self._cache_dirty = True
            self.logger.info(f"Imported {imported_count} keywords from {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error importing keywords: {e}")
            return False