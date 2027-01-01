# Progresso e auditoria — Smart Water Tank

**Data:** 31/12/2026. **Fonte:** `smart-watert-tank(1).zip` enviado pelo titular. Versão declarada 0.1.0. HEAD/main recuperado do histórico contido no ZIP: `94ce164029bfca3482868aa22f19745c4b338bf4` — "feat: validate ultrasonic readings and handle timeouts". A árvore de trabalho contém dois arquivos de US21.5.3 ainda ausentes em HEAD. Não foi verificado repositório remoto, assinaturas ou histórico que não esteja alcançável a partir da main entregue.

## 1. Diagnóstico executivo

O domínio está preservado; não se identificou necessidade de refazê-lo. A árvore atual possui casos de uso, duas portas, fakes, adapters de Telegram e de nível simulado, runner, scripts diagnósticos e reader de pulso. O problema impeditivo é uma etapa de conversão pulada: `UltrasonicWaterLevelReader` importa `src.infrastructure.sensors.level_from_distance`, que não existe.

Não se encontrou a definição da função nem seus testes no ZIP, nem a definição em commits alcançáveis da main investigada com `git log -S 'def level_from_distance' -- src tests`. Portanto, não há evidência de que tenha sido implementada e posteriormente deletada; parece uma etapa discutida mas não incorporada. Não é necessário alterar PYTHONPATH, apagar cache ou inventar outro reader. O arquivo `ultrasonic_water_level_reader.py` e seu teste já existem na árvore de trabalho; o módulo ausente é outro.

### Recuperação proposta (US21.1 → US21.5.3)

1. Adicionar `src/infrastructure/sensors/level_from_distance.py`, função pura.
2. Adicionar `tests/unit/infrastructure/sensors/test_level_from_distance.py`: 24 cenários (8 conversões, 9 configurações inválidas, 7 distâncias inválidas).
3. Preservar `UltrasonicWaterLevelReader` e seus 6 casos existentes; formatar somente esses dois arquivos.
4. Rodar Pytest e Ruff. A proposta já foi verificada em cópia independente, não aplicada no repositório privado.

Contrato proposto para montagem superior: `sensor_height_cm >= tank_height_cm > 0`, valores finitos; distância finita e positiva; resultado `sensor_height_cm - distance_cm` em [0, tank_height_cm]. Configuração inválida: ValueError. Leitura inválida: WaterLevelReadError. Não normalizar leitura acima da borda ou abaixo do fundo para um valor aparentemente válido. A definição da montagem superior e a rejeição de distância zero são escolhas explícitas deste adapter para revisão, não regras universais de caixa. A zona cega nominal permanece no reader de distância e na validação física.

## 2. Estado por etapa

IDs abaixo seguem a sequência funcional discutida; US19 agrega ciclo e reader simulado, US20 runner. Os números detalhados de US21 são um mapa de continuidade, não uma declaração de tags Git existentes.

| US | Evidência no snapshot | Estado |
|---|---|---|
| 01–03 | litros/cm, dimensões, capacidade física | Implementadas/testadas |
| 04–06 | volume em nível, ladrão, capacidade operacional | Implementadas; teste dedicado de config operacional inválida ainda falta |
| 07–09 | restante, percentual, classificação | Implementadas/testadas |
| 10–12 | tempos, vazão líquida e validação finita | Implementadas; complementar níveis/limites não finitos |
| 13 | MonitorWaterLevel, WaterLevelReport (2212fa2) | Implementada/testada |
| 14 | NotificationPort (3ceb3fa) | Implementada |
| 15 | FakeNotifier, reorganização de testes (8e4fad1, b733a35) | Implementada/testada |
| 16 | NotificationPolicy (bde85dc) | Implementada/testada |
| 17 | TelegramNotifier (59df10b), estilo (cd8d7c4) | Implementada/testada em CPython; smoke real reportado |
| 18 | Deduplicação e nova tentativa (df94e60) | Implementada/testada; não persistente |
| 19 | RunMonitoringCycle (7ec3749), porta de leitura, simulação (bab787c) | Implementada/testada |
| 20 | Runner (1d6ee85) | Implementada/testada; síncrona |
| 21.1 | Função level_from_distance | Ausente no ZIP; recuperação proposta testada |
| 21.2 | Setup/hello (d6ef027, 014ab1e) | ESP32/REPL validado pelo titular |
| 21.3–21.4 | Scripts de bancada (9ed5289 + ajustes locais) | Comunicação validada; calibração não |
| 21.5.1 | UltrasonicDistanceReader (205f27f) | Implementada/testada |
| 21.5.2 | Validação de pulso e faixa (94ce164) | Implementada/testada |
| 21.5.3 | UltrasonicWaterLevelReader e 6 testes | Presentes fora do HEAD; bloqueados pela falta da US21.1. Passam com correção proposta |
| 21.5.4 | Callable real de aquisição via machine | Pendente |
| 21.6 | Fluxo completo com adapter ultrassônico | Pendente |
| 21.7 | Instalação e calibração | Adiada a pedido do titular, aguarda fotos e medidas |
| Posterior | Firmware autônomo, Wi-Fi, escolha de transporte, dashboard, histórico | Não implementadas |

O registro anterior de 28/12 (contido no histórico/documentação do projeto) indicava 142 testes do domínio verdes, Mypy limpo antes da aplicação, oito erros Ruff e quatro arquivos a formatar. A auditoria desta data substitui esses números, não apaga o histórico das decisões.

## 3. Evidência executada

CPython 3.12.16; Pytest 9.2.0, Ruff 0.17.8, Mypy 2.5.0 provenientes das dependências contidas no ZIP, em cópia separada. Caches e plugins externos do Pytest não foram usados. Nenhuma requisição real ao Telegram, nenhum hardware e nenhum deploy foram executados.

| Verificação | Snapshot original | Após correção proposta |
|---|---|---|
| Pytest completo | ERROR na coleta (módulo ausente) | **250 passed** |
| Pytest excluindo apenas o teste bloqueado | 220 passed | Não necessário |
| Testes preexistentes + adapter bloqueado | 220 + 6 casos não executados inicialmente | 226 casos preexistentes passam |
| Novos testes de conversão | Não existem | 24 passam |
| Ruff check . | 1 I001 (import do módulo ausente) | All checks passed |
| Ruff format --check . | 2 arquivos precisam formatar | 56 arquivos formatados |
| Mypy strict | 6 erros em 3 arquivos | 4 erros em 2 arquivos, 48 analisados |

Distribuição de testes após recuperação: domínio 142; application 46; fakes 4; infraestrutura 58. Não foi medida cobertura de linha/branch. Não confundir contagem de testes com cobertura ou precisão do sensor.

### Mypy: lacunas reais a resolver em commit separado

| Arquivo | Erros encontrados | Caminho sugerido |
|---|---|---|
| ultrasonic_distance_reader.py | `read_pulse_us` sem anotação; retorno inferido como Any | Definir contrato callable de pulso (int) e testar compatibilidade MicroPython; não importar typing no firmware sem verificar ou desativar strict genericamente |
| tests/unit/infrastructure/notifications/test_telegram_notifier.py | `json.loads(request.data)` tipo não restrito; `HTTPError(..., hdrs=None)` incompatível com stub | Estreitar o tipo de body antes de decodificar e construir cabeçalhos compatíveis; manter cenário testado |

Esses quatro apontamentos já estavam no snapshot: a recuperação resolve apenas os dois relativos ao módulo ausente. Se o titular deseja strict como gate, sanear antes de considerar a entrega concluída.

## 4. Outras lacunas identificadas (não corrigidas neste pacote)

| Prioridade | Área | Observação / próximo passo |
|---|---|---|
| P0 | Conversão ausente | Aplicar recuperação US21.1, rodar testes; confirmar diff |
| P1 | Tipagem | Quatro erros descritos acima; preservar strict e avaliar portabilidade |
| P1 | Integração | Acrescentar teste de composição pulso → adapter → ciclo → FakeNotifier; ainda não existe |
| P1 | Aquisição | Extrair pulso de GPIO e checagem de ECHO dos scripts para adapter/callable real; sem hardware nos unitários |
| P1 | Disponibilidade | Runner captura falha conhecida mas só imprime; adicionar teste de recuperação após WaterLevelReadError e, depois, sinal de leitura indisponível/última leitura válida |
| P1 antes de confiar no hardware | Montagem + calibração + erro | Faixa inteira, zona cega, ecos e margens; não instalar definitivamente antes de validar |
| P1 implantação | Runtime alvo | Telegram usa urllib/http/html; reader e runner simulados importam collections.abc; verificar anotações, libs e TLS no MicroPython; definir composição/boot sem PC |
| P2 | Notificação | Ícone LOW não aparece para constante LOW_LEVEL; estilo ainda parcialmente na aplicação; adicionar teste e separar formatação quando necessário |
| P2 | Deduplicação | Sem histerese, lembrete, estado após reboot; latência de envio bloqueia fluxo; teste de oscilação e indisponibilidade antes de produção |
| P2 | Consistência do smoke | Percentual físico em console difere do percentual operacional; mudança de status no smoke pode impedir retry no mesmo estado; migrar script para ciclo/runner ou identificar como diagnóstico |
| P2 | Domínio | Testar operacional inválido e níveis/configs não finitos explicitamente; já validados por código em casos usuais, não refazer regras |
| P2 | Projeto | README atualizado nesta proposta; dependências não fixadas; não há CI nem LICENSE; exclusão de .git/.venv/caches/segredos ao compartilhar snapshots |
| Sob demanda | Infraestrutura adicional | Banco, fila, dashboard, métricas, estimativa automática de vazão, Hypothesis; nenhuma dessas funcionalidades é necessária para recuperar US21.1 |

A leitura inválida não deve produzir falso 0, falsa caixa normal ou notificação enganosa. O estado da bomba ainda não é medido. A operação continua manual.

## 5. Ordem de trabalho proposta (pequenas entregas)

1. **Recovery US21.1:** preservar configuração e adapter; testar a função pura. Revisar os resultados locais, aplicar a correção e fazer commit próprio com Pytest/Ruff verdes; Mypy ainda tem pendências conhecidas.
2. **Saneamento:** resolver tipagem e teste de icon LOW_LEVEL, em commits distintos (o estilo completo fica adiado). Não adicionar novo framework.
3. **US21.5.4:** teste de integração em memória com fluxo de nível, pulsos válidos/timeout, recuperação e alertas. Encapsular aquisição real `machine` separadamente e ensaiar sem bomba. Nenhum novo adaptador precisa de banco.
4. **US21.6:** validar compatibilidade MicroPython em import e ciclo mínimo; escolher execução autônoma local ou backend. Construir composição com reader real e saída console/fake antes de Telegram. Testar conectividade, segredos e falhas sem assumir entrega.
5. **US21.7:** depois das novas fotos, confirmar viabilidade e instalação/calibração (ver [hardware](hardware-validation.md)). Repetir ensaio com água nos limites seguros e testar comportamento de falhas.
6. **Versão utilizável:** boot sem computador, watchdog/reconexão/indisponibilidade observável, configuração confiável, margem validada e proteção física independente. Dashboard e persistência somente por demanda.

### Critério de encerramento do incremento imediato

- [ ] Função pura recuperada e proposta revisada pelo titular.
- [ ] Novos testes e seis testes do adapter incorporados no repositório local.
- [ ] Pytest/Ruff verdes no computador do titular.
- [ ] Mypy: quatro apontamentos tratados em incremento próprio, salvo decisão explícita sobre o gate.
- [ ] Documentação atualizada e commitada.
- [ ] Não marcar US21 inteira como concluída (hardware físico, integração e calibração aguardam).

## 6. Integração desta entrega

O ZIP de documentação contém README.md e docs/, sem código ou metadados Git. Compare com suas mudanças locais antes de copiar. O patch de recuperação separado é opcional e criado contra o snapshot enviado; contém apenas dois arquivos novos e formatação dos dois arquivos já em desenvolvimento. Se os arquivos locais já mudaram, use o diff como referência; não force a aplicação.

Exemplo na raiz do repositório, depois de salvar os arquivos localmente:

```bash
git status
git apply --check /caminho/recuperacao-us21.1.patch
git apply /caminho/recuperacao-us21.1.patch
python -m pytest -q
ruff check .
ruff format --check .
python -m mypy
git diff
```

Sugestão de commits independentes, incluindo os arquivos já em trabalho que forem validados:

```bash
git add src/infrastructure/sensors/ tests/unit/infrastructure/sensors/
git commit -m "feat: recover sensor distance to water level conversion"
git add README.md docs/
git commit -m "docs: record application and sensor integration decisions"
```

Se alterações não relacionadas estiverem no staging, revisar e separar antes. Nenhum commit, push ou publicação foi executado pelo assistente.
