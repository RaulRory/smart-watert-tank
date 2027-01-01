# ADRs — Application, Infrastructure e Hardware

**Registro retrospectivo:** 31/12/2026. Continuação dos [ADRs 001–015](core-domain-decisions.md). IDs novos sugeridos nesta revisão; as decisões reconstroem discussões e evidência do código, não são datas de aprovação formal. «Proposta» significa que o titular ainda precisa revisar. As matrizes são qualitativas para o MVP.

| ADR | Decisão | Estado |
|---|---|---|
| 016 | Casos de uso e DTO simples | Implementada |
| 017 | Portas mínimas, DI manual e composição | Implementada |
| 018 | Fakes in-memory e testes por camada | Implementada |
| 019 | Telegram como adapter de saída, formatação específica do canal | Implementada parcialmente; estilo a separar |
| 020 | Política de alerta + deduplicação/retry em memória | Implementada; robustez pendente |
| 021 | Runner periódico e tratamento de falha por contrato | Implementada em CPython |
| 022 | MicroPython + scripts diagnósticos fora do domínio | Validada em bancada, não no fluxo completo |
| 023 | Separar aquisição de pulso, distância e nível | Parcial; recuperação proposta |
| 024 | Montagem configurável e calibração real | Decisão de adiar montagem definitiva |
| 025 | Banco, fila, Docker e Hypothesis sob demanda | Adiados |
| 026 | Estratégia de implantação e compatibilidade MicroPython | Aberta |

## ADR-016 — Caso de uso e DTO sem framework (US13)

**Contexto.** Exibir volume, nível, estado, quanto falta e previsões juntos sem reimplementar matemática em cada consumidor.

| Alternativa | Tipagem/contrato | Dependência | Decisão |
|---|---|---|---|
| Dicionário ad hoc | Chaves livres | Nenhuma | Evitada |
| Objeto simples WaterLevelReport | Atributos explícitos | Nenhuma | Adotada |
| Dataclass/modelo de framework | Maior conveniência | Compatibilidade embarcada a verificar | Adiada |

**Decisão e consequências.** `MonitorWaterLevel.execute` compõe `WaterTank` e `WaterLevelPolicy` e retorna `WaterLevelReport`; sem I/O. Ausência de vazão gera previsões None; volume e estado continuam disponíveis. Os atributos do DTO são mutáveis; imutabilidade ou serialização rica não são requisitos atuais.

**Revisitar:** histórico de medições, timestamps, qualidade, API e payload externo.

## ADR-017 — Portas mínimas e injeção por construtor (US14/US19)

**Contexto.** O caso de uso precisa ler e enviar, mas não deve saber se a entrada é simulada ou física nem conhecer protocolo HTTP.

| Alternativa | Testabilidade | Custo/complexidade |
|---|---|---|
| Instanciar Telegram/sensor no caso de uso | Baixa | Baixa inicialmente; alto acoplamento |
| Contratos mínimos e composição manual | Alta | Poucas classes; dependências explícitas |
| Container/factory genérica | Alta | Prematuro para este MVP |

**Decisão.** `NotificationPort.send` e `WaterLevelReaderPort.read_level_cm` são classes-base com métodos que levantam NotImplementedError. Injeção por construtor. O caso de uso de entrada expõe seu `execute`; não é necessário criar interface adicional apenas para seguir um diagrama. Na leitura solicitada pela aplicação, a porta é driven/saída na terminologia hexagonal. Não confundir a direção da informação com a direção da dependência.

**Consequências.** Um segundo adapter não altera o domínio; a composição fica visível. Não usamos ABC/Protocol por obrigação. Erros externos têm contratos próprios (`WaterLevelReadError`, `NotificationDeliveryError`).

**Revisitar:** contratos realmente distintos, múltiplas configurações ou volume maior de wiring.

## ADR-018 — Fakes, mocks de fronteira e espelhamento dos testes (US15)

| Alternativa | Isolamento | Velocidade | Uso |
|---|---|---|---|
| FakeNotifier/FakeWaterLevelReader | Alto | Alto | Regras da aplicação |
| Patch de HTTP e sleep | Alto | Alto | Adapter e runner |
| Banco/Docker ou serviço real | Integração | Menor | Somente quando existir dependência real |

**Decisão.** Fakes em memória são test doubles, não tecnologia ultrapassada; registram efeitos por `get_messages()` e permitem modificar nível. Os testes unitários espelham as camadas; auxiliares em `tests/fakes`. Validar comportamento e saída, não campos privados. O teste real do bot é smoke manual separado.

**Consequências.** Sem rede/ESP32 na suíte. Testes de integração futuros devem verificar contratos entre componentes reais e infraestrutura, não apenas repetir os unitários.

## ADR-019 — Telegram como adapter e estilo por canal (US16–US17)

**Contexto.** A entrega móvel precisa ser simples e o titular já validou um bot no próprio celular.

| Alternativa | Esforço | Acoplamento |
|---|---|---|
| Telegram diretamente no domínio | Baixo | Inaceitável |
| Telegram via NotificationPort | Moderado | Isolado |
| App próprio / push completo | Maior | Pode ser isolado, mas sem demanda |

**Decisão.** TelegramNotifier em infraestrutura, HTTP síncrono com timeout, escape e HTML (negrito nas duas primeiras linhas). Credenciais via ambiente no smoke de CPython; não versionar. Testes simulam HTTP, falha de rede e resposta inválida.

**Consequências.** Telegram foi validado manualmente pelo titular, não reexecutado na auditoria. Não assumimos gratuidade permanente, entrega ao celular ou compatibilidade dessas libs com MicroPython. Estilo do canal deve ficar no adapter, mas o snapshot ainda possui ícones e texto formatado em NotifyWaterLevel; inclusive a chave LOW não corresponde a LOW_LEVEL. Corrigir o detalhe em teste pequeno e, se necessário, evoluir a porta para um payload estruturado; não refatorar sem requisito.

## ADR-020 — Política e estado volátil de alerta (US18)

| Estratégia | Spam | Recuperação |
|---|---|---|
| Notificar toda leitura | Alto | Repetição excessiva |
| Chave do alerta + entregue em memória | Baixo | Tenta de novo se send falhar; reinício perde estado |
| Persistência, janela de tempo e confirmação | Configurável | Maior custo |

**Decisão.** NotificationPolicy é pura e separada do estado de NotifyWaterLevel. Chave `(status, message)`; rearmar ao mudar/entrar em estado sem mensagem; marcar entregue somente após `send` retornar. O estado da bomba é ternário. CRITICAL/OVERFLOW sempre elegíveis.

**Consequências.** Evita spam em condições estáveis e repete em próximo ciclo após falha de envio. Não promete exatamente uma entrega: resposta perdida ou reboot pode duplicar mensagem. Não há histerese, lembretes ou confirmação humana. Avaliar comportamento quando leitura fica indisponível e quando oscila junto de limiar, sem mascarar urgência.

## ADR-021 — Orquestração e runner periódico (US19–US20)

| Alternativa | Complexidade | Falhas |
|---|---|---|
| Loop com domínio e transporte misturados | Baixa inicialmente | Difícil testar |
| Caso de uso + runner injetado | Moderada | Captura falhas conhecidas |
| Fila/async distribuído | Alta | Pode desacoplar I/O |

**Decisão.** RunMonitoringCycle conecta porta de leitura, monitor e notificação; runner consome condições e aguarda intervalo entre ciclos. Captura WaterLevelReadError/NotificationDeliveryError e continua. Estado de bomba/vazão é fornecido externamente.

**Consequências.** Testável com níveis simulados, sem rede. Envio síncrono pode atrasar ciclos; quando falha, relatório não chega ao runner. Não há execução contínua embarcada, sinalização remota de indisponibilidade ou política de retry temporal. O smoke anterior permanece uma ferramenta diagnóstica, não a composição final.

## ADR-022 — CPython para desenvolvimento e MicroPython para bancada

| Alternativa | Experiência | Restrições |
|---|---|---|
| C/C++ direto | Controle fino | Troca de workflow |
| MicroPython + Pytest CPython | Familiar | Diferenças de bibliotecas e runtime |
| Rodar Python desktop e serial permanentemente | Fácil de depurar | Dependência do computador |

**Decisão.** Continuação do ADR-002. Instalar firmware genérico compatível e ferramentas esptool/mpremote no computador. Scripts diagnósticos isolados do domínio. Usa sensor AJ-SR04M e ESP32-WROOM-32, conforme identificação do titular. `machine` pertence ao MicroPython, não ao venv desktop.

**Consequências.** Comunicação em bancada reportada como funcional. Firmware definitivo, boot autônomo e integração de rede seguem pendentes. O idioma Python comum não significa que as bibliotecas de CPython sejam automaticamente portáveis.

## ADR-023 — Converter pulso → distância → nível (US21)

| Alternativa | Responsabilidade | Testabilidade |
|---|---|---|
| Tudo no domínio | Mistura protocolo e negócio | Parcial |
| Tudo no script de bancada | Depende de hardware | Baixa |
| Callable de pulso + reader + conversão pura + adapter | Isola hardware e geometria | Alta |

**Decisão.** UltrasonicDistanceReader injeta função que retorna µs; trata -2, -1, pulsos não positivos e distâncias fora da faixa nominal. UltrasonicWaterLevelReader deve compor esse reader com `level_from_distance`, implementar a porta e devolver cm de nível.

**Lacuna observada.** A função pura não existe na árvore recebida nem em commits de main alcançáveis no histórico copiado. A correção proposta preserva o adapter, adiciona o módulo ausente e testa limites. Configuração aprovada para revisão: altura física positiva e finita; face do sensor no mínimo na altura física (montagem superior), distância positiva e finita, nível entre zero e altura. Erros de configuração são ValueError; erro de leitura, WaterLevelReadError; não fazer clamp. A geometria não valida a zona cega — isso é papel do reader/instalação.

**Consequências.** Sem alterar WaterTank ou WaterLevelPolicy. A conexão `machine` → callable e a composição completa ainda não existem no firmware. Altura acima da caixa adotada como condição deste adapter, não restrição de todos os sensores; revisar com novas modalidades/montagens.

## ADR-024 — Instalação configurável e calibração

| Alternativa | Benefício | Restrição |
|---|---|---|
| Sensor na borda | Montagem aparentemente simples | Próximo da lâmina de água, zona cega |
| Sensor elevado no centro | Menos risco de ecos laterais | Espaço e tampa da caixa são limitantes |
| Posição acessível/elevada, após inspeção | Pode preservar acesso | Exige validar ecos, abertura, alcance e fechamento |
| Outro princípio de medição | Alternativa se ultrassom inviável | Novo adapter e ensaio |

**Decisão.** Não alterar material da caixa, telha ou posição definitiva antes de novas fotos/medidas. Altura H=90 cm é cenário provisório de software, não projeto aprovado. A montagem, a medição de água e a calibração de faixa inteira estão pendentes. Ver [registro de hardware](../hardware-validation.md).

**Consequências.** A precisão de bancada não comprova qualidade sobre água, temperatura, ondulação ou reflexos. O domínio fica reutilizável; se ultrassom não servir, trocar o adapter. Não atribuir falsa segurança a uma notificação.

## ADR-025 — Adiar infra e ferramentas sem necessidade concreta

| Necessidade atual | Solução mínima | Gatilho de evolução |
|---|---|---|
| Isolar notificação e leitura | Fake/patch | Integração real de backend |
| Guardar estado de alerta | Memória | Reinício, auditoria, entrega durável |
| Ampliar entradas testadas | Parametrize + limites | Propriedades ou casos extremos relevantes |
| Ambiente local | venv + scripts | CI/serviços externos, padronização de execução |

**Decisão.** Não introduzir banco, fila, Docker, Hypothesis nem Value Objects por antecipação. A experiência real com sensor permite reavaliar Property-Based Testing, mas segue como opção complementar. Não exigir infraestrutura distribuída de um monitor local sem sinal concreto de necessidade.

## ADR-026 — Onde executar o monitoramento? (proposta aberta)

| Alternativa | Operação sem PC | Trade-off |
|---|---|---|
| Tudo no ESP32 | Sim, após implantação | Portabilidade, memória, Wi-Fi/TLS e credenciais |
| ESP32 envia medições a backend CPython | Sim, se backend disponível | Serviço remoto/local adicional, rede e operação |
| PC como host via USB | Não | Ótimo apenas para ensaio |

**Próximo passo proposto.** Antes de escolher implantação definitiva, validar a camada de aquisição e executar um ciclo mínimo com MicroPython, incluindo imports e recursos de linguagem. Adaptar Telegram ou transporte conforme evidência. Preservar contratos e não prometer execução autônoma até existir teste de reboot sem computador; reavaliar tipo de hardware se a montagem for inviável.
