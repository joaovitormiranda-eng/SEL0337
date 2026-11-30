/*
 * SEL0337 - Projetos em Sistemas Embarcados
 * Pratica 6 - Checkpoint 2 | FreeRTOS e ESP32 dual-core
 *
 * Aplicacao: potenciometro controla o brilho de um LED externo via PWM.
 * Task ADC (prioridade 3, core 0): amostra GPIO34 a cada 20 ms.
 * Task PWM (prioridade 1, core 1): recebe amostra por fila, atualiza GPIO25
 * e apresenta telemetria no Serial Monitor a cada ~1000 ms.
 *
 * Alvos: ESP32 classico dual-core (DevKit V1 / WROOM-32), Arduino-ESP32 2.x/3.x.
 * Ligacoes: potenciometro entre 3V3 e GND, cursor no GPIO34;
 * GPIO25 -> resistor 330 ohms -> anodo LED; catodo -> GND.
 *
 * Autores: Joao Vitor Miranda Sousa (14802702),
 * Fernando Shoji Ogusuku (15636682),
 * Eduardo Yumoto Carvalheira (15636150).
 */

#include <Arduino.h>
#include <esp_arduino_version.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"

namespace {
constexpr uint8_t kAdcPin = 34;       // ADC1; pino exclusivamente de entrada.
constexpr uint8_t kLedPin = 25;       // Saida PWM externa.
constexpr uint8_t kPwmChannel = 0;   // Apenas Arduino-ESP32 2.x.
constexpr uint8_t kPwmBits = 8;
constexpr uint32_t kPwmFrequencyHz = 5000;
constexpr uint16_t kAdcMax = 4095;
constexpr uint16_t kPwmMax = 255;
constexpr uint32_t kSamplePeriodMs = 20;
constexpr uint32_t kTelemetryPeriodMs = 1000;
constexpr uint32_t kTaskStackBytes = 4096; // Espressif: bytes, nao words.
constexpr UBaseType_t kAdcPriority = 3;
constexpr UBaseType_t kPwmPriority = 1;
constexpr BaseType_t kAdcCore = 0;
constexpr BaseType_t kPwmCore = 1;

struct AdcSample {
  uint16_t raw;
  uint32_t sequence;
  TickType_t sampledAt;
  uint8_t actualCore; // Nucleo medido durante a aquisicao.
};

QueueHandle_t sampleQueue = nullptr;
TaskHandle_t adcTaskHandle = nullptr;
TaskHandle_t pwmTaskHandle = nullptr;

// Sem float: operacao limitada, 12 bits ADC -> 8 bits PWM, com arredondamento.
uint8_t adcToDuty(const uint16_t raw) {
  const uint32_t bounded = (raw > kAdcMax) ? kAdcMax : raw;
  return static_cast<uint8_t>((bounded * kPwmMax + kAdcMax / 2U) / kAdcMax);
}

bool configurePwm() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  // Core >= 3: configuracao pelo GPIO; canal alocado automaticamente.
  return ledcAttach(kLedPin, kPwmFrequencyHz, kPwmBits);
#else
  // Core 2.x: configuracao por canal e associacao posterior ao pino.
  const double actualFreq = ledcSetup(kPwmChannel, kPwmFrequencyHz, kPwmBits);
  if (actualFreq <= 0.0) {
    return false;
  }
  ledcAttachPin(kLedPin, kPwmChannel);
  return true;
#endif
}

void writePwm(const uint8_t duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(kLedPin, duty);
#else
  ledcWrite(kPwmChannel, duty);
#endif
}

void taskAdc(void *parameters) {
  (void)parameters;
  TickType_t lastWake = xTaskGetTickCount();
  uint32_t sequence = 0;

  for (;;) {
    AdcSample sample{};
    sample.raw = static_cast<uint16_t>(analogRead(kAdcPin));
    sample.sampledAt = xTaskGetTickCount();
    sample.sequence = ++sequence;
    sample.actualCore = static_cast<uint8_t>(xPortGetCoreID());

    // Fila de tamanho 1: substitui dado antigo pelo mais recente.
    // Nao ha leitura de dado compartilhado sem sincronizacao.
    xQueueOverwrite(sampleQueue, &sample);
    vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(kSamplePeriodMs));
  }
}

void taskPwm(void *parameters) {
  (void)parameters;
  AdcSample sample{};
  uint32_t lastReportMs = millis();
  uint32_t lastSequence = 0;
  uint32_t receivedInPeriod = 0;
  uint32_t peakAgeMs = 0;

  for (;;) {
    // Espera passiva: a task nao consome CPU enquanto nao existe amostra.
    if (xQueueReceive(sampleQueue, &sample, portMAX_DELAY) != pdTRUE) {
      continue;
    }

    const uint8_t duty = adcToDuty(sample.raw);
    writePwm(duty);
    ++receivedInPeriod;

    const uint32_t ageMs =
        static_cast<uint32_t>(xTaskGetTickCount() - sample.sampledAt) *
        portTICK_PERIOD_MS;
    if (ageMs > peakAgeMs) {
      peakAgeMs = ageMs;
    }

    const uint32_t nowMs = millis();
    if (nowMs - lastReportMs >= kTelemetryPeriodMs) {
      // Debug limitado a ~1 Hz para nao sobrecarregar o escalonamento.
      const uint32_t skipped = (lastSequence == 0U)
          ? 0U
          : (sample.sequence - lastSequence - receivedInPeriod);
      Serial.printf(
          "[RTOS] ADC=%4u | PWM=%3u/255 (%3u%%) | "
          "core_ADC=%d core_PWM=%d | amostras=%lu | perdidas=%lu | idade_max=%lu ms\n",
          static_cast<unsigned>(sample.raw),
          static_cast<unsigned>(duty),
          static_cast<unsigned>((static_cast<uint32_t>(duty) * 100U) / kPwmMax),
          static_cast<int>(sample.actualCore),
          static_cast<int>(xPortGetCoreID()),
          static_cast<unsigned long>(receivedInPeriod),
          static_cast<unsigned long>(skipped),
          static_cast<unsigned long>(peakAgeMs));
      lastReportMs = nowMs;
      lastSequence = sample.sequence;
      receivedInPeriod = 0;
      peakAgeMs = 0;
    }
  }
}
}  // namespace

void setup() {
  Serial.begin(115200);
  delay(400); // Apenas inicializacao da porta serial, antes de criar tasks.

#if defined(CONFIG_FREERTOS_UNICORE) && CONFIG_FREERTOS_UNICORE
  Serial.println("[ERRO] Este projeto exige ESP32 dual-core. Selecione ESP32 Dev Module.");
  while (true) { delay(1000); }
#endif

  analogReadResolution(12);  // 0..4095
  analogSetPinAttenuation(kAdcPin, ADC_11db);
  pinMode(kAdcPin, INPUT);
  pinMode(kLedPin, OUTPUT);

  if (!configurePwm()) {
    Serial.println("[ERRO] Falha ao configurar LEDC PWM.");
    while (true) { delay(1000); }
  }
  writePwm(0);

  sampleQueue = xQueueCreate(1, sizeof(AdcSample));
  if (sampleQueue == nullptr) {
    Serial.println("[ERRO] Nao foi possivel criar fila FreeRTOS.");
    while (true) { delay(1000); }
  }

  Serial.println("===================================================");
  Serial.println("SEL0337 | Pratica 6 CP2 | FreeRTOS multicore");
  Serial.println("ADC GPIO34 -> fila tamanho 1 -> LED PWM GPIO25");
  Serial.println("Task ADC: prioridade 3 / core 0 / periodo 20 ms");
  Serial.println("Task PWM: prioridade 1 / core 1 / dirigida por fila");
  Serial.println("Serial Monitor: 115200 baud");
  Serial.println("===================================================");

  const BaseType_t adcCreated = xTaskCreatePinnedToCore(
      taskAdc, "LeituraADC", kTaskStackBytes, nullptr,
      kAdcPriority, &adcTaskHandle, kAdcCore);
  const BaseType_t pwmCreated = xTaskCreatePinnedToCore(
      taskPwm, "SaidaPWM", kTaskStackBytes, nullptr,
      kPwmPriority, &pwmTaskHandle, kPwmCore);

  if (adcCreated != pdPASS || pwmCreated != pdPASS) {
    Serial.println("[ERRO] Falha na criacao de uma das tasks.");
    if (adcTaskHandle != nullptr) { vTaskDelete(adcTaskHandle); }
    if (pwmTaskHandle != nullptr) { vTaskDelete(pwmTaskHandle); }
    writePwm(0);
    while (true) { delay(1000); }
  }
}

void loop() {
  // No Arduino-ESP32 o FreeRTOS ja gerencia as tasks criadas.
  // O loop padrao fica bloqueado e nao realiza trabalho concorrente.
  vTaskDelay(pdMS_TO_TICKS(1000));
}
