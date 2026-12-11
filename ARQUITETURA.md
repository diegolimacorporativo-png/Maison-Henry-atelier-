# Henry Ateliê — arquitetura atual

Site estático publicado na Vercel a partir do repositório. Não há etapa de build nem backend na configuração atual.

## Arquivos principais

| Arquivo | Responsabilidade |
|---|---|
| `index.html` | Página inicial pública, navegação e apresentação |
| `atelie.html` | Aplicação principal: editor de embalagens, projetos, vistas 3D, tampas, animais, editor 3D e moldes |
| `vercel.json` | Reescreve as rotas internas para `atelie.html` |
| `js/carregador.js` | Carregador de bibliotecas externas e fallback CDN |
| `js/geometria-util.js` | Funções geométricas puras |
| `js/vetor-util.js` | Utilitários de cores e limites vetoriais |
| `assets/modelos/` | Modelos GLB de animais |
| `testes/` | Testes Playwright, scripts de auditoria e relatórios |

## Rotas internas

`/criar`, `/biblioteca`, `/rotulos`, `/tampas`, `/animais`, `/editor-3d`, `/molde`, `/conferir`, `/projetos` e `/como-montar` são reescritas para `atelie.html`. O estado da rota seleciona a ferramenta/painel correspondente.

## Bibliotecas externas

Three.js r128 e seus loaders/exporters são carregados sob demanda. Também existem dependências de jsPDF, QR code, OpenType e PDF.js. O carregador tenta cdnjs e jsDelivr.

## Persistência atual

- `atelie_caixas_v1`: estado atual do editor de embalagens.
- `atelie_projetos_v1`: projetos salvos de embalagens.
- `atelie_hist_v1`: versões recentes.
- `henry_lib_mode`, `henry_seen` e outras chaves de interface: preferências locais.
- Backup JSON: estado atual e projetos de embalagem.

Não foi identificado backend, banco de dados, login ou sincronização em nuvem. O estado do Editor 3D (`ED.items`) é mantido em memória e não foi encontrado serializado no sistema atual de projetos.

## Editor 3D

O motor usa um estado de renderização compartilhado `R3`, com Three.js Renderer, Scene, Camera e grupo de objetos. `build3d0()` inicializa a cena e seleciona a vista; as ferramentas incluem embalagem 3D, frasco, tampa, Editor 3D e molde de fundição.

A pipeline `P3` coleta triângulos, prepara orientação e escala em milímetros, analisa arestas e gera STL, OBJ, 3MF e GLB. O relatório atual é uma verificação básica de malha, não certificação completa de fabricação.

O mapa de funções, linhas aproximadas, riscos e plano de modularização está em [`MAPA_MOTOR_3D.md`](MAPA_MOTOR_3D.md).

## Testes

Os testes automatizados usam Playwright. Os scripts antigos `run_all.sh` e `rodar_todos.sh` continham caminhos de uma máquina anterior (`/home/claude/mh/wz`) e foram substituídos por um executor baseado na estrutura atual `testes/`.

Para instalar dependências básicas:

```bash
python3 -m pip install playwright pillow numpy shapely
python3 -m playwright install chromium
```

Para executar a bateria local:

```bash
bash testes/run_all.sh
```

O executor cria servidores locais nas portas usadas pelos testes e aplica as rewrites da Vercel para as rotas da aplicação. Alguns testes de produção/CDN e geração de documentos podem exigir acesso à internet ou ferramentas de sistema adicionais.

Testes automatizados não substituem a validação física: imprima, monte e teste protótipos antes de fabricar em série.
