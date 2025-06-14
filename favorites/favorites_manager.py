"""
Gerenciador de favoritos para o PokeTibia Bot.
Permite adicionar, remover e executar caminhos favoritos com hotkeys rápidas.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class FavoritesManager:
    """Gerencia os caminhos favoritos do bot."""
    
    def __init__(self, favorites_file: str = "favorites/favorites.json"):
        self.favorites_file = favorites_file
        self.favorites: List[Dict] = []
        self.usage_stats: Dict[str, int] = {}
        self.load_favorites()
    
    def load_favorites(self) -> None:
        """Carrega os favoritos do arquivo JSON."""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.favorites = data.get('favorites', [])
                    self.usage_stats = data.get('usage_stats', {})
                logger.info(f"Carregados {len(self.favorites)} favoritos")
            except Exception as e:
                logger.error(f"Erro ao carregar favoritos: {e}")
                self.favorites = []
                self.usage_stats = {}
        else:
            self.save_favorites()
    
    def save_favorites(self) -> None:
        """Salva os favoritos no arquivo JSON."""
        try:
            os.makedirs(os.path.dirname(self.favorites_file), exist_ok=True)
            data = {
                'favorites': self.favorites,
                'usage_stats': self.usage_stats,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.favorites_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            logger.info("Favoritos salvos com sucesso")
        except Exception as e:
            logger.error(f"Erro ao salvar favoritos: {e}")
    
    def add_favorite(self, path: str, alias: Optional[str] = None, 
                    hotkey: Optional[str] = None) -> Tuple[bool, str]:
        """
        Adiciona um caminho aos favoritos.
        
        Args:
            path: Nome do arquivo de caminho (ex: 'hause.json')
            alias: Apelido opcional para o favorito
            hotkey: Tecla de atalho (1-9) opcional
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        # Verifica se o caminho existe
        full_path = os.path.join('paths', path)
        if not os.path.exists(full_path):
            return False, f"Caminho não encontrado: {path}"
        
        # Verifica se já é favorito
        for fav in self.favorites:
            if fav['path'] == path:
                return False, f"'{path}' já está nos favoritos"
        
        # Verifica hotkey
        if hotkey:
            if not hotkey.isdigit() or int(hotkey) < 1 or int(hotkey) > 9:
                return False, "Hotkey deve ser um número entre 1 e 9"
            
            # Verifica se hotkey já está em uso
            for fav in self.favorites:
                if fav.get('hotkey') == hotkey:
                    return False, f"Hotkey {hotkey} já está em uso por '{fav['alias'] or fav['path']}'"
        
        # Adiciona o favorito
        favorite = {
            'path': path,
            'alias': alias or os.path.splitext(path)[0],
            'hotkey': hotkey,
            'added_at': datetime.now().isoformat()
        }
        
        self.favorites.append(favorite)
        self.save_favorites()
        
        msg = f"'{path}' adicionado aos favoritos"
        if hotkey:
            msg += f" com hotkey {hotkey}"
        return True, msg
    
    def remove_favorite(self, identifier: str) -> Tuple[bool, str]:
        """
        Remove um favorito por path, alias ou hotkey.
        
        Args:
            identifier: Path, alias ou hotkey do favorito
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        for i, fav in enumerate(self.favorites):
            if (fav['path'] == identifier or 
                fav.get('alias') == identifier or 
                fav.get('hotkey') == identifier):
                removed = self.favorites.pop(i)
                self.save_favorites()
                return True, f"Favorito '{removed['alias']}' removido"
        
        return False, f"Favorito '{identifier}' não encontrado"
    
    def get_favorite_by_hotkey(self, hotkey: str) -> Optional[Dict]:
        """Retorna o favorito associado a uma hotkey."""
        for fav in self.favorites:
            if fav.get('hotkey') == hotkey:
                return fav
        return None
    
    def get_favorite_by_identifier(self, identifier: str) -> Optional[Dict]:
        """Retorna o favorito por path, alias ou hotkey."""
        for fav in self.favorites:
            if (fav['path'] == identifier or 
                fav.get('alias') == identifier or 
                fav.get('hotkey') == identifier):
                return fav
        return None
    
    def list_favorites(self, sort_by: str = 'usage') -> List[Dict]:
        """
        Lista todos os favoritos.
        
        Args:
            sort_by: Critério de ordenação ('usage', 'name', 'date')
        
        Returns:
            Lista de favoritos ordenada
        """
        favorites_copy = self.favorites.copy()
        
        if sort_by == 'usage':
            # Ordena por uso (mais usado primeiro)
            favorites_copy.sort(
                key=lambda x: self.usage_stats.get(x['path'], 0), 
                reverse=True
            )
        elif sort_by == 'name':
            # Ordena por nome/alias
            favorites_copy.sort(key=lambda x: x['alias'].lower())
        elif sort_by == 'date':
            # Ordena por data de adição (mais recente primeiro)
            favorites_copy.sort(
                key=lambda x: x.get('added_at', ''), 
                reverse=True
            )
        
        return favorites_copy
    
    def increment_usage(self, path: str) -> None:
        """Incrementa o contador de uso de um favorito."""
        self.usage_stats[path] = self.usage_stats.get(path, 0) + 1
        self.save_favorites()
    
    def update_hotkey(self, identifier: str, new_hotkey: Optional[str]) -> Tuple[bool, str]:
        """
        Atualiza a hotkey de um favorito.
        
        Args:
            identifier: Path, alias ou hotkey atual
            new_hotkey: Nova hotkey (1-9) ou None para remover
        
        Returns:
            Tupla (sucesso, mensagem)
        """
        # Encontra o favorito
        favorite = None
        for fav in self.favorites:
            if (fav['path'] == identifier or 
                fav.get('alias') == identifier or 
                fav.get('hotkey') == identifier):
                favorite = fav
                break
        
        if not favorite:
            return False, f"Favorito '{identifier}' não encontrado"
        
        # Valida nova hotkey
        if new_hotkey:
            if not new_hotkey.isdigit() or int(new_hotkey) < 1 or int(new_hotkey) > 9:
                return False, "Hotkey deve ser um número entre 1 e 9"
            
            # Verifica se já está em uso
            for fav in self.favorites:
                if fav != favorite and fav.get('hotkey') == new_hotkey:
                    return False, f"Hotkey {new_hotkey} já está em uso"
        
        # Atualiza
        old_hotkey = favorite.get('hotkey')
        favorite['hotkey'] = new_hotkey
        self.save_favorites()
        
        if new_hotkey:
            return True, f"Hotkey atualizada de {old_hotkey or 'nenhuma'} para {new_hotkey}"
        else:
            return True, f"Hotkey {old_hotkey} removida"
    
    def get_available_hotkeys(self) -> List[str]:
        """Retorna lista de hotkeys disponíveis (1-9)."""
        used_hotkeys = {fav.get('hotkey') for fav in self.favorites if fav.get('hotkey')}
        all_hotkeys = [str(i) for i in range(1, 10)]
        return [hk for hk in all_hotkeys if hk not in used_hotkeys]