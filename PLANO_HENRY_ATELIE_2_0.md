# Henry Ateliê 2.0 — Plano técnico e auditoria da Fase 1

**Status:** Fase 1 em andamento  
**Público-alvo definido:** Maison Henry + fabricantes, designers e empresas  
**Primeira entrega de produto:** Laboratório 3D e fabricação  
**Persistência nesta etapa:** local, com arquitetura preparada para nuvem futura  
**Repositório:** `diegolimacorporativo-png/Maison-Henry-atelier-`  
**Branch de trabalho e ponto de restauração:** `chore/henry-atelier-2-0-phase-1-audit`  
**Base preservada:** `main` no commit `f3ff404f5d7f719b758428fb4636e0bf28711e43`

---

## 1. Decisões de produto

1. O Henry Ateliê será uma plataforma multiuso, não exclusiva da Maison Henry.
2. A experiência atual da Maison Henry deve continuar funcionando.
3. A primeira evolução de produto será o Laboratório 3D, aproveitando o motor e os modelos já existentes.
4. Nesta fase, projetos continuam armazenados no navegador. Não será criado login, banco de dados ou sincronização remota.
5. O modelo de dados deve permitir introduzir no futuro organizações/workspaces, usuários e sincronização, sem acoplar o editor a um provedor de nuvem.
6. Não publicar alterações de produção sem testes de regressão e aprovação explícita.

## 2. Auditoria inicial do repositório

### Estrutura confirmada

- Site estático publicado pela Vercel, sem etapa de build descrita na configuração atual.
- `index.html`: página inicial/entrada do site.
- `atelie.html`: aplicação principal; contém aproximadamente 695 mil caracteres e a maior parte da lógica do editor.
- `vercel.json`: reescreve rotas como `/criar`, `/editor-3d`, `/tampas`, `/animais`, `/molde` e `/projetos` para a aplicação principal.
- Módulos JavaScript separados encontrados: `js/carregador.js`, `js/geometria-util.js`, `js/vetor-util.js`.
- A aplicação principal ainda possui um bloco JavaScript grande, incluindo a lógica 3D.
- O projeto já carrega Three.js r128 e GLTFLoader sob demanda.
- O repositório contém 12 modelos GLB de animais em `assets/modelos/`, além de imagens de frascos, tampas e biblioteca visual.
- `package.json` contém somente `@vercel/analytics`; os testes Python dependem de Playwright.

### Persistência e usuários

- Foram encontradas chamadas a `localStorage` e as chaves `atelie_caixas_v1`, `atelie_projetos_v1`, `henry_lib_mode` e `henry_seen`.
- Não foi encontrada utilização de IndexedDB no HTML principal.
- A documentação do projeto registra que não existe backend, banco de dados ou login atualmente.
- Portanto, hoje os dados pertencem ao perfil/navegador local. Isso não equivale a isolamento seguro entre clientes ou usuários que compartilham o mesmo aparelho.
- O backup/restauração em JSON e o armazenamento local devem continuar funcionando durante a evolução.

### Testes e documentação

- O repositório contém baterias Playwright/Python, incluindo testes de etapas, navegação, 3D, geometrias, exportações e responsividade.
- `RELATORIO_FINAL.md` registra historicamente 289 testes aprovados na evolução anterior.
- Esse número é um resultado documentado anteriormente, não uma execução feita nesta auditoria.
- Os scripts `testes/run_all.sh` e `testes/rodar_todos.sh` ainda apontam para caminhos antigos como `/home/claude/mh` e `wz/`, que não correspondem à estrutura atual `testes/`. O executor geral precisa ser corrigido e validado antes de ser usado como prova de regressão.
- `ARQUITETURA.md` descreve partes da aplicação como estando em `index.html`; a inspeção atual confirma que a aplicação principal e o grande bloco de lógica estão em `atelie.html`. A documentação precisa ser atualizada para refletir a estrutura real.

## 3. Riscos identificados e tratamento

| Risco | Consequência | Tratamento |
|---|---|---|
| Aplicação principal monolítica | Mudanças 3D podem afetar editor, projetos e exportações | Extrair módulos em etapas pequenas, com APIs explícitas |
| Test runner com caminhos antigos | Falsa sensação de cobertura ou bateria que não executa | Corrigir executor e registrar resultado real |
| Dados só no navegador | Perda ao limpar dados ou trocar aparelho | Preservar backup JSON; nuvem fica para etapa futura |
| Sem identidade/contas | Não há isolamento confiável entre clientes no mesmo navegador | Não prometer multiusuário seguro até existir autenticação e backend |
| Geometria visual não garante peça fabricável | STL pode ter espessura, malha ou encaixe inadequado | Validadores geométricos e protótipos físicos |
| Bibliotecas/CDNs externas | Falhas de rede podem afetar funções específicas | Preservar carregamento sob demanda, fallback e mensagens |
| Relatórios de testes antigos | Resultado histórico pode não refletir o código atual | Reexecutar a bateria no commit de referência |

## 4. Arquitetura-alvo

A evolução deve separar responsabilidades, sem migrar tudo de uma vez:

- **Core de projeto:** estado, criação, duplicação, versionamento, importação/exportação.
- **Core geométrico:** parâmetros em milímetros, primitivas, curvas, perfis e operações geométricas puras.
- **Scene 3D:** cena Three.js, câmera, luzes, materiais, seleção e transformações.
- **Componentes de produto:** frascos, gargalos, tampas, encaixes, caixas, berços e acessórios.
- **Fabricação:** validação de malha, unidades, orientação, espessura mínima configurável e exportadores.
- **Interface:** ferramentas, painéis, atalhos, visualização e fluxo responsivo.
- **Persistência:** interface de armazenamento desacoplada. Implementação local primeiro; adaptador remoto poderá ser acrescentado futuramente.
- **Testes:** unitários para geometria, integração para editor/armazenamento/exportação e E2E para fluxos reais.

### Modelo de dados recomendado

Cada projeto deve ter identificadores estáveis e metadados independentes do navegador:

- `projectId`, `workspaceId`, `schemaVersion`, `createdAt`, `updatedAt`.
- Unidades declaradas; dimensões físicas armazenadas em milímetros.
- Componentes com tipo, parâmetros, transformações, materiais e referências a assets.
- Histórico/versionamento com migrações de schema.
- Exportação/importação versionada em JSON.

Nesta fase, `workspaceId` é apenas uma fronteira lógica local, não uma credencial nem um mecanismo de segurança. A autenticação e o isolamento real ficam para uma futura fase de backend.

## 5. Plano de execução por fases

### Fase 1 — Proteção, diagnóstico e base confiável
1. Preservar a referência de produção em branch separada.
2. Mapear arquivos, rotas, bibliotecas, armazenamento, módulos e testes.
3. Atualizar documentação de arquitetura.
4. Corrigir os scripts de execução de testes.
5. Rodar as baterias existentes e registrar falhas/requisitos do ambiente.
6. Criar uma matriz de regressão para os fluxos 2D, 3D, projetos, PDF/SVG e mobile.

**Critério de aceite:** branch de restauração criada; documentação condizente com o código; executor de testes reproduzível; baseline real registrado; nenhuma mudança destrutiva em produção.

### Fase 2 — Núcleo do Laboratório 3D
1. Auditar o editor 3D já existente e suas funções públicas.
2. Separar cena, câmera, luzes, materiais, seleção e controles em módulos.
3. Definir sistema único de unidades: milímetros no domínio, conversão explícita para unidades da cena.
4. Implementar árvore de objetos e transformações numéricas. **Implementado na branch:** hierarquia com seleção, renomeação, ocultar/exibir e exclusão individual, mantendo a visibilidade no salvamento e na importação/exportação JSON.
5. Adicionar salvamento/restauração de cena sem quebrar projetos existentes. **Implementado na branch:** IndexedDB schema v1, autosave, recuperação após reload, cenas nomeadas e exportação/importação portátil `.henry3d.json`.
6. Garantir operação em celular, tablet e desktop.

**Critério de aceite:** abrir, editar, salvar, fechar e reabrir um projeto 3D com dimensões idênticas; exportar/importar cena em outro aparelho; testes de regressão aprovados.

### Fase 3 — Frascos, tampas e encaixes
1. Biblioteca paramétrica de frascos: cilíndrico, retangular, oval, quadrado, facetado e formatos especiais.
2. Gargalos e bocas com dimensões configuráveis.
3. Tampas com encaixe, folga e profundidade configuráveis. **Primeira entrega implementada na branch:** gerador paramétrico de par gargalo macho + tampa fêmea com diâmetro, altura, passo, altura do filete, folga radial e parede configuráveis; as duas peças entram separadas na hierarquia do Editor 3D.
4. Componentes decorativos e tampas escultóricas (incluindo modelos animais).
5. Medição de altura, largura, profundidade, volume aproximado e folgas.
6. Pré-visualização de montagem e interferências.

**Critério de aceite:** componentes editáveis, medidas rastreáveis e relatório de interferência para os encaixes suportados.

### Fase 4 — Fabricação digital
1. Exportar GLB para visualização/compartilhamento.
2. Exportar STL para impressão 3D.
3. Avaliar e implementar 3MF com biblioteca compatível e licença revisada.
4. Validar escala, normais, componentes desconectados, malha fechada e espessura mínima quando mensurável.
5. Mostrar alertas e impedir que a interface declare uma peça como pronta quando houver erro conhecido.
6. Criar instruções de protótipo e checklist de validação física.

**Critério de aceite:** arquivos reabertos em um fatiador de referência com escala correta; validação geométrica documentada; ao menos um protótipo físico testado.

### Fase 5 — Integração e preparação multiempresa
1. Conectar projetos 3D à Central de Projetos.
2. Relacionar frasco, tampa, rótulo, caixa e berço no mesmo produto.
3. Introduzir workspaces locais e exportação/importação por workspace.
4. Preparar contratos de persistência para sincronização futura.
5. Só projetar contas, permissões e backend quando houver decisão de implantação e requisitos de privacidade/LGPD.

### Fase 6 — Henry AI
1. Receber descrição em linguagem natural.
2. Converter em especificação estruturada e dimensões sugeridas.
3. Pedir confirmação para medidas ambíguas.
4. Gerar plano de operações e prévia.
5. Aplicar alterações editáveis no motor do Ateliê.
6. Validar geometria e exportação antes de declarar o produto concluído.

## 6. Próximas tarefas imediatas

- [x] Atualizar `ARQUITETURA.md` com a estrutura real (`index.html` + `atelie.html`).
- [x] Inspecionar os módulos e pontos de entrada do editor 3D atual.
- [x] Corrigir `testes/run_all.sh` e `testes/rodar_todos.sh` para usar a pasta `testes/`; criar servidor local com as rewrites da Vercel.
- [ ] Verificar dependências Playwright/Chromium e documentar instalação reproduzível.
- [ ] Executar bateria completa e separar falhas reais de falhas ambientais.
- [x] Criar `MAPA_MOTOR_3D.md` com o fluxo de renderização, frascos, tampas, Editor 3D, moldes, exportação P3 e persistência.
- [x] Definir teste E2E para criar, alterar, salvar, abrir cena nomeada, exportar/importar JSON e recuperar após reload (`testes/teste_persistencia_editor_3d.py`).
- [x] Implementar arquivo portátil de cena `.henry3d.json` sem alterar o backup antigo de embalagens.
- [x] Implementar hierarquia de objetos com seleção, renomeação, visibilidade e exclusão individual.
- [x] Ampliar o teste E2E para cobrir as ações da hierarquia (execução pendente).
- [ ] Executar o novo teste E2E e a bateria de regressão no Chromium.
- [x] Criar gerador paramétrico inicial de gargalo e tampa roscados (teste E2E adicionado; execução pendente).

## 7. Regras de segurança da evolução

- Não sobrescrever `main` diretamente durante a implementação.
- Trabalhar em branches pequenas e commits focados.
- Não remover nem renomear chaves de armazenamento sem migração e teste.
- Não alterar o formato de projeto sem `schemaVersion` e migração.
- Não adicionar login ou sincronização apenas no front-end e chamar isso de multiusuário seguro.
- Não considerar um modelo visualmente bonito como comprovadamente fabricável.
- Não publicar na produção antes de regressão e validação do usuário.
- Preservar o idioma, acessibilidade e responsividade atuais.

---

## Registro de execução da Fase 1

- [x] Confirmado repositório e branch principal.
- [x] Criada branch de restauração a partir do commit de produção.
- [x] Inventariada a árvore de arquivos e os assets 3D.
- [x] Identificada a aplicação principal em `atelie.html`.
- [x] Identificados armazenamento local e ausência de backend/login.
- [x] Identificados os módulos JavaScript existentes.
- [x] Identificada divergência entre documentação e estrutura atual.
- [x] Identificados caminhos obsoletos nos scripts de teste.
- [x] Corrigir os scripts e incluir teste E2E para persistência do Editor 3D.
- [ ] Executar a bateria completa de testes.
- [x] Atualizar `ARQUITETURA.md` após concluir o inventário detalhado do editor 3D.

**Limite desta auditoria:** o código e os scripts foram inspecionados no GitHub. Os executores foram corrigidos e preparados, mas a bateria ainda não foi executada nesta sessão. A montagem física de peças também não foi validada.


### Evolução do gerador de fechamentos (branch de auditoria)

- [x] Seletor entre rosca, pressão e rosca + O-ring visual.
- [x] Presets dimensionais M18 × 2, M20 × 2 e M24 × 3 como referências nominais não certificadas.
- [x] Teste E2E estendido para verificar os três modos e o carregamento do preset.
- [ ] Executar teste no Chromium e validar visualmente as geometrias.
- [ ] Conferir exportações em fatiador e testar protótipos físicos; não declarar vedação ou encaixe industrial sem essa validação.


### Verificação geométrica dos fechamentos

- [x] Corrigir o raio de raiz da rosca interna para considerar altura do filete e folga radial.
- [x] Verificar analiticamente as duas folgas radiais teóricas do par roscado antes da criação.
- [x] Calcular e exibir a interferência nominal do encaixe por pressão.
- [x] Ampliar o E2E com as relações dimensionais esperadas e manter o cubo como peça selecionada nas verificações de persistência.
- [ ] Executar E2E em Chromium; não foi localizado workflow de CI executado para este commit.
- [ ] Inspecionar malhas exportadas no fatiador e testar protótipos físicos.
