"""Testes de bancada lógica, executáveis no PC sem ESP32.

Não substituem compilação com o core Arduino-ESP32 nem ensaio em hardware.
"""
from pathlib import Path
import unittest

ADC_MAX = 4095
PWM_MAX = 255


def adc_to_duty(raw: int) -> int:
    bounded = min(raw, ADC_MAX)
    return (bounded * PWM_MAX + ADC_MAX // 2) // ADC_MAX


class TesteModeloRTOS(unittest.TestCase):
    def test_extremos(self):
        self.assertEqual(adc_to_duty(0), 0)
        self.assertEqual(adc_to_duty(4095), 255)

    def test_meio(self):
        self.assertEqual(adc_to_duty(2048), 128)

    def test_toda_faixa_12_bits(self):
        duties = [adc_to_duty(raw) for raw in range(4096)]
        self.assertTrue(all(0 <= duty <= 255 for duty in duties))
        self.assertTrue(all(a <= b for a, b in zip(duties, duties[1:])))

    def test_sem_limite_excedido(self):
        self.assertEqual(adc_to_duty(5000), 255)

    def test_invariantes_estruturais(self):
        arquivo = Path(__file__).resolve().parents[1] / "firmware_esp32" / "firmware_esp32.ino"
        texto = arquivo.read_text(encoding="utf-8")
        for simbolo in (
            "xTaskCreatePinnedToCore", "xQueueCreate", "xQueueOverwrite",
            "xQueueReceive", "vTaskDelayUntil", "kAdcCore = 0",
            "kPwmCore = 1", "kAdcPriority = 3", "kPwmPriority = 1",
            "analogRead(kAdcPin)", "writePwm(duty)",
        ):
            with self.subTest(simbolo=simbolo):
                self.assertIn(simbolo, texto)


if __name__ == "__main__":
    unittest.main()
