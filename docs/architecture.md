# Arquitetura — Smart Water Tank

**Baseline:** 28/12/2026 · Core Domain (US01–US12)  
**Objetivo:** explicar o desenho efetivamente encontrado no código e o caminho de evolução, sem confundir planejamento com funcionalidade pronta.

## 1. Estratégia adotada

**Domain First + entregas funcionais incrementais**. Construímos as regras atualmente conhecidas sem depender da compra do hardware, da internet ou da escolha de um provedor de mensagens. A segunda fase será uma entrega de ponta a ponta, passando pelas camadas necessárias para usar o domínio em um caso real.

Domain First não significa projetar todo o sistema antecipadamente: o domínio poderá evoluir conforme as necessidades surgirem. A primeira fase é uma base de regras, não uma afirmação de que o domínio esteja definitivo ou completo para produção.

| Abordagem | Benefício | Trade-off | Decisão |
|---|---|---|---|
| Implementar hardware primeiro | Feedback físico imediato | Regras misturadas com acesso ao dispositivo; testes dependentes do sensor | Não no início |
| Construir todas as camadas horizontalmente | Separação clara no papel | Infraestrutura prematura; valor demora a aparecer | Não |
| Domain First, depois fatias verticais | Regras testáveis e entregas incrementais | Integração e limitações reais ficam para fases posteriores | Adotada |

## 2. Estrutura observada no projeto

```text
smart-watert-tank/                   # Nome do diretório no ZIP
├── .gitignore
├── README.md
├── pyproject.toml
├── requirements-dev.txt
├── src/
│   ├── __init__.py
│   └── domain/
│       ├── __init__.py
│       ├── water_tank.py
│       ├── water_level_status.py
│       └── water_level_policy.py
└── tests/
    └── unit/
        ├── conftest.py
        ├── test_water_tank.py
        └── test_water_level_policy.py
```

O ZIP também continha .git e .venv. Não são necessários para os documentos entregues. A estrutura acima é a estrutura de código e configuração, não uma lista de todo o conteúdo do arquivo.

Nenhuma camada Application, Infrastructure ou Presentation foi encontrada. Isso é coerente com a fase atual: ainda não temos portas e adaptadores implementados; a arquitetura hexagonal é a direção planejada, não uma integração já concluída.

## 3. Modelo de domínio existente

```mermaid
classDiagram
    class WaterTank {
        -float _length
        -float _width
        -float _height
        -float _overflow_height
        -float _operational_height
        +operational_height
        +overflow_height
        +validate_level(level)
        +liters_per_centimeter() float
        +volume_at(level) float
        +physical_capacity() float
        +overflow_capacity() float
        +operational_capacity() float
        +remaining_volume(level) float
        +fill_percentage(level) float
        +filling_time_minutes(level, net_flow_lph)
        +time_until_overflow_minutes(level, net_flow_lph)
        -_remaining_volume_until(level, target_volume) float
        -_estimate_time_minutes(remaining_volume, net_flow_lph)
    }
    class WaterLevelPolicy {
        -WaterTank _tank
        -float _low_level
        -float _almost_full_level
        -float _critical_level
        +classify(level) str
    }
    class WaterLevelStatus {
        +LOW_LEVEL
        +NORMAL
        +ALMOST_FULL
        +FULL
        +CRITICAL
        +OVERFLOW
    }
    WaterLevelPolicy --> WaterTank : consulta e valida
    WaterLevelPolicy ..> WaterLevelStatus : retorna constante
```

### WaterTank — Information Expert

Possui as dimensões e os limites físicos/operacionais necessários para realizar os cálculos. Não armazena a medição atual nem a vazão. Cada chamada recebe os valores variáveis como parâmetros, sem alterar a configuração da instância.

* Não é formalmente uma entidade DDD com identidade persistente; não possui ID nem ciclo de vida de persistência.
* Seus atributos com prefixo `_` são internos por convenção, não inacessíveis; as propriedades de altura são expostas para leitura.
* A construção garante as invariantes de configuração para entradas numéricas finitas representativas.

### WaterLevelPolicy — Política de classificação

Possui critérios de monitoramento, usa as alturas já armazenadas na caixa e delega a validação física a `tank.validate_level()`. É uma composição unidirecional: a caixa desconhece a política.

A política não precisa calcular volume para classificar altura. Isso evita duplicar a regra de validade ou executar um cálculo desnecessário. Não envia notificações nem mantém estado anterior.

### WaterLevelStatus — Vocabulário

Classe simples com seis constantes de texto. Evita espalhar literais por todo o domínio; não é um Enum real e não impõe tipos fechados. A escolha reduz dependências até verificarmos a distribuição de MicroPython.

## 4. Grafo real das chamadas principais

```mermaid
flowchart TD
    PC["physical_capacity"] --> V["volume_at"]
    OC["operational_capacity"] --> V
    XC["overflow_capacity"] --> V
    V --> VL["validate_level"]
    V --> LCM["liters_per_centimeter"]
    FP["fill_percentage"] --> V
    FP --> OC
    RV["remaining_volume"] --> OC
    RV --> R["_remaining_volume_until"]
    R --> V
    FT["filling_time_minutes"] --> RV
    FT --> E["_estimate_time_minutes (static)"]
    OT["time_until_overflow_minutes"] --> XC
    OT --> R
    OT --> E
    P["WaterLevelPolicy.classify"] --> VL
    P --> H["operational_height / overflow_height"]
    P --> S["WaterLevelStatus"]
```

A interface pública fala a linguagem do negócio. Os métodos privados centralizam conhecimentos compartilhados. Os testes exercitam os métodos públicos sem depender de detalhes privados.

## 5. Princípios e evidências práticas

| Conceito | Como se manifesta no código | Limitação / cuidado |
|---|---|---|
| TDD | Evolução por casos de negócio, cobertura de extremos e refatoração | A suíte atual não prova por si só que todo commit foi escrito test-first |
| KISS | Três classes simples no domínio | Simples não significa deixar invariantes sem teste |
| YAGNI | Sem entidades de bomba, persistência, factories e interfaces prematuras | Rever quando existir consumidor concreto |
| DRY | `volume_at`, `validate_level`, `_remaining_volume_until`, `_estimate_time_minutes` | Evitar confundir repetição sintática com duplicação de conhecimento |
| SRP | Separação da política de classificação e dos cálculos da caixa | Limite operacional ainda vive na caixa, decisão pragmática |
| GRASP / Information Expert | A caixa calcula com seus próprios dados | Um estimador independente pode surgir com histórico e algoritmos mais complexos |
| Composição | `WaterLevelPolicy` recebe `WaterTank` | Não duplicar a configuração em dois objetos |
| Encapsulamento | Propriedades, atributos e métodos internos | Python não torna os atributos privados por prefixo |
| Ubiquitous Language | `volume_at`, `filling_time_minutes`, `time_until_overflow_minutes` | Unidades explícitas nos nomes ajudam a evitar ambiguidades |
| Separation of Concerns | Domínio rejeita valores inválidos; futura aplicação orquestra mensagens | Conversão e falha de protocolo pertencem a adaptadores |
| Dependência para dentro | O domínio não importa bibliotecas de sensor, bot, HTTP ou banco | Portas e inversão ainda serão implementadas |
| Arquitetura evolutiva | Novo padrão é adotado quando há evidência concreta | Não tratar o desenho atual como arquitetura final |

## 6. Fluxo futuro — primeira entrega funcional

A primeira entrega deve funcionar com níveis simulados e, posteriormente, trocar o adaptador de entrada por leitura física.

```mermaid
flowchart TD
    CLI["Entrada manual / simulada"] --> UC["Application: MonitorWaterLevel"]
    SENSOR["ESP32 + sensor (fase posterior)"] --> UC
    UC --> T["Domain: WaterTank"]
    UC --> P["Domain: WaterLevelPolicy"]
    UC --> OUT["Application: NotificationPort"]
    FAKE["FakeNotifier (testes)"] -. implementa .-> OUT
    TG["TelegramNotifier (infraestrutura)"] -. implementa .-> OUT
    UC --> RESULT["Resultado para dashboard / console"]
```

**Somente WaterTank, WaterLevelPolicy e WaterLevelStatus existem no ZIP.** O restante é uma proposta de evolução.

### Responsabilidades por camada

| Camada | Faz | Não faz |
|---|---|---|
| Domain | Calcula, valida e classifica | HTTP, leitura de GPIO, strings de protocolo, controle de repetição de mensagens |
| Application | Orquestra caso de uso, trata resultados e falhas, decide quando notificar | Reimplementa matemática do domínio, conhece token de API |
| Ports | Define contratos necessários para comunicar ou ler dados | Impõe um framework sem necessidade |
| Infrastructure | Converte distância em nível, integra Wi-Fi e notificações, lida com timeouts | Decide por conta própria o significado de FULL/CRITICAL |
| Presentation | Exibe/formata resultados, mostra última atualização e condição da leitura | Altera silenciosamente os dados de negócio |

A primeira US13 deve começar com `MonitorWaterLevel` recebendo nível e vazão manualmente, sem dependência de notificador. Testar orquestração pelo resultado observável. Só introduzir a porta de saída quando o caso de uso tiver necessidade de emitir notificação.

### Pontos de design que devem ser revisitados na fase 02

- DTO de resultado: discutir se um objeto de resultado, dicionário ou outra representação facilita consumo e tipagem.
- Injeção de dependências: caixa e política configuradas consistentemente no ponto de composição.
- Uma leitura inválida não equivale a nível zero. O caso de uso deve tornar o erro visível e não gerar mensagem falsa de caixa normal.
- O envio de mensagem não deve bloquear o monitoramento de nível; para alertas críticos será necessário lidar com tempo-limite, fila/repetição e falhas.
- A ausência de vazão conhecida não impede classificação de segurança. O resultado de estimativa deve ser apresentado como indisponível, sem inventar vazão.
- Estado da bomba: inicialmente manual ou desconhecido, não deduzir automaticamente uma condição física só pela classificação.
- Deduplicação, rearme/histerese e repetição de alertas precisam de estado e tempo; não pertencem à política de classificação pura.
- Credenciais e tokens devem ficar fora do código versionado. Nenhuma API real foi chamada nesta fase.

## 7. Restrições de implantação (a validar)

- MicroPython é o alvo, mas o código foi testado apenas em CPython 3.12 nesta auditoria. Validar suporte a `math.isfinite`, anotações (inclusive `float | None`), propriedades, imports e consumo de memória no firmware escolhido.
- A zona cega, o ângulo e a precisão da versão JSN-SR04T/AJ-SR04 precisam ser medidos. A montagem diretamente na borda seria problemática para sensores com zona cega maior que a distância disponível; avaliar instalação elevada, sem prejudicar o fechamento e a higiene da caixa.
- Não considerar leituras simuladas como calibração. O projeto depende de validação física próxima aos limiares 55, 59, 61 e 62,5 cm.
- Hardware, integração Wi-Fi e serviços de mensagens dependem de testes e verificação das condições vigentes quando forem escolhidos.
- Não há circuito de acionamento da bomba neste escopo. Pressupor que uma notificação chegou ou foi atendida pode gerar risco; a instalação exige proteção independente.

## 8. Qualidade e governança

- O processo de desenvolvimento segue RED → GREEN → REFACTOR, preservando os contratos públicos.
- Resultados esperados dos testes de exemplo devem ser independentes das funções que estamos verificando.
- Assinaturas Git, tags e decisões registradas contribuem para rastreabilidade; não comprovam isoladamente titularidade intelectual.
- O arquivo de dependências é de desenvolvimento, não de firmware. Fixar versões posteriormente, documentar versões verificadas e evitar arquivar ambientes virtuais nas entregas.
- O índice histórico de decisões está em [ADRs](adr/core-domain-decisions.md); o estado de testes e as pendências estão em [progresso](progress.md).

