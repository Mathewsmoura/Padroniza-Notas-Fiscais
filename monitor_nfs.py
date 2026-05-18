"""
Monitor em tempo real de Notas Fiscais
=======================================
Fica rodando em background monitorando a pasta Downloads. Quando um novo PDF
aparece, processa automaticamente — extrai número e emitente da NF, renomeia
e move para a pasta 'Notas Fiscais' em Documentos.

Use:
    python monitor_nfs.py

Para parar: Ctrl+C

Garante uma unica instancia rodando atraves de lock file (Windows: msvcrt;
Linux/macOS: fcntl).
"""

import os
import sys
import time
import logging
import threading
from pathlib import Path
from datetime import datetime

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("[ERRO] watchdog nao esta instalado. Rode: pip install watchdog")
    sys.exit(1)

# Importa o modulo organizar_nfs (deve estar na mesma pasta)
sys.path.insert(0, str(Path(__file__).parent))
import organizar_nfs

# =========================================================================
# CONFIGURACOES
# =========================================================================
PASTA_MONITORADA = Path.home() / "Downloads"
PASTA_LOG = organizar_nfs.PASTA_LOG

# Tempo de espera (em segundos) antes de processar um arquivo recem-criado.
DELAY_PROCESSAMENTO = 3

# Lock file para garantir apenas uma instancia do monitor por vez
LOCK_FILE = Path(__file__).parent / "_logs" / ".monitor.lock"

# =========================================================================
# LOGGING
# =========================================================================
PASTA_LOG.mkdir(parents=True, exist_ok=True)
log_file = PASTA_LOG / f"monitor_nfs_{datetime.now().strftime('%Y-%m-%d')}.log"

log = logging.getLogger("monitor_nfs")
log.setLevel(logging.INFO)
log.handlers.clear()
# Evita duplicacao com o logger raiz configurado por organizar_nfs
log.propagate = False
log.addHandler(logging.FileHandler(log_file, encoding="utf-8"))
log.addHandler(logging.StreamHandler(sys.stdout))
formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
for h in log.handlers:
    h.setFormatter(formatter)


# =========================================================================
# LOCK DE INSTANCIA UNICA
# =========================================================================
def _obter_lock():
    """
    Tenta criar/abrir o lock file. Retorna o handle aberto se conseguir o
    exclusivo, ou None se outra instancia ja estiver com o lock.
    """
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        f = open(LOCK_FILE, "a+")
    except Exception as e:
        log.error(f"Nao consegui abrir lock file: {e}")
        return None

    try:
        if sys.platform.startswith("win"):
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, IOError):
        f.close()
        return None

    try:
        f.seek(0)
        f.truncate()
        f.write(f"{os.getpid()}\n")
        f.flush()
    except Exception:
        pass
    return f


# =========================================================================
# HANDLER DO WATCHDOG
# =========================================================================
class PDFHandler(FileSystemEventHandler):
    """Reage a criacao ou movimentacao de arquivos PDF na pasta monitorada."""

    def __init__(self):
        super().__init__()
        # Caminhos em processamento (evita disparos duplicados do watchdog)
        self._em_processamento = set()
        self._lock = threading.Lock()

    def _processar_se_pdf(self, caminho):
        p = Path(caminho)
        if p.suffix.lower() != ".pdf":
            return
        if p.name.endswith(".crdownload") or p.name.endswith(".part"):
            return

        # Dedup atomica por caminho: descarta eventos repetidos do watchdog
        chave = str(p.resolve()) if p.exists() else str(p)
        with self._lock:
            if chave in self._em_processamento:
                return
            if not p.exists():
                return
            self._em_processamento.add(chave)

        try:
            log.info(f"Novo PDF detectado: {p.name}")
            log.info(f"Aguardando {DELAY_PROCESSAMENTO}s para garantir que download terminou...")
            time.sleep(DELAY_PROCESSAMENTO)

            if not p.exists():
                log.warning(f"Arquivo sumiu antes de processar: {p.name}")
                return

            if not self._aguardar_estabilizar(p):
                log.warning(f"Arquivo nao estabilizou - pulando: {p.name}")
                return

            if not p.exists():
                return

            try:
                organizar_nfs.processar_pdf(p)
            except Exception as e:
                log.error(f"Erro ao processar {p.name}: {e}")
        finally:
            # Mantem caminho marcado por +5s para absorver eventos atrasados
            def _liberar():
                time.sleep(5)
                with self._lock:
                    self._em_processamento.discard(chave)
            threading.Thread(target=_liberar, daemon=True).start()

    def _aguardar_estabilizar(self, caminho, max_tentativas=5):
        ultimo = -1
        for _ in range(max_tentativas):
            try:
                atual = caminho.stat().st_size
            except FileNotFoundError:
                return False
            if atual == ultimo and atual > 0:
                return True
            ultimo = atual
            time.sleep(1)
        return False

    def on_created(self, event):
        if not event.is_directory:
            self._processar_se_pdf(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._processar_se_pdf(event.dest_path)


# =========================================================================
# MAIN
# =========================================================================
def main():
    # Adquire lock antes de qualquer outra coisa
    lock = _obter_lock()
    if lock is None:
        log.warning("=" * 60)
        log.warning("Outra instancia do monitor ja esta rodando - encerrando.")
        log.warning(f"Lock file: {LOCK_FILE}")
        log.warning("=" * 60)
        sys.exit(0)

    log.info("=" * 60)
    log.info("Monitor de Notas Fiscais iniciado")
    log.info(f"Monitorando: {PASTA_MONITORADA}")
    log.info(f"Destino: {organizar_nfs.PASTA_DESTINO}")
    log.info(f"PID: {os.getpid()}")
    log.info("Pressione Ctrl+C para parar.")
    log.info("=" * 60)

    if not PASTA_MONITORADA.exists():
        log.error(f"Pasta monitorada nao existe: {PASTA_MONITORADA}")
        sys.exit(1)

    log.info("Verificando PDFs ja existentes em Downloads...")
    organizar_nfs.main()

    handler = PDFHandler()
    observer = Observer()
    observer.schedule(handler, str(PASTA_MONITORADA), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        log.info("Encerrando monitor...")
        observer.stop()
    finally:
        observer.join()
        try:
            lock.close()
            LOCK_FILE.unlink(missing_ok=True)
        except Exception:
            pass
        log.info("Monitor encerrado.")


if __name__ == "__main__":
    main()
