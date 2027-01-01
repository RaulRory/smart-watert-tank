# Arquitetura — Smart Water Tank

**Revisão:** 31/12/2026. **Escopo:** US01–US21 em andamento. Fonte: ZIP enviado e histórico da conversa. O baseline US01–US12 permanece registrado nos [ADRs históricos](adr/core-domain-decisions.md). Este documento distingue a árvore existente da correção proposta e da evolução planejada.

## 1. Estratégia

Domain First, depois entregas verticais incrementais. O domínio é a primeira base de conhecimento; não é imutável nem precisa prever necessidades futuras. Ao surgir a necessidade de ler o nível e enviar mensagens, introduzimos contratos mínimos e adapters. O design permite testar o fluxo antes de possuir hardware, e preservar o negócio se o meio de medição mudar.

| Alternativa | Feedback | Isolamento de regras | Decisão |
|---|---|---|---|
| Tudo no script do ESP32 | Rápido em bancada | Baixo; depende de hardware | Apenas diagnóstico |
| Construir todas as camadas antes de uma entrega | Tardio | Alto no papel | Evitada |
| Domínio + fluxo simulado + integração progressiva | Incremental | Alto | Adotada |

## 2. Estrutura observada (resumo)

```text
src/
├── domain/
│   ├── water_tank.py
│   ├── water_level_policy.py
│   └── water_level_status.py
├── application/
│   ├── monitor_water_level.py
│   ├── water_level_report.py
│   ├── notification_policy.py
│   ├── notify_water_level.py
│   ├── run_monitoring_cycle.py
│   └── ports/
│       ├── notification_port.py
│       └── water_level_reader_port.py
└── infrastructure/
    ├── notifications/telegram_notifier.py
    ├── readers/simulated_water_level_reader.py
    ├── monitoring/monitoring_runner.py
    └── sensors/
        ├── ultrasonic_distance_reader.py
        ├── ultrasonic_water_level_reader.py
        └── level_from_distance.py    # AUSENTE no ZIP; recuperação proposta
tests/
├── fakes/
│   ├── fake_notifier.py
│   └── fake_water_level_reader.py
└── unit/
    ├── conftest.py
    ├── domain/
    ├── application/
    ├── fakes/
    └── infrastructure/
        ├── monitoring/
        ├── notifications/
        ├── readers/
        └── sensors/
scripts/
├── smoke_monitoring.py
└── hardware/
    ├── hello.py
    ├── check_echo_idle.py
    └── read_distance.py
```

Arquivos de inicialização foram omitidos da árvore resumida. Alguns subdiretórios de infraestrutura não têm `__init__.py`; os imports CPython funcionam via namespaces. Validar o empacotamento no MicroPython em vez de reorganizar sem evidência. O snapshot não tem `firmware/`, `boot.py`, `main.py`, dashboard, API de telemetria nem banco.

## 3. Grafo do fluxo e direção de dependência

```mermaid
flowchart TD
    R["Runner / composition root"] --> C["RunMonitoringCycle"]
    C --> P["WaterLevelReaderPort"]
    S["SimulatedWaterLevelReader"] -. implementa .-> P
    U["UltrasonicWaterLevelReader (incompleto no ZIP)"] -. implementa .-> P
    U --> D["UltrasonicDistanceReader"]
    U --> G["level_from_distance (ausente; proposta)"]
    D --> F["Callable: pulso em µs"]
    H["machine.Pin / time_pulse_us: script de bancada"] -. futuro adapter .-> F
    C --> M["MonitorWaterLevel"]
    M --> T["WaterTank"]
    M --> W["WaterLevelPolicy"]
    W --> T
    M --> DTO["WaterLevelReport"]
    C --> N["NotifyWaterLevel"]
    N --> NP["NotificationPolicy"]
    N --> O["NotificationPort"]
    TN["TelegramNotifier CPython"] -. implementa .-> O
    FN["FakeNotifier"] -. implementa .-> O
    C --> DTO
```

As setas sólidas mostram dependências/chamadas; as pontilhadas indicam implementação de contrato ou ligação futura, não um fluxo físico hoje em produção.

- **Domínio:** `WaterTank` calcula geometria, capacidades, percentual e tempos; `WaterLevelPolicy` valida e classifica via caixa; `WaterLevelStatus` centraliza constantes. Sem import de infraestrutura.
- **Aplicação:** `MonitorWaterLevel.execute` recebe nível e vazão opcional; retorna `WaterLevelReport` (objeto simples). `NotificationPolicy` decide conteúdo/necessidade de alertas sem rede. `NotifyWaterLevel` contém estado de deduplicação em memória e invoca o notificador. `RunMonitoringCycle` compõe leitura, cálculo e notificação.
- **Portas:** são contratos mínimos definidos do lado consumidor. `NotificationPort.send` e `WaterLevelReaderPort.read_level_cm` possuem corpos que apenas lançam `NotImplementedError`; não implementam regra ou integração. O caso de uso expõe sua entrada pública via `execute`. Embora a leitura traga dados para dentro da aplicação, na terminologia hexagonal ela é uma porta de saída/driven quando o caso de uso solicita a leitura.
- **Infraestrutura:** adapters de leitura simulado/físico, Telegram, runner e detalhes de I/O. `machine` ainda reside nos scripts diagnósticos. A matemática de distância → nível não define regras de caixa cheia.
- **Composição:** instanciar uma caixa e uma política coerentes, readers, notificador e único caso de uso de notificação para preservar seu estado. Não introduzir container de DI ou factories genéricas sem necessidade.
- **Apresentação:** console no runner; Telegram escapa HTML e aplica negrito nas duas primeiras linhas. Icons ainda estão em `NotifyWaterLevel`; separar apresentação específica de canal é evolução, não estado atual.

## 4. Sequência real em CPython

```mermaid
sequenceDiagram
    participant R as Runner
    participant C as RunMonitoringCycle
    participant L as WaterLevelReaderPort
    participant M as MonitorWaterLevel
    participant N as NotifyWaterLevel
    participant A as NotificationPort
    R->>C: execute(pump_running, net_flow_lph)
    C->>L: read_level_cm()
    L-->>C: nível em cm
    C->>M: execute(level, net_flow_lph)
    M-->>C: WaterLevelReport
    C->>N: execute(report, pump_running)
    alt alerta ativo ainda não entregue
        N->>A: send(message)
        A-->>N: retorno sem erro
    end
    C-->>R: report
```

Se a leitura falhar com `WaterLevelReadError`, o ciclo não calcula/avisa um nível inexistente. Se `send` falhar com `NotificationDeliveryError`, o ciclo não devolve relatório nesse caminho; o runner captura essas exceções e continua em condições seguintes. A tentativa de envio não é marcada como entregue. Não há tratamento geral de falhas, timeout global, proteção contra indisponibilidade prolongada nem aviso específico de sensor offline. O fluxo é síncrono: HTTP pode bloquear temporariamente a leitura; avaliar desacoplamento apenas com requisito e testes.

`smoke_monitoring.py` é um ensaio separado: usa nível manual/simulado e chama notificação por mudança de status, sem usar `RunMonitoringCycle`. Sua porcentagem exibida é física (altura/67), ao contrário do percentual operacional do relatório; alinhar ou rotular explicitamente antes de reusar em dashboard.

## 5. Fronteira do sensor — próximo incremento

```text
Aquisição de pulso (GPIO; µs)
    → UltrasonicDistanceReader (distância; cm)
    → level_from_distance (altura do sensor, distância, altura física)
    → UltrasonicWaterLevelReader (contrato de leitura; nível; cm)
    → RunMonitoringCycle
```

A aquisição real ainda não foi encapsulada como um callable de produção. Os scripts são úteis para investigar erro de alimentação, ECHO alto ou timeouts. Manter 0,0343 cm/µs, limites nominais 20–800 cm e timeout de bancada separados das alturas do domínio. Ver [hardware](hardware-validation.md). A correção proposta adiciona a função pura que faltava (US21.1), com testes de configuração e de leitura. Não impõe altura de 90 cm ao produto; ela é um cenário de teste de montagem elevada.

## 6. Testes e portabilidade

Testes espelham as camadas sob `tests/unit`; fakes reutilizáveis em `tests/fakes`. A suite injeta níveis, pulsos e respostas HTTP falsas; patch de sleep evita aguardar. Composição de objetos reais pequenos com fakes nas fronteiras evita mocks de regras do domínio. Não é necessário Docker para esses testes. Banco, broker, containers e Hypothesis serão avaliados se houver demandas concretas.

O alvo é ESP32 com MicroPython. A execução de scripts em bancada foi reportada pelo titular, mas o pacote completo ainda não foi executado no ESP32. `urllib.request`, `http.client`, `html`, `collections.abc` e outras dependências/recursos atuais de CPython devem ser testados/substituídos na fronteira embarcada. Verificar `math.isfinite`, anotações de tipo, imports, TLS, memória e credenciais. Uma arquitetura possível é processamento e notificações no ESP32; outra é transmitir nível a um serviço CPython. Decisão de implantação pendente, guiada pelo teste mínimo de compatibilidade e pelos requisitos de operação sem computador.

## 7. Segurança e disponibilidade

O sistema informa; não aciona bomba. Estado da bomba é informado (`True`, `False`, `None`), não inferido. A confirmação de API não confirma recebimento pelo usuário ou ação física. Leituras inválidas, sensor desconectado, falha de rede e reinício precisam ser observáveis; o estado atual é volátil. Proteção física independente e calibração real são condições para confiar na instalação. Nenhuma alteração física está autorizada pela documentação.

Veja [regras de negócio](business-rules.md), [estado de qualidade e pendências](progress.md) e [ADRs atuais](adr/application-and-hardware-decisions.md).
