# Henry Ateliê 3.0 — auditoria e plano de implementação

Data da auditoria: 2026-12-12  
Repositório: `diegolimacorporativo-png/Maison-Henry-atelier-`  
Branch de trabalho: `feature/henry-atelier-3-0-library`  
Base: commit `f425c5f2be3bc83ca7b0661ee06dc138eedc3883`

## Decisões de produto

- Público: designers/marcas e gráficas/fabricantes.
- Henry Ateliê 3.0 deve ser completo, mas evoluído em entregas seguras.
- Preservar integralmente o motor de embalagens existente e tudo que já funciona.
- Manter `atelie.html`, as rotas estáticas, os utilitários geométricos/vetoriais, localStorage, projetos e exportações compatíveis.
- Contas, sincronização e armazenamento em nuvem ficam para uma etapa posterior.
- A primeira grande entrega é organizar e qualificar a biblioteca comercial. O 3D continua no escopo, mas não deve desviar esta primeira entrega.

## Estado confirmado no repositório

- Site estático servido pela Vercel; não há backend nem etapa de build.
- `index.html` é a página inicial; `atelie.html` contém a aplicação principal.
- A navegação inclui criar embalagem, biblioteca, rótulos, tampas 3D, coleção animal, editor 3D, molde, conferência, projetos e instruções.
- A biblioteca já tem 65 modelos em `LIB`, com filtros de produto, estilo, formato, acabamento e material; favoritos e itens recentes são guardados localmente.
- A aplicação já possui motor de caixas, berços, rótulos/tags, PDF/SVG/DXF, projetos locais, frascos/tampas e editor 3D.
- O editor 3D tem persistência local em IndexedDB e formato portátil `.henry3d.json`, independente dos projetos 2D.
- Há testes Playwright em `testes/` e documentação técnica do motor 3D.
- O commit de base registra regressão executada para o editor 3D; a validação física dos modelos continua pendente.
- Não foram encontrados workflow runs de GitHub Actions associados ao commit de base nesta consulta.

## Auditoria de risco e limites

1. O motor de embalagem está concentrado em um arquivo HTML grande; alterações amplas nesse arquivo têm risco de regressão.
2. A biblioteca já existe; criar uma segunda seria duplicação e fragmentaria favoritos/histórico.
3. Os cartões da biblioteca mostravam produto/estilo/formato, material e acabamento, mas não exibiam dimensões do modelo.
4. A busca textual não contemplava acabamento, material e coleção, e não ignorava acentos.
5. As imagens da biblioteca usam o padrão `/assets/biblioteca/{id}.jpg`; a existência/qualidade de todos os 65 arquivos precisa de verificação visual em navegador.
6. A validação automatizada não substitui protótipos físicos nem certifica que todo STL/3MF é fabricável.

## Primeira alteração isolada já aplicada nesta branch

- A busca da biblioteca agora normaliza acentos.
- A busca considera nome, produto, tipo, estilo, formato, material, acabamento e coleção.
- Os cartões exibem as dimensões disponíveis do projeto, em centímetros; quando não há medidas cadastradas, informam que são configuráveis.
- Os nomes de acabamento foram centralizados em um único mapa.
- Nenhuma função do motor geométrico, 3D ou de exportação foi alterada.
- Nenhuma alteração foi publicada em produção.

## Plano de implementação 3.0

### Fase 1 — Biblioteca comercial
- Validar os 65 registros e a correspondência de imagens.
- Padronizar nome comercial, categoria, estrutura, dimensões, material e acabamento.
- Incluir descrição de aplicação e indicação de uso sem inventar dados técnicos.
- Melhorar navegação por categorias, filtros combinados, busca e favoritos.
- Verificar cada modelo abrindo a prévia 3D e aplicando ao editor.
- Critério de aceite: todos os modelos abrem, aplicam, podem ser desfeitos e salvam como projeto sem corromper o projeto anterior.

### Fase 2 — Projetos e fluxo profissional local
- Organizar projetos por cliente, marca, produto e status sem exigir conta.
- Manter os formatos de backup e armazenamento atuais compatíveis.
- Criar metadados adicionais opcionais e migração retrocompatível.

### Fase 3 — Preparação para gráfica e fabricação
- Centralizar especificações de arquivo, sangria, corte, vinco e materiais.
- Diferenciar claramente prévia visual, arquivo técnico e validação de fabricação.
- Ampliar testes de exportação e relatórios.

### Fase 4 — Henry AI e design gráfico
- Assistente que recomenda e configura estruturas existentes, sem criar geometrias incompatíveis.
- Fluxos próprios para rótulos, tags, identidade visual e artes.

### Fase 5 — 3D avançado
- Evoluir frascos, tampas, animais, moldes e edição de cenas.
- Validar malhas, tolerâncias e encaixes com testes e protótipos físicos.

### Fase 6 — Nuvem e contas
- Somente depois das fases locais e da compatibilidade de dados estarem estáveis.

## Regras de engenharia

- Trabalhar nesta branch; não editar `main` diretamente.
- Não substituir nem reescrever o motor de embalagens.
- Preferir módulos e funções isoladas; manter o arquivo atual como ponto de entrada até existir uma migração testada.
- Antes de cada entrega: regressão existente, testes novos da biblioteca e comparação do comportamento do editor.
- Não fazer deploy de produção sem validação e aprovação explícita.


## Verificação da biblioteca — 2026-12-12

- Os 65 registros do catálogo possuem IDs únicos.
- Os 65 arquivos de imagem esperados em `assets/biblioteca/{id}.jpg` existem no repositório.
- Não foram encontrados arquivos de imagem órfãos na pasta da biblioteca.
- Esta é uma conferência estática de correspondência de nomes; não substitui a inspeção visual de cada imagem no navegador.

## Incremento seguinte — filtros da biblioteca

- Adicionado o botão **Limpar filtros**, exibido somente quando há busca, filtro ou visualização especial ativa.
- A ação restaura busca, produto, estilo, formato, acabamento, material e visualização para o padrão, sem alterar favoritos, histórico, projeto atual ou motor geométrico.
- Adicionado teste Playwright em `testes/t28_biblioteca_filtros.py` para busca, filtros combinados, reset, carregamento das imagens visíveis e erros JavaScript.
- O teste foi incluído no repositório, mas ainda precisa ser executado em navegador no ambiente de teste antes de qualquer integração em produção.


## Expansão da biblioteca — 2026-12-12

- Catálogo ampliado de 65 para 82 modelos (17 novos modelos).
- Novas estruturas aproveitam geometrias já existentes no motor: gaveta, luva, caixa com alça, vitrine, cilíndrica, hexagonal, expositor, bandeja, travesseiro, livro, rígida, cubo com frente, pétala e cartucho.
- Cada modelo novo possui configuração própria de dimensões iniciais, paleta, acabamento, estilo e opções de berço quando aplicável; permanece editável pelo fluxo normal de personalização.
- Criadas 17 miniaturas SVG dedicadas; os 65 JPEG existentes permanecem intactos. O carregador da biblioteca respeita a extensão individual informada no registro.
- Verificação estática: 82 IDs únicos, 82 arquivos de imagem correspondentes, nenhuma imagem ausente; os 7 scripts inline passaram na compilação sintática.
- Não executado teste visual/Playwright nem teste físico de corte, montagem ou fechamento. A compatibilidade dimensional precisa ser validada no preview 3D e em protótipo impresso antes de produção.
- Nenhuma função geométrica, algoritmo de faca, editor 3D ou exportador foi alterado.
