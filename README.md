# Minha Bíblia em 1 Ano

Aplicativo web (funciona no navegador do iPhone e do Android) para ler a Bíblia
inteira em 365 dias, na ordem cronológica dos acontecimentos.

## O que tem nesta pasta

| Arquivo | Para que serve |
|---|---|
| raiz do repositório | **O aplicativo publicado** (index.html, ícones, manifest e sw.js). |
| `index.html` | O app completo num único arquivo, já com as 365 leituras. |
| `fonte/gerar_plano.py` | Script que monta a ordem cronológica e valida os 1.189 capítulos. |
| `fonte/build.py` | Junta o plano ao HTML e gera ícones, manifest e sw.js. |
| `fonte/src/app.html` | Código do app (HTML, CSS e JavaScript) antes de receber o plano. |
| `fonte/plan.json` | O plano gerado (livros, épocas, trechos, 365 dias, linha do tempo). |
| `fonte/VALIDACAO.md` | Relatório da validação (nenhum capítulo faltando ou repetido). |

## Publicar no GitHub Pages (grátis)

1. Crie uma conta em github.com e um repositório novo (por exemplo `biblia-1-ano`).
2. Envie **o conteúdo da pasta `app/`** para o repositório (botão *Add file → Upload files*).
3. Em *Settings → Pages*, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)` e salve.
4. Em um ou dois minutos o app fica em `https://SEU-USUARIO.github.io/biblia-1-ano/`.

Outras opções que funcionam do mesmo jeito: Netlify (arraste a pasta `app/` em
app.netlify.com/drop) ou Cloudflare Pages. Não é preciso servidor nem banco de dados.

## Adicionar à tela inicial

- **iPhone (Safari):** abra o endereço do app, toque em Compartilhar (quadrado com seta)
  → *Adicionar à Tela de Início* → *Adicionar*.
- **Android (Chrome):** abra o endereço, toque no menu ⋮ → *Adicionar à tela inicial*
  ou *Instalar app*.

Depois disso o app abre em tela cheia, como um aplicativo, e funciona até sem internet
(a leitura do texto bíblico abre no JW.ORG e precisa de internet).

## Onde o progresso fica salvo

- No próprio aparelho (armazenamento do navegador), automaticamente a cada leitura marcada.
- Na versão aberta pelo claude.ai, também na sua conta Claude.
- Para trocar de aparelho ou de endereço, use *Progresso → Copiar backup* e depois
  *Restaurar backup* no outro aparelho.
- Atenção: limpar os dados do Safari/Chrome apaga o progresso salvo no aparelho.

## Como o plano foi montado e validado

`python3 gerar_plano.py <pasta>` monta a sequência histórica em trechos (livro e capítulos,
com um resumo curto e, quando a época é incerta, uma observação de posição aproximada).
Depois o script:

1. confere que os 66 livros somam 1.189 capítulos e que cada capítulo aparece **exatamente uma vez**
   (o script para com erro se algum faltar ou se repetir);
2. divide a sequência em 365 dias de 3 ou 4 capítulos, escolhendo as quebras que menos
   cortam um acontecimento ao meio;
3. confere que a divisão em dias mantém a mesma sequência e grava `plan.json` e `VALIDACAO.md`.

Para alterar a ordem, edite os trechos em `gerar_plano.py` e rode:

```
python3 gerar_plano.py build
python3 build.py build app
```

## Fontes e fidelidade

- Nomes dos livros conforme a Tradução do Novo Mundo; links para a Bíblia de Estudo no JW.ORG
  (formato `https://www.jw.org/pt/biblioteca/biblia/biblia-de-estudo/livros/<livro>/<capítulo>/`).
- O app não copia o texto bíblico; mostra referências e resumos curtos escritos para o app.
- As datas são aproximadas, segundo a cronologia usada nas publicações que acompanham a
  Tradução do Novo Mundo; outras obras podem indicar datas diferentes.

## Gerar de novo a partir da fonte

```
cd fonte
python3 gerar_plano.py .
python3 build.py . ..
```
