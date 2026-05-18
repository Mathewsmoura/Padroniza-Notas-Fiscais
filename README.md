# Organizador Automático de Notas Fiscais

Sistema que monitora sua pasta **Downloads** em tempo real e organiza automaticamente os PDFs de notas fiscais (DANFE): extrai o **número da NF** e o **nome do emitente**, renomeia o arquivo para `Emitente_NumeroNF.pdf` e move para a pasta `Notas Fiscais`.

## Estrutura

```
C:\Users\Mathews\Documents\Notas Fiscais\
├── Emitente_NumeroNF.pdf            ← Aqui ficam todos os PDFs renomeados
├── Emitente_NumeroNF.pdf
├── ...
│
└── Rename-Notas-Fiscais\            ← Pasta de sistema (não mexer)
    ├── organizar_nfs.py             # Script principal
    ├── monitor_nfs.py               # Monitor em tempo real
    ├── setup_inicial.bat            # Instala dependências (rodar 1 vez)
    ├── organizar_nfs.bat            # Executa o organizador manualmente
    ├── monitor_nfs.bat              # Inicia o monitor com janela visível
    ├── monitor_nfs_silencioso.vbs   # Inicia o monitor em background
    ├── instalar_monitor_inicializacao.bat   # Configura inicialização com Windows
    ├── desinstalar_monitor_inicializacao.bat # Remove da inicialização
    ├── README.md                    # Este arquivo
    └── _logs\                       # Logs de execução por dia
```

## Como usar

### Primeira vez

1. Abra a pasta `Rename-Notas-Fiscais`.
2. Clique duas vezes em `setup_inicial.bat` — instala `pdfplumber` e `watchdog`.
3. Clique duas vezes em `instalar_monitor_inicializacao.bat` — configura para iniciar com o Windows e já roda o monitor.

> **Importante**: se voce havia rodado `instalar_monitor_inicializacao.bat` antes da reorganizacao das pastas, rode-o novamente para atualizar o caminho do atalho.

### Uso diario

Nenhuma acao necessaria. O monitor fica rodando em background. Quando um PDF de NF entrar na pasta Downloads, ele sera automaticamente:

1. Detectado em segundos
2. Lido para extrair `Numero da NF` e `Emitente`
3. Renomeado para `Emitente_NumeroNF.pdf`
4. Movido para `C:\Users\Mathews\Documents\Notas Fiscais\`

## Como funciona a extracao

- **Numero da NF**: extraido da **chave de acesso** (44 digitos, posicoes 26-34), que e a forma mais confiavel. Fallback: regex `No 1021`, `NUMERO: 1021`, etc.
- **Emitente**: lido do cabecalho `RECEBEMOS DE [EMITENTE] OS PRODUTOS` do DANFE. Fallback: linha apos `IDENTIFICACAO DO EMITENTE`. Sufixos comuns (`LTDA`, `ME`, `EIRELI`, `S/A`) sao removidos.

## Logs

Cada execucao grava em `Rename-Notas-Fiscais\_logs\` o que foi feito (arquivos detectados, sucessos, falhas).

## Configuracoes ajustaveis

Edite `organizar_nfs.py` no topo do arquivo:

- `PASTA_ORIGEM` — pasta monitorada (padrao: Downloads)
- `PASTA_DESTINO` — pasta destino (padrao: Documents\Notas Fiscais)
- `MOVER_ARQUIVO` — se `True`, move o PDF (some da origem). Se `False`, apenas copia.

## Comandos uteis

- **Parar o monitor**: Gerenciador de Tarefas -> finalize os processos `python.exe`.
- **Rodar uma vez sem monitor**: clique duas vezes em `organizar_nfs.bat`.
- **Desativar inicializacao automatica**: clique duas vezes em `desinstalar_monitor_inicializacao.bat`.

## Solucao de problemas

- **"python nao e reconhecido"**: instale o Python 3.x e marque *Add Python to PATH* no instalador.
- **PDF nao foi reconhecido como NF**: veja o log do dia em `_logs\`. Se emitente/numero nao foram encontrados, me envie o PDF para eu ajustar os padroes regex.
- **Nome do emitente truncado**: o limite e 60 caracteres — edite `limpar_nome_arquivo` em `organizar_nfs.py`.
