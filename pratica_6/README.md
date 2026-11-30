# Prática 6 — FreeRTOS e processamento multinúcleo no ESP32

**Disciplina:** SEL0337 — Projetos em Sistemas Embarcados, EESC/USP.

| Integrante | NUSP |
|:--|--:|
| João Vitor Miranda Sousa | 14802702 |
| Fernando Shoji Ogusuku | 15636682 |
| Eduardo Yumoto Carvalheira | 15636150 |

O **Checkpoint 1** é uma atividade introdutória de familiarização com FreeRTOS, tarefas e afinidade de núcleo, sem submissão separada, conforme as páginas 6 e 7 do roteiro.

O **Checkpoint 2** exige uma aplicação própria com duas tarefas principais, prioridades distintas, execução em núcleos separados, demonstração em hardware e documentação. O roteiro aceita a entrega por link do GitHub; o vídeo é opcional.

O projeto desenvolvido controla o brilho de um LED por potenciômetro, separando aquisição ADC e atuação PWM em duas tarefas comunicadas por fila. O grupo registrou fotografias e telemetria do ensaio em ESP32 de 30/11/2026.

[Acessar a documentação completa do Checkpoint 2](checkpoint_2/README.md), com código-fonte, esquema elétrico, resultados, evidências e instruções de reprodução.
