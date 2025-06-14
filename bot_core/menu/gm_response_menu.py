"""
GM Response Configuration Menu
=============================

Menu para configurar respostas do sistema de detecção de GM.
"""

import os
import sys
from typing import Dict, Any, Optional

from bot_core.menu.base_menu import BaseMenu
# Importação opcional para evitar problemas de dependência
try:
    from gm_detection_v2.infrastructure.services.advanced_response_service import AdvancedResponseService
    ADVANCED_RESPONSE_AVAILABLE = True
except ImportError:
    ADVANCED_RESPONSE_AVAILABLE = False
    AdvancedResponseService = None
from utils.ui_logger import info, success, error, warning, header, separator, menu_title
from utils.safe_input import SafeInput

def safe_input(prompt: str) -> str:
    """Wrapper para entrada segura."""
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        return ""


class GMResponseMenu(BaseMenu):
    """Menu de configuração de respostas para detecção de GM."""
    
    def __init__(self):
        super().__init__("CONFIGURAÇÃO DE RESPOSTAS GM")
        
        if not ADVANCED_RESPONSE_AVAILABLE:
            error("❌ Sistema de respostas GM não disponível")
            self.response_service = None
            self.current_config = self._get_default_config()
        else:
            try:
                self.response_service = AdvancedResponseService()
                self.current_config = self.response_service.get_config()
            except Exception as e:
                error(f"❌ Erro ao inicializar sistema de respostas: {e}")
                self.response_service = None
                self.current_config = self._get_default_config()
    
    def _setup_options(self):
        """Configura as opções do menu."""
        self.add_option('1', '📋 Ver Perfis de Resposta', self._configure_profiles)
        self.add_option('2', '⚡ Configurar Ações', self._configure_actions)
        self.add_option('3', '🧪 Testar Respostas', self._test_responses)
        self.add_option('4', '📊 Ver Estatísticas', self._show_statistics)
        self.add_option('5', '🔧 Configurações Avançadas', self._advanced_settings)
        self.add_option('6', '💾 Salvar Alterações', self._save_changes)
        self.add_option('7', '🔄 Ativar/Desativar Sistema', self._toggle_system)
        self.add_option('8', '🚨 Pausar/Resumir Bot Manualmente', self._manual_pause_resume)
        self.add_option('0', '🔙 Voltar', lambda: False)
    
    def _get_default_config(self):
        """Retorna configuração padrão quando o serviço não está disponível."""
        return {
            "enabled": False,
            "response_profiles": {
                "VISUAL": {"enabled": False, "priority": "high", "actions": []},
                "CHAT": {"enabled": False, "priority": "critical", "actions": []},
                "BEHAVIOR": {"enabled": False, "priority": "medium", "actions": []},
                "ITEM": {"enabled": False, "priority": "high", "actions": []}
            },
            "actions": {
                "pause_bot": {"enabled": False, "description": "Pausar bot automaticamente"},
                "screenshot": {"enabled": False, "description": "Capturar screenshot"},
                "alert_sound": {"enabled": False, "description": "Tocar som de alerta"},
                "stealth": {"enabled": False, "description": "Ativar modo stealth"}
            },
            "security": {
                "cooldown_seconds": 30,
                "max_responses_per_minute": 5,
                "auto_exit_on_critical": False
            }
        }
    
    def _show_header(self):
        """Mostra header customizado do menu."""
        # Status geral
        status = "✅ ATIVADO" if self.current_config["enabled"] else "❌ DESATIVADO"
        info(f"\n📊 Status do Sistema: {status}")
        
        # Estatísticas
        if self.response_service:
            try:
                stats = self.response_service.get_response_stats()
                info(f"📈 Respostas última hora: {stats['last_hour']}")
                info(f"🛑 Bot pausado: {'Sim' if stats['bot_paused'] else 'Não'}")
            except:
                info("📈 Sistema carregando...")
        else:
            warning("⚠️ Sistema de respostas não disponível")
        
        separator()
    
    def _configure_profiles(self) -> None:
        """Configura perfis de resposta por tipo de detecção."""
        while True:
            self._clear_screen()
            header("📋 PERFIS DE RESPOSTA")
            separator()
            
            # Listar perfis
            profiles = self.current_config["response_profiles"]
            for i, (prof_type, config) in enumerate(profiles.items(), 1):
                status = "✅" if config["enabled"] else "❌"
                priority = config.get("priority", "medium").upper()
                actions = ", ".join(config.get("actions", []))
                
                info(f"\n{i}. {status} {prof_type} [{priority}]")
                info(f"   📝 {config.get('description', 'Sem descrição')}")
                info(f"   ⚡ Ações: {actions}")
            
            separator()
            info("\nDigite o número do perfil para editar")
            info("0. ⬅️ Voltar")
            
            choice = safe_input("\n➤ Escolha: ")
            
            if choice == "0":
                break
            
            try:
                idx = int(choice) - 1
                profile_names = list(profiles.keys())
                if 0 <= idx < len(profile_names):
                    self._edit_profile(profile_names[idx])
                else:
                    error("❌ Perfil inválido!")
            except ValueError:
                error("❌ Digite um número válido!")
            
            self._pause()
    
    def _edit_profile(self, profile_type: str) -> None:
        """Edita um perfil específico."""
        profile = self.current_config["response_profiles"][profile_type]
        
        while True:
            self._clear_screen()
            header(f"✏️ EDITANDO PERFIL: {profile_type}")
            separator()
            
            info(f"Status: {'✅ Ativado' if profile['enabled'] else '❌ Desativado'}")
            info(f"Prioridade: {profile.get('priority', 'medium')}")
            info(f"Ações: {', '.join(profile.get('actions', []))}")
            separator()
            
            info("\n1. 🔄 Ativar/Desativar")
            info("2. 📊 Alterar Prioridade")
            info("3. ⚡ Configurar Ações")
            info("0. ⬅️ Voltar")
            
            choice = safe_input("\n➤ Escolha: ")
            
            if choice == "0":
                break
            elif choice == "1":
                profile["enabled"] = not profile["enabled"]
                status = "ativado" if profile["enabled"] else "desativado"
                success(f"✅ Perfil {profile_type} {status}!")
            elif choice == "2":
                self._set_priority(profile)
            elif choice == "3":
                self._configure_profile_actions(profile)
            
            self._pause()
    
    def _set_priority(self, profile: Dict[str, Any]) -> None:
        """Define prioridade do perfil."""
        info("\nPrioridades disponíveis:")
        info("1. 🔴 Critical")
        info("2. 🟠 High")
        info("3. 🟡 Medium")
        info("4. 🟢 Low")
        
        choice = safe_input("\n➤ Escolha a prioridade: ")
        
        priorities = {
            "1": "critical",
            "2": "high",
            "3": "medium",
            "4": "low"
        }
        
        if choice in priorities:
            profile["priority"] = priorities[choice]
            success(f"✅ Prioridade alterada para: {priorities[choice]}")
        else:
            error("❌ Prioridade inválida!")
    
    def _configure_profile_actions(self, profile: Dict[str, Any]) -> None:
        """Configura ações do perfil."""
        available_actions = list(self.current_config["actions"].keys())
        current_actions = profile.get("actions", [])
        
        info("\nAções disponíveis:")
        for i, action in enumerate(available_actions, 1):
            status = "✅" if action in current_actions else "❌"
            desc = self.current_config["actions"][action].get("description", "")
            info(f"{i}. {status} {action} - {desc}")
        
        info("\nDigite os números das ações (separados por vírgula)")
        info("Exemplo: 1,2,3")
        
        choice = safe_input("\n➤ Ações: ")
        
        try:
            indices = [int(x.strip()) - 1 for x in choice.split(",") if x.strip()]
            new_actions = [available_actions[i] for i in indices if 0 <= i < len(available_actions)]
            
            profile["actions"] = new_actions
            success(f"✅ Ações atualizadas: {', '.join(new_actions)}")
        except:
            error("❌ Entrada inválida!")
    
    def _configure_actions(self) -> None:
        """Configura ações individuais."""
        while True:
            self._clear_screen()
            header("⚡ CONFIGURAÇÃO DE AÇÕES")
            separator()
            
            # Listar ações
            actions = self.current_config["actions"]
            for i, (action_name, config) in enumerate(actions.items(), 1):
                status = "✅" if config["enabled"] else "❌"
                desc = config.get("description", "Sem descrição")
                info(f"\n{i}. {status} {action_name}")
                info(f"   📝 {desc}")
            
            separator()
            info("\nDigite o número da ação para configurar")
            info("0. ⬅️ Voltar")
            
            choice = safe_input("\n➤ Escolha: ")
            
            if choice == "0":
                break
            
            try:
                idx = int(choice) - 1
                action_names = list(actions.keys())
                if 0 <= idx < len(action_names):
                    self._edit_action(action_names[idx])
                else:
                    error("❌ Ação inválida!")
            except ValueError:
                error("❌ Digite um número válido!")
            
            self._pause()
    
    def _edit_action(self, action_name: str) -> None:
        """Edita configuração de uma ação."""
        action = self.current_config["actions"][action_name]
        
        while True:
            self._clear_screen()
            header(f"✏️ CONFIGURANDO: {action_name}")
            separator()
            
            info(f"Status: {'✅ Ativado' if action['enabled'] else '❌ Desativado'}")
            info(f"Descrição: {action.get('description', 'N/A')}")
            separator()
            
            # Configurações específicas por ação
            if action_name == "pause_bot":
                info(f"\nAuto-resume após: {action.get('auto_resume_after', 0)}s (0 = manual)")
                info(f"Mostrar countdown: {'Sim' if action.get('show_countdown', True) else 'Não'}")
                
            elif action_name == "screenshot":
                info(f"\nDelay captura: {action.get('capture_delay', 0.5)}s")
                info(f"Formato: {action.get('save_format', 'png')}")
                info(f"Incluir timestamp: {'Sim' if action.get('include_timestamp', True) else 'Não'}")
                
            elif action_name == "alert_sound":
                info(f"\nRepetições: {action.get('repeat', 1)}")
                info(f"Volume: {action.get('volume', 0.5)}")
                
            elif action_name == "stealth":
                info(f"\nAções stealth: {', '.join(action.get('actions', []))}")
                info(f"Delay: {action.get('delay_range', [2, 5])}")
            
            separator()
            info("\n1. 🔄 Ativar/Desativar")
            
            # Opções específicas
            if action_name == "pause_bot":
                info("2. ⏱️ Configurar Auto-Resume")
            elif action_name == "screenshot":
                info("2. 📸 Configurar Captura")
            elif action_name == "stealth":
                info("2. 🤫 Configurar Stealth")
            
            info("0. ⬅️ Voltar")
            
            choice = safe_input("\n➤ Escolha: ")
            
            if choice == "0":
                break
            elif choice == "1":
                action["enabled"] = not action["enabled"]
                status = "ativada" if action["enabled"] else "desativada"
                success(f"✅ Ação {action_name} {status}!")
            elif choice == "2":
                self._configure_action_specific(action_name, action)
            
            self._pause()
    
    def _configure_action_specific(self, action_name: str, action: Dict[str, Any]) -> None:
        """Configurações específicas por ação."""
        if action_name == "pause_bot":
            info("\nAuto-resume em segundos (0 para desativar):")
            seconds = safe_input("➤ Segundos: ")
            try:
                action["auto_resume_after"] = int(seconds)
                success(f"✅ Auto-resume configurado: {seconds}s")
            except:
                error("❌ Valor inválido!")
                
        elif action_name == "screenshot":
            info("\nDelay antes da captura (segundos):")
            delay = safe_input("➤ Delay: ")
            try:
                action["capture_delay"] = float(delay)
                success(f"✅ Delay configurado: {delay}s")
            except:
                error("❌ Valor inválido!")
                
        elif action_name == "stealth":
            info("\nAções stealth disponíveis:")
            info("1. random_movement")
            info("2. stop_attacking")
            info("3. minimize_window")
            info("4. change_behavior")
            info("\nDigite os números (separados por vírgula):")
            
            choices = safe_input("➤ Ações: ")
            stealth_actions = {
                "1": "random_movement",
                "2": "stop_attacking",
                "3": "minimize_window",
                "4": "change_behavior"
            }
            
            selected = []
            for c in choices.split(","):
                c = c.strip()
                if c in stealth_actions:
                    selected.append(stealth_actions[c])
            
            if selected:
                action["actions"] = selected
                success(f"✅ Ações stealth configuradas: {', '.join(selected)}")
    
    def _test_responses(self) -> None:
        """Testa o sistema de respostas."""
        if not self.response_service:
            error("❌ Sistema de respostas não disponível!")
            self._pause()
            return
            
        self._clear_screen()
        header("🧪 TESTE DE RESPOSTAS")
        separator()
        
        info("Tipos de detecção para teste:")
        info("1. 👁️ VISUAL - GM visível na tela")
        info("2. 💬 CHAT - Mensagem de GM")
        info("3. 🎯 BEHAVIOR - Comportamento suspeito")
        info("4. 🎁 ITEM - Item de GM")
        
        choice = safe_input("\n➤ Escolha o tipo: ")
        
        test_types = {
            "1": "VISUAL",
            "2": "CHAT", 
            "3": "BEHAVIOR",
            "4": "ITEM"
        }
        
        if choice in test_types:
            warning("\n⚠️ INICIANDO TESTE - As ações configuradas serão executadas!")
            confirm = safe_input("Continuar? (s/n): ")
            
            if confirm.lower() == 's':
                try:
                    import asyncio
                    result = asyncio.run(self.response_service.test_response(test_types[choice]))
                    
                    if result["success"]:
                        success(f"\n✅ Teste concluído com sucesso!")
                        info(f"Ações executadas: {', '.join(result['actions_taken'])}")
                    else:
                        error(f"\n❌ Teste falhou: {result.get('reason', 'Erro desconhecido')}")
                except Exception as e:
                    error(f"❌ Erro durante teste: {e}")
        else:
            error("❌ Tipo inválido!")
        
        self._pause()
    
    def _show_statistics(self) -> None:
        """Mostra estatísticas de respostas."""
        self._clear_screen()
        header("📊 ESTATÍSTICAS DE RESPOSTAS")
        separator()
        
        if not self.response_service:
            error("❌ Sistema de respostas não disponível!")
            self._pause()
            return
        
        try:
            stats = self.response_service.get_response_stats()
            
            info(f"\n📈 Total de respostas: {stats['total_responses']}")
            info(f"⏱️ Última hora: {stats['last_hour']}")
            info(f"⚡ Último minuto: {stats['last_minute']}")
            separator()
            
            info(f"\n🛑 Bot pausado: {'Sim' if stats['bot_paused'] else 'Não'}")
            info(f"🤫 Modo stealth: {'Ativo' if stats['stealth_active'] else 'Inativo'}")
            separator()
            
            if stats["actions_count"]:
                header("\n📊 Ações executadas:")
                for action, count in stats["actions_count"].items():
                    info(f"  • {action}: {count}x")
            else:
                info("\n📊 Nenhuma ação executada ainda")
        except Exception as e:
            error(f"❌ Erro ao obter estatísticas: {e}")
        
        self._pause()
    
    def _advanced_settings(self) -> None:
        """Configurações avançadas de segurança."""
        while True:
            self._clear_screen()
            header("🔧 CONFIGURAÇÕES AVANÇADAS")
            separator()
            
            security = self.current_config["security"]
            
            info(f"\n⏱️ Cooldown entre detecções: {security['cooldown_seconds']}s")
            info(f"📊 Máx respostas/minuto: {security['max_responses_per_minute']}")
            info(f"🚪 Auto-exit em crítico: {'Sim' if security['auto_exit_on_critical'] else 'Não'}")
            separator()
            
            info("\n1. ⏱️ Alterar Cooldown")
            info("2. 📊 Alterar Limite por Minuto")
            info("3. 🚪 Toggle Auto-Exit")
            info("0. ⬅️ Voltar")
            
            choice = safe_input("\n➤ Escolha: ")
            
            if choice == "0":
                break
            elif choice == "1":
                seconds = safe_input("\nCooldown em segundos: ")
                try:
                    security["cooldown_seconds"] = int(seconds)
                    success(f"✅ Cooldown configurado: {seconds}s")
                except:
                    error("❌ Valor inválido!")
            elif choice == "2":
                limit = safe_input("\nMáximo por minuto: ")
                try:
                    security["max_responses_per_minute"] = int(limit)
                    success(f"✅ Limite configurado: {limit}/min")
                except:
                    error("❌ Valor inválido!")
            elif choice == "3":
                security["auto_exit_on_critical"] = not security["auto_exit_on_critical"]
                status = "ativado" if security["auto_exit_on_critical"] else "desativado"
                success(f"✅ Auto-exit {status}!")
            
            self._pause()
    
    def _save_changes(self) -> None:
        """Salva alterações na configuração."""
        if self.response_service:
            try:
                self.response_service.update_config(self.current_config)
                success("💾 Configurações salvas com sucesso!")
            except Exception as e:
                error(f"❌ Erro ao salvar: {e}")
        else:
            warning("⚠️ Sistema não disponível - configurações só em memória")
        self._pause()
    
    def _toggle_system(self) -> None:
        """Ativa/desativa o sistema de respostas."""
        self.current_config["enabled"] = not self.current_config["enabled"]
        status = "ativado" if self.current_config["enabled"] else "desativado"
        
        if self.response_service:
            try:
                self.response_service.update_config(self.current_config)
            except Exception as e:
                error(f"❌ Erro ao atualizar: {e}")
        
        if self.current_config["enabled"]:
            success(f"✅ Sistema de respostas {status}!")
        else:
            warning(f"⚠️ Sistema de respostas {status}!")
        
        self._pause()
    
    def _manual_pause_resume(self) -> None:
        """Pausa ou resume o bot manualmente."""
        if not self.response_service:
            error("❌ Sistema de respostas não disponível!")
            self._pause()
            return
            
        try:
            stats = self.response_service.get_response_stats()
            
            if stats["bot_paused"]:
                info("▶️ Resumindo bot...")
                import asyncio
                asyncio.run(self.response_service.resume_bot())
                success("✅ Bot resumido!")
            else:
                warning("⏸️ Pausando bot...")
                import asyncio
                asyncio.run(self.response_service.pause_bot())
                success("✅ Bot pausado!")
        except Exception as e:
            error(f"❌ Erro na operação: {e}")
        
        self._pause()
    
    # Métodos helper necessários
    def _clear_screen(self):
        """Limpa a tela."""
        self.clear_screen()

    def _pause(self):
        """Pausa para input do usuário."""
        try:
            input("\nPressione Enter para continuar...")
        except (KeyboardInterrupt, EOFError):
            pass

    def show_error(self, message: str):
        """Mostra mensagem de erro."""
        error(message)

    def show_success(self, message: str):
        """Mostra mensagem de sucesso."""
        success(message)

    def show_info(self, message: str):
        """Mostra mensagem informativa."""
        info(message)

    def show_warning(self, message: str):
        """Mostra mensagem de aviso."""
        warning(message)