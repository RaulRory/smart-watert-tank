# Regras de negócio — domínio e notificação

**Referência:** US01–US21 em andamento · 31/12/2026  
**Escopo:** monitoramento de caixas de seção retangular constante; não inclui avaliação hidráulica da instalação, automação da bomba ou integração real com sensores.

## 1. Dados e premissas

| Propriedade | Configuração de referência | Natureza |
|---|---:|---|
| Comprimento interno | 125 cm | Geometria |
| Largura interna | 116 cm | Geometria |
| Altura física | 67 cm | Geometria |
| Altura do ladrão | 62,5 cm | Característica física |
| Limite de abastecimento | 59 cm | Política operacional |
| Nível baixo | 20 cm | Política de monitoramento |
| Pré-alerta | 55 cm | Política de monitoramento |
| Nível crítico | 61 cm | Política de monitoramento |
| Vazão real medida | 430–490 L/h | Dado experimental informado |
| Vazão de referência | 460 L/h | Cenário ilustrativo |
| Vazão nominal da bomba | 1.700 L/h | Etiqueta, não vazão efetiva |
| Bomba / desnível | Ferrari 1/2 cv, 220 V / ~10 m | Contexto da instalação |

Os valores da caixa não são constantes universais. São parâmetros de criação de `WaterTank` e `WaterLevelPolicy`, ou entradas para cada cálculo. A área interna de 125 × 116 cm é assumida constante. Paredes inclinadas, cantos arredondados e outras geometrias exigem outro modelo ou calibração de volume.

O nível é a altura da água **a partir do fundo da caixa**, em centímetros. A leitura bruta de distância do sensor não é o nível: a conversão deve considerar a montagem e a calibração.

A vazão líquida (L/h) é entrada menos saída. A estimativa não presume que o sensor ou a bomba já esteja integrado. A regra aproximada antiga de 2 min/cm é útil manualmente, mas o software utiliza a vazão informada.

## 2. Glossário / linguagem ubíqua

| Termo | Significado |
|---|---|
| `WaterTank` | Modelo geométrico e operacional de uma caixa configurada |
| `WaterLevelPolicy` | Política de classificação baseada em alturas configuradas |
| `WaterLevelStatus` | Vocabulário de seis classificações |
| `volume_at(level)` | Volume em determinada altura, real ou hipotética |
| Physical capacity | Volume até a borda física; não é objetivo normal |
| Overflow capacity | Volume teórico até a altura do ladrão |
| Operational capacity | Volume desejado no enchimento normal |
| Remaining volume | Litros que ainda faltam até o limite operacional |
| Fill percentage | Relação entre volume informado e capacidade operacional |
| Net flow | Variação líquida de volume, em L/h |
| Filling time | Tempo estimado até o limite operacional |
| Time until overflow | Tempo estimado até a altura do ladrão; não confirma água extravasando |

## 3. Regras rastreáveis às User Stories

| US | Regra e contrato público | Exemplo ou critério |
|---|---|---|
| US01 | `liters_per_centimeter()`: comprimento × largura / 1000 | 14,5 L/cm; 100 × 100 cm → 10 L/cm |
| US02 | As dimensões devem ser números finitos e positivos (reforçada na US12) | zero, negativo, NaN e infinito → ValueError |
| US03 | `physical_capacity()`: volume na altura física | 67 cm → 971,5 L |
| US04 | `volume_at(level)`: volume na altura dada; 0 ≤ nível ≤ altura física | 26 cm → 377 L; -1 e 68 → ValueError |
| US05 | `0 < overflow_height < height`; `overflow_capacity()` | 62,5 cm → 906,25 L |
| US06 | `0 < operational_height < overflow_height`; `operational_capacity()` | 59 cm → 855,5 L |
| US07 | `remaining_volume(level)`: máximo entre 0 e a diferença de volumes | 26 cm → 478,5 L; 61 cm → 0 L |
| US08 | `fill_percentage(level)`: volume / capacidade operacional × 100 | 29,5 cm → 50%; 61 cm → 103,39% |
| US09 | `classify(level)`: classificação por limites configuráveis | 61 cm → CRITICAL |
| US10 | `filling_time_minutes(level, net_flow_lph)`: tempo até operacional | 26 cm, 460 L/h → 62,41 min |
| US11 | `time_until_overflow_minutes(level, net_flow_lph)`: tempo até ladrão | 61 cm, 460 L/h → 2,84 min |
| US12 | Rejeitar valores não finitos nas dimensões e na vazão; manter níveis válidos e contratos de tempo | NaN/inf → ValueError; vazão líquida -40 → válida |

### 3.1. Geometria e capacidades

1 litro = 1.000 cm³.

```text
L_cm = comprimento_cm × largura_cm / 1000
V(h) = L_cm × h
V_física = V(altura_física)
V_ladrão = V(altura_ladrão)
V_operacional = V(altura_operacional)
V_restante = max(0, V_operacional - V(nível))
P = V(nível) / V_operacional × 100
```

A capacidade operacional é a referência de 100%. Percentuais acima de 100% são legítimos e devem ser preservados no domínio. A apresentação pode limitar visualmente uma barra a 100%, mas deve mostrar a informação real e o risco correspondente.

Não há arredondamento intencional dentro do domínio; formatação é responsabilidade de quem consome o resultado.

## 4. Limites e classificações (US09)

Invariante de configuração:

```text
0 < low_level < almost_full_level < operational_height
  < critical_level < overflow_height < height
```

A tabela abaixo usa a configuração da caixa de referência.

| Intervalo de nível (cm) | Estado | Interpretação e comunicação |
|---|---|---|
| 0 ≤ h ≤ 20 | LOW_LEVEL | Nível baixo; verificar necessidade de abastecer |
| 20 < h < 55 | NORMAL | Monitoramento normal |
| 55 ≤ h < 59 | ALMOST_FULL | Pré-alerta se estiver abastecendo |
| 59 ≤ h < 61 | FULL | Limite operacional atingido; avisar para desligar se a bomba estiver ligada |
| 61 ≤ h < 62,5 | CRITICAL | Urgente: verificar e interromper abastecimento se estiver ativo |
| 62,5 ≤ h ≤ 67 | OVERFLOW | Altura do ladrão atingida; emergência e verificação |
| h fora de [0, 67] ou não finito | Inválido | ValueError; a aplicação tratará a falha |

`WaterLevelPolicy` classifica a leitura, não comanda a bomba nem envia mensagens. A decisão de notificar e considerar a situação informada da bomba está implementada em NotificationPolicy; NotifyWaterLevel deduplica o alerta ativo em memória. O código atual não define um estado SENSOR_ERROR; uma leitura inválida gera exceção.

O intervalo de 5–10 cm entre o ladrão e a borda, discutido como possível recomendação de instalação, **não foi incorporado**. Sua aplicabilidade técnica não foi verificada. A caixa medida tem 4,5 cm. O monitoramento não deve recusar uma instalação representável somente por não cumprir uma recomendação de projeto. A aceitação matemática não é certificação de segurança hidráulica.

## 5. Vazão e retorno das estimativas (US10–US12)

```text
Q_líquida = Q_entrada - Q_saída
T_min = (V_restante / Q_líquida) × 60  (se Q_líquida > 0)
V_até_ladrão = max(0, V_ladrão - V(nível))
```

| Condição | Contrato de ambos os métodos de tempo |
|---|---|
| Nível inválido | ValueError |
| Vazão NaN, +inf ou -inf | ValueError, mesmo se o objetivo foi alcançado |
| Objetivo atingido ou ultrapassado e vazão finita | 0.0 |
| Objetivo não atingido e vazão líquida ≤ 0 | None (não há previsão finita sob a taxa atual) |
| Objetivo não atingido e vazão líquida > 0 | Minutos estimados, sem arredondamento de apresentação |

Vazões negativas representam consumo maior que entrada; não são necessariamente medições inválidas. `None` não significa caixa cheia, tempo zero, nem ausência garantida de risco futuro. A classificação deve funcionar independentemente da disponibilidade de vazão.

## 6. Cenários de referência para validação

Valores da caixa real configurada e vazão líquida constante de 460 L/h. Valores de tempo e percentual são arredondados somente nesta tabela.

| Nível (cm) | Volume (L) | Restante operacional (L) | % operacional | Estado | Até 59 cm (min) | Até 62,5 cm (min) |
|---:|---:|---:|---:|---|---:|---:|
| 0 | 0 | 855,5 | 0,00 | LOW_LEVEL | 111,59 | 118,21 |
| 20 | 290 | 565,5 | 33,90 | LOW_LEVEL | 73,76 | 80,38 |
| 26 | 377 | 478,5 | 44,07 | NORMAL | 62,41 | 69,03 |
| 47 | 681,5 | 174 | 79,66 | NORMAL | 22,70 | 29,32 |
| 55 | 797,5 | 58 | 93,22 | ALMOST_FULL | 7,57 | 14,18 |
| 59 | 855,5 | 0 | 100,00 | FULL | 0 | 6,62 |
| 60 | 870 | 0 | 101,69 | FULL | 0 | 4,73 |
| 61 | 884,5 | 0 | 103,39 | CRITICAL | 0 | 2,84 |
| 62 | 899 | 0 | 105,08 | CRITICAL | 0 | 0,95 |
| 62,5 | 906,25 | 0 | 105,93 | OVERFLOW | 0 | 0 |
| 67 | 971,5 | 0 | 113,56 | OVERFLOW | 0 | 0 |

## 7. Margens e limites de segurança

| Intervalo | Altura | Volume teórico | Tempo com 490 L/h e consumo zero |
|---|---:|---:|---:|
| Pré-alerta → operacional | 4 cm | 58 L | 7,10 min |
| Operacional → ladrão | 3,5 cm | 50,75 L | 6,21 min |
| Crítico → ladrão | 1,5 cm | 21,75 L | 2,66 min |
| Ladrão → borda física | 4,5 cm | 65,25 L | Não inferir tempo: o escoamento do ladrão altera a vazão efetiva |

São estimativas condicionais, não margens garantidas. O alerta de 59 cm é de desligamento, e o de 61 cm é urgente — não se deve aguardar o alerta crítico para desligar a bomba. A instalação e as próximas entregas precisam considerar erro de leitura, latência, ondas na superfície, indisponibilidade de rede e tempo de resposta humano. Proteção física independente e revisão da instalação permanecem necessárias. O escopo não inclui operar a bomba de 220 V.



## 8. Política de notificação (US14–US18)

Contrato observado em `NotificationPolicy.message_for(status, pump_running)`:

| Estado | Bomba ligada (True) | Desligada (False) | Desconhecida (None) |
|---|---|---|---|
| LOW_LEVEL | Sem alerta | Avisar para verificar necessidade de ligar | Avisar para verificar necessidade de ligar |
| NORMAL | Sem alerta | Sem alerta | Sem alerta |
| ALMOST_FULL | Pré-alerta de interrupção | Sem alerta | Pré-alerta de interrupção |
| FULL | Avisar para desligar se ligada | Sem alerta | Avisar para desligar se ligada |
| CRITICAL | URGENTE | URGENTE | URGENTE |
| OVERFLOW | EMERGÊNCIA | EMERGÊNCIA | EMERGÊNCIA |

CRITICAL e OVERFLOW não são suprimidos pela informação de bomba desligada. Uma classificação desconhecida gera ValueError. Estado desconhecido significa ausência de informação, não bomba desligada. A aplicação não modifica o estado físico da bomba.

### Emissão e deduplicação

- A chave do alerta ativo é `(status, message)` (ou None se não há mensagem).
- A mesma chave já entregue não é reenviada a cada leitura; alterações de nível dentro do mesmo estado não bastam por si sós para reenviar.
- Uma transição de chave, inclusive para None, rearma a emissão. Se o notificador levantar exceção, a entrega não é marcada como concluída e outra execução pode tentar de novo.
- Estado mantido na instância; reinício perde deduplicação. Não há lembretes periódicos, histerese, armazenamento de alertas, confirmação humana ou garantia de entrega.
- Uma leitura inválida deve interromper o ciclo como erro, nunca virar nível zero ou reutilizar relatório antigo como se fosse atual. O runner atualmente só registra falha de leitura no console; alerta de indisponibilidade e identificação da última leitura válida permanecem pendentes.

### Conversão técnica (não é regra de domínio)

Distância = pulso × 0,0343 / 2 (cm, pulso em µs); nível = altura do sensor em relação ao fundo − distância. A constante acústica é uma aproximação; condições ambientais e calibração podem afetá-la. O módulo de conversão de nível falta no ZIP; a recuperação proposta centraliza essa geometria, rejeita configurações ou distâncias inválidas sem truncar o nível e conserva exatamente os limites de negócio acima. O domínio não conhece os GPIOs, a faixa nominal do AJ-SR04M ou a altura do sensor.

A altura de sensor de 90 cm usada nos testes é ilustrativa. A instalação real está pendente de medidas e teste de água. Não tratar tolerância matemática de testes (0,02 cm) como precisão física do sensor.
