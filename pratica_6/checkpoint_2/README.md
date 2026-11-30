# Prática 6 — Checkpoint 2 | FreeRTOS e ESP32

**SEL0337 — Projetos em Sistemas Embarcados · EESC/USP**

| Integrante | NUSP |
|:--|--:|
| João Vitor Miranda Sousa | 14802702 |
| Fernando Shoji Ogusuku | 15636682 |
| Eduardo Yumoto Carvalheira | 15636150 |

## 1. Objetivo e montagem

Controlar o brilho de um LED por potenciômetro, separando aquisição ADC e atuação PWM em duas tarefas FreeRTOS, uma em cada núcleo da ESP32. O ensaio em hardware foi realizado pelo grupo em **30/11/2026**.

<p align="center">
  <img src="diagramas/esquema_eletrico.png" width="780" alt="Esquema CircuitikZ: potenciômetro em GPIO34 e LED com resistor série em GPIO25">
</p>

*Figura 1 — Esquema elétrico de referência. [Fonte CircuitikZ](diagramas/esquema_eletrico.tex), [SVG](diagramas/esquema_eletrico.svg) e [reprodução do esquema](diagramas/README.md).*

| Componente | Ligação |
|:--|:--|
| Potenciômetro, referência de 10 kΩ | Terminais externos em 3V3 e GND; cursor em GPIO34 (ADC1) |
| LED verde e resistor, referência de 330 Ω | GPIO25 → resistor → ânodo do LED; cátodo → GND |
| ESP32 DevKit V1, referência ESP32-WROOM-32D | Alimentação USB e GND comum aos componentes |

GPIO34 é exclusivamente entrada. Não aplicar 5 V às GPIOs. As resistências são **referências nominais, não medições**; o resistor série limita a corrente do LED.

## 2. Arquitetura FreeRTOS e critérios temporais

```mermaid
graph TD
    P["Potenciometro GPIO34"] --> A["Task ADC - Core 0 - prioridade 3 - periodo 20 ms"]
    A --> Q["Fila FreeRTOS - uma amostra"]
    Q --> B["Task PWM - Core 1 - prioridade 1 - acionamento por evento"]
    B --> L["LED GPIO25"]
    B --> S["Serial Monitor"]
```

| Tarefa | Núcleo / prioridade | Ativação e prazo de referência | Consequência de atraso |
|:--|:--:|:--|:--|
| `taskAdc()`: aquisição | 0 / 3 | Período de 20 ms (50 Hz nominais); concluir antes do próximo ciclo | Irregularidade da aquisição |
| `taskPwm()`: atuação e telemetria | 1 / 1 | Receber a amostra e aplicar PWM antes da próxima aquisição | Resposta visual atrasada ou sobrescrita de amostra |

A aquisição tem maior prioridade para favorecer sua cadência. `xTaskCreatePinnedToCore()` fixa as tarefas em núcleos diferentes: as prioridades ordenam tarefas elegíveis em cada núcleo, sem preempção direta entre essas duas tarefas. As capturas confirmam os núcleos utilizados; **não demonstram experimentalmente preempção por prioridade**. Os prazos são metas de um sistema *soft real-time*, sem garantia de pior caso.

`vTaskDelayUntil()` usa uma referência temporal acumulada e `pdMS_TO_TICKS(20)`. No core 3.3.12 auditado, o tick é de 1 ms. A fila transfere por cópia ADC, sequência, tick após a leitura e núcleo da aquisição. `xQueueOverwrite()` mantém o registro mais recente; `xQueueReceive(..., portMAX_DELAY)` bloqueia a consumidora enquanto não há dados.

A amostra não é compartilhada sem sincronização. O produtor não espera espaço na fila, e não existem mutexes de aplicação nem aquisição circular de recursos entre as tarefas; não foi identificado deadlock ou inversão de prioridade entre elas. Isso não constitui prova de ausência de bloqueios internos dos drivers. Uma consumidora atrasada pode perder registros sobrescritos deliberadamente.

## 3. Implementação e comparação com Linux

O [firmware completo e comentado](firmware_esp32/firmware_esp32.ino) foi preservado após a validação física. `setup()` configura periféricos e verifica a criação da fila e das tarefas; falhas interrompem a inicialização, com PWM zerado quando aplicável. `taskAdc()` produz amostras; `taskPwm()` converte, atua e imprime telemetria aproximadamente a cada segundo. `configurePwm()` e `writePwm()` encapsulam LEDC; `loop()` permanece bloqueado, sem espera ocupada.

A configuração usa **ADC de 12 bits no GPIO34**, **PWM de 5 kHz e 8 bits no GPIO25** e serial em **115200 baud**. `adcToDuty()` implementa, para entradas `uint16_t`:

$$
D = \left\lfloor \frac{255 \times \min(ADC, 4095) + 2047}{4095} \right\rfloor
$$

O mínimo satura a entrada em 4095; somar 2047 antes da divisão inteira implementa o arredondamento ao inteiro mais próximo. O resultado permanece em 0–255, sem overflow do intermediário de 32 bits. A linearidade digital não implica linearidade do ADC em volts ou da percepção de brilho.

O código distingue as APIs LEDC 2.x/3.x. A compatibilidade **2.x foi inspecionada estaticamente, sem compilação**; a versão 3.3.12 foi compilada na auditoria. Nessa versão, a chamada de atenuação por pino ocorre antes da inicialização efetiva do canal no primeiro `analogRead()`, portanto não reconfigura o canal naquele momento. O funcionamento observado é compatível com o padrão `ADC_11db` do core; o firmware não foi alterado para modificar essa sequência.

| Unidade de execução | Memória e contexto |
|:--|:--|
| Task FreeRTOS | Pilha e contexto próprios; normalmente compartilha o espaço de endereçamento do firmware |
| Processo Linux | Espaço de endereçamento próprio, com comunicação por IPC ou memória compartilhada explícita |
| Thread Linux | Compartilha o espaço de endereçamento do processo, incluindo globais e heap; mantém pilha própria |

O FreeRTOS oferece escalonamento por prioridades e mecanismos como filas, mutexes e notificações. Linux também dispõe de afinidade, sincronização e políticas de tempo real; sua configuração convencional de propósito geral não implica garantia estrita de prazo. Nenhum desses sistemas garante deadlines apenas pela escolha do sistema operacional.

São reservados 4.096 **bytes** de pilha por tarefa, além de outras alocações dinâmicas. Não foram medidos WCET, jitter, margem mínima de pilha ou pico de heap; não há comprovação formal de *hard real-time*.

## 4. Resultados e evidências experimentais

| Condição | ADC observado | PWM observado | Percentual reportado |
|:--|--:|--:|--:|
| Mínimo | 0 | 0/255 | 0% |
| Intermediária | 1975–1999 | 123–124/255 | 48% |
| Máximo | 4095 | 255/255 | 100% |

As três capturas registram **COM5**, **115200 baud**, `core_ADC=0`, `core_PWM=1`, `amostras=50`, `perdidas=0` e `idade_max=0 ms`. `amostras` conta registros recebidos por relatório. `perdidas` estima sobrescritas pelas sequências entre relatórios: **o primeiro relatório não contabiliza perdas anteriores**. O contador não mede atrasos de aquisição que não produziram amostras.

A idade começa após `analogRead()` e termina após a chamada de atualização PWM. Zero indica ausência de diferença de tick detectada, **não latência física nula**. O percentual é truncado a partir de `100 × PWM / 255`. As observações não garantem ausência universal de perdas ou atendimento de todos os deadlines.

<table>
  <tr>
    <th width="50%">LED apagado — condição mínima</th>
    <th width="50%">LED aceso — condição máxima</th>
  </tr>
  <tr>
    <td align="center" valign="middle">
      <a href="evidencias/montagem_led_apagado.jpeg"><img src="evidencias/montagem_led_apagado.jpeg" width="440" alt="Montagem com LED externo apagado"></a>
    </td>
    <td align="center" valign="middle">
      <a href="evidencias/montagem_led_maximo.jpeg"><img src="evidencias/montagem_led_maximo.jpeg" width="440" alt="Montagem com LED verde aceso"></a>
    </td>
  </tr>
</table>

*Figuras 2 e 3 — Fotografias horizontais da montagem nos estados extremos. Os valores numéricos vêm da telemetria; as fotografias não são medições fotométricas.*

![Serial no mínimo: ADC 0 e PWM 0/255](evidencias/serial_minimo.png)

*Figura 4 — Condição mínima, com 0% reportado.*

![Serial intermediária: ADC 1975–1999 e PWM 123–124/255](evidencias/serial_intermediario.png)

*Figura 5 — Condição intermediária, com 48% reportados.*

![Serial no máximo: ADC 4095 e PWM 255/255](evidencias/serial_maximo.png)

*Figura 6 — Condição máxima, com 100% reportados.*

O [índice das evidências](evidencias/README.md) descreve os arquivos e o tratamento de apresentação e metadados das fotografias.

## 5. Reprodução, testes e conclusão

Na Arduino IDE, instalar `esp32 by Espressif Systems`, abrir o sketch, selecionar **ESP32 Dev Module** e a porta da placa, compilar e gravar. Para reproduzir o ambiente compilado na auditoria, selecionar o core **3.3.12**; isso não identifica a versão do ensaio histórico. Abrir o monitor em 115200 baud e variar o potenciômetro. O [roteiro de laboratório](ROTEIRO_LABORATORIO.md) detalha montagem e ensaio.

| Registro de compilação | Ambiente | Programa | Variáveis globais |
|:--|:--|--:|--:|
| Histórico informado pelo grupo | Versão do toolchain não registrada; sem log de compilação no repositório | 289.123 bytes (22%) | 22.400 bytes (6%) |
| Compilação independente da auditoria | Arduino CLI 1.6.0; core 3.3.12; ESP-IDF 5.5.5; GCC 14.2.0; `esp32:esp32:esp32` | 288.915 bytes (22%) | 22.400 bytes (6%) |

A compilação independente terminou sem diagnósticos com `--warnings all`. Os valores globais não representam todo o consumo de memória em execução.

Os [testes Python](testes/test_modelo.py) usam somente a biblioteca padrão. A suíte revisada compara os **4096 códigos ADC** com um oráculo racional exato independente, preserva extremos, ponto médio, monotonicidade e limites, e verifica a saturação nas **61.440 entradas restantes de `uint16_t`**. A inspeção estrutural exclui comentários e conteúdo de strings e verifica chamadas nos corpos das funções; não executa nem interpreta funcionalmente o C++.

A partir de `checkpoint_2`:

```bash
python -m unittest discover -s testes -p "test_*.py" -v
```

O [registro histórico de cinco testes](evidencias/testes_modelo.txt) foi preservado. A [revalidação da suíte revisada](evidencias/testes_revisados.txt) registra **8 testes aprovados** e mutações exclusivamente em memória: o modelo em degraus é detectado pelo teste exato; o C++ que retorna sempre zero **não é detectado**, pois o modelo Python não executa essa função. Os testes não validam escalonamento ou comportamento físico.

O projeto atende aos requisitos funcionais do CP2: duas tarefas com prioridades distintas, afinidade de núcleo e comunicação sincronizada. A telemetria e as fotografias sustentam a conversão e a execução multicore observadas, dentro das limitações apresentadas.

**Referências:** roteiro oficial da Prática 6, SEL0337/EESC-USP, páginas 7–8; [FreeRTOS](https://www.freertos.org/); [FreeRTOS na Espressif](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/system/freertos_idf.html); [ADC no Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html); [LEDC e migração 2.x/3.x](https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/2.x_to_3.0.html); [fonte ADC do core 3.3.12](https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-adc.c); [threads no Linux](https://man7.org/linux/man-pages/man7/pthreads.7.html).
