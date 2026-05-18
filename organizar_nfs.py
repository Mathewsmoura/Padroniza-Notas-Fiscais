"""
Organizador de Notas Fiscais (DANFE PDF)
=========================================
Le PDFs de DANFE da pasta Downloads, extrai o numero da NF e o nome do emitente,
renomeia como 'Emitente_NumeroNF.pdf' e move para a pasta 'Notas Fiscais' em Documentos.
"""

import os
import re
import sys
import shutil
import hashlib
import logging
from pathlib import Path
from datetime import datetime

try:
    import pdfplumber
except ImportError:
    print("[ERRO] pdfplumber nao esta instalado. Rode: pip install pdfplumber")
    sys.exit(1)

# =========================================================================
# CONFIGURACOES
# =========================================================================
PASTA_ORIGEM = Path.home() / "Downloads"
PASTA_DESTINO = Path.home() / "Documents" / "Notas Fiscais"
PASTA_LOG = Path(__file__).parent / "_logs"
MOVER_ARQUIVO = True

# =========================================================================
# LOGGING
# =========================================================================
PASTA_DESTINO.mkdir(parents=True, exist_ok=True)
PASTA_LOG.mkdir(parents=True, exist_ok=True)

log_file = PASTA_LOG / f"organizar_nfs_{datetime.now().strftime('%Y-%m-%d')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


# =========================================================================
# EXTRATORES
# =========================================================================
def extrair_texto_pdf(caminho_pdf):
    try:
        with pdfplumber.open(caminho_pdf) as pdf:
            paginas = []
            for p in pdf.pages[:2]:
                t = p.extract_text() or ""
                paginas.append(t)
            return "\n".join(paginas)
    except Exception as e:
        log.error(f"Falha ao ler PDF {caminho_pdf.name}: {e}")
        return ""


def extrair_chave_acesso(texto):
    match = re.search(r"(\d{4}\s*){10,11}\d{0,4}", texto)
    if match:
        somente_digitos = re.sub(r"\D", "", match.group(0))
        if len(somente_digitos) == 44:
            return somente_digitos
    match = re.search(r"\b\d{44}\b", texto.replace(" ", ""))
    if match:
        return match.group(0)
    return None


def numero_nf_da_chave(chave):
    if not chave or len(chave) != 44:
        return None
    numero = chave[25:34]
    return str(int(numero))


def extrair_numero_nf(texto):
    chave = extrair_chave_acesso(texto)
    if chave:
        num = numero_nf_da_chave(chave)
        if num:
            return num
    padroes = [
        r"N[ºo°]\s*(\d{1,9})",
        r"N[ÚU]MERO\s*[:\-]?\s*(\d{1,9})",
        r"NF[-\s]?e?\s*N[ºo°]?\s*(\d{1,9})",
    ]
    for padrao in padroes:
        match = re.search(padrao, texto, re.IGNORECASE)
        if match:
            return match.group(1)
    return None


def limpar_nome_arquivo(nome):
    nome = re.sub(r'[\\/:*?"<>|]', "", nome)
    nome = re.sub(r"\s+", " ", nome).strip()
    sufixos = [" LTDA", " ME", " EIRELI", " S/A", " SA", " EPP", " S.A.", " S.A"]
    nome_curto = nome.upper()
    for s in sufixos:
        if nome_curto.endswith(s):
            nome_curto = nome_curto[: -len(s)].strip()
    return nome_curto[:60].strip() if nome_curto else nome[:60].strip()


def extrair_emitente(texto):
    match = re.search(
        r"RECEBEMOS DE\s+(.+?)\s+OS PRODUTOS",
        texto,
        re.IGNORECASE | re.DOTALL,
    )
    if match:
        nome = match.group(1).strip()
        nome = " ".join(nome.split())
        if 3 < len(nome) < 100:
            return limpar_nome_arquivo(nome)

    match = re.search(
        r"IDENTIFICA[ÇC][ÃA]O DO EMITENTE[^\n]*\n([^\n]+)",
        texto,
        re.IGNORECASE,
    )
    if match:
        nome = match.group(1).strip()
        nome = re.sub(r"\bDANFE\b", "", nome, flags=re.IGNORECASE).strip()
        if 3 < len(nome) < 100:
            return limpar_nome_arquivo(nome)
    return None


def _arquivos_iguais(a, b):
    """Compara dois arquivos por hash SHA-256."""
    def _hash(p):
        sha = hashlib.sha256()
        with open(p, "rb") as f:
            for bloco in iter(lambda: f.read(8192), b""):
                sha.update(bloco)
        return sha.hexdigest()
    try:
        if a.stat().st_size != b.stat().st_size:
            return False
        return _hash(a) == _hash(b)
    except Exception:
        return False


# =========================================================================
# PROCESSAMENTO
# =========================================================================
def processar_pdf(caminho_pdf):
    log.info(f"Processando: {caminho_pdf.name}")
    texto = extrair_texto_pdf(caminho_pdf)
    if not texto:
        log.warning("  -> texto vazio, ignorando")
        return False

    if not re.search(r"DANFE|NOTA FISCAL ELETR|CHAVE DE ACESSO", texto, re.IGNORECASE):
        log.info("  -> nao parece um DANFE, ignorando")
        return False

    numero = extrair_numero_nf(texto)
    emitente = extrair_emitente(texto)

    if not numero:
        log.warning("  -> numero da NF nao encontrado")
        return False
    if not emitente:
        log.warning("  -> emitente nao encontrado, usando 'NF'")
        emitente = "NF"

    novo_nome = f"{emitente}_{numero}.pdf"
    destino = PASTA_DESTINO / novo_nome

    # Dedup por hash: se ja existe um PDF identico no destino, remove a duplicata
    if destino.exists():
        if _arquivos_iguais(caminho_pdf, destino):
            log.info(f"  -> duplicata exata de '{destino.name}' ja existe no destino")
            try:
                if MOVER_ARQUIVO:
                    caminho_pdf.unlink()
                    log.info(f"  -> duplicata removida da origem: {caminho_pdf.name}")
                else:
                    log.info("  -> (modo copia) origem mantida intacta")
                return True
            except Exception as e:
                log.error(f"  -> falha ao remover duplicata: {e}")
                return False
        # Conteudo diferente: preserva ambos com sufixo
        contador = 1
        while destino.exists():
            destino = PASTA_DESTINO / f"{emitente}_{numero}_({contador}).pdf"
            contador += 1
        log.info(f"  -> nome ja existia com conteudo diferente; salvando como {destino.name}")

    try:
        if MOVER_ARQUIVO:
            shutil.move(str(caminho_pdf), str(destino))
            log.info(f"  -> MOVIDO para: {destino.name}")
        else:
            shutil.copy2(str(caminho_pdf), str(destino))
            log.info(f"  -> COPIADO para: {destino.name}")
        return True
    except Exception as e:
        log.error(f"  -> falha ao mover/copiar: {e}")
        return False


def main():
    log.info("=" * 60)
    log.info(f"Iniciando organizacao - origem: {PASTA_ORIGEM}")
    log.info(f"Destino: {PASTA_DESTINO}")
    log.info("=" * 60)

    if not PASTA_ORIGEM.exists():
        log.error(f"Pasta de origem nao existe: {PASTA_ORIGEM}")
        return

    pdfs = list(PASTA_ORIGEM.glob("*.pdf")) + list(PASTA_ORIGEM.glob("*.PDF"))
    if not pdfs:
        log.info("Nenhum PDF encontrado em Downloads.")
        return

    log.info(f"PDFs encontrados: {len(pdfs)}")
    sucesso = 0
    for pdf in pdfs:
        if processar_pdf(pdf):
            sucesso += 1

    log.info("=" * 60)
    log.info(f"Concluido: {sucesso}/{len(pdfs)} arquivo(s) organizado(s).")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
