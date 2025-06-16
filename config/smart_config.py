#!/usr/bin/env python3
"""
Sistema de Configuração Inteligente - PokeTibia Bot v4.0

Características:
- Validação automática de configurações
- Valores padrão inteligentes 
- Detecção de configurações obsoletas
- Backup automático
- Sugestões de otimização
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Tuple

class SmartConfig:
    """Gerenciador inteligente de configurações."""
    
    def __init__(self, config_path: str = "config/config.json"):
        self.config_path = Path(config_path)
        self.config = {}
        self.validation_errors = []
        self.suggestions = []
        
    def load_config(self) -> Dict[str, Any]:
        """Carrega configuração com validação automática."""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self._get_default_config()
                self.save_config()
            
            self._validate_config()
            self._check_optimizations()
            
            return self.config
            
        except Exception as e:
            print(f"❌ Erro ao carregar config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Retorna configuração padrão otimizada."""
        return {
            "module_name": "PokeAlliance_dx.exe",
            "version": "4.0.1",
            "last_updated": datetime.now().isoformat(),
            
            # Configurações de gravação otimizadas
            "recording": {
                "record_interval": 0.08,  # Mais responsivo que 0.1
                "min_movement_distance": 1,
                "record_mouse": True,
                "min_mouse_interval": 0.25,  # Mais ágil que 0.3
                "mouse_click_delay": 0.15    # Mais rápido que 0.2
            },
            
            # Configurações de reprodução otimizadas
            "playback": {
                "playback_delay": 0.12,      # Balanceado
                "playback_timeout": 1.2,     # Mais ágil que 1.5
                "use_precise_timing": True,
                "retry_on_failure": True,
                "max_retries": 2,
                "adaptive_playback": True
            },
            
            # Sistema de escadas v4.0
            "stairs": {
                "cooldown_enabled": True,
                "stair_cooldown_seconds": 1.5,  # Otimizado
                "validate_floor_change": True,
                "max_validation_attempts": 3,
                "validation_delay": 0.4      # Mais rápido que 0.5
            },
            
            # Movimento otimizado
            "movement": {
                "movement_wait_time": 0.12,     # Mais ágil que 0.15
                "post_move_delay": 0.02,        # Mais rápido que 0.03
                "obstacle_reaction_time": 0.04, # Mais responsivo
                "max_retry_attempts": 3,
                "pathfinding_enabled": True,
                "precision_mode": "balanced"
            },
            
            # Hotkeys intuitivas
            "hotkeys": {
                "start_stop": "F8",
                "pause_resume": "F9", 
                "toggle_mouse": "F10",
                "turbo_mode": "F7"
            },
            
            # Logging otimizado
            "logging": {
                "level": "INFO",
                "max_file_size": 5242880,  # 5MB (menor que 10MB)
                "backup_count": 3,         # Menos backups
                "debug_mode": False
            },
            
            # Configurações de memória
            "memory": {
                "include_z": True,
                "pointer_chains": {
                    "x": {"base_offset": 17459164, "offsets": []},
                    "y": {"base_offset": 17459168, "offsets": []},
                    "z": {"base_offset": 17459172, "offsets": []}
                }
            },
            
            # Sistemas auxiliares
            "battle": {"enabled": False},
            "heal": {"enabled": False},
            "gm_detection": {"enabled": False}
        }
    
    def _validate_config(self) -> None:
        """Valida configuração e identifica problemas."""
        self.validation_errors = []
        
        # Verificar seções obrigatórias
        required_sections = ['recording', 'playback', 'stairs', 'movement', 'hotkeys']
        for section in required_sections:
            if section not in self.config:
                self.validation_errors.append(f"Seção obrigatória ausente: {section}")
        
        # Verificar valores específicos
        validations = [
            ('stairs.stair_cooldown_seconds', lambda x: 0.5 <= x <= 5.0, "Cooldown deve estar entre 0.5s e 5.0s"),
            ('movement.movement_wait_time', lambda x: 0.05 <= x <= 0.5, "Wait time deve estar entre 0.05s e 0.5s"),
            ('recording.record_interval', lambda x: 0.05 <= x <= 0.2, "Intervalo deve estar entre 0.05s e 0.2s"),
        ]
        
        for path, validator, message in validations:
            try:
                value = self._get_nested_value(path)
                if value is not None and not validator(value):
                    self.validation_errors.append(f"{path}: {message}")
            except:
                self.validation_errors.append(f"Valor inválido em {path}")
    
    def _check_optimizations(self) -> None:
        """Identifica oportunidades de otimização."""
        self.suggestions = []
        
        # Sugestões baseadas em valores
        optimizations = [
            ('stairs.stair_cooldown_seconds', 3.0, 1.5, "Reduzir cooldown de escada para melhor performance"),
            ('movement.movement_wait_time', 0.15, 0.12, "Movimento mais ágil"),
            ('recording.record_interval', 0.1, 0.08, "Gravação mais precisa"),
            ('playback.playback_timeout', 2.5, 1.2, "Timeout mais eficiente"),
        ]
        
        for path, old_value, new_value, description in optimizations:
            try:
                current = self._get_nested_value(path)
                if current == old_value:
                    self.suggestions.append({
                        'path': path,
                        'current': current,
                        'suggested': new_value,
                        'description': description
                    })
            except:
                pass
    
    def _get_nested_value(self, path: str) -> Any:
        """Obtém valor de configuração aninhada."""
        keys = path.split('.')
        value = self.config
        for key in keys:
            value = value[key]
        return value
    
    def _set_nested_value(self, path: str, value: Any) -> None:
        """Define valor de configuração aninhada."""
        keys = path.split('.')
        config = self.config
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        config[keys[-1]] = value
    
    def apply_optimizations(self, auto_apply: bool = False) -> int:
        """Aplica otimizações sugeridas."""
        applied = 0
        
        if not self.suggestions:
            return 0
        
        for suggestion in self.suggestions:
            if auto_apply:
                self._set_nested_value(suggestion['path'], suggestion['suggested'])
                applied += 1
            else:
                print(f"💡 {suggestion['description']}")
                print(f"   {suggestion['path']}: {suggestion['current']} → {suggestion['suggested']}")
                response = input("   Aplicar? (y/N): ").strip().lower()
                if response == 'y':
                    self._set_nested_value(suggestion['path'], suggestion['suggested'])
                    applied += 1
        
        if applied > 0:
            self.config['last_updated'] = datetime.now().isoformat()
            self.save_config()
        
        return applied
    
    def backup_config(self) -> str:
        """Cria backup da configuração atual."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"config/backups/config_{timestamp}.json"
        
        os.makedirs("config/backups", exist_ok=True)
        
        with open(backup_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        return backup_path
    
    def save_config(self) -> None:
        """Salva configuração com backup automático."""
        # Backup automático se arquivo existe
        if self.config_path.exists():
            self.backup_config()
        
        # Salvar nova configuração
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def print_status(self) -> None:
        """Exibe status da configuração."""
        print("⚙️ STATUS DA CONFIGURAÇÃO")
        print("=" * 40)
        
        if self.validation_errors:
            print("❌ ERROS ENCONTRADOS:")
            for error in self.validation_errors:
                print(f"   • {error}")
        else:
            print("✅ Configuração válida")
        
        if self.suggestions:
            print(f"\n💡 {len(self.suggestions)} OTIMIZAÇÕES DISPONÍVEIS")
            for suggestion in self.suggestions:
                print(f"   • {suggestion['description']}")
        else:
            print("\n✨ Configuração já otimizada")
        
        print(f"\n📊 Versão: {self.config.get('version', 'N/A')}")
        print(f"📅 Última atualização: {self.config.get('last_updated', 'N/A')}")

def main():
    """Função principal para uso standalone."""
    print("🚀 CONFIGURAÇÃO INTELIGENTE - PokeTibia Bot v4.0")
    print("=" * 55)
    
    smart_config = SmartConfig()
    smart_config.load_config()
    smart_config.print_status()
    
    if smart_config.suggestions:
        print("\n❓ Aplicar otimizações? (y/N): ", end="")
        if input().strip().lower() == 'y':
            applied = smart_config.apply_optimizations()
            print(f"\n✅ {applied} otimizações aplicadas!")
    
    print("\n🎉 Configuração otimizada!")

if __name__ == "__main__":
    main()