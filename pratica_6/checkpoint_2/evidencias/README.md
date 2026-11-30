# Evidências experimentais — 30/11/2026

| Arquivo | Registro |
|:--|:--|
| [serial_minimo.png](serial_minimo.png) | ADC 0, PWM 0/255 |
| [serial_intermediario.png](serial_intermediario.png) | ADC 1975–1999, PWM 123–124/255 |
| [serial_maximo.png](serial_maximo.png) | ADC 4095, PWM 255/255 |
| [montagem_led_apagado.jpeg](montagem_led_apagado.jpeg) | Montagem com LED apagado |
| [montagem_led_maximo.jpeg](montagem_led_maximo.jpeg) | Montagem com LED verde aceso |
| [testes_modelo.txt](testes_modelo.txt) | Registro histórico preservado: cinco testes originais aprovados |
| [testes_revisados.txt](testes_revisados.txt) | Nova suíte: oito testes aprovados; resultados das mutações em memória |

As cinco imagens foram fornecidas pelo grupo. A fotografia do LED apagado foi rotacionada em 90° para apresentação horizontal; essa versão já havia sido regravada em JPEG. Na revisão final, os metadados pessoais foram removidos das cópias destinadas à publicação, sem recomprimir os dados de imagem: as dimensões e os pixels decodificados foram preservados em relação ao início desta revisão. A foto apagada já não continha EXIF; a foto acesa teve seu EXIF removido. O conteúdo experimental não foi alterado. O perfil de cor ICC foi mantido para preservar a apresentação.

Os três prints registram COM5, 115200 baud, núcleos 0/1, 50 registros recebidos por relatório, zero perdas reportadas e idade máxima reportada de 0 ms. A primeira janela não contabiliza perdas anteriores; o contador não mede atrasos sem produção de amostras. A idade começa após a leitura ADC e termina após a chamada de atualização PWM; zero não representa latência física nula.

As fotografias mostram os estados visuais extremos; não medem luminosidade ou duty cycle. Os testes Python não são medições de tempo real nem ensaios físicos. Os números históricos de compilação foram informados pelo grupo; não há captura ou log dessa compilação nestes arquivos.

A remoção de metadados das cópias atuais não elimina versões anteriores do histórico Git. Esse histórico deve ser tratado separadamente, mediante autorização; não foi reescrito nesta revisão.
