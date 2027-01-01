# Registro de hardware e bancada — US21

**Data:** 31/12/2026. Fonte: relatos, fotos e capturas do titular. Esta auditoria não teve acesso físico ao dispositivo. Não é um manual de instalação elétrica nem aprovação de segurança.

## Identificação e ambiente

| Item | Evidência informada |
|---|---|
| Placa | ESP32-WROOM-32; esptool identificou ESP32-D0WD-V3 rev. v3.0 |
| Flash | 4 MB |
| Porta serial Linux | /dev/ttyACM0; permissão dialout resolvida pelo titular |
| Firmware | MicroPython genérico, REPL funcional (v1.30.0 informado) |
| Sensor | AJ-SR04M, pinos 5V, TRIG/RX, ECHO/TX, GND visíveis |
| GPIO do teste | TRIG 25, ECHO 26 |
| Proteção testada | Titular confirmou divisor de tensão de dois resistores de 10 kΩ |
| Ferramentas | esptool, mpremote; dependências do computador, não da placa |

Não se conclui pela foto que a revisão/modo do sensor ou níveis elétricos são os especificados em todas as versões. Antes de instalar, validar documentação da placa e tensão de saída/entrada, margem lógica e alimentação. Não contornar o divisor e não conectar sinal de 5 V diretamente ao GPIO do ESP32. Não unir fontes positivas por tentativa; manter circuito de baixa tensão e protegido da umidade, sem interferência na rede de 220 V. A eletrônica não foi validada para uso permanente.

## Evolução dos testes

| Ensaio | Resultado informado | Interpretação |
|---|---|---|
| REPL e hello | Hello, Smart Water Tank! | MicroPython comunicando |
| Primeiras leituras | -2, raw REPL com reset/timeout | Falha de comunicação; não era nível zero |
| ECHO em repouso | Alternava 0 e 1, inclusive desconectado | Possível entrada flutuante/conexão; diagnóstico não conclusivo |
| Reorganização dos jumpers | 30 leituras ECHO=0 em repouso | Comportamento esperado em modo pulso |
| Distância ~60 cm até piso, mão segurando | Leituras iniciais aproximadamente 60,56–61,43 cm; LED azul piscando | Comunicação e resposta a movimento; não é calibração |
| Mudança manual de distância | Valores desceram para ~37–38 cm e variaram durante o movimento | Resposta coerente qualitativa |
| Distância de 97 cm | Adiada por falta de suporte em bancada | Pendente |
| Teste com lâmina d'água | Não reportado | Pendente |

Não aplicar compensação fixa de 1–2 cm a partir de referência movida à mão. A variação pode ser da montagem, aproximação de velocidade de som, geometria, reflexo ou medição de referência. A tolerância de 0,02 cm dos testes matemáticos não corresponde à precisão do sensor.

## Scripts existentes (run temporário pelo mpremote)

- `hello.py` — confirma comunicação e versão do sistema.
- `check_echo_idle.py` — mantém TRIG baixo e verifica ECHO.
- `read_distance.py` — pulso de 15 µs; timeout configurado de 60.000 µs; trata -2/-1, pulso não positivo, distância nominal 20–800 cm; aguarda 1 s entre iterações.
- `UltrasonicDistanceReader` — mesma lógica de conversão/validação, callable injetado em testes; ligação com GPIO ainda não encapsulada.

## Caixas de água e piso

A distância é o percurso de ultrassom no ar até a superfície. A geometria do nível não muda; reflexão, ondulação, espuma, condensação, obstruções, temperatura e água entrando podem afetar medidas. A altura de referência é da face do sensor ao fundo interno, não do piso externo ao teto. Usar referência independente e estável, sem expor a água a contaminação.

## Espaço atual e posição candidata

O titular informou caixa antiga de 125 × 116 × 67 cm, ladrão a 62,5 cm, tampa feita com telha e acesso difícil no centro sob telhado/vigas. Não é viável trocar material agora. Nova fotografia/medidas definirão viabilidade da posição. Não assumir tipo de material antigo pela foto, nem furar/cortar/lixar a caixa ou telha ou alterar estrutura; verificar com profissional caso seja necessário adaptar. A caixa deve permanecer fechada e a trajetória acústica livre; telha sólida não é passagem útil para a medição ultrassônica.

H=90 cm é cenário ilustrativo (23 cm acima da borda), não instalação escolhida. Com uma zona cega nominal de 20 cm ainda a confirmar:

| Nível de água (cm) | Distância teórica sensor–água (cm) |
|---:|---:|
| 0 | 90 |
| 20 | 70 |
| 55 | 35 |
| 59 | 31 |
| 61 | 29 |
| 62,5 | 27,5 |
| 67 | 23 |

Mesmo fora da zona cega nominal, feixe e ecos das paredes ou entrada de água podem tornar uma posição inadequada; confirmar na faixa toda. Não é suficiente adaptar matematicamente a altura. Se não houver passagem e montagem viáveis e seguras, estudar outro princípio de medição sem alterar domínio/porta.

## Critérios de aceite antes de uso real

- [ ] Medir altura disponível, trajeto livre, dimensões internas e posição do ladrão; preservar cobertura, higiene e acesso.
- [ ] Validar alimentação e interface elétrica com especificação da revisão da placa e sensor, montagem fixa e eletrônica protegida.
- [ ] Repetir bancada com suportes e referências conhecidas, incluindo 97 cm quando viável; registrar pulso, distância, temperatura quando possível, repetições e falhas.
- [ ] Medir sobre água em diferentes níveis seguros com referência independente; avaliar agitação e entrada de água, sem provocar transbordamento de propósito.
- [ ] Estimar erro, perda de leitura, latência e efeito de filtro/histerese; definir tolerância e margem de alerta compatíveis com 59 cm e 61 cm.
- [ ] Verificar indisponibilidade de sensor, rede, reinício e avisos; sem depender de uma notificação para proteção física.
- [ ] Ensaiar boot final com fonte adequada, sem computador e sem operar bomba automaticamente.

A distância crítica de 61 a 62,5 cm corresponde a apenas 21,75 L na geometria assumida — cerca de 2,66 min a 490 L/h sem consumo. É pequena frente a erro, latência e resposta humana. O desligamento deve ser orientado já no nível operacional, evitando confiar no alerta urgente como única proteção. A instalação não está validada.
