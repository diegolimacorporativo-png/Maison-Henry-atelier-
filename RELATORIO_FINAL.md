# Henry Ateliê — Relatório final da evolução profissional (Etapas 1 a 7)

Data: 09/12/2026 · Site: https://henry-atelie.vercel.app · Repositório: diegolimacorporativo-png/Maison-Henry-atelier-

## Resultado da validação final (Etapa 7)

Todas as baterias rodaram juntas sobre a versão publicada:

| Bateria | O que confere | Resultado |
|---|---|---|
| Etapa 2 | Medidas internas e papel, validações, projetos, backup | 46/46 |
| Etapa 3 | Faca vetorial, PDF para gráfica, SVG em camadas | 29/29 |
| Etapa 4 | 3D igual ao molde, berço com folga, berço no 3D | 25/25 |
| Etapa 5 | Carregamento sob demanda, espelho, falhas de rede | 13/13 |
| Etapa 6 | Telas de celular, tablet e computador, modos, avisos | 13/13 |
| Etapa 7 | Amostras reais dos 9 modelos com medição dentro dos arquivos | 9/9 |
| Textos em curvas | Textos da arte em vetor no PDF para gráfica e no SVG | 24/24 |
| Assistente "Monte a sua" | Fluxo completo até o PDF e salvar | sem erros |
| Auditoria de celular | Estouro de tela, toques pequenos, zoom do iPhone | 0 problemas |

**Total: 159 testes automáticos aprovados, 0 falhas.**

## Amostras geradas (pasta Amostras)

Para cada modelo: PDF de casa, PDF para gráfica (arte + faca) e SVG vetorial.
A faca de cada folha foi medida dentro do PDF e do SVG e comparada com a geometria do molde (tolerância de 0,05 mm).

| Modelo | Medidas | Folhas (PDF casa) | Faca da 1ª folha | Cortes / vincos | Faca no PDF confere | Faca no SVG confere |
|---|---|---|---|---|---|---|
| Cartucho | 11,5 × 5,8 × 3,6 cm | 2 (210×297 mm) | 204,0 × 217,4 mm | 28 / 12 | sim | sim |
| Cilindrica | 6 × 10 × 3 cm | 4 (210×297 mm) | 204,2 × 156,0 mm | 137 / 4 | sim | sim |
| Rigida | 12 × 8 × 5 cm | 5 (210×297, 297×420 mm) | 197,6 × 157,6 mm | 82 / 32 | sim | sim |
| Luva | 10 × 7 × 4 cm | 2 (210×297 mm) | 232,0 × 100,0 mm | 6 / 4 | sim | sim |
| Gaveta | 10 × 7 × 4 cm | 4 (210×297 mm) | 244,0 × 101,5 mm | 43 / 12 | sim | sim |
| Travesseiro | 10 × 7 × 4 cm | 2 (210×297 mm) | 152,0 × 128,0 mm | 116 / 114 | sim | sim |
| Hexagonal | 6 × 6 × 10 cm | 2 (210×297 mm) | 190,0 × 177,9 mm | 46 / 19 | sim | sim |
| Caixa livro | 12 × 8 × 4 cm | 4 (210×297 mm) | 124,0 × 233,5 mm | 24 / 11 | sim | sim |
| Vitrine | 12 × 8 × 4 cm | 4 (197×452, 210×297 mm) | 424,0 × 141,0 mm | 37 / 16 | sim | sim |

Avisos mostrados pelo próprio site nessas amostras: o travesseiro limitou a curva a 2,4 cm (a espessura pedida não dobra bem) e a vitrine usa uma folha personalizada maior que A3 para a tampa.

## Erros reais encontrados e corrigidos pelos testes

1. **Difusor no berço:** as varetas saíam fora da plataforma. O furo agora tem só o vidro.
2. **Gaveta no 3D:** a arte das paredes da ponta aparecia girada e esticada.
3. **Rígida, página do papelão:** em caixas maiores, as peças de papelão passavam do fim da folha e seriam cortadas na impressão. Agora a folha é escolhida pelo tamanho real e as peças se dividem em mais folhas quando preciso.
4. **Berço sem folga:** o furo tinha exatamente o tamanho do frasco. Agora há folga configurável (1 mm por padrão).
5. **Recomeçar do padrão:** apagava a caixa sem perguntar. Agora pede confirmação e guarda a versão anterior.
6. **50 ml no A4:** a compensação do papel faria o molde pular para A3; a aba de cola é reduzida automaticamente (mínimo 10 mm) para continuar no A4.

## O que foi entregue por etapa

- **Etapa 2:** medidas internas com espessura do papel (cartucho), validações que bloqueiam medidas impossíveis, projetos com duplicar, renomear, excluir com confirmação, backup/restauração em .json, versões automáticas e aviso de alterações não salvas.
- **Etapa 3:** faca em vetor (corte, vinco, cola, área segura, sangria) para todos os modelos, berço, tags e rótulos; PDF para gráfica e SVG em camadas.
- **Etapa 4:** conferência automática 2D × 3D, berço com folga e avisos de altura, berço e frasco visíveis no 3D.
- **Etapa 5:** HTML de 1,46 MB para 0,37 MB; editor pronto em 2,7 s em vez de 10,9 s num 4G lento; bibliotecas sob demanda com espelho e mensagens claras sem internet.
- **Etapa 6:** imprimir e baixar por destino (casa, gráfica, editar), aviso flutuante, toques de 40 px no celular, modos simples e avançado com nomes claros.

## Textos em curvas (entregue depois da Etapa 7)

No PDF para gráfica e no SVG, todos os textos da arte (marca, nome, volume, notas, rótulos e tags) saem convertidos em curvas vetoriais, com as mesmas fontes do site.
A gráfica não precisa ter as fontes instaladas e os textos ficam nítidos em qualquer ampliação.
O dourado metálico fica como degradê vetorial no SVG; no PDF usa a cor dourada sólida do meio do degradê.
Se as fontes não carregarem, o arquivo sai mesmo assim com os textos como imagem, e o site avisa.
Conferido: a página com textos em curvas fica igual à versão em imagem (diferença de 0,05% a 0,22% dos pixels, só no contorno das letras).

## O que NÃO foi verificado (com honestidade)

- **Teste físico de montagem:** nenhum molde foi impresso e montado. Recomendado: imprimir e montar 1 de cada modelo antes de vender, conferindo encaixe, folga e fechamento.
- **Celulares reais:** os testes simulam celular no Chrome; não foram feitos em iPhone/Android físicos, Safari ou Firefox.
- **CMYK e PDF/X:** não implementados; não há declaração de compatibilidade com esses padrões.

## Pendências identificadas

1. Compensação da espessura do papel nos outros modelos de papel (hoje só no cartucho).
2. Área segura e limite de sangria fora do cartucho.
3. Conferência 2D × 3D das faces curvas do travesseiro.
4. Berço visível no 3D nos modelos além de cartucho e rígida.
5. Separação gradual do código em módulos (mapa e plano em ARQUITETURA.md).
6. Sangria configurável (hoje fixa em 3 mm).
7. Sincronização opcional na nuvem, só com consentimento.
8. Logos enviados ou criados no gerador de logo continuam como imagem (são desenhos, não texto).

## Como reverter

Cada etapa é um commit separado no GitHub; qualquer uma pode ser desfeita na Vercel (Deployments → Promote/Rollback) sem perder as outras.


---

# Fase final de refinamento (8 pendências)

Feita em 4 commits independentes, publicados só depois de toda a bateria passar.

## Testes

| Bateria | Resultado |
|---|---|
| **Anteriores (159)**: Etapas 2 a 6, textos em curvas, amostras dos 9 modelos | **159/159** |
| Assistente "Monte a sua" e auditoria de celular | sem erros · 0 problemas |
| Novos: papel nos outros modelos, sangria configurável, sangria e área segura (`teste_refino_papel_sangria.py`) | 29/29 |
| Novos: travesseiro 2D × 3D e berço no 3D (`teste_refino_3d.py`) | 12/12 |
| Novos: módulos separados (`teste_refino_modulos.py`) | 17/17 |
| **Total** | **217 testes aprovados, 0 falhas** |

Um teste antigo foi ajustado: o da Etapa 5 passou a conferir só scripts **externos** (os novos módulos em `js/` são do próprio site e pequenos). A intenção do teste continua a mesma.

## O que mudou

1. **Papel nos outros modelos.** Com "medidas internas", luva, gaveta, travesseiro, hexagonal, caixa livro, vitrine e cilíndrica somam a espessura do papel em cada medida, a mesma regra do cartucho. Conferido: o molde é idêntico ao de medidas + 0,4 mm (diferença 0,00 mm). A rígida não muda, porque o papelão já tem compensação própria. Projetos antigos abrem iguais.
2. **Sangria e área segura em todos os modelos.** Antes, luva, gaveta, caixa livro, vitrine, a lateral da cilíndrica e a rígida não tinham sangria na arte (risco de borda branca). Agora todos têm, e a faca mostra limite da sangria e área segura em todos. Conferido na luva: a arte passa 3 mm do corte e para depois disso.
3. **Travesseiro 2D × 3D.** A conferência descobriu que a face curva do 3D estava **6% a 14% maior que o papel** (ex.: 74,7 × 82,7 mm para um papel de 70,4 × 72,2 mm). Corrigido: agora o arco tem exatamente a largura e o comprimento do papel, e a conferência mede essas faces.
4. **Berço no 3D** também na gaveta, caixa livro, vitrine e cilíndrica, com conferência de que a plataforma cabe na caixa. A regressão pegou um erro de inicialização (site abrindo com berço salvo), corrigido antes de publicar.
5. **Módulos.** Primeiros arquivos separados: `js/carregador.js`, `js/geometria-util.js`, `js/vetor-util.js`. Regra e próximos passos em `ARQUITETURA.md`.
6. **Sangria configurável**: 2, 3, 4 ou 5 mm (padrão 3 mm). Projetos antigos ficam em 3 mm e os moldes de 3 mm são idênticos aos de antes.
7. **Nuvem:** avaliada em `AVALIACOES.md`. Recomendação: Google Drive da própria pessoa, desligado por padrão; precisa de um projeto no Google Cloud para implementar.
8. **Vetorização de logos:** avaliada com teste real em `AVALIACOES.md`. Fiel em logos de cores chapadas (99,75%); distorce degradês e traços finos. Recomendação: não vetorizar automaticamente.

## Limitações

- Nenhum molde foi impresso e montado: a compensação do papel nos novos modelos segue a mesma regra do cartucho, mas precisa de montagem física para confirmar a folga.
- Sangria acima de 3 mm pode mudar o tamanho de folha escolhido (o site mostra qual folha usa; nada é reduzido).
- A área segura é desenhada por peça (3 mm para dentro do corte e do vinco); em peças curvas não convexas do travesseiro ela não é desenhada.
- Sincronização em nuvem e vetorização de logos foram avaliadas, não implementadas.


---

# Novo modelo: caixa de fundo automático (crash-lock)

- Tampa de encaixe por cima e fundo automático por baixo: a caixa vem colada achatada e, ao apertar as quinas, o fundo desce e trava sozinho.
- Estrutura: abas da frente e das costas passam do meio e têm degrau na metade (cada uma fica por cima da outra de um lado); abas laterais com abinha triangular de cola depois de um vinco a 45°, na quina onde a caixa achata.
- Medidas internas (altura × frente × profundidade) com a espessura do papel; tamanhos prontos iguais aos do cartucho; 50 ml cabe em A4 deitado com 7,4 mm até a borda.
- Mínimos para o fundo travar: 2 cm de profundidade e 3 cm de frente (o site barra medidas menores).
- 61 testes novos (geometria nos 5 tamanhos, cobertura do fundo, travamento, posição das abinhas de cola, faca vetorial, 3D, berço, validações e arquivos). Total da bateria: 289 testes aprovados.
- **Não foi impresso nem montado.** Antes de vender, imprima e monte uma de 50 ml para confirmar que o fundo arma e trava.
