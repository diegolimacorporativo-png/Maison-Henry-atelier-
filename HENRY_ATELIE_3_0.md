# Henry Ateliê 3.0 — implementação incremental

## Estado inicial auditado

- Repositório: `diegolimacorporativo-png/Maison-Henry-atelier-`
- Base: `main`
- Commit-base: `f425c5f2be3bc83ca7b0661ee06dc138eedc3883`
- Aplicação principal: `atelie.html`
- Persistência atual do editor: `localStorage`, chave `atelie_caixas_v1`
- Biblioteca atual: 18 identificadores de estrutura presentes no seletor `#wzModel`.
- Deploy de produção consultado: estado `READY`, apontando para o commit-base.
- Checks do commit-base: os três status Vercel retornaram `success`.
- Pull requests abertos encontrados: nenhum.
- Branch principal: sem proteção configurada no metadado consultado.
- O repositório contém testes Playwright/Python, mas esta auditoria não executou a suíte em um ambiente de navegador.

## Regras de preservação

1. Não reescrever nem refatorar o motor geométrico como parte de funcionalidades de produto.
2. Não alterar identificadores existentes de modelos.
3. Não mudar o formato da chave `atelie_caixas_v1` nem migrar projetos sem plano de compatibilidade.
4. Novas telas e módulos devem integrar por adaptadores e contratos explícitos.
5. Mudanças que afetem molde, corte, vinco, sangria, dimensões ou exportação exigem regressão e comparação com a versão-base.
6. Não publicar diretamente em `main`; trabalhar nesta branch e abrir PR para revisão.

## Fases

### Fase 0 — Proteção
- Criar branch de trabalho.
- Registrar commit-base e inventário de estruturas.
- Definir contrato de preservação e regressão.

### Fase 1 — Biblioteca comercial
- Catalogar os 18 modelos já existentes sem duplicá-los.
- Separar metadados comerciais da geometria.
- Futuramente integrar filtros por categoria, família e aplicação ao seletor existente.
- Não anunciar um modelo como suportado sem existir no motor e passar pela validação correspondente.

### Fase 2 — Projetos e clientes
- Definir modelo de dados versionado.
- Criar adaptador de leitura/escrita compatível com `atelie_caixas_v1`.
- Fazer exportação/importação e backup antes de considerar sincronização em nuvem.

### Fase 3 — Assistente Henry AI
- Traduzir pedidos em parâmetros validados.
- Usar apenas estruturas e parâmetros suportados pelo motor.
- Solicitar dados faltantes; não inventar medidas nem geometrias.

### Fase 4 — Design gráfico
- Acrescentar recursos visuais em camadas independentes do motor de faca.

### Fase 5 — Produção gráfica
- Desenvolver perfis e pré-impressão como camada complementar.
- CMYK/PDF-X dependem de especificação técnica e testes com gráficas; não prometer conformidade sem validação.

### Fase 6 — Experiência para marcas e gráficas
- Separar fluxos de criação e produção sem duplicar a lógica geométrica.

## Primeira entrega desta branch

`data/catalogo-estruturas.v1.json` descreve os identificadores existentes em `atelie.html`. É um catálogo complementar e ainda não é consumido pela interface. A integração visual será uma mudança posterior, depois de validar os metadados e o contrato de leitura.
