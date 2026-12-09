# Henry Ateliê — arquitetura

Site estático publicado na Vercel a partir deste repositório (branch `main`).
Não há etapa de build: a Vercel serve os arquivos como estão.

## Arquivos

| Arquivo | O que é |
|---|---|
| `index.html` | HTML, CSS e o código principal em JavaScript (um bloco). |
| `js/carregador.js` | Carregador de bibliotecas externas com espelho (`loadLib`, `loadJS`). |
| `js/geometria-util.js` | Funções puras de geometria (`offsetConvex`, `ar`, `segs`, `circPoly`, `isConvexP`). |
| `js/vetor-util.js` | Funções puras de vetor (`vcol`, `vecBounds`). |
| `assets/tex_fino.jpg`, `assets/tex_marcante.jpg` | Texturas do fundo "esfumado". Só a textura escolhida é baixada. |
| `og-image.jpg`, `robots.txt`, `sitemap.xml` | Compartilhamento e SEO. |
| `Exemplos/` | PDFs de exemplo. |
| `testes/` | Testes automáticos (Playwright). |

## Bibliotecas externas (carregadas só quando usadas)

| Biblioteca | Para quê | Quando carrega |
|---|---|---|
| jsPDF 2.5.1 | PDFs | Quando o aparelho fica livre depois de abrir, ou ao gerar um PDF |
| three.js r128 | 3D | Quando o aparelho fica livre, ou ao abrir o 3D |
| qrcode-generator 1.4.4 | QR code | Só quando há um QR code na caixa |
| pdf.js 2.16.105 | Conferir arquivo em PDF | Só ao enviar um PDF |

Cada biblioteca tenta primeiro o cdnjs e depois o espelho jsDelivr (`loadLib`).
Se as duas falharem, aparece uma mensagem clara e o resto do editor continua funcionando.

## Mapa do código em `index.html` (seções)

| Seção (comentário `// ----------`) | Módulo planejado |
|---|---|
| estado (`DEF`, `S`), `save`, projetos, histórico, backup | **Projects** |
| geometria, modelos cilíndrica e rígida, modelos extras (luva, gaveta, travesseiro, hexagonal, livro, vitrine), berço (`insGeom`) | **Geometry / Packaging** |
| desenho (mm), arte da caixa inteira, textura e logo, ícones, rótulos, tags, criador de logo | **Editor** |
| 3D, frascos 3D, `audit3d`, `addInside` | **Renderer3D** |
| PDF / impressão, `page`, `pages`, `makePdf` | **PDF** |
| exportação vetorial (`vecWrap`, `makePdfPro`, `makeSvg`) | **SVG / Vetor** |
| validações (`valCheck`, `showVal`, `insHint`) | **Core** |
| prévia, controles, assistente "Monte a sua", conferir arquivo | **UI** |

## Separação em módulos: como está e próximos passos

**Feito (Refino 5):** as funções que não dependem do estado da aplicação saíram para `js/`.
Elas são carregadas antes do código principal, como scripts clássicos, sem etapa de build.

**Regra para mover uma função:** ela só sai do `index.html` quando não lê nem escreve o estado (`S`, `GEO`, `R3`),
não mexe na tela e não depende de variáveis declaradas dentro do bloco principal. Cada movimento roda a bateria completa.

**Próximos passos, nesta ordem:**
1. Geometria dos modelos (`geom`, `cylGeom0`, `rigGeom`, `XM`): recebem o estado como parâmetro em vez de ler `S`.
2. Exportação vetorial (`vecWrap`, `makePdfPro`, `makeSvg`): dependem só da geometria e das funções de vetor.
3. 3D (`build3d*`, `audit3d`, `addInside`).
4. Projetos e backup.
5. Interface (controles, assistente), que fica por último por depender de tudo.

## Testes

Os testes abrem o site num navegador sem tela (Playwright) e conferem medidas, PDFs, SVG, 3D,
projetos e falhas de rede. Para rodar:

```bash
pip install playwright && playwright install chromium
python3 -m http.server 8765 &          # na pasta do site
python3 testes/teste_etapa2.py         # medidas, validações e projetos
python3 testes/teste_etapa3.py         # faca vetorial, PDF para gráfica e SVG
python3 testes/teste_etapa4.py         # 2D x 3D e berço
python3 testes/teste_etapa5.py         # carregamento e falhas de rede
```

Testes automáticos não substituem a montagem física: imprima e monte um molde de cada modelo
antes de vender.
