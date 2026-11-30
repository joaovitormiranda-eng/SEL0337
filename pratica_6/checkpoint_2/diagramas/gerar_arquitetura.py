"""Gera o SVG da arquitetura usando apenas a biblioteca padrao do Python."""

from html import escape
from pathlib import Path


def gerar_svg():
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="180" '
        'viewBox="0 0 1120 180" role="img" aria-labelledby="titulo descricao">',
        '<title id="titulo">Arquitetura FreeRTOS e ESP32</title>',
        '<desc id="descricao">Potenciometro GPIO34, tarefa ADC no Core 0, '
        'fila de uma amostra, tarefa PWM no Core 1, LED GPIO25 e Serial Monitor.</desc>',
        '<rect width="1120" height="180" fill="white"/>',
        '<defs><marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 0 L 10 5 L 0 10 z" fill="black"/></marker></defs>',
        '<g fill="none" stroke="black" stroke-width="1.5" marker-end="url(#seta)">',
        '<path d="M 160 90 H 200"/>',
        '<path d="M 380 90 H 420"/>',
        '<path d="M 570 90 H 610"/>',
        '<path d="M 830 90 H 870 V 45 H 910"/>',
        '<path d="M 870 90 V 135 H 910"/>',
        '</g>',
        '<circle cx="870" cy="90" r="3" fill="black"/>',
    ]
    # x, y, largura, altura, linhas: coordenadas fixas permitem reproducao exata.
    blocos = [
        (10, 58, 150, 64, ["Potenci\u00f4metro", "GPIO34"]),
        (200, 35, 180, 110, ["Task ADC", "Core 0 | prioridade 3", "Per\u00edodo: 20 ms"]),
        (420, 58, 150, 64, ["Fila FreeRTOS", "Uma amostra"]),
        (610, 35, 220, 110, ["Task PWM", "Core 1 | prioridade 1", "Acionamento por evento"]),
        (910, 15, 200, 60, ["LED", "GPIO25"]),
        (910, 105, 200, 60, ["Serial Monitor"]),
    ]
    for x, y, largura, altura, linhas in blocos:
        partes.append(
            f'<rect x="{x}" y="{y}" width="{largura}" height="{altura}" '
            'fill="white" stroke="black" stroke-width="1.5"/>'
        )
        for indice, linha in enumerate(linhas):
            centro_y = y + altura / 2 + (indice - (len(linhas) - 1) / 2) * 24 + 5
            partes.append(
                f'<text x="{x + largura / 2:g}" y="{centro_y:g}" '
                'text-anchor="middle" font-family="Arial, sans-serif" '
                f'font-size="16" fill="black">{escape(linha)}</text>'
            )
    partes.append('</svg>')
    return '\n'.join(partes) + '\n'


if __name__ == '__main__':
    Path(__file__).with_name('arquitetura.svg').write_text(
        gerar_svg(), encoding='utf-8', newline='\n'
    )
