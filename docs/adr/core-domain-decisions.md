# ADRs — decisões arquiteturais do Core Domain

**Registro retrospectivo:** 28/12/2026  
**Fonte:** discussões de desenvolvimento US01–US12 e código do ZIP enviado. Não representa histórico de ADRs criados em cada commit. Os status abaixo descrevem a situação observada ou a decisão de escopo acordada nesta conversa.

Esta coleção documenta o contexto, alternativas, critérios, decisão, consequências e condições que justificariam mudar a arquitetura. As avaliações Alta/Média/Baixa são qualitativas, específicas deste MVP; não são pontuações universais de qualidade.

> **Nota de atualização (31/12/2026):** este arquivo é histórico, correspondente à auditoria do Core Domain de 28/12. As decisões posteriores, incluindo a execução parcial dos ADRs 002 e 015, estão em [ADRs de aplicação e hardware](application-and-hardware-decisions.md). Afirmações de ausência de integração abaixo referem-se àquele baseline, não ao snapshot atual.

## Índice

| ADR | Decisão | US | Status |
|---|---|---|---|
| 001 | Domain First e desenvolvimento incremental | US01–US12 | Adotada |
| 002 | Python, tipagem e ferramentas locais | US01–US12 | Adotada; MicroPython a validar |
| 003 | Dimensões configuráveis e invariantes no construtor | US01–US03, US12 | Adotada |
| 004 | Nível por argumento e modelo de volume | US04 | Adotada |
| 005 | Ladrão e capacidade operacional na caixa | US05–US06 | Adotada |
| 006 | Volume restante não negativo | US07 | Adotada |
| 007 | Percentual operacional sem truncamento | US08 | Adotada |
| 008 | Separar classificação em WaterLevelPolicy | US09 | Adotada |
| 009 | Status representados por constantes | US09 | Adotada |
| 010 | Vazão líquida como parâmetro; tempo em minutos | US10 | Adotada |
| 011 | Ausência de previsão representada por None | US10–US11 | Adotada |
| 012 | Centralizar algoritmos comuns privados | US07, US10–US11 | Adotada |
| 013 | Validar números finitos e preservar ValueError | US12 | Adotada com limites |
| 014 | Testes por exemplos, fronteiras e fixtures | US01–US12 | Adotada; Hypothesis adiado |
| 015 | Notificar por porta de saída, sem automatizar bomba | Fase 02+ | Planejada |

---

## ADR-001 — Domain First e entregas verticais

**Contexto.** O problema é bem definido pelas medidas de uma caixa, mas o sensor, a API de notificação e o formato de interface ainda não foram validados. Raul deseja implementar em pequenas etapas para compreender a arquitetura.

| Critério | Hardware primeiro | Todas as camadas de uma vez | Domain First + fatias verticais |
|---|---|---|---|
| Testar sem ESP32 | Difícil | Possível | Fácil |
| Validar cálculos isoladamente | Menor | Média | Alta |
| Evidenciar necessidades de abstração | Progressivo, com hardware | Menor | Alta |
| Infraestrutura prematura | Baixa | Alta | Baixa |
| Feedback do dispositivo real | Imediato | Variável | Posterior |

**Decisão.** Construir as regras conhecidas na Fase 01 com TDD; a Fase 02 entrega um fluxo real ou simulado ponta a ponta. Nenhum framework é necessário no domínio.

**Consequências.** Alta capacidade de testar e refatorar antes da integração. A validação do hardware é uma etapa futura obrigatória; não afirmar que os testes unitários demonstram precisão física.

**Revisitar:** se medições físicas revelarem novos comportamentos, corrigir o domínio com novos critérios de aceitação, em vez de preservá-lo artificialmente.

## ADR-002 — Python e ferramentas de desenvolvimento

**Contexto.** O projeto inicialmente cogitou C/C++, mas o usuário prefere desenvolver em Python. O trabalho é composto por poucos cálculos e eventual comunicação; o objetivo também é estudar arquitetura e TDD.

| Critério | C/C++ + testes nativos | MicroPython + CPython para testes |
|---|---|---|
| Controle de memória e temporização | Maior | Menor |
| Simplicidade para o usuário | Menor | Maior |
| Testes locais sem hardware | Possível | Possível, com Pytest |
| Tipagem/validação estática | Compilador | Type Hints + Mypy |
| Portabilidade de bibliotecas | Depende do firmware | Recursos do CPython podem faltar no MicroPython |

**Decisão.** Código do domínio em Python, Type Hints básicos, Pytest, Mypy strict e Ruff. MicroPython é alvo planejado para o ESP32, sujeito à verificação. Não adicionar ferramentas de desenvolvimento ao firmware.

**Consequências.** Melhor fluxo local; a análise estática não substitui validação de negócio. O uso de `float | None`, módulos e comportamento numérico requer teste de compatibilidade embarcada. Não há evidência de execução no ESP32.

**Revisitar:** após selecionar firmware e realizar testes de precisão, latência, memória e compatibilidade.

## ADR-003 — Geometria configurável e invariantes no construtor

**Contexto.** 14,5 L/cm é verdadeiro para a caixa de 125 × 116 cm, não para toda caixa. Dimensões inválidas comprometeriam todos os cálculos subsequentes.

| Critério | Constante fixa | Tipos primitivos + validação | TankDimensions Value Object |
|---|---|---|---|
| Diferentes caixas retangulares | Não | Sim | Sim |
| Simplicidade | Alta | Alta | Média |
| Encapsulamento de unidade | Baixo | Por nome/convenção | Alto |
| Novas classes | 0 | 0 | 1 |
| Adequação no momento inicial | Baixa | Alta | Média |

**Decisão.** Calcular litros por cm a partir das dimensões e proteger o construtor. A US02 começou com validação positiva; a US12 acrescentou `math.isfinite`. Capacidade física reutiliza a regra de volume.

**Consequências.** Não existe duplicação do valor 14,5. Tipos primitivos simplificam a primeira versão, mas não impedem por si sós troca de unidades ou entradas inesperadas em runtime.

**Revisitar:** novas geometrias, unidades, compartilhamento de dimensões entre objetos ou erros concretos de parametrização.

## ADR-004 — Nível como argumento de método; nomenclatura volume_at

**Contexto.** As dimensões são quase estáveis; o nível é medido continuamente. Não queremos introduzir estado desatualizado ou mutabilidade sem uma necessidade real.

| Critério | Nível armazenado na caixa | Nível como argumento | WaterLevelMeasurement |
|---|---|---|---|
| Consulta do último nível | Sim | Não | Sim, se armazenado |
| Mutação durante monitoramento | Sim | Não | Depende |
| Simplicidade | Média | Alta | Média/baixa |
| Simular várias leituras | Requer atualizações | Fácil | Fácil |
| Suporta timestamp e qualidade | Não naturalmente | Não | Sim |

**Decisão.** Receber `level` nas chamadas. Renomear `current_volume()` para `volume_at(level)` porque o cálculo vale inclusive para alturas hipotéticas e limites de capacidade.

**Consequências.** Operações determinísticas para uma configuração fixa; o domínio não mantém a última leitura. A aplicação/histórico poderá representar uma leitura futura com horário, qualidade e origem.

**Revisitar:** integração de sensor, detecção de leituras antigas ou persistência.

## ADR-005 — Ladrão e limite operacional como atributos

**Contexto.** O ladrão é físico. O limite normal de abastecimento é uma escolha operacional, mas ambos são usados em diversas regras matemáticas.

| Critério | Constantes | Argumentos em todos os métodos | Atributos de WaterTank | Objeto SafetyPolicy completo |
|---|---|---|---|---|
| Configurável por caixa | Não | Sim | Sim | Sim |
| Consistência entre cálculos | Baixa | Depende de cada chamada | Alta | Alta se integrado corretamente |
| Simplicidade | Alta | Média | Alta | Média |
| Separação física/operacional | Não | Alta | Parcial | Alta |
| Abstrações adicionais | 0 | 0 | 0 | ≥1 |

**Decisão.** Alternativa de atributos obrigatórios no construtor: `overflow_height` e `operational_height`; garantir 0 < operacional < ladrão < altura física. Sem valores universais padrão.

A recomendação discutida de 5–10 cm de afastamento do ladrão em relação à borda foi deixada de fora: a nossa própria caixa mede 4,5 cm. Ela não foi confirmada como exigência universal e o produto é de monitoramento, não certificação de instalação.

**Consequências.** Configuração coerente para calcular capacidades e estimativas. Uma configuração com margens pequenas pode ser válida para a modelagem, mas não necessariamente segura. O limite operacional ainda é mantido na caixa por pragmatismo.

**Revisitar:** política operacional variável por modo, requisito de margem mínima validada no hardware ou regras hidráulicas confirmadas.

## ADR-006 — Volume restante limitado a zero

**Contexto.** Ao ultrapassar 59 cm, o cálculo da diferença produz número negativo. O método pergunta quanto falta para abastecimento, não quanto excedeu o alvo.

| Critério | Diferença assinada | Exceção acima do alvo | Máximo entre 0 e diferença |
|---|---|---|---|
| Significa quantidade a adicionar | Ambíguo | Incompleto | Sim |
| Aceita leitura física acima do alvo | Sim | Não | Sim |
| Evita tempo negativo | Não | Parcial | Sim |
| Preserva excesso em outra consulta | Sim | Sim | Sim, com volume/percentual/estado |

**Decisão.** `remaining_volume(level)` retorna zero se o alvo está atingido ou ultrapassado. Nível fisicamente inválido continua sendo rejeitado.

**Consequências.** O contrato fica explícito e as previsões não se tornam negativas. Para identificar risco, consultar classificação e percentual, não somente o volume restante.

**Revisitar:** quando surgir necessidade explícita de um comportamento `excess_volume` ou margem até algum alvo.

## ADR-007 — Percentual operacional sem truncamento

**Contexto.** A capacidade física, a capacidade até o ladrão e a operacional produzem percentuais diferentes.

| Referência | 59 cm | 61 cm | Alinhamento com abastecimento desejado |
|---|---:|---:|---|
| Física (67 cm) | 88,06% | 91,04% | Baixo |
| Ladrão (62,5 cm) | 94,40% | 97,60% | Médio |
| Operacional (59 cm) | 100% | 103,39% | Alto |

| Critério | Limitar a 100% | Retornar percentual real |
|---|---|---|
| Barra visual direta | Fácil | Requer adaptação |
| Preserva excesso | Não | Sim |
| Separa apresentação de domínio | Não | Sim |

**Decisão.** `fill_percentage` divide volumes, não alturas, usa capacidade operacional como referência e não trunca nem arredonda. Em caixas de área constante, dividir alturas seria equivalente; a expressão em volumes explicita a regra e permite evolução se os cálculos geométricos mudarem.

**Consequências.** Barra visual poderá ser limitada pela camada de apresentação enquanto o percentual real e o status continuam disponíveis. A fórmula não adiciona suporte a outras geometrias por si só.

**Revisitar:** necessidade de exibir outros percentuais com nomes explícitos, sem substituir a semântica do atual.

## ADR-008 — Política de classificação independente

**Contexto.** A US09 trouxe novos limites de monitoramento e uma razão de mudança diferente da geometria. Adicioná-los todos a WaterTank deixaria o construtor maior e misturaria classificação com cálculo.

| Critério | Tudo em WaterTank | WaterLevelPolicy por composição | Policy + Domain Service |
|---|---|---|---|
| Novas classes de comportamento | 0 | 1 | ≥2 |
| Independência da política | Baixa | Alta | Alta |
| Evita configuração repetida | Sim | Sim, com referência à caixa | Depende |
| Testar classificação isoladamente | Sim | Sim | Sim |
| Complexidade no MVP | Baixa | Moderada | Alta |

**Decisão.** `WaterLevelPolicy` depende de `WaterTank`, nunca o inverso. A caixa expõe apenas as propriedades necessárias e o método `validate_level`. Verificar condições de maior gravidade primeiro; manter limites ordenados. Não mover o limite operacional para a política nesta fase, pois ele já governa capacidades e estimativas.

**Consequências.** Possibilidade de evoluir critérios de classificação sem alterar a geometria. Não há dependência circular. A classificação não é uma máquina de estados: não guarda histórico nem realiza transições temporais.

**Revisitar:** diferentes estratégias de classificação, necessidade de políticas independentes da instância da caixa ou modelagem mais rica de limites.

## ADR-009 — Status como constantes de string

**Contexto.** Strings literais dispersas criam risco de erros de digitação. Enum seria idiomático em CPython, mas não verificamos sua disponibilidade no firmware.

| Critério | Strings literais | Classe de constantes | Enum |
|---|---|---|---|
| Vocabulário centralizado | Não | Sim | Sim |
| Tipo fechado de estados | Não | Não | Maior |
| Dependência adicional no firmware | Não | Não | Pode exigir implementação/biblioteca |
| Simplicidade | Alta | Alta | Média |

**Decisão.** `WaterLevelStatus` como classe de constantes, retorno anotado como `str`.

**Consequências.** Vocabulário único com menor dependência, sem as garantias de tipo e imutabilidade de uma enumeração formal.

**Revisitar:** quando houver firmware escolhido ou necessidade de reforçar o contrato entre domínio, application e serialização.

## ADR-010 — Vazão líquida variável por chamada

**Contexto.** A bomba informa 1.700 L/h nominalmente, mas na instalação a vazão observada é 430–490 L/h. Consumo simultâneo pode reduzir a velocidade líquida de enchimento.

| Critério | Atributo da caixa | Parâmetro de vazão líquida | Entidade WaterPump | FlowRate Value Object |
|---|---|---|---|---|
| Modela cenário variável | Parcial | Sim | Sim | Sim |
| Simula sem bomba | Sim | Sim | Requer objeto | Sim |
| Novas classes | 0 | 0 | 1 | 1 |
| Encapsula unidade | Não | Nome do parâmetro | Possível | Sim |
| Adequação atual | Média | Alta | Baixa | Média |

**Decisão.** `net_flow_lph` é parâmetro, não atributo de WaterTank. Receber uma taxa líquida (entrada menos consumo) e retornar minutos. Os nomes `filling_time_minutes` e `time_until_overflow_minutes` deixam a unidade explícita.

**Consequências.** Permite simulação e futuras estimativas por variação de nível; não modela estado, potência ou eficiência da bomba. A taxa precisa ser informada por uma fonte apropriada. O cálculo presume constância durante o intervalo.

**Revisitar:** entidade de bomba, conversão de unidades, algoritmos com histórico ou incerteza.

## ADR-011 — Ausência de previsão como None

**Contexto.** Vazão zero ou negativa pode ser legítima. Divisão por zero, tempo negativo ou zero quando ainda falta água não expressam a realidade.

| Alternativa | Quando falta água e Q ≤ 0 | Trade-off |
|---|---|---|
| 0.0 | Indica objetivo atingido erroneamente | Inadequado |
| ValueError | Trata dado finito válido como erro | Inadequado |
| Infinito | Representa ausência de tempo finito | Complica comunicação/serialização |
| None | Representa ausência de estimativa | Consumidor precisa distinguir None de 0 |
| Objeto de resultado | Pode explicar causa | Complexidade adicional |

**Decisão.** `float | None`: retorno zero para objetivo alcançado com vazão válida; None se objetivo não atingido e Q ≤ 0; tempo calculado se Q > 0. Na US12, validação de vazão não finita passou a anteceder a verificação do alvo.

**Consequências.** A aplicação deve tratar explicitamente `is None`; zero é retorno válido. A classificação de segurança não depende da existência de previsão.

**Revisitar:** quando o consumidor precisar de um indicador rico de motivos, qualidade, intervalo de confiança ou indisponibilidade de medição.

## ADR-012 — Centralização de regras privadas e testes públicos

**Contexto.** US10 estima tempo até a altura operacional; US11 estima até o ladrão. A matemática e a decisão de retorno são iguais.

| Critério | Duplicar métodos | Método privado compartilhado | Método genérico público | Serviço independente |
|---|---|---|---|---|
| Evita duplicação de regra | Não | Sim | Sim | Sim |
| Preserva nomes de negócio | Sim | Sim | Depende | Sim |
| Encapsulamento | Médio | Alto | Menor | Alto |
| Novas classes | 0 | 0 | 0 | 1 |
| Adequação atual | Média | Alta | Média | Baixa |

**Decisão.** Centralizar:
- `volume_at(level)` para volume em qualquer altura válida.
- `validate_level(level)` para a invariante de nível, reutilizada pela política.
- `_remaining_volume_until(level, target_volume)` para diferença limitada a zero.
- `_estimate_time_minutes(remaining_volume, net_flow_lph)` como método estático privado; não usa o estado da caixa.

| Forma do estimador | Precisa de self | Encapsulado na classe | Avaliação |
|---|---|---|---|
| Método de instância | Sim | Sim | Válido, porém self não é usado |
| Staticmethod | Não | Sim | Adotado |
| Função independente | Não | Não na classe | Considerar caso surja segundo consumidor |

**Consequências.** A US12 acrescentou a validação finita da vazão em um ponto compartilhado pelos dois métodos públicos. Os testes de comportamento permanecem úteis após a refatoração.

**Revisitar:** quando houver um segundo tipo de reservatório ou estimador com histórico, médias móveis ou algoritmos alternativos.

## ADR-013 — Validação de números finitos, rejeição de leituras e ValueError

**Contexto.** Anotações de tipo não garantem valores físicos. NaN e infinito são floats e podem produzir comparações ou tempos enganosos.

| Critério | Somente adaptador | Somente domínio | Adaptador + domínio |
|---|---|---|---|
| Protege invariantes independentemente da origem | Não | Sim | Sim |
| Interpreta protocolos/entrada bruta | Sim | Inadequado | Sim |
| Evita acoplamento | Parcial | Depende | Alto |
| Adequação | Baixa | Média | Alta |

| Entrada inválida | Normalizar silenciosamente | Rejeitar |
|---|---|---|
| Nível negativo / acima da caixa | Oculta erro | Preserva contrato |
| NaN / infinito | Pode gerar falsa certeza | Impede cálculo enganoso |
| Necessidade de resposta | Pode sugerir estado incorreto | Aplicação poderá sinalizar falha |

| Exceções | ValueError | Exceções de domínio específicas |
|---|---|---|
| Simplicidade | Alta | Média |
| Distinção de tipo de falha | Limitada | Alta |
| Novas classes | 0 | Várias |
| Necessidade observada | Suficiente no domínio atual | A avaliar na aplicação |

**Decisão.** Validar dimensões positivas e finitas, níveis dentro dos limites físicos, configuração ordenada e vazão finita. Manter vazão líquida negativa válida. Rejeitar valores não finitos inclusive se o alvo estiver atingido. Manter ValueError; não criar Value Objects apenas por antecipação.

**Consequências.** Domínio robusto para entradas previstas. A tipagem e a validação de finitude não garantem proteção contra bool, strings, números extremos ou underflow/overflow de cálculos. Conversão e interpretação de informações externas serão responsabilidade dos adaptadores; tratamento de falhas, da aplicação.

**Revisitar:** integração com CLI, API, sensor ou necessidade de tratamento diferenciado de erros. Verificar casos extremos de representação antes de produção.

## ADR-014 — Testes automatizados por exemplo e valores limite

**Contexto.** Raul decidiu manter a suíte simples e adiar a adoção do Hypothesis até a chegada do sensor. As regras já possuem exemplos de negócio verificáveis.

| Critério | Exemplos fixos | Random sem estratégia | Property-Based Testing (Hypothesis) |
|---|---|---|---|
| Documenta casos reais | Alto | Baixo | Alto se combinado com exemplos |
| Reprodutibilidade | Alta | Depende de seed | Suportada |
| Explora entradas adicionais | Manual | Variável | Sistemática conforme estratégia |
| Dependência extra | Não | Não | Sim |
| Adequação imediata | Alta | Baixa | Adiada por escolha do usuário |

**Decisão.** Pytest com parametrização e fixtures, resultados conhecidos independentes da implementação, testes de fronteira e exceções. Mypy strict e Ruff no ambiente local. Não testar diretamente os métodos privados. Hypothesis poderá complementar (não substituir) testes conhecidos.

**Consequências.** Suíte legível e reproduzível. Não prova exaustivamente todas as combinações nem a precisão física do sensor.

**Revisitar:** novas fontes de medições, casos extremos e propriedades matemáticas.

## ADR-015 — Comunicação como adaptador; monitoramento, não automação (planejada)

**Contexto.** O produto precisa informar pelo celular quando ligar/desligar manualmente a bomba. Escolher um provedor não deveria alterar o domínio. Não há integração implementada nesta versão.

| Critério | Chamar Telegram no domínio | Porta de saída na aplicação | Infraestrutura completa de streaming |
|---|---|---|---|
| Teste sem internet | Difícil | Fácil com FakeNotifier | Possível, mais oneroso |
| Troca de provedor | Altera domínio | Troca adaptador | Depende dos contratos |
| Complexidade do MVP | Baixa inicialmente, acoplada | Baixa/moderada | Alta |
| Adequação atual | Baixa | Alta | Baixa |

**Decisão planejada.** Implementar MonitorWaterLevel; introduzir NotificationPort e FakeNotifier conforme o caso de uso precisar; depois testar integração real com Telegram ou outra alternativa aprovada. A preferência preliminar é Telegram, mas disponibilidade, limites, autenticação e comportamento precisam ser verificados na etapa de integração. Nenhum backend dedicado é necessário antes de existir demanda concreta.

**Consequências.** O domínio permanece independente de rede. A aplicação precisa gerir repetição de alertas, falhas de comunicação, indicação de leitura inválida, estado da bomba e latência. Não presumir entrega nem acionamento pelo usuário.

**Revisitar:** acesso remoto completo, exigência de persistência, múltiplos dispositivos, necessidade de aplicativo próprio ou mudança de provedor.

