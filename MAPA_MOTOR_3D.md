# Mapa técnico do motor 3D — Henry Ateliê

**Referência auditada:** branch `chore/henry-atelier-2-0-phase-1-audit`  
**Arquivo principal:** `atelie.html`  
**Biblioteca:** Three.js r128, carregada sob demanda por `js/carregador.js`  
**Unidade de projeto/fabricação:** milímetros (mm), com conversões locais para a escala da cena.

Este documento descreve o que existe no código hoje. Não significa que todos os caminhos foram executados em navegador nesta auditoria.

## 1. Visão geral do fluxo

```text
Interface / seleção de ferramenta
        |
        v
VIEW (3d | fr3 | cap3 | ed3 | mold3)
        |
        v
build3d() -> build3d0()
        |
        +--> cria/reutiliza WebGLRenderer, Scene, Camera, Lights, Environment
        |
        +--> constrói o objeto conforme VIEW
               |-- 3d: caixa / embalagem + berço
               |-- fr3: frasco de biblioteca, foto ou arquivo importado
               |-- cap3: tampa paramétrica ou escultura animal/importada
               |-- ed3: cena com objetos e primitivas
               |-- mold3: molde de fundição em duas partes
        |
        v
R3.mesh dentro de R3.grp
        |
        +--> controles de câmera e render loop
        +--> auditoria dimensional/visual
        +--> P3: preparar, validar e exportar STL / OBJ / 3MF / GLB
```

## 2. Núcleo de renderização

| Símbolo | Linha aproximada | Responsabilidade |
|---|---:|---|
| `is3V(v)` | 2817 | Identifica as vistas 3D |
| `R3` | 3204 | Estado compartilhado do renderer, cena, câmera, grupo, mesh e piso |
| `studioEnv(r)` | 3210 | Gera ambiente de iluminação/reflexos via CanvasTexture e PMREM |
| `build3d()` | 3216 | Entrada de reconstrução da vista; preserva estado da animação de dobra |
| `build3d0()` | 3217 | Cria/reutiliza WebGLRenderer, Scene, Camera, luzes, chão e loop; escolhe o construtor da vista |
| `faceCanvas()`, `sheetCv()`, `crop()` | 3206+, 1340+ | Convertem arte 2D em texturas para faces 3D |
| `audit3d()`, `audit3dMsg()` | após 3250 | Conferem medidas de faces curvas e compatibilidade do berço |
| `dropRig()`, `foldUI()`, `setFold()` | 3D packaging | Montagem animada da embalagem |

**Observação:** existe um único estado global `R3` compartilhado pelas ferramentas 3D. O loop usa `requestAnimationFrame` continuamente, mas só renderiza quando a área 3D está visível. A limpeza do objeto anterior ocorre em `build3d0()`; a gestão do ciclo de vida do renderer merece teste específico ao alternar muitas vezes entre ferramentas.

## 2.1 Geometria 3D das embalagens

Além da vista principal do cartucho, há construtores específicos para as demais estruturas:

| Função | Responsabilidade |
|---|---|
| `build3dNew()` | Monta geometrias especiais, incluindo maleta, expositores e caixas com bandejas/berços |
| `trayMesh()` (interna a `build3dNew`) | Constrói base, paredes e laterais inclinadas de bandejas |
| `build3dX()` | Constrói modelos com mais de uma peça, aplicando texturas às faces e ao berço |
| `build3dOther()` | Despacha modelos não-cartucho, incluindo cilíndrica, rígida e outras estruturas |
| `dropRig()` | Descarta a malha temporária da animação de montagem |
| `setFold(t)` | Alterna entre caixa montada e rig de montagem, atualizando câmera |
| `foldUI()` | Mostra/oculta os controles de montagem conforme a vista e o modelo |

A construção 3D usa arte 2D como textura nas faces. Isso mantém a identidade visual da embalagem sincronizada com o editor 2D, mas significa que parte das geometrias é uma representação de visualização, não necessariamente um sólido pronto para impressão 3D.

## 3. Frascos

| Função/estado | Responsabilidade |
|---|---|
| `BOT`, `BSZ`, `GLASS`, `CAPC`, `LIQ` | Catálogo de formatos, dimensões-base, vidro, tampa e líquido |
| `botFace()`, `botFit()` | Área útil frontal/curva e ajuste do rótulo |
| `buildBottleLib()` | Geometria paramétrica dos frascos e acabamentos |
| `placeLabel()`, `finishGrp()` | Aplicação do rótulo e escala da visualização |
| `analyzePhoto()`, `buildPhoto()` | Extração de silhueta e geração de frasco aproximado a partir de foto |
| `buildImported()`, `import3d(file)` | Carregamento de GLB/GLTF/OBJ para a vista de frasco |
| `exp3d(kind)` | Exportação da vista de frasco em STL/GLB |

**Ponto a validar:** o modelo obtido de foto é uma aproximação derivada da silhueta, não uma digitalização dimensional do objeto real. A interface deve deixar isso claro antes de tratar o modelo como fabricável.

## 4. Tampas e esculturas

| Função/estado | Responsabilidade |
|---|---|
| `CAPDEF`, `CAPFORM`, `CAPMAT` | Parâmetros, formatos e materiais |
| `capBody()`, `capLathe()`, `capMaterial()` | Geometria e acabamento de tampas convencionais |
| `ANMOD`, `ANGLB`, `anModel()` | Catálogo/cache e carregamento dos modelos GLB animais |
| `anRealGeo()`, `anRealClosed()`, `anRealMat()` | Ajuste dimensional, fechamento volumétrico e material das esculturas realistas |
| `capImport(file)` | Importa escultura externa |
| `buildAnimalCap()`, `buildCap()`, `buildCapView()` | Montagem da tampa e visualização |
| `capOnBottle()` | Posiciona a tampa no frasco |
| `capExport(kind, box)` | Valida e exporta tampa |

O catálogo de animais tem 12 arquivos GLB em `assets/modelos/`: águia, cavalo, cervo, cobra, elefante, gorila, leão, porco, rinoceronte, tigre, touro e urso.

**Ponto a validar:** a rotina `anRealClosed()` cria uma malha fechada por volume/SDF para exportação; isso precisa de validação geométrica e comparação em fatiadores, especialmente em esculturas finas.

## 5. Editor 3D de composição

O estado `ED` contém `items`, `sel` e `seq`. Cada item tem nome, raiz Three.js, posição, rotação, escala, material, cor e visibilidade. A hierarquia permite selecionar, renomear, ocultar/exibir e excluir cada objeto individualmente.

| Função | Responsabilidade |
|---|---|
| `edPrimGeo()` | Primitivas: cubo, cilindro, esfera, cone, toro, pirâmide e placa |
| `edAdd()` | Normaliza origem/apoio e adiciona objeto à cena |
| `edApply()` | Aplica transformações e material |
| `edBox()` | Calcula bounding box do item |
| `buildEdView()` | Monta cena, grade e caixa de seleção |
| `edScene()` | Clona os objetos para exportação |
| `edImport(files)` | Importa STL/OBJ/GLB/GLTF e cena portátil JSON `.henry3d.json` |
| `edAddPrim()`, `edAddCap()` | Adiciona primitivas e tampa atual |
| `edBuildThreadPair()` | Gera gargalo macho e tampa fêmea paramétricos com passo, filete, folga radial e parede configuráveis; cria duas peças independentes |
| `edSet()`, `edSel()`, `edUI()` | Atualização de propriedades, seleção e hierarquia de objetos |
| `edDeleteItem()` | Exclui uma peça individual e corrige o índice de seleção |
| `edSceneRecord()`, `edRestoreRecord()` | Serialização/restauração versionada da cena Three.js |
| `edExportJson()` | Exporta a cena completa como arquivo JSON portátil (`.henry3d.json`) |
| `P3.save()` / `P3.report()` | Exportação e relatório da cena |

**Correção implementada na branch de trabalho:** o Editor 3D agora serializa a árvore Three.js de cada peça (`Object3D.toJSON`) e guarda a cena em IndexedDB, com schema `henry-atelier-3d-scene` versão 1. Há recuperação automática após recarregar a página e salvamento manual de cenas nomeadas, com abrir/excluir. As transformações, seleção, nome, visibilidade, acabamento e cor são armazenados; os materiais originais são preservados separadamente dos acabamentos aplicados pelo editor. O armazenamento 3D é independente de `atelie_projetos_v1`, portanto não altera o formato dos projetos 2D. **Exportação portátil implementada na branch:** o botão “Exportar cena (.json)” gera um arquivo `.henry3d.json` com schema/version, transformações, materiais, cores e árvore de objetos. O mesmo arquivo pode ser importado pelo seletor “Abrir modelo / cena JSON”; a importação restaura a cena e atualiza a recuperação automática local. O formato portátil de cena é separado do backup JSON antigo de embalagens. **Limites:** IndexedDB pertence ao navegador/aparelho; não há sincronização em nuvem. A regressão E2E cobre o ciclo exportar/importar e recuperação, mas ainda precisa ser rodada em Chromium.

## 6. Exportação e validação de fabricação — P3

O objeto `P3` concentra:

- `tris()`: coleta triângulos das malhas visíveis e aplica matrizes de mundo.
- `prep()`: agrupa por peça, orienta Z para cima, centraliza e apoia na mesa.
- `weld()`: une vértices coincidentes para análise de arestas.
- `check()`: calcula triângulos, bordas abertas, arestas não-manifold, volume e bounding box.
- `stl()`: gera STL binário.
- `obj()`: gera OBJ.
- `tmf()`: cria pacote 3MF com unidade em milímetros e objetos separados.
- `glb()`: usa GLTFExporter.
- `file()`, `save()`: produzem arquivo e abrem prévia.
- `report()`, `txt()`: geram diagnóstico de malha e texto para interface.

**Limites do validador atual:** a checagem de arestas não equivale a uma certificação completa de fabricação. Ainda precisamos cobrir orientação consistente das faces, auto-interseções, componentes desconectados, espessura mínima, tolerâncias de encaixe e unidades/importação em fatiadores. A checagem básica agora também conta triângulos degenerados/coordenadas inválidas e arestas com orientação inconsistente; calcula o volume absoluto por peça para evitar cancelamento entre sólidos. O resultado não deve ser apresentado como “pronto para fabricar”: mesmo uma malha fechada e orientada ainda pode conter auto-interseções, paredes finas, folgas incorretas ou problemas de processo.

## 7. Molde de fundição

| Função | Responsabilidade |
|---|---|
| `MOLDDEF`, `moldS()` | Configuração de espessura, pinos, canais, folga e resolução voxel |
| `moldBuild()` | Gera volumes e malhas das metades A/B, pinos e canais |
| `moldGroup(print)` | Organiza as metades para visualização ou impressão |
| `buildMoldView()` | Cena de molde explodida/fechada |
| `moldUI()`, `moldSet()` | Controles de fabricação |
| `moldExport(kind)` | Exportação via P3 |

O cálculo usa malha volumétrica/SDF e resolução ajustável. O custo de memória/tempo depende da resolução voxel e do tamanho do molde; a interface deve mostrar progresso, estimativa e limites em dispositivos móveis.

## 8. Persistência atual

- `save()` grava o estado de embalagem em `atelie_caixas_v1`.
- `atelie_projetos_v1` armazena projetos de embalagem com nome, data e estado.
- `atelie_hist_v1` mantém versões recentes.
- Backup JSON exporta estado atual e projetos.
- O Editor 3D usa IndexedDB (`henry_atelie_3d`, store `scenes`) com autosave e cenas nomeadas; projetos de embalagem continuam em `localStorage`.

A camada de persistência futura deve oferecer uma interface independente do navegador e suportar migrações. Nesta fase, manter armazenamento local; nuvem e autenticação ficam para etapa posterior.

## 9. Plano de modularização recomendado

Não mover funções de uma vez. Ordem segura:

1. **Core geométrico 3D:** helpers puros de conversão, bounds, validação e unidades.
2. **P3 exportação:** separar coleta/preparação/relatório/exportadores e cobrir com testes.
3. **Editor 3D:** estado serializável, cena, itens, seleção e propriedades.
4. **Frascos:** catálogo paramétrico, foto e importação.
5. **Tampas e animais:** geometria, materiais e assets.
6. **Moldes:** cálculo volumétrico, visualização e exportação.
7. **Renderização compartilhada:** ciclo de vida do renderer, resize, controles e descarte de recursos.

Cada extração deve manter uma API explícita e ser seguida pela bateria de regressão.

## 10. Matriz mínima de testes para o Laboratório 3D

- Abrir e alternar entre todas as vistas sem erros JavaScript.
- Verificar renderer único, resize, retorno de aba e liberação de geometrias/texturas.
- Conferir dimensões em mm antes e depois de importar/exportar.
- Salvar/reabrir cena do Editor 3D com várias peças, transformações, materiais, visibilidade e hierarquia (coberto por `testes/teste_persistencia_editor_3d.py`; execução pendente).
- Importar GLB, GLTF, OBJ e STL; validar arquivos inválidos e limites de tamanho.
- Exportar STL/OBJ/3MF/GLB e reabrir os arquivos em ferramentas externas.
- Testar tampa/frascos e encaixes com tolerâncias positivas/negativas. O gerador de rosca é geométrico/conceitual; verificar interferência, folga efetiva, malha e protótipo físico antes de produção.
- Validar malha aberta, não-manifold, faces degeneradas, orientação das arestas e escala. O teste Playwright `teste_exportacao_malhas.py` foi executado em Chromium e passou: confere o STL binário (contagem e comprimento), o OBJ (vértices, faces e índices) e o 3MF (estrutura ZIP, XML, unidade em milímetros e índices). A recuperação automática após reload também passou em smoke test com posição X=37 mm. A suíte E2E completa de persistência e a regressão geral ainda precisam ser concluídas.
- Testar frascos e moldes em desktop, tablet e celular.
- Testar falhas de CDN, arquivos ausentes e cancelamento de exportação.

## 11. Estado da auditoria

- [x] Identificadas as entradas e o estado compartilhado do renderizador.
- [x] Mapeadas as famílias de frascos, tampas, animais, editor e moldes.
- [x] Mapeada a pipeline de exportação P3.
- [x] Confirmado armazenamento de projetos de embalagem.
- [x] Identificada a ausência original de persistência do Editor 3D.
- [x] Implementados autosave local em IndexedDB, recuperação após reload e cenas nomeadas (schema v1).
- [ ] Executar os testes no navegador e registrar baseline real.
- [ ] Validar arquivos exportados em fatiadores externos.
- [ ] Validar encaixes e protótipos fisicamente.
- [x] Adicionar gerador paramétrico inicial de gargalo/tampa roscados no Editor 3D (validação em navegador e física pendentes).

**Não foi executado teste de navegador ou fabricação física nesta auditoria.**


## 12. Sistemas de fechamento paramétricos

O Editor 3D oferece três modos iniciais: rosca helicoidal visual, encaixe por pressão com ressaltos de retenção e rosca acompanhada de um O-ring visual separado. O modo roscado inclui presets dimensionais de referência M18 × 2, M20 × 2 e M24 × 3; eles apenas preenchem diâmetro e passo e **não representam conformidade com perfil ISO, GPI, PP ou outra norma industrial**. O modo pressão usa folga radial nominal e ressaltos simplificados. O modo O-ring cria um anel separado para visualização; não calcula compressão, dureza, canal ou vedação certificada. Todos exigem protótipo, inspeção de malha e validação com o material e processo de fabricação reais.


## 13. Verificações geométricas analíticas dos fechamentos

O gerador verifica, antes de criar as peças, a igualdade da folga radial teórica nos dois lados do par de rosca: raiz interna menos crista externa e crista interna menos raiz do gargalo. A geometria reserva o diâmetro interno da tampa para a altura do filete e a folga informada, mantendo a parede nominal configurada. No encaixe por pressão, calcula a interferência radial nominal entre o ressalto do gargalo e o ressalto interno da tampa a partir da folga escolhida. Os valores são exibidos com duas casas decimais.

Essas são verificações dimensionais analíticas do modelo paramétrico, não uma análise de interseção de triângulos, espessura real em toda a malha, deformação, fadiga, força de abertura ou estanqueidade. O O-ring segue como peça visual sem canal calculado. A validação final exige abrir os STL/3MF em um fatiador, inspecionar as malhas e fabricar protótipos no material pretendido.
