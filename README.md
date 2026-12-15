# Henry Ateliê

**Crie. Personalize. Produza.**

O Henry Ateliê é um site para criar embalagens de perfumaria e cosméticos (perfume, body splash, vela e sabonete) e imprimir o molde em tamanho real. Tudo roda no navegador, sem instalar nada.

Site no ar: **https://henry-atelie.vercel.app**

---

## O que dá para fazer

### Criar embalagem (`/criar`)
Monte a caixa em 6 passos e veja como ela fica montada em 3D antes de imprimir:

1. **Caixa:** escolha o produto, o modelo e o tamanho.
2. **Personalizar:** cores, fundo, molduras, padrões e logo.
3. **Textos:** marca, nome do produto, tipo e volume.
4. **Berço:** suporte interno para segurar o frasco.
5. **Rótulos e tags:** rótulo do frasco e tag de presente.
6. **Imprimir:** molde em tamanho real, com sangria e marcas de corte.

Modelos de caixa: cartucho, cilíndrica, rígida (tampa e fundo), luva, gaveta, travesseiro, poligonal, caixa livro, vitrine, fundo automático, expositor, bandeja aberta, caixa com alça, caixa de envio, cubo com frente que abre, caixa portão e outros.

### Biblioteca (`/biblioteca`)
Mais de 80 modelos prontos para começar com um toque e depois personalizar. Dá para filtrar por produto, estilo, acabamento e material.

### Logos
Biblioteca com mais de 130 modelos de logo, gerados com o nome e as iniciais da sua marca. Inclui a categoria **Emblemas dourados**: brasões, coroas, leões, águias e monogramas. Em alguns, o nome e as iniciais são editáveis, como o brasão dos cavalos, o escudo alado, os louros com coroa e a moldura ornamental.

### Rótulos e tags (`/rotulos`)
Rótulos para frascos e tags de presente, organizados em folha A4 para imprimir.

### Cap Designer 3D (`/tampas`) e Coleção Animal (`/animais`)
Tampas de frasco em 3D, incluindo tampas com cabeças de animais, prontas para baixar para impressão 3D.

### Editor 3D (`/editor-3d`)
Visualização e ajuste do frasco e da embalagem em 3D.

### Molde de fundição (`/molde`)
Gera moldes a partir das peças 3D para fabricação.

### Conferir arquivo (`/conferir`)
Verifica um arquivo antes de mandar para a gráfica.

### Meus projetos (`/projetos`)
Salva, abre e faz backup dos seus projetos no próprio navegador.

### Como montar (`/como-montar`)
Passo a passo para dobrar e montar as caixas.

---

## Impressão

O site escolhe o papel sozinho e nunca reduz o molde para ele caber:

- tenta primeiro **A4 paisagem**, depois **A3 paisagem**;
- se nem A3 servir, monta uma folha personalizada do tamanho certo.

Também dá para escolher o papel e a orientação manualmente. Se o molde não couber no papel escolhido, o site avisa e recomenda outro.

Arquivos que o site gera:

- **PDF:** molde com arte, molde para imprimir e versão com faca vetorial.
- **SVG e DXF:** faca de corte, para gráfica e plotter.
- **PNG:** imagem da arte e do logo.
- **STL e GLB:** peças 3D, para impressora 3D e visualização.
- **Folha de prova:** para conferir as medidas no papel antes de produzir.

---

## Estrutura do repositório

| Caminho | O que é |
|---|---|
| `atelie.html` | O editor completo (criar, biblioteca, rótulos, 3D, molde, projetos) |
| `index.html` / `inicio/` | Página inicial |
| `estudio-rotulos.html` | Estúdio de rótulos |
| `js/` | Utilitários compartilhados (geometria, vetores, carregamento) |
| `assets/` | Imagens da biblioteca, emblemas, ícones, texturas e modelos |
| `testes/` | Testes automáticos de regressão |
| `vercel.json` | Rotas do site (`/criar`, `/biblioteca` etc.) |
| `AGENTS.md` / `CLAUDE.md` | Instruções para agentes de IA que trabalham no projeto |
| `.agents/skills/` / `.claude/skills/` | Habilidades de 3D/Blender usadas pelos agentes |

---

## Rodar localmente

```bash
python3 testes/servidor_local.py --port 8765
```

Depois abra `http://127.0.0.1:8765/criar` no navegador.

## Testes

Os testes usam Python e Playwright (Chromium):

```bash
bash testes/run_all.sh
```

Eles também rodam no GitHub Actions a cada envio para o `main` (workflow `henry-regression-tests`).

## Publicação

O site é publicado na Vercel (projeto `henry-atelie`). Cada alteração que entra no `main` gera um novo deploy de produção.
