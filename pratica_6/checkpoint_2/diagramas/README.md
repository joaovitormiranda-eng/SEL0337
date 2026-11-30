# Esquema elétrico — fontes e reprodução

- [esquema_eletrico.tex](esquema_eletrico.tex): fonte LaTeX/CircuitikZ.
- [esquema_eletrico.svg](esquema_eletrico.svg): representação vetorial.
- [esquema_eletrico.png](esquema_eletrico.png): imagem incorporada ao README.

Os três arquivos aprovados na auditoria foram preservados nesta revisão. O TEX utiliza `standalone`, `fontenc`, `lmodern` e `circuitikz`. Os valores são referências nominais.

**Verificado:** inspeção do TEX, abertura do PNG e renderização do SVG com PyMuPDF, com comparação visual das representações. A cadeia completa de geração a partir de LaTeX **não foi executada**: LaTeX e Poppler não estavam disponíveis. As versões e os comandos usados originalmente para produzir as imagens não foram registrados.

**Procedimento sugerido, não verificado:** com LaTeX, os pacotes citados e Poppler instalados, executar no PowerShell, a partir deste diretório:

```powershell
$diagramaTemp = Join-Path $env:TEMP 'sel0337-circuitikz'
New-Item -ItemType Directory -Force -Path $diagramaTemp | Out-Null
pdflatex -interaction=nonstopmode -halt-on-error "-output-directory=$diagramaTemp" esquema_eletrico.tex
pdftocairo -svg "$diagramaTemp/esquema_eletrico.pdf" "$diagramaTemp/esquema_eletrico.svg"
pdftocairo -png -singlefile -r 300 "$diagramaTemp/esquema_eletrico.pdf" "$diagramaTemp/esquema_eletrico"
```

Esse procedimento prevê apenas um PDF técnico intermediário na pasta temporária, não um relatório ou arquivo de submissão. Nenhum PDF foi gerado nesta revisão. Conferir visualmente os resultados antes de substituir SVG/PNG; versões de fontes e ferramentas podem impedir reprodução byte a byte.

## Diagrama de arquitetura

O [SVG da arquitetura](arquitetura.svg) incorporado ao README é gerado pelo [script Python](gerar_arquitetura.py), usando apenas a biblioteca padrão. O desenho monocromático usa posições fixas, texto vetorial e setas para representar as duas tarefas e a fila.

**Procedimento executado e verificado com Python 3.11.9:** a partir deste diretório, executar:

```powershell
python gerar_arquitetura.py
```

O comando grava `arquitetura.svg` em UTF-8 com finais de linha LF. A geração repetida produziu o mesmo arquivo. Graphviz e Mermaid CLI não estavam disponíveis no ambiente; o script dispensa sua instalação.
