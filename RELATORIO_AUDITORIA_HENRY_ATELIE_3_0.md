# Relatório de Auditoria — Henry Ateliê 3.0

Data: 2026-12-13 · Auditoria técnica completa, validação e estabilização a partir do
código-fonte em produção, com execução de testes e medição dos arquivos gerados
(não só análise visual). Correções aplicadas e publicadas com autorização de Diego
(“continue e assim que finalizar publique”, 2026-12-13 06:34 -03).

**Regras respeitadas:** sem login/nuvem novos; nenhuma funcionalidade ou modelo
removido; nenhuma dimensão de molde validado alterada sem justificativa e teste;
compatibilidade com projetos antigos mantida; **fabricação não declarada aprovada
sem validação física** — fundo automático (crash-lock), tampa separada, rosca,
encaixe por pressão, O-ring, berços novos e animais reprovados seguem como
pendência física/geometria até prova real.

## 1. Escopo e base auditada

- Produção conferida nos três lados antes de editar: `main` do GitHub em
  `9f8679ab` (“Esclarece modo e itens por página na Biblioteca”), deploy de
  produção do projeto Vercel **henry-atelie** `READY` nesse commit, e site ao
  vivo servindo `index.html` de 120.703 bytes e `atelie.html` de 766.973 bytes,
  idênticos byte a byte (SHA-256) à base de trabalho da auditoria.
- Branch de trabalho local: `auditoria/henry-atelie-3-0-estabilizacao`.
- Cinco frentes de auditoria (editor/berço/rótulo, confirmação em execução,
  biblioteca/projetos/UX, 3D/exportação, inventário/testes) e três frentes de
  correção (editor, projetos, 3D), integradas e revalidadas em conjunto.

## 2. Inventário do produto

Site estático sem build e sem backend (Vercel), persistência 100% local
(localStorage + IndexedDB), sem conta e sem sincronização — por decisão de produto.

| Parte | Conteúdo |
|---|---|
| `index.html` (120.703 B) | Home/estúdio 3D: tour, personagem, vitrine, CTA para o editor no modelo escolhido |
| `atelie.html` (766.973 B) | Aplicação principal: editor de embalagens (18 modelos), biblioteca (86 modelos), berço inteligente, rótulos/tags, Cap Designer (34 tampas), Coleção Animal (12 GLBs), Editor 3D, molde de fundição, projetos/backup |
| `estudio-rotulos.html` (21.933 B) | Estúdio de Rótulos independente |
| `js/` (4 arquivos) | Carregador de CDN com espelho, geometria/vetor utilitários, analytics |
| `assets/` | 86 miniaturas da biblioteca, 69 ícones, 12 GLBs de animais (~34 MB), Three local + personagem |
| `testes/` | Suíte Playwright (31 scripts no `run_all.sh` + auditoria mobile) — agora 35 scripts com os 4 novos desta auditoria |
| Rotas | `/criar`, `/biblioteca`, `/rotulos`, `/tampas`, `/animais`, `/editor-3d`, `/molde`, `/conferir`, `/projetos`, `/como-montar`, `/estudio-rotulos` |

Funcionalidades inventariadas e exercitadas: 18 estruturas de caixa (cartucho,
cilíndrica, rígida, luva, gaveta, travesseiro, hexagonal 3–8 lados, livro,
vitrine, fundo automático e variantes expositor/bandeja com tampa separada/alça,
maleta, cubo com frente, portão, pedestal, pétala), folhas A4/A3/personalizado
sem reduzir escala, sangria 0–5 mm, área segura, corte×vinco×cola, várias por
folha, berço inteligente (5 modelos, semáforo, sugestão de 1 toque), rótulo
inteligente por categoria, biblioteca com filtros/busca/favoritos/recentes,
projetos locais com versões e backup JSON, tampas paramétricas e fechamentos
(rosca/pressão/O-ring, referências M18/M20/M24), animais realistas, Editor 3D
com cenas nomeadas e export/import JSON, molde de fundição, saídas PDF
casa/gráfica/prova, SVG em camadas, DXF, STL/OBJ/3MF/GLB com validação de malha.

## 3. Método

Leitura de código + execução real: Playwright/Chromium headless (viewport
390×844 e desktop, `window.__HA` só em localhost/`?ha-test`), harness CDP
dirigindo a UI real, jsdom para biblioteca/projetos, e medição dos arquivos
gerados fora do navegador com parsers próprios (STL binário, GLB/glTF com
transformações de nó, 3MF ZIP+XML, DXF, PDF com poppler). Números deste
relatório são medidos, não estimados, salvo onde indicado “aritmética/leitura”.
Limites do ambiente estão na seção 12.

## 4. Problemas encontrados — críticos e altos

### Críticos (corrigidos)
1. **Frasco 3D exportado na escala da cena** (`exp3d`): frasco de 88 mm saía com
   STL de 1,97 unidades e GLB de 1,97 **metros**, ainda com a rotação de
   apresentação do momento. O botão prometia “para impressora 3D”.
2. **Animal exportado antes de o GLB carregar saía só com a base** (22×22×10 mm,
   1.152 tri) com relatório “✓ Malha fechada” — na biblioteca de tampas, no Cap
   Designer e ao adicionar ao Editor 3D.

### Altos (corrigidos)
3. **Berço com eixos trocados** em hexagonal/pétala/maleta: plataforma
   hexagonal de 115×60 mm aprovada para um hexágono de círculo interno Ø52 mm;
   altura interna de 30/36 mm gerando falso “não fecha”.
4. **Sugestão “aumentar a caixa” crescia o eixo errado** nos fundos automáticos:
   loop infinito engordando a frente, profundidade/altura nunca corrigidas.
5. **Rótulo inteligente aplicava silenciosamente** ao trocar categoria/produto,
   sobrescrevendo caixa, frasco, volume, tipo e medidas manuais, sem prévia —
   chamando de “Sugestão” algo já aplicado.
6. **Import/autosave sem saneamento derrubava o app**: `cat`/`model` inválidos
   ou medidas absurdas (`dh:1e9`) no backup ou no autosave impediam o editor de
   abrir (0 cartões, sem recuperação).
7. **“Salvar como projeto” sobrescrevia projeto homônimo sem confirmar** —
   perda silenciosa de projeto do usuário.
8. **Backup não restaurava o que prometia**: a caixa atual (`current`) era
   exportada e ignorada; tampa (`cap`), foil (`fxEls`), molde (`mold`) e `lib`
   eram descartados na importação.
9. **Validador de malha não media o arquivo entregue**: degenerados eram
   descartados na solda antes de contar; o STL/GLB saía com 192 degenerados e
   normais zero num cilindro “ok”. Prévia GLB reportava “0 × 0 × 0 mm”.
10. **Molde de fundição anunciava “prontas para o fatiador”** olhando só bordas
    abertas, ignorando não-manifold/degenerados (rinoceronte com nm=2 aprovado
    na mensagem).

### Altos (não corrigidos — pendência declarada)
11. **7 dos 12 animais reprovam** no próprio critério do app após o fechamento
    voxel (cobra 1 degenerado de área zero + 3 bordas abertas; tigre, touro,
    gorila, porco, águia, rinoceronte idem) e o GLB de 10/12 sai aberto. O
    relatório agora identifica a reprovação sem escondê-la; a geometria não foi
    “consertada” nesta auditoria e o download segue liberado com aviso.
12. **Rosca sai aberta** (20 bordas abertas por peça, tubo helicoidal sem tampa
    nem união booleana), pressão com interferência nominal de 0,04 mm (abaixo
    da tolerância típica de FDM) e O-ring apenas visual, sem canal/compressão.
    Nenhum fechamento foi impresso/montado: **fabricabilidade adiada**.

## 5. Problemas encontrados — médios e baixos

Corrigidos nesta auditoria: semáforo amarelo mesmo com furo maior que a
plataforma e borda negativa mascarada como “0,0 mm”; plataforma do berço XM na
medida nominal sem desconto de 1,5 mm; difusor/creme herdando caixa
splash/sabonete que não comporta o frasco (difusor de 25 cm em caixa de 13 cm);
home spray ausente do rótulo inteligente; “girar o produto” no berço mutando as
medidas do frasco e quebrando o rótulo; rótulo redondo maior que a volta inteira
considerado “ok” e folha de rótulos vazia sumindo do PDF em silêncio; 22 cartões
da biblioteca em branco sem CDN/WebGL (sem fallback para a imagem existente);
favoritos corrompidos zerando a biblioteca; home presa na tela de carregamento
sem WebGL; falta de aviso estrutural “só neste navegador, sem sincronização”;
DXF do cartucho sem camada COLA; peças de mesmo nome fundidas num objeto só no
3MF; importação 3D convertendo objeto de 1,5 mm para 1.500 mm pela heurística
metros/mm; import de backup cortando projetos acima de 300 sem avisar.

Não corrigidos (registrados, sem esconder): compensação de espessura soma 1× a
espessura por dimensão em vez de 2× (erro sistemático de ~0,4 mm com papel de
0,4 mm; mudar mexeria em dimensões validadas — decisão de produto pendente);
dimensão fantasma no cartão de hexagonal/pétala (10 modelos mostram 3ª medida
não usada) e acabamento do cartão ≠ aplicado em 35/86 modelos; “Personalizar”
apaga o “voltar ao meu projeto” e abrir projeto com alterações não salvas não
confirma; Tela cheia da biblioteca não persiste (causa do “11 às vezes, 15
outras” — já esclarecido no texto da contagem em produção); modo
iniciante/avançado morto na UI; PDF “para gráfica” é RGB sem CMYK/PDF-X/
TrimBox/cor spot/camadas (serve como arte+faca em vetor, não como arquivo
fechado de gráfica profissional); subtítulo de sangria fixo em “3 mm”; arte do
SVG é JPEG embutido, não vetor editável; arquivos 3D gigantes sem aviso (STL de
animal até ~18 MB, molde 16–22 MB, voxel 0,4 mm ≈ 741 mil tri e ~24 s);
GLTF com `.bin` externo não abre; pré-carga de jsPDF+Three para todos, prévia
de cartão em 2250×2250 sem cache, CDN sem SRI e versões antigas, sem service
worker/offline real; alvos de toque de 34–40 px; busca sem multi-termo;
autosave perdendo o logo em silêncio quando a quota estoura; CI não roda em
`main`/PR.

## 6. Correções aplicadas (por frente)

**Editor/berço/rótulo** — mapa de eixos por modelo (`insAxes()`) compartilhado
por geometria, altura interna e “aumentar a caixa”: hexagonal/pétala com
plataforma limitada ao círculo interno menos 1,5 mm, maleta/AUTOS com altura
correta, XM genérico com desconto de 1,5 mm; semáforo honesto (vermelho quando
não cabe, borda real com sinal); rótulo inteligente com **prévia da sugestão**
(Aplicar/Manter o meu) sem alterar o projeto ao selecionar, medidas manuais
preservadas, status “Aplicado:”; difusor/creme/home spray com caixa estimada
identificada como estimativa quando o tamanho da categoria não comporta o
frasco; home spray como categoria própria; rótulo maior que a volta/frente
reprovado e folha de rótulos vazia bloqueando a exportação com mensagem;
“girar 90°” só no berço (`insRot`), sem mutar o frasco.

**Projetos/biblioteca/home** — saneamento de estado (`sanitizeState`) na carga
do autosave, import, histórico e abertura de projeto (enum de categoria/modelo,
faixas de medida, cores, logo só data URL de imagem; inválido cai para o
padrão e o app abre); salvar nunca sobrescreve homônimo sem confirmar;
backup restaura `cap`/`fxEls`/`mold`/`lgEd`/`lib` e pergunta se restaura também
a caixa atual (guardando a anterior em Versões recentes); favoritos/recentes e
lista de projetos validados contra storage corrompido; 22 cartões com imagem de
fallback atrás do canvas 3D; home sem WebGL mostra erro com link para `/criar`
em vez de ficar no loading; aviso fixo em Meus projetos de que é só neste
navegador/aparelho, sem conta e sem sincronização.

**3D/exportação** — frasco exportado em mm reais sem escala/rotação de
apresentação, pelo motor P3 com relatório de malha; animal nunca exporta só a
base (aguarda o GLB ou bloqueia com mensagem, em todos os caminhos); validador
conta degenerados antes de descartar, separando colapso removível de área zero
que reprova, e o arquivo STL/GLB sai sem degenerados/normais zero; prévia GLB
em mm reais; mensagem do molde só aprova com bordas, não-manifold, degenerados
e orientação zerados, sempre com a ressalva de validação física; DXF/SVG do
cartucho com camada COLA; mesmo nome não funde peças no 3MF; importação só
converte metros→mm para GLB/GLTF, OBJ/STL mantêm mm com aviso do tamanho
detectado.

**Testes** — 4 testes novos ligados ao `testes/run_all.sh`:
`teste_berco_inteligente.py` (estendido), `teste_rotulo_inteligente.py`,
`teste_projetos_backup.py`, `teste_auditoria_3d.py` (este rodou pela primeira
vez em Playwright nesta integração; três defeitos de navegação/medição do
próprio teste foram corrigidos sem tocar nas assertivas).

## 7. Antes × depois (medido)

| Caso | Antes | Depois |
|---|---|---|
| Frasco cilíndrico 88×49 mm, STL | 0,88×1,62×0,90 un. (escala da cena) | **48,0×48,9×88,0 mm**, 0 degenerados |
| Frasco, GLB | 0,88×1,62×0,90 **m** | **0,048×0,088×0,049 m** |
| Leão exportado carregando | STL só da base 22×22×10, “malha fechada” | aguarda; STL **31,4×36,7×40 mm**, 5.410 tri, 0 degenerados |
| Tampa cilíndrica Ø24×20, STL | 960 tri, 192 degenerados/normais zero, relatório “ok” | **768 tri, 0/0**; relatório conta os 192 de polo removidos |
| Prévia GLB da tampa | “0 × 0 × 0 mm, volume ≈ 0” | **“24 × 24 × 20 mm, 8,9 cm³, 768 tri”** |
| Berço hexagonal 11,5×Ø6 | plataforma 115×60 mm aprovada, altura interna 30 mm | plataforma **50,5×50,5 mm**, altura **115 mm**; 1 aplicação da sugestão resolve |
| “Aumentar a caixa” (automático apertado) | loop crescendo a frente, borda sempre −2,55 mm | 1 aplicação: profundidade 3,0→**4,2 cm**, borda **3,45 mm**, ok |
| Semáforo, furo > plataforma | 🟡 “Cabe com ajuste… borda 0,0 mm” | 🔴 “Não cabe assim… borda **-0,55 mm**” |
| Trocar produto para vela | caixa/frasco/rótulo/medidas manuais sobrescritos sem aviso | só a **prévia** muda; “Manter o meu” não altera nada |
| Difusor 100 ml | caixa splash 13×5×3,2 cm sem aviso | caixa estimada **25,6×7,0×7,0 cm** identificada como estimativa |
| Rótulo 25×30 cm | folha some do PDF em silêncio | erro claro bloqueando, com o máximo que cabe |
| Backup com `cat` inválido | app não abre mais | saneado, app abre com o padrão |
| Salvar homônimo da biblioteca | projeto antigo substituído em silêncio | pergunta; cancelar mantém o antigo |
| DXF do cartucho | CORTE 28 / VINCO 12 / **COLA 0** | CORTE 28 / VINCO 12 / **COLA 4** |
| OBJ de 1,5 mm importado | virava 1.500 mm | entra **1,5 mm** com aviso |
| Matriz do berço (495 casos) | 179 encaixes aprovados | **164** — diferença é o desconto de 1,5 mm da plataforma XM: parte dos “encaixes” antigos era plataforma na medida nominal, que entraria forçada |

## 8. Testes aprovados

Suíte completa executada na integração (35 scripts do `run_all.sh` + auditoria
mobile), com reexecução dos que falharam por timeout de carregamento sob WebGL
por software. **30 scripts aprovados, 5 reprovados, 1 adiado** (seções 9–10).

| Script | Resultado |
|---|---|
| teste_etapa2 / etapa3 / etapa4 / etapa5 / etapa6 | 46/46 · 29/29 · 25/25 · 13/13 · 13/13 |
| teste_etapa7_amostras | 10/10 modelos, medidas dentro dos arquivos |
| teste_refino_3d / teste_exportacao_malhas / teste_refino_modulos | 12/12 · aprovado · 17/17 |
| teste_persistencia_editor_3d | aprovado na reexecução (1ª passagem: timeout de espera, flaky conhecido) |
| teste_refino_papel_sangria / teste_fundo_automatico | 29/29 · 61/61 (aprovação automatizada ≠ validação física) |
| teste_icone_com_logo / teste_navegacao_artes / teste_textos_curvas | 9/9 · 27/27 (41 artes) · 24/24 |
| t14 / t15 / t16 / t17 / t18 | 27/27 · 9/9 · 50/50 · 48/48 · 18/18 |
| t20 / t21 / t22 / t24 / t27_modelo_do_inicio | 29/29 · aprovado (7 checagens) · 61/61 · 67/67 · aprovado |
| auditoria_celular (390×844) | 20 cenários, overflow/small/zoom = 0 |
| teste_berco_inteligente / teste_rotulo_inteligente | 45/45 · 17/17 |
| teste_projetos_backup / teste_auditoria_3d | 42/42 · aprovado |


Testes novos desta auditoria (execução integrada, Chromium/Playwright):
berço inteligente **45/45**, rótulo inteligente **17/17**, projetos/backup
**42/42** (29 casos em Node sobre as funções reais + 13 checagens estáticas),
auditoria 3D/exportação **aprovado** (frasco mm/m, preload animal, validador,
prévia GLB, molde, DXF COLA, 3MF mesmo nome, importação). Sintaxe de todos os
scripts inline de `atelie.html` (9) e `index.html` (3) validada.

## 9. Testes reprovados

**5 scripts reprovados, todos conhecidos de antes desta auditoria e nenhum
causado pelas correções** (mesmos pontos de falha da bateria de auditoria;
timeouts de carregamento/clique sob SwiftShader dominam):

| Script | Evidência nesta integração | Leitura |
|---|---|---|
| t19 | 13 aprovadas e timeout determinístico no clique em “Voltar ao meu projeto”, reproduzido na integração igual à auditoria | candidato a defeito de acionabilidade ou artefato do ambiente; reproduzir em navegador real |
| t23 | 6 aprovadas e timeout após clique de paginação; reexecução com timeout de carregamento | idem |
| t25_navegacao | 10 aprovadas e timeout no ponto conhecido pós-atalhos | investigar em navegador real |
| t26_paginas | 14 aprovadas e timeout de clique, repetido | idem |
| t28_biblioteca_filtros | 10/11 nas duas passagens; só “Imagens dos cartões visíveis carregam” (86 modelos, busca, filtros e favoritos ok) | imagem de algum cartão não completa em 900 ms neste ambiente (lazy/timing); confirmar em navegador real |

O t22 inicialmente reprovou 1 assertiva porque esperava a heurística antiga de
importação (OBJ em metros ×1000) que esta auditoria corrigiu de propósito; a
expectativa foi atualizada para o comportamento validado e o t22 fechou
**61/61**. Nenhuma outra regressão foi causada pela integração: os scripts que
falharam na 1ª passagem por timeout de carregamento (persistência, fundo
automático, ícone, navegação de artes, textos em curvas, t14–t18, t20)
aprovaram na reexecução sem mudança de código.


Falhas conhecidas da bateria anterior (t19, t23, t25, t26 e imagens do
t28; o t21 aprovou na reexecução) foram reexecutadas nesta integração e estão classificadas acima sem
esconder nenhuma; timeouts de espera/clique sob WebGL por software
(SwiftShader) são o padrão dominante e não foram confirmados como defeito de
produto em navegador/aparelho real.

## 10. Testes adiados

- `t29_serpente_pendente`: marcador deliberado — tampa de serpente/cobra com
  degenerado conhecido **persiste como pendência** (reconfirmado: 1 degenerado
  de área zero + 3 bordas abertas após o fechamento voxel, `ok=false`).
- Fabricação de fundo automático, tampa separada, rosca/pressão/O-ring, berços
  hexagonais/pétala e animais voxel: **adiado até validação física**.
- Fatiamento em fatiador externo e impressão física: adiado.

## 11. Testes não executados

- iPhone/Android/Safari/Firefox reais, fluidez e toque no aparelho: **não
  executado** (só Chromium headless desktop com SwiftShader e jsdom).
- `pdfs.py` e `avaliacao_logos.py`: não são testes da suíte (gerador antigo e
  experimento, dependências/caminhos ausentes) — não executados, sem exclusão
  silenciosa do inventário.
- CMYK/PDF-X, quota de IndexedDB com cena grande, falha de CDN de fontes de
  ponta a ponta: não executado.
- Validação física de qualquer molde/encaixe novo: não executado.

## 12. Limitações, riscos de regressão e pendências físicas

**Limitações do ambiente:** o Chromium da VM bloqueia `localhost` (contornado
por harness que entrega os arquivos locais byte a byte e os bytes de CDN por
interceptação — rede real e timing de CDN não são exercitados como num
navegador comum); WebGL por software deixa a suíte lenta e gera timeouts
flaky; jsdom não faz layout nem WebGL. Resultados valem para
lógica/geometria/UI/arquivos gerados.

**Riscos de regressão:** `atelie.html` concentra quase tudo num arquivo só
(agora ~786 KB) — qualquer edição tem raio de impacto grande; os três patches
mexiam no mesmo arquivo e foram integrados com resolução manual de conflitos
preservando as três correções (campo `insRot`/`labManual` no saneamento de
estado e API de teste `capFile` aguardando o animal). A matriz do berço mudou
de 179 para 164 encaixes pelo desconto de plataforma (intencional, ver seção
7). Caixa estimada de difusor inclui as varetas na altura. `insRot` não tem
interruptor próprio na UI. Plataforma hexagonal/pétala continua retangular
limitada ao círculo interno — os cantos podem encostar nas paredes do prisma.
Prévia GLB do frasco conta peças por mesh e não vê não-manifold entre meshes
(o relatório principal mostra). CI continua sem rodar em `main`/PR.

**Pendências físicas (obrigatórias antes de produzir em quantidade):**
1. Fundo automático: imprimir 1 unidade de cada variante (automático,
   expositor, bandeja+tampa separada, alça) no cartão real, colar achatado,
   armar 10×, medir folga da tampa (2,5 mm se travar, 1,5 mm se frouxa).
2. Berços novos: um de cada modelo (plataforma, suspenso, cruz, rampa, anel) e
   um hexagonal e um pétala, encaixando o produto real.
3. Rosca/pressão/O-ring: imprimir o par gargalo+tampa, confirmar com
   paquímetro, testar rosqueamento, resistência e vedação.
4. Animais reprovados (cobra, tigre, touro, gorila, porco, águia,
   rinoceronte): geometria voxel a corrigir/decimar e revalidar; até lá,
   tratados como não fabricáveis, com a reprovação visível no relatório.
5. Conferir no iPhone: home, biblioteca (cartões com imagem offline), salvar
   homônimo, restaurar backup com caixa atual, prévia do rótulo e sugestão do
   berço.

## 13. Notas por módulo, arquivos modificados e publicação

### Notas (0–10, após as correções; entre parênteses, antes quando mudou)

| Módulo | Nota | Justificativa curta |
|---|---:|---|
| Home / estúdio 3D | 8,0 (7,0) | Tour e CTA sólidos; sem WebGL agora tem saída clara |
| Editor de embalagens e moldes | 8,0 | 18 modelos, folha sem reduzir escala, sangria/área segura; espessura 1× pendente |
| Berço inteligente | 8,0 (5,0) | Eixos, semáforo e sugestão corretos; falta físico hexagonal/pétala |
| Rótulo inteligente | 8,0 (5,0) | Prévia sem aplicar, estimativas identificadas, home spray; sem sangria própria |
| Biblioteca (86 modelos) | 7,5 (6,5) | Filtros/busca/fallback ok; dimensão fantasma e acabamento divergente |
| Projetos, backup e persistência local | 8,0 (5,0) | Saneamento, homônimo e restauração corretos; sem sincronização por decisão |
| Cap Designer | 7,5 | 14 formas fechadas; medidas nominais divergentes em esfera/hex/coroa |
| Coleção Animal | 5,0 (4,0) | Preload corrigido, mas 7/12 reprovam na geometria voxel |
| Editor 3D e cenas | 8,0 | Persistência, hierarquia e import/export validados |
| Fechamentos (rosca/pressão/O-ring) | 4,5 | Rosca aberta, pressão irrealista, O-ring visual; sem físico |
| Molde de fundição | 6,5 (5,5) | Mensagem honesta; arquivos gigantes e voxel lento |
| Exportação 2D (PDF/SVG/DXF) | 7,0 (6,5) | Escala e textos em curvas ok; sem CMYK/PDF-X |
| Exportação 3D (STL/OBJ/3MF/GLB) | 8,0 (5,0) | mm/m reais, arquivo limpo e relatório que descreve o arquivo |
| Performance e offline | 6,0 | Pré-carga e prévias caras, sem service worker |
| UX e mobile | 7,0 | Fluxos claros; alvos de toque pequenos, modo avançado morto |
| Testes automatizados | 7,0 (5,5) | 35 scripts na suíte; CI fora do main, timeouts flaky |
| Arquitetura e manutenção | 5,5 | Monólito de ~786 KB, sem build; risco de regressão alto |
| **Geral** | **7,2** | Produto funcional e agora honesto nos pontos críticos; fabricação segue pendente de físico |

### Arquivos modificados

- `atelie.html` — 766.973 → 785.848 bytes (editor, berço, rótulo,
  projetos, biblioteca, 3D/exportação).
- `index.html` — 120.703 → 121.531 bytes (home sem WebGL).
- `testes/teste_berco_inteligente.py` — estendido (+13 checagens).
- `testes/teste_rotulo_inteligente.py` — novo.
- `testes/teste_projetos_backup.py` — novo.
- `testes/teste_auditoria_3d.py` — novo.
- `testes/run_all.sh` — 4 testes novos ligados à suíte.
- `testes/t22.py` — expectativa de importação OBJ atualizada para o comportamento corrigido (não converter sem perguntar).
- `RELATORIO_AUDITORIA_HENRY_ATELIE_3_0.md` — este relatório.

Nenhum modelo, funcionalidade ou dimensão de molde validado foi removido ou
alterado; nenhum login/nuvem foi criado.

### Publicação

Publicação autorizada por Diego e feita sobre o `main` `9f8679ab` conferido
antes do push (GitHub, deploy de produção `READY` e site ao vivo idênticos à
base auditada). Arquivos publicados: os 9 listados acima, nenhum outro.
`atelie.html` publicado com 785.848 bytes (SHA-256
`b6bdab9b20ac4f446d6304f215445c556553ee3e7abadfc5a4dce745fcaf54b3`) e
`index.html` com 121.531 bytes (SHA-256
`1f1bf68d16647a2bae60a5fe25340708ae64e4c1a19116103e617e6ef88f1dc1`), os mesmos
arquivos validados localmente. Commit de publicação:
`95307fc86e7b5363f3480e336d9137e13b626678`; deploy de produção do projeto
henry-atelie `READY` nesse commit; site ao vivo conferido servindo
`index.html` de 121.531 bytes e `atelie.html` de 785.848 bytes com os mesmos
SHA-256 acima, e rotas `/`, `/criar`, `/biblioteca`, `/rotulos`, `/tampas`,
`/animais` e `/editor-3d` respondendo 200. O projeto Vercel duplicado não foi
tocado.
