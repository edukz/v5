#!/usr/bin/env python3
"""
Utilitário para gerenciamento de logs do PokeTibia Bot.
Permite visualizar estatísticas, forçar rotação e limpar logs antigos.
"""
import argparse
import sys
import os

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.unified_logging import get_log_stats, force_log_rotation, clean_old_logs


def show_stats(log_dir="logs"):
    """Exibe estatísticas dos logs."""
    print("📊 Estatísticas dos Logs")
    print("=" * 50)
    
    stats = get_log_stats(log_dir)
    
    if stats["total_files"] == 0:
        print("❌ Nenhum arquivo de log encontrado")
        return
    
    print(f"📁 Total de arquivos: {stats['total_files']}")
    print(f"💾 Tamanho total: {stats['total_size_mb']:.2f} MB")
    print(f"📄 Log atual: {stats['current_log_size_mb']:.2f} MB")
    
    if stats["oldest_log"]:
        print(f"⏰ Mais antigo: {stats['oldest_log']}")
    if stats["newest_log"]:
        print(f"🆕 Mais recente: {stats['newest_log']}")
    
    # Alertas
    if stats['current_log_size_mb'] > 5:
        print("⚠️  Log atual está grande (>5MB)")
    if stats['total_size_mb'] > 50:
        print("⚠️  Total de logs está grande (>50MB)")


def rotate_logs():
    """Força rotação dos logs."""
    print("🔄 Forçando rotação de logs...")
    
    if force_log_rotation():
        print("✅ Rotação executada com sucesso")
    else:
        print("ℹ️  Rotação não necessária no momento")


def clean_logs(days=7):
    """Limpa logs antigos."""
    print(f"🧹 Limpando logs com mais de {days} dias...")
    
    clean_old_logs("logs", days_to_keep=days)
    print("✅ Limpeza concluída")


def main():
    """Função principal."""
    parser = argparse.ArgumentParser(
        description="Gerenciador de logs do PokeTibia Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python utils/log_manager.py stats          # Mostrar estatísticas
  python utils/log_manager.py rotate         # Forçar rotação
  python utils/log_manager.py clean          # Limpar logs >7 dias
  python utils/log_manager.py clean --days 3 # Limpar logs >3 dias
        """
    )
    
    parser.add_argument(
        "action",
        choices=["stats", "rotate", "clean"],
        help="Ação a executar"
    )
    
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Dias para manter logs (usado com clean, default: 7)"
    )
    
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Diretório dos logs (default: logs)"
    )
    
    args = parser.parse_args()
    
    # Verificar se diretório existe
    if not os.path.exists(args.log_dir):
        print(f"❌ Diretório {args.log_dir} não encontrado")
        return 1
    
    # Executar ação
    if args.action == "stats":
        show_stats(args.log_dir)
    elif args.action == "rotate":
        rotate_logs()
    elif args.action == "clean":
        clean_logs(args.days)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())