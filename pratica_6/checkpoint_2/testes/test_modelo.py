"""Modelo matemático e inspeção estrutural, sem executar firmware C++.

Domínio do modelo: inteiros de 0 a 65535 (uint16_t). As verificações de
estrutura não substituem compilação, testes funcionais C++ ou ensaio físico.
"""
from fractions import Fraction
from pathlib import Path
import re
import unittest

ADC_MAX = 4095
PWM_MAX = 255
FIRMWARE = Path(__file__).resolve().parents[1] / "firmware_esp32" / "firmware_esp32.ino"


def adc_to_duty(raw: int) -> int:
    bounded = min(raw, ADC_MAX)
    return (bounded * PWM_MAX + ADC_MAX // 2) // ADC_MAX


def duty_esperado(raw: int) -> int:
    """Oráculo racional: arredonda pela distância ao inteiro, sem float.

    Usa os limites da especificação, sem reutilizar a expressão ou as
    constantes do modelo testado. Empates seriam arredondados para cima.
    """
    proporcao = Fraction(min(raw, 4095), 4095) * 255
    inteiro, resto = divmod(proporcao.numerator, proporcao.denominator)
    return inteiro + int(2 * resto >= proporcao.denominator)


def codigo_estrutural(texto: str) -> str:
    """Exclui comentários e conteúdo de strings/chars antes da inspeção.

    Abrange a sintaxe presente neste sketch; não é um parser/preprocessador
    C++ e não determina se caminhos são alcançáveis ou funcionalmente corretos.
    """
    tokens = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*.*?\*/'
    return re.sub(tokens, lambda m: '""' if m[0][0] in "\"'" else "", texto, flags=re.S)


def corpo_funcao(codigo: str, nome: str) -> str:
    inicio = re.search(rf"\bvoid\s+{re.escape(nome)}\s*\([^)]*\)\s*\{{", codigo)
    if inicio is None:
        raise AssertionError(f"Definição de {nome} não encontrada")
    profundidade = 1
    for posicao in range(inicio.end(), len(codigo)):
        profundidade += (codigo[posicao] == "{") - (codigo[posicao] == "}")
        if profundidade == 0:
            return re.sub(r"\s+", "", codigo[inicio.end():posicao])
    raise AssertionError(f"Corpo de {nome} não delimitado")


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

    def test_mapeamento_exato_12_bits(self):
        for raw in range(4096):
            self.assertEqual(adc_to_duty(raw), duty_esperado(raw), f"ADC={raw}")

    def test_sem_limite_excedido(self):
        for raw in range(4096, 65536):
            self.assertEqual(adc_to_duty(raw), 255, f"Saturação: ADC={raw}")

    def test_invariantes_estruturais(self):
        codigo = codigo_estrutural(FIRMWARE.read_text(encoding="utf-8"))
        for nome, valor in {
            "kAdcPin": 34, "kLedPin": 25, "kAdcCore": 0, "kPwmCore": 1,
            "kAdcPriority": 3, "kPwmPriority": 1, "kSamplePeriodMs": 20,
            "kAdcMax": 4095, "kPwmMax": 255, "kPwmBits": 8,
            "kPwmFrequencyHz": 5000,
        }.items():
            with self.subTest(constante=nome):
                self.assertRegex(codigo, rf"\bconstexpr\s+\w+\s+{nome}\s*=\s*{valor}\s*;")
        setup = corpo_funcao(codigo, "setup")
        for tarefa, prioridade, handle, core in (
            ("taskAdc", "kAdcPriority", "adcTaskHandle", "kAdcCore"),
            ("taskPwm", "kPwmPriority", "pwmTaskHandle", "kPwmCore"),
        ):
            self.assertIn(
                f'xTaskCreatePinnedToCore({tarefa},"",kTaskStackBytes,nullptr,'
                f'{prioridade},&{handle},{core})', setup,
            )

    def test_comunicacao_e_periodicidade(self):
        codigo = codigo_estrutural(FIRMWARE.read_text(encoding="utf-8"))
        setup = corpo_funcao(codigo, "setup")
        adc = corpo_funcao(codigo, "taskAdc")
        pwm = corpo_funcao(codigo, "taskPwm")
        self.assertIn("sampleQueue=xQueueCreate(1,sizeof(AdcSample));", setup)
        self.assertIn("analogReadResolution(12);", setup)
        self.assertIn("analogRead(kAdcPin)", adc)
        self.assertIn("lastWake=xTaskGetTickCount();", adc)
        self.assertIn("xQueueOverwrite(sampleQueue,&sample);", adc)
        self.assertIn("vTaskDelayUntil(&lastWake,pdMS_TO_TICKS(kSamplePeriodMs));", adc)
        self.assertIn("xQueueReceive(sampleQueue,&sample,portMAX_DELAY)", pwm)
        self.assertIn("duty=adcToDuty(sample.raw);", pwm)
        self.assertIn("writePwm(duty);", pwm)

    def test_falhas_de_criacao(self):
        codigo = codigo_estrutural(FIRMWARE.read_text(encoding="utf-8"))
        setup = corpo_funcao(codigo, "setup")
        self.assertIn("if(sampleQueue==nullptr){", setup)
        self.assertIn("if(adcCreated!=pdPASS||pwmCreated!=pdPASS){", setup)
        self.assertIn("vTaskDelete(adcTaskHandle);", setup)
        self.assertIn("vTaskDelete(pwmTaskHandle);", setup)
        self.assertIn("writePwm(0);", setup)


if __name__ == "__main__":
    unittest.main()
