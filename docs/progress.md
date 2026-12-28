# Progresso e auditoria — Core Domain

**Data:** 28/12/2026  
**Fonte:** snapshot `smart-watert-tank.zip` enviado pelo usuário.  
**Versão declarada:** 0.1.0, em `pyproject.toml`.  
**Referência Git encontrada nos metadados do ZIP:** HEAD aponta para main; ref main = `2e15f95712cffa9589374f23c0965a6476c8c9b3`. Não foi feita verificação de equivalência entre a árvore de trabalho e o commit, de assinatura ou de publicação remota.

## 1. Resumo executivo

A estrutura e os comportamentos observados estão alinhados com o desenho desenvolvido nas 12 User Stories da primeira fase.

- Três classes de domínio, nenhuma dependência externa de produção; apenas `math` e imports internos.
- Duas suítes de testes unitários, com fixture compartilhada da caixa e fixture da política.
- 142 casos de Pytest passando (116 de WaterTank, 26 de WaterLevelPolicy).
- Mypy em modo strict sem problemas em 8 arquivos de origem.
- Ruff detectou 8 problemas de lint e 4 arquivos que precisam de formatação.
- A validação de alturas operacionais inválidas está implementada e sondagens adicionais a confirmaram, mas falta um teste unitário dedicado na suíte.
- Não há hardware, notificações, dashboard, persistência, CI/CD ou arquivo LICENSE na árvore de código/documentação recebida.
- O código-fonte e os testes originais não foram modificados nesta entrega. A documentação foi preparada em separado.

**Conclusão:** o escopo funcional inicial do domínio está implementado. Recomendamos concluir o pequeno saneamento de testes e lint antes de registrar formalmente o encerramento da Fase 01 e avançar para a US13. Não é uma versão pronta para uso em instalação real.

## 2. Rastreabilidade por User Story

| US | Descrição | Evidência observada | Situação |
|---|---|---|---|
| 01 | Litros por cm | `WaterTank.liters_per_centimeter`; testes com duas geometrias | Implementada e testada |
| 02 | Dimensões válidas | Construtor com positividade e finitude; casos negativos, zero e não finitos | Implementada e testada |
| 03 | Capacidade física | `physical_capacity`; parametrização com cinco caixas | Implementada e testada |
| 04 | Volume atual | `volume_at`; medições de zero à altura total e níveis inválidos | Implementada e testada |
| 05 | Altura do ladrão | Construtor e `overflow_capacity`; quatro alturas inválidas | Implementada e testada |
| 06 | Capacidade operacional | Construtor e `operational_capacity`; cinco cenários válidos | Implementada; falta teste dedicado de alturas inválidas |
| 07 | Volume restante | `remaining_volume`; limites e valores acima do alvo; exceções | Implementada e testada |
| 08 | Percentual | `fill_percentage`; 0 a mais de 100%; níveis inválidos | Implementada e testada |
| 09 | Segurança | `WaterLevelPolicy.classify`; 14 classificações, 10 configurações inválidas, 2 leituras inválidas | Implementada e testada |
| 10 | Tempo de enchimento | `filling_time_minutes`; casos com vazões positivas, zero, negativas e níveis inválidos | Implementada e testada |
| 11 | Tempo até o ladrão | `time_until_overflow_minutes`; mesmas classes de cenário e helpers privados compartilhados | Implementada e testada |
| 12 | Níveis e vazões | `math.isfinite` no construtor/estimador; comparação encadeada para níveis; testes de dimensões e vazões não finitas | Implementada; complementar testes de níveis e limites não finitos |

A situação acima se baseia em arquivos e execução, não apenas no checklist da conversa. Não foram executados testes de integração, MicroPython, sensores ou mensagens reais.

## 3. Execução de qualidade

A cópia de trabalho foi extraída separadamente da original. Foi utilizado CPython 3.12.16 e as versões das ferramentas encontradas no ambiente virtual incluído no ZIP; os caches não foram utilizados. Testes e análise foram executados localmente, sem acesso ao hardware e sem enviar mensagens externas.

| Comando | Ferramenta | Resultado |
|---|---|---|
| `python -m pytest -q` | Pytest 9.2.0 | **142 passed** |
| `python -m pytest -q tests/unit/test_water_tank.py` | Pytest | 116 passed |
| `python -m pytest -q tests/unit/test_water_level_policy.py` | Pytest | 26 passed |
| `python -m mypy` | Mypy 2.5.0 | Success: no issues found in 8 source files |
| `ruff check .` | Ruff 0.17.8 | 8 erros de lint |
| `ruff format --check .` | Ruff | 4 arquivos seriam reformatados; 5 já formatados |

Não foi medida cobertura de linhas/branches, pois pytest-cov não faz parte das dependências atualmente configuradas. Não afirmar 100% de cobertura.

### Diagnóstico do Ruff

| Arquivo | Ocorrências de lint | Formatação |
|---|---|---|
| src/domain/water_tank.py | I001 (imports) | Ajustar |
| src/domain/water_level_policy.py | I001; E501 (linha longa) | Ajustar |
| tests/unit/test_water_tank.py | I001; 3 × E501 | Ajustar |
| tests/unit/test_water_level_policy.py | I001 | Ajustar |

I001 refere-se à organização dos imports; E501 refere-se a linhas acima do limite de 88 caracteres configurado. Não indica uma falha matemática.

Correção proposta, em um commit próprio:

```bash
ruff check . --fix
ruff format .
ruff check .
ruff format --check .
python -m pytest -q
python -m mypy
git diff
```

Se persistir E501, quebrar as linhas manualmente e repetir as verificações. Após revisar:

```bash
git add src tests
git commit -m "style: format core domain and tests"
```

Esse commit ainda não foi executado no repositório.

## 4. Testes e refinamentos antes de US13

### Prioridade alta — lacunas de contrato

A validação da US06 existe no código, porém não há teste explícito de limites operacionais inválidos no snapshot. Sondagens adicionais sem alterar a suíte confirmaram rejeição de -1, 0, 62,5, 63, NaN e infinitos como altura operacional; é recomendado registrar esses casos como regressão.

```python
@pytest.mark.parametrize(
    "operational_height",
    [-1, 0, 62.5, 63, float("nan"), float("inf"), float("-inf")],
)
def test_should_reject_invalid_operational_height(
    operational_height: float,
) -> None:
    with pytest.raises(ValueError, match="Invalid operational height"):
        WaterTank(125, 116, 67, 62.5, operational_height)
```

A US12 também permite complementar os testes já existentes de níveis inválidos com NaN e ±inf. Sondagens adicionais confirmaram sua rejeição em `validate_level`, `volume_at` e `classify` na configuração de referência.

```python
@pytest.mark.parametrize(
    "level",
    [float("nan"), float("inf"), float("-inf")],
)
def test_should_reject_non_finite_level(
    tank: WaterTank,
    level: float,
) -> None:
    with pytest.raises(ValueError, match="Invalid water level"):
        tank.volume_at(level)
```

Na suíte da política, adicionar os mesmos valores ao teste de leitura inválida. Considerar também NaN/inf na altura do ladrão e nos três limites da política. As comparações encadeadas atuais já são esperadas a rejeitá-los, mas os testes documentam o contrato.

As propostas de teste acima não foram adicionadas ao código enviado. Depois de adicioná-las, executar novamente o Pytest e o Mypy.

### Prioridade média — empacotamento, rastreabilidade e configuração

| Pendência | Ação sugerida | Quando |
|---|---|---|
| README atual é somente um título | Incorporar README entregue e links para docs | Agora |
| LICENSE não encontrado; cabeçalhos proprietários também não aparecem no código enviado | Formalizar reserva de direitos conforme orientação e titularidade; preservar licenças de terceiros | Antes de distribuição |
| Dependências de desenvolvimento sem versões fixadas | Registrar as versões verificadas, definir lock/pins adequados à estratégia do projeto | Antes de CI |
| .venv incluído no ZIP apesar de ignorado no Git | Excluir ambientes e caches de futuras cópias; não copiar .git nem credenciais para distribuição | Agora |
| Git e assinatura remota | Verificar localmente os commits e criar tag assinada v0.1.0 se ainda não existir | Após todos os checks |
| Documentação técnica | Commitar os arquivos desta entrega com um commit docs | Agora |

### Prioridade futura — integração e robustez

- Verificar a versão de MicroPython e o suporte a anotações, módulos e representação de float.
- Tratar tipos brutos inválidos na fronteira (strings, booleanos, None e códigos de falha). Atualmente a tipagem estática não garante que o runtime rejeite uniformemente esses valores; bool, por exemplo, é um subtipo de int em Python.
- Dimensões e vazões finitas extremas ainda podem causar resultados não finitos, zero por underflow ou estouro de cálculos; avaliar limites físicos plausíveis e testar conforme necessário.
- Não foi adotada uma margem mínima obrigatória de centímetros entre limites. Validar precisão, ambiente e tempo real de resposta antes de usar a classificação para segurança.
- Introduzir Hypothesis quando houver demanda acordada para explorar propriedades: aumento do nível aumenta volume; restante nunca negativo; percentual a 100% no alvo; dobrar vazão reduz tempo pela metade; tempo até ladrão não inferior ao tempo operacional quando ambos definidos.
- Adicionar testes de integração de hardware, Wi-Fi e notificações; não confundir com a suíte atual.
- Não realizar acionamento elétrico neste MVP. Notificações não são proteção física garantida.

## 5. Roadmap a partir da Fase 02

| US | Entrega proposta | Critérios de aceitação iniciais |
|---|---|---|
| US13 | Caso de uso MonitorWaterLevel | Com a configuração real e entradas simuladas, retorna volume, percentual, restante, estado e previsões coerentes; orquestra o domínio sem internet/hardware |
| US14 | Contrato NotificationPort | Aplicação depende de contrato mínimo; domínio segue sem camada externa |
| US15 | FakeNotifier | Testes observam mensagens sem requisições reais |
| US16 | Política de emissão | Diferenciar estados, estado conhecido/desconhecido da bomba e falhas; mensagem urgente para CRITICAL/OVERFLOW |
| US17 | TelegramNotifier | Receber notificação real com configuração segura, tratamento de falhas e timeout; condições do serviço a confirmar |
| US18 | Deduplicação e repetição | Alertar em mudanças relevantes, evitar spam, permitir escalonamento e rearme; não confundir confirmação de mensagem com desligamento |
| US19 | Monitoramento simulado ponta a ponta | Inserir manualmente leituras sucessivas de 26, 55, 59, 61, 62,5 cm e observar saídas esperadas, inclusive erros e perda de conexão simulada |

As US13–US19 são backlog proposto. Detalhes de contratos, prioridades e critérios podem mudar conforme decisões de implementação. Não precisamos definir todas as portas ou DTO antes de criar o primeiro teste.

Fases posteriores: ESP32 + sensor + calibração; dashboard web; persistência e estimativa dinâmica de vazão; suporte a diferentes geometrias. O acionamento automático da bomba fica fora do MVP.

## 6. Critério de encerramento do domínio (Definition of Done)

- [x] US01–US12 presentes no código recebido.
- [x] Todos os testes existentes passam (142 casos na auditoria).
- [x] Mypy strict sem erros na auditoria.
- [ ] Testes explícitos de altura operacional inválida e novos casos não finitos incorporados.
- [ ] Ruff check e format --check sem pendências.
- [ ] Documentação revisada pelo titular e commitada.
- [ ] Tag de versão inicial criada/verificada pelo titular após validação.
- [ ] Compatibilidade com MicroPython verificada posteriormente, antes do firmware ser considerado pronto.

## 7. Como integrar esta documentação ao repositório

O pacote de documentação contém README.md e a pasta docs/. O README é uma proposta de substituição do arquivo que atualmente tem somente o título; preserve qualquer mudança local feita depois do envio. Extraia o pacote, compare os arquivos, copie para a raiz do repositório e revise o diff.

```bash
git status
git add README.md docs/
git diff --cached
git commit -m "docs: document core domain and architecture decisions"
```

Se o commit assinado estiver configurado globalmente, não é necessário repetir a configuração. A assinatura e o push não foram feitos nesta auditoria.

