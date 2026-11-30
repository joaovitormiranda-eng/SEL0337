# Prática 6 — Checkpoint 2 | FreeRTOS e ESP32 dual-core

**SEL0337 — Projetos em Sistemas Embarcados · EESC/USP**  
**Aplicação:** controle de intensidade luminosa de um LED por potenciômetro.  
**Ensaio em hardware:** 30/11/2026.

| Integrante | NUSP |
|:--|--:|
| João Vitor Miranda Sousa | 14802702 |
| Fernando Shoji Ogusuku | 15636682 |
| Eduardo Yumoto Carvalheira | 15636150 |

> Firmware compilado, gravado e executado em ESP32 física. Os três níveis ADC/PWM e os núcleos foram confirmados por telemetria. As três capturas originais e as duas fotografias da montagem integram esta documentação.

## 1. Objetivo e montagem

Demonstrar multitarefa, prioridades distintas, comunicação sincronizada e processamento em dois núcleos por meio do FreeRTOS. O potenciômetro fornece um sinal analógico; o ESP32 converte a leitura em duty cycle do PWM que aciona o LED externo.

![Esquema elétrico de referência](diagramas/esquema_eletrico.png)

| Componente | Conexões |
|:--|:--|
| Potenciômetro (referência: 10 kΩ) | Extremos em 3V3 e GND; cursor em GPIO34 (ADC1) |
| LED e resistor (referência: 330 Ω) | GPIO25 → resistor → ânodo; cátodo → GND |
| ESP32 DevKit V1 (ESP32-WROOM-32D) | Alimentação USB; GND comum |

O GPIO34 é somente entrada. A alimentação do potenciômetro deve ser de 3,3 V; não aplicar 5 V às GPIOs. O resistor limita a corrente do LED. Os valores nominais dos componentes acima são os do esquema de referência.

## 2. Arquitetura e critérios de tempo real

```mermaid
flowchart LR
    P[Potenciômetro] --> A["Task ADC · Core 0 · prioridade 3"]
    A --> Q["Queue · 1 elemento"]
    Q --> B["Task PWM · Core 1 · prioridade 1"]
    B --> L[LED externo]
    B --> S[Serial Monitor]
```

| Critério | Task ADC (`taskAdc`) | Task PWM (`taskPwm`) |
|:--|:--|:--|
| Núcleo / prioridade | 0 / 3 | 1 / 1 |
| Ativação | Periódica, 20 ms (50 Hz nominais) | Por chegada de amostra |
| Prazo de referência | Próximo ciclo de 20 ms | Aplicar duty antes da próxima amostra |
| Consequência do atraso | Irregularidade na aquisição | Atraso visual ou perda de amostra |
| Mecanismo | `vTaskDelayUntil` | `xQueueReceive` bloqueante |

A aquisição recebe prioridade maior por sua periodicidade e pela necessidade de preservar a cadência da leitura. A atuação espera dados e atualiza o LEDC (5 kHz, 8 bits); a telemetria é emitida aproximadamente a cada segundo. Como as duas tarefas estão fixadas em núcleos diferentes, a prioridade não implica preempção direta entre elas: influencia o escalonamento das tarefas elegíveis em cada núcleo.

A fila FreeRTOS contém uma amostra com leitura ADC, sequência, tick de aquisição e núcleo. `xQueueOverwrite` mantém o valor mais recente, e `xQueueReceive` copia o registro para a tarefa consumidora. Não há variável de amostra acessada simultaneamente sem sincronização, nem espera circular por mutexes de aplicação; evita-se a inversão de prioridade associada a esses mutexes. Uma fila cheia pode sobrescrever dados antigos deliberadamente.

A aplicação é de tempo real não crítico (*soft real-time*): atrasos degradam a resposta, mas não representam risco de segurança. Os prazos são metas de projeto; não foi demonstrada garantia de pior caso.

## 3. Firmware e comparação com Linux

O [firmware completo e comentado](firmware_esp32/firmware_esp32.ino) é organizado nos blocos abaixo:

| Bloco | Função |
|:--|:--|
| `setup()` | Inicializa ADC (12 bits), LEDC, serial e fila; cria tasks com `xTaskCreatePinnedToCore` |
| `taskAdc()` | Lê GPIO34, registra sequência e tick, publica a amostra a cada 20 ms |
| `taskPwm()` | Recebe amostra, atualiza GPIO25 e calcula métricas de telemetria |
| `adcToDuty()` | Converte ADC de 0–4095 para PWM de 0–255 com arredondamento inteiro |
| `configurePwm()` / `writePwm()` | Compatibilidade condicional com Arduino-ESP32 2.x/3.x |
| `loop()` | Cede processamento às tarefas da aplicação |

O mapeamento é $D=\operatorname{round}(255\min(ADC,4095)/4095)$. O duty cresce monotonicamente com a leitura; isso não implica linearidade da percepção de brilho ou do ADC em volts.

No Linux convencional, processos possuem espaços de endereçamento próprios e threads de um mesmo processo compartilham memória. No FreeRTOS, tasks são unidades leves de execução, com pilha e prioridade próprias, normalmente no mesmo espaço de endereçamento do firmware. O escalonador preemptivo e a afinidade de núcleo facilitam controle temporal e paralelismo próximo ao hardware. O Linux de propósito geral não fornece, por padrão, garantia estrita de prazo; no RTOS, a garantia também depende de análise de carga, bloqueios e tempos de execução.

## 4. Reprodução e resultados experimentais

Abrir o arquivo `.ino` na Arduino IDE com o pacote `esp32 by Espressif Systems`, selecionar `ESP32 Dev Module` e a porta USB serial da placa, compilar e gravar. Abrir o Serial Monitor em 115200 baud. Girar o potenciômetro e comparar as leituras nos três níveis. O procedimento completo está no [roteiro de laboratório](ROTEIRO_LABORATORIO.md).

A compilação registrada utilizou 289.123 bytes de programa (22%) e 22.400 bytes de variáveis globais (6%). Após solução da conexão USB, o firmware foi gravado e a telemetria foi registrada na COM5.

| Posição | ADC observado | PWM observado | Duty reportado |
|:--|--:|--:|--:|
| Mínimo | 0 | 0/255 | 0% |
| Intermediária | 1975–1999 | 123–124/255 | 48% |
| Máximo | 4095 | 255/255 | 100% |

Nos três registros enviados, a telemetria apresentou `core_ADC=0`, `core_PWM=1`, `amostras=50`, `perdidas=0` e `idade_max=0 ms`. A contagem de perdas é baseada em sequências entre relatórios (o primeiro relatório não contabiliza perdas anteriores). A idade é medida em ticks após a chamada de atualização PWM; zero indica ausência de diferença de tick detectada, não latência física nula. As capturas não demonstram jitter ou atendimento de todos os deadlines em pior caso.

![Serial Monitor no mínimo](evidencias/serial_minimo.png)

*Figura 2 — Captura real: aquisição e atuação nos núcleos 0 e 1, sem perdas reportadas.*

![Serial Monitor na posição intermediária](evidencias/serial_intermediario.png)

*Figura 3 — ADC entre 1975 e 1999; PWM de 123 a 124/255 (48% reportados).*

![Serial Monitor no máximo](evidencias/serial_maximo.png)

*Figura 4 — ADC 4095; PWM 255/255 (100%).*

| LED apagado | LED no brilho máximo |
|:--:|:--:|
| <img src="evidencias/montagem_led_apagado.jpeg" width="250" alt="Montagem com LED apagado"> | <img src="evidencias/montagem_led_maximo.jpeg" width="440" alt="Montagem com LED verde aceso"> |

*Figuras 5 e 6 — Montagem real em protoboard; LED externo apagado e aceso no máximo, conforme ensaio do grupo. As fotos documentam os extremos; a condição intermediária é documentada pela telemetria.*

[Índice das evidências](evidencias/README.md) · [Relatório conciso (PDF, 3 páginas)](relatorio_pratica_6.pdf).

## 5. Testes complementares e conclusão

A suíte [Python](testes/test_modelo.py) verifica os extremos, o ponto médio, a faixa completa de 4096 códigos ADC, monotonicidade, saturação e presença de símbolos estruturais FreeRTOS. Executada em computador durante o fechamento: **5 testes aprovados** ([log](evidencias/testes_modelo.txt)).

```bash
python -m unittest discover -s testes -p 'test_*.py' -v
```

Os testes locais não substituem o ensaio físico. A telemetria confirma o mapeamento e a execução multinúcleo conforme a arquitetura proposta. As fotografias confirmam visualmente o LED externo apagado e aceso no máximo; não constituem medição fotométrica. A aplicação demonstra a utilização de FreeRTOS com aquisição periódica, atuação por eventos e comunicação por fila em dois núcleos.

**Referências:** roteiro da Prática 6 (SEL0337); documentação [FreeRTOS](https://www.freertos.org/), [ESP-IDF FreeRTOS](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/system/freertos_idf.html), [ADC](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html) e [LEDC](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html).
