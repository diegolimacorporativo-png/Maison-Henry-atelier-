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
