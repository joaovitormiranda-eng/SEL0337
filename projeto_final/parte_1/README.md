# Projeto Final — Parte 1 | Crazyflie 2.1

**SEL0337 — Projetos em Sistemas Embarcados · EESC/USP**

Estudo documental de hardware, software e aplicações científicas — Parte 1 obrigatória.

| Integrante | NUSP |
|:--|--:|
| João Vitor Miranda Sousa | 14802702 |
| Fernando Shoji Ogusuku | 15636682 |
| Eduardo Yumoto Carvalheira | 15636150 |

## Sumário

- [1. Seleção e descrição do produto](#1-seleção-e-descrição-do-produto)
- [2. Caracterização técnica](#2-caracterização-técnica)
- [3. Validação científica](#3-validação-científica)
- [4. Conclusão](#4-conclusão)
- [Referências](#referências)

## 1. Seleção e descrição do produto

O Crazyflie 2.1, desenvolvido pela Bitcraze AB, é um quadricóptero de pequeno porte comercializado como plataforma aberta para ensino e pesquisa em robótica aérea. O modelo analisado é o original com motores CC escovados, não o 2.1+ nem o Brushless. O modelo foi comercializado como produto real e foi descontinuado pelo fabricante, que o substituiu pelo Crazyflie 2.1+. Não se confirma disponibilidade de unidades novas no mercado atual [[1]](#ref-01). A escolha de uma geração anterior privilegia a disponibilidade de documentação e estudos científicos, conforme a orientação do roteiro. O segmento de mercado é o de plataformas educacionais e de pesquisa em robótica aérea. A disponibilidade de esquemas, documentação e firmware permite identificar os componentes efetivamente empregados, em vez de inferi-los a partir das funções do produto [[1]](#ref-01) [[2]](#ref-02) [[3]](#ref-03).

Sua função principal é o voo controlado, com estabilização embarcada, comunicação com uma estação externa e possibilidade de ampliação por módulos de sensores. Aplicações incluem experimentos de controle, navegação em ambientes internos e robótica cooperativa. A ficha técnica informa dimensões de 92 × 92 × 29 mm, autonomia nominal de aproximadamente 7 minutos e carga útil recomendada de até 15 g. Adota-se a massa nominal de decolagem de 29 g da ficha técnica; a loja menciona 27 g, sem especificar as mesmas condições. São valores publicados, não medições deste trabalho [[1]](#ref-01) [[2]](#ref-02) [[4]](#ref-04).

<p align="center">
  <img src="https://www.bitcraze.io/images/crazyflie2-1/crazyflie_2.1_585px.jpg" width="400" alt="Crazyflie 2.1 original com quatro motores escovados">
</p>

*Figura 1 — Crazyflie 2.1 em sua configuração comercial original. Fotografia oficial da Bitcraze AB [[1]](#ref-01).*

## 2. Caracterização técnica

### 2.1. Unidade de processamento e memória

O equipamento emprega uma placa dedicada que também compõe sua estrutura mecânica. A divisão entre dois microcontroladores físicos permite que o processamento de voo seja separado das funções de rádio e gerenciamento de energia; não se trata de um único processador dual-core [[3]](#ref-03) [[5]](#ref-05).

| Característica | MCU principal | SoC de comunicação |
|:--|:--|:--|
| Componente | STM32F405RG, STMicroelectronics | nRF51822, Nordic Semiconductor |
| Arquitetura | Arm Cortex-M4 de 32 bits, com FPU | Arm Cortex-M0 de 32 bits |
| Clock de CPU | Até 168 MHz; configuração de firmware de referência: 168 MHz | 16 MHz, segundo Nordic |
| SRAM | 192 KiB de SRAM interna (inclui 64 KiB de CCM) | 16 KiB, conforme ficha do produto |
| Flash interna | 1 MiB | 256 KiB, conforme mapa de memória do firmware de referência [[11]](#ref-11) |
| Responsabilidade | Sensores, estimação, controle de voo e telemetria | Rádio, BLE, alimentação e inicialização do STM32 |

Fontes: ficha do produto [[2]](#ref-02), esquemático rev. B [[3]](#ref-03), especificações ST e Nordic [[6]](#ref-06) [[7]](#ref-07) e configuração do firmware [[8]](#ref-08). A arquitetura geral da Bitcraze cita 160 MHz para o STM32 e a ficha do produto cita 168 MHz; o valor de 168 MHz é corroborado pelo limite do componente e pela configuração `FREERTOS_MCU_CLOCK_HZ` [[8]](#ref-08). Para o nRF51822, a ficha indica 32 MHz, mas a Nordic especifica CPU de 16 MHz e o esquemático mostra cristal de 16 MHz (X3, folha 3). Adota-se 16 MHz como especificação da CPU. Não houve medição de clock em uma unidade física.

A ficha da Bitcraze informa 128 KiB de Flash para o nRF51822, enquanto a Nordic oferece variantes de 128 e 256 KiB. O arquivo de ligação do firmware oficial define a região da aplicação com início em `0x1B000` e comprimento `0x25000`, chegando ao limite exclusivo `0x40000` (256 KiB). Adota-se, portanto, 256 KiB para a configuração de referência do firmware [[2]](#ref-02) [[7]](#ref-07) [[11]](#ref-11). A variante comercial completa do chip não é especificada no esquemático consultado; não houve identificação física da memória instalada.

A EEPROM externa 24AA64FT (64 kbit, equivalentes a 8 KiB) está conectada ao barramento I²C (U1, folha 1 do esquemático). É memória não volátil para configuração; as SRAMs armazenam dados temporários e a Flash contém firmware. Não foi identificada DRAM externa na placa analisada [[3]](#ref-03).

### 2.2. Sistema operacional e arquitetura de software

O firmware principal utiliza FreeRTOS no STM32. As tarefas de estabilização, aquisição de sensores e telemetria possuem prioridades distintas na configuração de referência [[8]](#ref-08). A documentação de desenvolvimento descreve tarefas do sistema e prioriza alocações estáticas de memória [[9]](#ref-09) [[10]](#ref-10). No nRF51822, o firmware de referência opera em bare metal, com laço principal, interrupções e suporte à pilha de rádio Nordic SoftDevice, sem o escalonador FreeRTOS do STM32 [[11]](#ref-11). Linux pode ser usado no computador externo, mas não é o sistema operacional do controlador de voo.

O caminho de controle é formado por aquisição, estimação de estado, cálculo do comando e atuação. A configuração padrão documentada utiliza controle PID em cascata. A estimação pode ser feita por filtro complementar ou por filtro de Kalman estendido (EKF), conforme os módulos e a configuração do firmware [[12]](#ref-12) [[13]](#ref-13). A execução periódica e a latência de reação são relevantes para a estabilidade, mas não se dispõe de análise formal de pior caso para afirmar garantias de hard real-time.

```mermaid
flowchart TD
    PC["Computador"]
    RADIO["Crazyradio"]
    APP["Dispositivo móvel"]
    BAT["Bateria LiPo / USB"]
    subgraph CF["Crazyflie 2.1"]
        NRF["nRF51822 - Cortex-M0 / bare metal"]
        STM["STM32F405RG - Cortex-M4 / FreeRTOS"]
        IMU["BMI088 - Acelerômetro e giroscópio"]
        BAR["BMP388 - Pressão"]
        MEM["24AA64FT - EEPROM 8 KiB"]
        EXP["Conector de expansão"]
        DRV["Drivers MOSFET"]
        MOT["4 motores CC"]
        PWR["BQ24075 e reguladores"]
        NRF <-->|UART / Syslink| STM
        STM <-->|I2C| IMU
        STM <-->|I2C| BAR
        STM <-->|I2C| MEM
        STM <-->|SPI / UART / I2C / GPIO| EXP
        NRF <-->|1-Wire / GPIO| EXP
        STM -->|PWM| DRV
        DRV --> MOT
        PWR -.-> NRF
        PWR -.-> STM
    end
    PC <-->|USB| RADIO
    RADIO <-->|CRTP - 2.4 GHz| NRF
    PC <-->|USB de dados| STM
    APP <-->|BLE| NRF
    BAT --> PWR
```

*Figura 2 — Arquitetura funcional simplificada. Linhas tracejadas indicam alimentação selecionada; não representam todas as redes elétricas. Fontes: esquemático rev. B, arquitetura e Syslink [[3]](#ref-03) [[5]](#ref-05) [[14]](#ref-14).*

#### Malha de controle de voo

```mermaid
flowchart TD
    REF["Referência de voo"] --> POS["PID de posição e velocidade - 100 Hz"]
    REF --> ATT["PID de atitude - 500 Hz"]
    REF -->|Modo de velocidade angular| RATE
    POS --> ATT
    ATT --> RATE["PID de velocidade angular - 500 Hz"]
    RATE --> DIST["Distribuição dos comandos"]
    POS -->|Empuxo| DIST
    DIST --> MOT["PWM, drivers e motores"]
    MOT --> DYN["Dinâmica do quadricóptero"]
    DYN --> SEN["Sensores embarcados e decks, quando presentes"]
    SEN --> EST["Estimador de estado"]
    EST --> POS
    EST --> ATT
    SEN -->|Giroscópio filtrado| RATE
```

*Figura 3 — Malha fechada de controle PID em cascata, em representação funcional simplificada [[12]](#ref-12) [[13]](#ref-13).*

As malhas de atitude e velocidade angular operam a 500 Hz (2 ms), e as de posição e velocidade linear a 100 Hz (10 ms), na implementação PID documentada. O estimador realimenta as malhas externas; o giroscópio filtrado fornece a realimentação da malha de velocidade angular. As referências aplicadas dependem do modo de voo; a malha de posição horizontal requer informações de localização adequadas. Os valores são frequências de execução documentadas, não medições nem frequências do PWM [[12]](#ref-12) [[13]](#ref-13).

### 2.3. Comunicação, entradas e saídas

| Interface | Emprego identificado |
|:--|:--|
| UART | Comunicação entre MCUs pelo protocolo Syslink; UARTs também disponíveis no conector de expansão |
| I²C | BMI088 e BMP388 no barramento IMU; EEPROM em barramento de expansão |
| SPI | Disponível para módulos de expansão |
| USB | Micro-USB para dados no STM32 e alimentação/recarga |
| 1-Wire | Identificação de módulos de expansão |
| Rádio 2,4 GHz | Comunicação CRTP com adaptador Crazyradio |
| Bluetooth Low Energy | Comunicação com clientes móveis; o nRF51 encaminha pacotes ao STM32 |
| GPIO | Indicadores, interrupções dos sensores, botão e sinais de expansão |
| ADC | Medição analógica da bateria no nRF51822; entradas analógicas disponíveis para expansão |
| DAC | O STM32 possui DAC; PA5 (DAC_OUT2) é multiplexado com SCK/ADC no conector de expansão. Não foi identificado uso do DAC no controle de voo |
| PWM | Acionamento dos quatro drivers dos motores |

O datasheet, seção 7 (p. 2), detalha os conectores de expansão: VCC de 3,0 V (máx. 100 mA), VCOM não regulado (máx. 1 A), I²C a 400 kHz, duas UARTs e pinos multiplexados. A figura de multiplexação deve ser consultada antes de conectar um deck; as funções alternativas não são necessariamente simultâneas [[2]](#ref-02) [[17]](#ref-17). O desenho oficial de posicionamento [[23]](#ref-23) permite localizar o STM32 (U2), o nRF51822 (U6), o BMI088 (U9) e o BMP388 (U10) nas duas faces da placa.

A tabela combina o esquema [[3]](#ref-03), a documentação de comunicação [[14]](#ref-14) [[15]](#ref-15) [[16]](#ref-16) e as especificações do microcontrolador [[6]](#ref-06) [[7]](#ref-07). Não foram identificados Wi-Fi, CAN, Ethernet, Zigbee, LoRa ou NB-IoT ativos na configuração original. A capacidade de um chip não prova que uma interface esteja implementada no produto.

### 2.4. Sensores e atuadores

| Componente | Tipo e grandeza | Interface e função |
|:--|:--|:--|
| BMI088 | Acelerômetro de três eixos e giroscópio de três eixos, digitais | I²C e sinais de interrupção; estimação de movimento e orientação |
| BMP388 | Sensor digital de pressão barométrica | I²C; informação para estimação de altitude |
| Circuito de leitura da bateria | Divisor resistivo de tensão | Entrada analógica do nRF51822; acompanhamento da alimentação |
| Quatro motores CC coreless | Atuadores eletromecânicos com hélices | PWM do STM32 e transistores MOSFET; geração de empuxo |
| LEDs | Atuadores luminosos | GPIO; estado, atividade e indicação de bateria |

A folha 1 do esquema mostra os drivers dos motores Q1–Q4 e a folha 2 mostra o barramento IMU_SCL/IMU_SDA e as interrupções do BMI088. A folha 3 mostra o circuito de monitoramento de bateria [[3]](#ref-03). O modelo original não deve ser confundido com os que usam motores brushless. Sensores ópticos de fluxo, distância ToF e localização UWB podem ser adicionados por decks; não são sensores nativos da placa base [[17]](#ref-17).

### 2.5. Alimentação, firmware, proteção e armazenamento

**Alimentação.** Bateria LiPo de uma célula, 250 mAh no kit de referência, recarregada por micro-USB. A folha 3 identifica o circuito BQ24075 de carga e gerenciamento de alimentação, os reguladores NCP702SN30 e LP2985-30 e o controle de habilitação do restante do sistema pelo nRF51822. O esquemático inclui reset do STM32 e capacitores de desacoplamento. A rede de expansão opera nominalmente em 3,0 V [[2]](#ref-02) [[3]](#ref-03) [[5]](#ref-05). Não foi identificada bateria dedicada de backup na revisão analisada.

**Firmware e atualizações.** Os dois firmwares são mantidos em repositórios oficiais distintos. O bootloader e as interfaces de programação permitem atualizar o software; o fabricante documenta atualizações sem fio por rádio ou BLE. Isso permite manter e adaptar a plataforma sem substituir a placa [[1]](#ref-01) [[11]](#ref-11) [[18]](#ref-18).

**Segurança e proteção.** O nRF51822 possui suporte de hardware a AES-CCM de 128 bits [[7]](#ref-07). Essa capacidade não comprova que o CRTP proprietário esteja cifrado ou autenticado. Não foi possível confirmar mecanismos de autenticação obrigatória, secure boot ou assinatura de atualizações para a configuração original. A documentação atual do firmware descreve supervisor de voo, condições de habilitação dos motores e mecanismo de parada de emergência por ausência de mensagens periódicas de manutenção (keepalive) [[19]](#ref-19). São proteções funcionais distintas de segurança criptográfica; sua presença depende da versão de firmware.

**Armazenamento externo.** Além da EEPROM já descrita, não foi identificada unidade SD, SSD ou HDD integrada à placa de referência. Um deck microSD comercial possibilita armazenamento de arquivos e registro de telemetria, mas é acessório opcional [[20]](#ref-20).

**Interface com o usuário.** O botão da placa controla a energização, e LEDs informam estados do equipamento. A interface mais elaborada é externa: aplicativos móveis e clientes de computador possibilitam comando, visualização de telemetria e configuração. Não há display integrado indicado para o modelo básico [[1]](#ref-01) [[21]](#ref-21).

## 3. Validação científica

A pesquisa distingue uma tecnologia implementada no estimador EKF do firmware de uma aplicação experimental realizada com o Crazyflie 2.1. Foram selecionados dois artigos de periódicos revisados por pares, cujos registros foram confirmados diretamente no Scopus [[22]](#ref-22), em 04/12/2026, por meio do acesso institucional da Universidade de São Paulo (USP). A identificação inicial dos trabalhos partiu da documentação do estimador e da literatura sobre aplicações da plataforma; a consulta ao Scopus foi realizada posteriormente para confirmação bibliográfica e de indexação. Os manuscritos completos dos autores fundamentam os resumos e as análises críticas.

| Critério | Artigo 1 — Estimação de atitude | Artigo 2 — Mapeamento colaborativo |
|:--|:--|:--|
| Base consultada | Scopus | Scopus |
| Campo de pesquisa | Article title, Abstract, Keywords | Article title, Abstract, Keywords |
| Termos de busca | Covariance Correction Step for Kalman Filtering with an Attitude | Fully Onboard SLAM for Distributed Mapping With a Swarm of Nano-Drones |
| Resultados encontrados | 9 | 2 |
| Posição do artigo selecionado | 6ª | 2ª |
| Tipo de documento | Article | Article |
| Ano de publicação | 2017 | 2024 |
| Citações registradas na data da consulta | 44 | 27 |

O refinamento consistiu na seleção manual dos registros por correspondência de título, autores, periódico, ano, tipo de documento e pertinência temática. Não foram aplicados filtros automáticos de ano ou tipo de documento nas buscas exibidas. As contagens de citações são registros da data da consulta, não medidas de qualidade científica. O acesso aos textos completos foi realizado pelas versões abertas dos autores [[24]](#ref-24) [[25]](#ref-25).

### 3.1. Artigo sobre tecnologia central — Estimação de atitude

**Referência IEEE [[24]](#ref-24):** M. W. Mueller, M. Hehn e R. D’Andrea, “Covariance Correction Step for Kalman Filtering with an Attitude,” *Journal of Guidance, Control, and Dynamics*, vol. 40, no. 9, pp. 2301–2306, 2017, doi: [10.2514/1.G000848](https://doi.org/10.2514/1.G000848).

**Base e busca:** Scopus [[22]](#ref-22), consulta em 04/12/2026. Termos: `Covariance Correction Step for Kalman Filtering with an Attitude`. Refinamento por seleção manual: artigo de periódico de 2017, de Mueller, Hehn e D’Andrea, identificado no sexto resultado entre nove. A pertinência tecnológica foi estabelecida pela referência ao artigo na documentação oficial de estimação de estado [[12]](#ref-12). O [DOI](https://doi.org/10.2514/1.G000848) identifica a publicação final; o manuscrito aberto dos autores [[24]](#ref-24) foi utilizado na análise.

**Resumo (até 10 linhas):** O trabalho propõe corrigir a matriz de covariância quando a estimativa de orientação é atualizada por uma mudança de atitude de referência. A abordagem combina uma representação de erro tridimensional com a atitude de referência, podendo ser incorporada às etapas de predição e atualização de filtros de Kalman estendidos ou unscented. A correção está relacionada ao filtro de Kalman estendido multiplicativo (MEKF) e ao estimador de quatérnios unscented (USQUE). Os autores avaliam a correção por amostragem de Monte Carlo e observam redução do erro associado à covariância quando comparada à alternativa que a mantém inalterada.

**Análise crítica:** A questão é como preservar a consistência estatística da estimação de atitude durante a redefinição da referência. Isso importa para veículos aéreos porque erros na orientação e na incerteza estimada afetam as decisões do controlador. Os autores reconhecem que a aproximação perde precisão para desvios maiores e que permanece o risco de divergência típico de filtros não lineares (seções IV e V). Como aprofundamento, seria relevante medir o custo computacional da correção em um Cortex-M4 e sua influência na estabilidade sob ruído e vibração reais. No exemplo da seção IV-A.1 (p. 13 do manuscrito), o erro normalizado de covariância cai de aproximadamente 0,050 para 0,0008: um erro mais de 60 vezes menor, específico daquela distribuição. A Fig. 1 (p. 14) também mostra aumento dos erros para maiores desvios de atitude, coerente com a aproximação de primeira ordem. O artigo valida o método matemático por Monte Carlo, não o desempenho físico do Crazyflie em particular.

**Relação com o produto:** a documentação do estimador EKF da Bitcraze cita diretamente esse artigo como referência de implementação [[12]](#ref-12). O filtro complementar é a configuração padrão documentada sem decks que exijam o EKF; por isso não se presume que o algoritmo esteja ativo em todas as unidades e situações.

### 3.2. Artigo sobre aplicação — Mapeamento colaborativo

**Referência IEEE [[25]](#ref-25):** C. Friess, V. Niculescu, T. Polonelli, M. Magno e L. Benini, “Fully Onboard SLAM for Distributed Mapping With a Swarm of Nano-Drones,” *IEEE Internet of Things Journal*, vol. 11, no. 20, pp. 32363–32380, 2024, doi: [10.1109/JIOT.2024.3367451](https://doi.org/10.1109/JIOT.2024.3367451).

**Base e busca:** Scopus [[22]](#ref-22), consulta em 04/12/2026. Termos: `Fully Onboard SLAM for Distributed Mapping With a Swarm of Nano-Drones`. Refinamento por seleção manual: artigo de periódico de 2024, de Friess et al., identificado no segundo resultado entre dois. O critério temático foi a aplicação experimental do Crazyflie 2.1. A publicação final é identificada pelo [DOI](https://doi.org/10.1109/JIOT.2024.3367451) e pelo [registro IEEE Xplore](https://ieeexplore.ieee.org/document/10440144/); a análise utiliza o manuscrito aberto v2 [[25]](#ref-25).

**Resumo (até 10 linhas):** O estudo desenvolve mapeamento distribuído por nanodrones com recursos computacionais restritos. O Crazyflie 2.1 recebe sensores de distância adicionais, e algoritmos de alinhamento de medidas (ICP) e localização e mapeamento simultâneos (SLAM) são executados no microcontrolador. Os ensaios cooperativos em três labirintos, com até quatro aeronaves, reportam erros RMS de mapeamento de 11,6 a 15,9 cm após otimização. O aumento do número de agentes reduziu o tempo de mapeamento nas condições experimentais.

**Análise crítica:** A pergunta central é se um conjunto de nanodrones consegue produzir mapas cooperativamente com processamento embarcado, sem depender de infraestrutura externa para o mapeamento. A relevância está em permitir autonomia com restrições de massa, energia e memória. Na seção VI-E da versão aberta, os autores apontam limites de área mapeável impostos pela RAM e pela distância entre poses, além das restrições do sensoriamento ToF. A seção VI-D reporta até 7,882 s para otimizar 176 poses e 32 restrições; durante essa operação, os drones precisam aguardar em voo estacionário. Esse custo mostra o compromisso entre precisão, memória e tempo de missão. Uma questão adicional é como o desempenho mudaria com obstáculos dinâmicos, perda de comunicação ou ambientes menos estruturados. Os experimentos com quatro drones não comprovam por si só desempenho idêntico em enxames maiores.

**Resultados quantitativos:** a seção VI-C.1 e a Tabela III (p. 13 do manuscrito) permitem comparar os erros RMS de mapeamento antes e depois do SLAM nos três experimentos:

| Experimento | Drones | Sem SLAM (cm) | Com SLAM (cm) |
|:--|--:|--:|--:|
| 1 | 2 | 14,4 | 11,6 |
| 2 | 2 | 30,9 | 13,1 |
| 2 | 4 | 22,5 | 14,5 |
| 3 | 2 | 25,3 | 15,9 |
| 3 | 4 | 17,9 | 12,7 |

Fonte: Friess et al. [[25]](#ref-25), seção VI-C.1 (experimento 1) e Tabela III (experimentos 2 e 3). A tabela acima apresenta apenas o erro de mapeamento, não o erro de estimação de pose. No experimento 2, o tempo caiu de 328 s para 158 s (redução de 51,8%); no experimento 3, de 187 s para 150 s (19,8%). O ganho depende da geometria e das trajetórias; dobrar o número de drones não implica necessariamente reduzir o tempo pela metade. O sistema Vicon foi empregado para obter a referência experimental (ground truth), não para executar o mapeamento embarcado. Os 20 agentes e a área de cerca de 180 m² correspondem à análise de capacidade sob hipóteses dos autores, não a ensaios de voo com 20 drones. As medidas são dos pesquisadores, não do grupo. A análise utiliza o manuscrito arXiv v2 de 31/05/2025, mantendo a referência da publicação de 2024.

**Relação com o produto:** a seção III da versão aberta identifica explicitamente o Crazyflie 2.1 equipado com Flow-deck v2 e um módulo personalizado de quatro sensores ToF. O estudo demonstra o potencial de expansão e processamento local da plataforma; não significa que a unidade de fábrica possua esses sensores ou execute SLAM de forma nativa.

## 4. Conclusão

O Crazyflie 2.1 ilustra a integração de eletrônica, processamento digital, sensoriamento, comunicação e controle em um produto real. A divisão de responsabilidades entre o STM32 e o nRF51822 permite dedicar recursos às tarefas de voo e às de conectividade e energia. A arquitetura aberta possibilita relacionar os componentes e interfaces aos conceitos de sistemas embarcados estudados na disciplina.

Os dois artigos complementam essa caracterização em níveis diferentes: o primeiro fundamenta a estimação de orientação e o segundo demonstra uma aplicação de mapeamento colaborativo com processamento local. Trata-se de estudo documental; não foram realizados ensaios físicos, desmontagem ou medições próprias. Os valores publicados pelos fabricantes e pesquisadores não são resultados experimentais do grupo.

## Referências

Fontes técnicas consultadas em 04/12/2026. As referências [[24]](#ref-24) [[25]](#ref-25) correspondem aos artigos discutidos na seção 3.

<a name="ref-01"></a>

**[1]** Bitcraze AB, [Crazyflie 2.1 — página do produto](https://www.bitcraze.io/products/old-products/crazyflie-2-1/).

<a name="ref-02"></a>

**[2]** Bitcraze AB, [Datasheet Crazyflie 2.1, rev. 3 — PDF oficial](https://www.bitcraze.io/documentation/hardware/crazyflie_2_1/crazyflie_2_1-datasheet.pdf).

<a name="ref-03"></a>

**[3]** Bitcraze AB, [Crazyflie 2.1 — esquemáticos, rev. B, três folhas, 07 dez. 2018](https://www.bitcraze.io/documentation/hardware/crazyflie_2_1/crazyflie_2.1_schematics_rev.b.pdf).

<a name="ref-04"></a>

**[4]** Bitcraze AB, [Crazyflie 2.1 — loja oficial](https://store.bitcraze.io/products/crazyflie-2-1).

<a name="ref-05"></a>

**[5]** Bitcraze AB, [Hardware Architecture of the Crazyflie 2.x](https://www.bitcraze.io/documentation/system/platform/cf2-architecture/).

<a name="ref-06"></a>

**[6]** STMicroelectronics, [STM32F405RG — especificações do componente](https://www.st.com/en/microcontrollers-microprocessors/stm32f405rg.html).

<a name="ref-07"></a>

**[7]** Nordic Semiconductor, [nRF51822 — especificações do SoC](https://www.nordicsemi.com/Products/nRF51822).

<a name="ref-08"></a>

**[8]** Bitcraze AB, [Crazyflie firmware — config.h](https://github.com/bitcraze/crazyflie-firmware/blob/master/src/config/config.h).

<a name="ref-09"></a>

**[9]** Bitcraze AB, [Adding a new system task](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/development/systemtask/).

<a name="ref-10"></a>

**[10]** Bitcraze AB, [Memory management](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/development/memory_management/).

<a name="ref-11"></a>

**[11]** Bitcraze AB, [Firmware do nRF51](https://github.com/bitcraze/crazyflie2-nrf-firmware); [instruções de build e SoftDevice](https://github.com/bitcraze/crazyflie2-nrf-firmware/blob/master/docs/build/build.md); [mapa de memória](https://github.com/bitcraze/crazyflie2-nrf-firmware/blob/master/crazyflie2_nrf_firmware.ld); [programa principal](https://github.com/bitcraze/crazyflie2-nrf-firmware/blob/master/src/main.c).

<a name="ref-12"></a>

**[12]** Bitcraze AB, [State estimation](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/sensor-to-control/state_estimators/).

<a name="ref-13"></a>

**[13]** Bitcraze AB, [Controllers in the Crazyflie](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/sensor-to-control/controllers/).

<a name="ref-14"></a>

**[14]** Bitcraze AB, [Syslink protocol](https://www.bitcraze.io/documentation/repository/crazyflie2-nrf-firmware/master/protocols/syslink/).

<a name="ref-15"></a>

**[15]** Bitcraze AB, [CRTP — Communication with the Crazyflie](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/crtp/).

<a name="ref-16"></a>

**[16]** Bitcraze AB, [Crazyflie 2.X BLE Protocol](https://www.bitcraze.io/documentation/repository/crazyflie2-nrf-firmware/master/protocols/ble/).

<a name="ref-17"></a>

**[17]** Bitcraze AB, [Expansion decks of the Crazyflie 2.x](https://www.bitcraze.io/documentation/system/platform/cf2-expansiondecks/).

<a name="ref-18"></a>

**[18]** Bitcraze AB, [Firmware principal](https://github.com/bitcraze/crazyflie-firmware) e [bootloader do nRF51](https://github.com/bitcraze/crazyflie2-nrf-bootloader).

<a name="ref-19"></a>

**[19]** Bitcraze AB, [The supervisor](https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/supervisor/).

<a name="ref-20"></a>

**[20]** Bitcraze AB, [Micro SD card deck](https://www.bitcraze.io/products/micro-sd-card-deck/).

<a name="ref-21"></a>

**[21]** Bitcraze AB, [Component explanation of the Crazyflie 2.x](https://www.bitcraze.io/documentation/system/platform/cf2-components/).

<a name="ref-22"></a>

**[22]** Elsevier, [Scopus — base de pesquisa bibliográfica](https://www.scopus.com/). Consulta institucional pela USP em 04/12/2026; registros dos artigos [[24]](#ref-24) e [[25]](#ref-25) confirmados por pesquisa de título, resumo e palavras-chave.

<a name="ref-23"></a>

**[23]** Bitcraze AB, [Crazyflie 2.1 — Component Placement](https://www.bitcraze.io/documentation/hardware/crazyflie_2_1/cf2.1_component_placement.pdf).

<a name="ref-24"></a>

**[24]** M. W. Mueller, M. Hehn e R. D’Andrea, “Covariance Correction Step for Kalman Filtering with an Attitude,” *Journal of Guidance, Control, and Dynamics*, vol. 40, no. 9, pp. 2301–2306, 2017. [DOI](https://doi.org/10.2514/1.G000848) · [Manuscrito dos autores](https://hiperlab.berkeley.edu/wp-content/uploads/2018/05/2016_CovarianceCorrectionStepForKalmanFilteringWithAnAttitude.pdf).

<a name="ref-25"></a>

**[25]** C. Friess, V. Niculescu, T. Polonelli, M. Magno e L. Benini, “Fully Onboard SLAM for Distributed Mapping With a Swarm of Nano-Drones,” *IEEE Internet of Things Journal*, vol. 11, no. 20, pp. 32363–32380, 2024. [DOI](https://doi.org/10.1109/JIOT.2024.3367451) · [Manuscrito v2](https://arxiv.org/abs/2309.03678v2).
