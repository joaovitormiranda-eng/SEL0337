# Prática 6 — Passo a passo objetivo para o laboratório

**Objetivo:** obter o projeto funcionando e guardar evidências para o Checkpoint 2 sem precisar redigitar códigos.

## Antes de conectar

1. Separar ESP32 DevKit **dual-core**, protoboard, potenciômetro (~10 kΩ), LED e resistor (330 Ω), jumpers e USB para dados.
2. Conferir a identificação dos pinos **no seu modelo** de ESP32. O código usa **GPIO34** para ADC e **GPIO25** para PWM.
3. Desconectar a alimentação antes de montar. Potenciômetro entre **3V3** e **GND**, terminal central no GPIO34. GPIO25 → resistor 330 Ω → ânodo do LED (+); cátodo → GND.
4. **Não usar 5 V nas GPIOs da ESP32.** Não dispensar o resistor série do LED.

## Arduino IDE / VS Code

1. Abrir `firmware_esp32/firmware_esp32.ino`.
2. Em Gerenciador de Placas, instalar o pacote **esp32** mantido por **Espressif Systems** se ainda não instalado.
3. Em *Tools > Board*, selecionar **ESP32 Dev Module** (para ESP32 clássico dual-core; confirmar o modelo real); selecionar a porta COM.
4. Compilar primeiro (**Verify**); guardar eventual log de compilação.
5. Enviar (**Upload**) para a placa. Em caso de `Connecting...` persistente, consultar o procedimento BOOT/EN da placa.
6. Abrir Serial Monitor em **115200 baud**.

## Resultado esperado — apenas referência, não medição

```text
SEL0337 | Pratica 6 CP2 | FreeRTOS multicore
ADC GPIO34 -> fila tamanho 1 -> LED PWM GPIO25
Task ADC: prioridade 3 / core 0 / periodo 20 ms
Task PWM: prioridade 1 / core 1 / dirigida por fila
[RTOS] ADC=.... | PWM=.../255 (...) | core_ADC=0 core_PWM=1 | amostras=... | perdidas=... | idade_max=... ms
```

Os campos com `...` são ilustrativos, **não representam uma execução real**.

## Checklist de ensaio, nesta ordem

- [ ] Com ESP32 alimentado via USB, a serial abre sem erros de criação de tasks ou LEDC.
- [ ] Girar o potenciômetro para o mínimo; conferir LED apagado/fraco e ADC/PWM baixos.
- [ ] Girar para aproximadamente metade; conferir brilho e valores intermediários.
- [ ] Girar para o máximo; conferir brilho mais intenso e PWM alto.
- [ ] Girar rapidamente; observar atualização do LED sem travamentos.
- [ ] Na serial, localizar `core_ADC=0 core_PWM=1` em pelo menos uma linha.
- [ ] Fotografar a montagem de forma legível (ESP32, conexões, LED, resistor e potenciômetro).
- [ ] Capturar prints de mínimo / meio / máximo / multicore; copiar para `evidencias/`.
- [ ] Anotar a versão do **esp32 Arduino core**, modelo exato da placa e quaisquer ajustes de GPIO/ADC realizados.

## Critérios e limitações

- A frequência de **50 amostras/s** é um valor de projeto (20 ms por amostra); pode variar por escalonamento e carga.
- No ESP32, o ADC não é perfeitamente linear e pode saturar próximo à alimentação de 3,3 V. O requisito fundamental é haver correspondência **monótona** entre a posição do potenciômetro e o brilho do LED.
- O LED pode parecer muito brilhante ou com resposta não linear por percepção visual, embora o PWM varie linearmente com o código do ADC.
- A fila de uma posição sobrescreve amostras antigas; `perdidas>0` ocasional não significa necessariamente falha.
- Caso o monitor mostre leituras constantes, verificar **cursor do potenciômetro em GPIO34**, alimentação 3,3 V e GND comum.

## Antes de subir ao GitHub

Executar testes lógicos no PC:

```bash
python3 -m unittest discover -s testes -p 'test_*.py' -v
```

Em seguida conferir código, README, evidências e resultados reais. Só publicar a pasta de evidências com fotos genuínas. Não incluir arquivos temporários de compilação, `.pio`, `__pycache__`, logs com credenciais ou `.exe` de ferramentas.
