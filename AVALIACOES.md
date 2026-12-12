# Henry Ateliê — Avaliações (Refino 7 e 8)

Estes dois itens foram **avaliados**, não implementados. Abaixo estão os dados, os riscos e a recomendação.

## 7. Sincronização opcional em nuvem

### Situação atual
- Tudo fica no aparelho (armazenamento do navegador), com salvamento automático, versões recentes e backup/restauração em arquivo `.json`.
- O site é estático na Vercel: não existe servidor próprio, banco de dados nem login.

### Opções avaliadas

| Opção | Como funciona | Consentimento e privacidade | Custo e manutenção | Offline |
|---|---|---|---|---|
| A. Backup manual (já existe) | Baixar o `.json` e guardar no Drive, e-mail ou WhatsApp | Total: o arquivo só sai do aparelho quando a pessoa decide | Zero | Mantido |
| B. Google Drive da própria pessoa | Botão "Salvar no meu Google Drive"; login Google; o site grava o `.json` numa pasta só do app (`drive.appdata`) | A pessoa autoriza no Google; os dados ficam na conta dela, não em um servidor seu | Criar projeto no Google Cloud, tela de consentimento e verificação do app (escopo restrito) | Mantido: continua salvando no aparelho e sincroniza quando houver internet |
| C. Servidor próprio (Vercel + banco) | Contas no Henry Ateliê, projetos guardados no seu banco | Você passa a guardar dados de clientes: exige política de privacidade e cuidados da LGPD | Banco pago, login, recuperação de senha, segurança | Exige lógica de conflito entre aparelhos |

### Recomendação
**B (Google Drive da própria pessoa), desligado por padrão**, quando houver demanda real:
- Só sincroniza depois que a pessoa liga a opção e autoriza no Google.
- O salvamento local continua sendo a fonte principal: sem internet, nada muda.
- Conflito simples: guarda as duas versões e pergunta qual manter.

**O que é preciso de você para implementar:** um projeto no Google Cloud (pode ser no seu Gmail), com o ID do cliente OAuth e o domínio `henry-atelie.vercel.app` autorizado.
Sem isso, a opção A (já pronta) cobre o risco de perda de dados.

## 8. Vetorização de logos enviados

### Teste feito
Quatro logos de teste (600 × 600 px) vetorizados com o ImageTracer (código aberto, roda no navegador), em três configurações.
A fidelidade foi medida pixel a pixel contra o original: **sobreposição da forma** (100% = idêntico) e **erro médio de cor** (0 a 255).
Script e resultados em `testes/avaliacao_logos.py` e `testes/avaliacao_logos_resultado.json`.

| Logo de teste | Melhor sobreposição | Erro de cor | Resultado visual |
|---|---|---|---|
| Cores chapadas (círculo, letras, aro) | 99,75% | 0,7 | Igual ao original |
| Letra cursiva fina | 85,82% | 1,9 | Parecido, mas as pontas finas mudam de espessura |
| Linhas finas sobrepostas | 86,38% | 1,5 | Parecido, arquivo pesado (321 KB, 2.089 caminhos) |
| Degradê e sombra | 99,51% | 4,1 a 20,8 | **Distorcido**: o degradê vira faixas de cor (a medida de forma engana aqui) |

### Conclusões
- Vetorizar automaticamente **muda a identidade visual** em logos com degradê, sombra, foto ou traço fino. Isso viola a regra de não distorcer.
- Para logos de **cores chapadas e traço grosso**, o resultado é fiel.
- O melhor caminho é sempre o **arquivo vetorial original** da marca (SVG, PDF, AI ou EPS), que a gráfica ou o designer já costuma ter.

### Recomendação
1. **Não vetorizar automaticamente.** O logo continua como imagem em alta resolução, como está hoje.
2. Implementar depois, se houver demanda: **"Vetorizar logo (prévia)"** opcional, mostrando o original e o vetor lado a lado, com a fidelidade medida. O botão só aparece para logos com poucas cores chapadas e sem degradê. O vetor só é usado se a pessoa aprovar.
3. Aceitar o envio de **logo em SVG** com limpeza de segurança (sem scripts, sem links externos), para quem já tem o vetor.
