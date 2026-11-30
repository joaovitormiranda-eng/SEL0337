# Prática 6 — FreeRTOS e processamento multinúcleo no ESP32

**Disciplina:** SEL0337 — Projetos em Sistemas Embarcados  
**Tema:** sistemas operacionais de tempo real (RTOS), multitarefa, escalonamento e processamento dual-core

| Integrante | NUSP |
|:--|--:|
| João Vitor Miranda Sousa | 14802702 |
| Fernando Shoji Ogusuku | 15636682 |
| Eduardo Yumoto Carvalheira | 15636150 |

## Checkpoints

| Etapa | Escopo | Entrega |
|:--|:--|:--|
| **Checkpoint 1** | Familiarização: exemplos FreeRTOS, tasks e afinidade de núcleo | Não exige submissão |
| **Checkpoint 2** | Aplicação própria com duas tasks, prioridades distintas, núcleos separados, teste em ESP32 e documentação | **Obrigatória** |

**Projeto escolhido:** controle de luminosidade de um LED por PWM a partir de um potenciômetro, com aquisição ADC e atuação divididas em dois núcleos e comunicando-se por uma fila FreeRTOS.

➡️ [Acessar código-fonte, esquema elétrico, documentação e protocolo de testes do CP2](checkpoint_2/README.md).

> **Situação:** firmware validado em hardware, telemetria nos três níveis e fotografias da montagem registradas. [Relatório de 3 páginas](checkpoint_2/relatorio_pratica_6.pdf).
