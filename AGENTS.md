# Instruções para agentes — site único dos concursos

Responda em português do Brasil. Este repositório publica **https://dijaelramos.github.io/concursos/**: a página inicial "Rumo à Aprovação", com um bloco quadrado por concurso, e o app de estudo de cada concurso em `/concursos/<id>/`.

## Como o site é montado

- O conteúdo **não fica aqui**. O GitHub Actions (`.github/workflows/publicar.yml`) roda `ferramentas/montar.py`. Para cada item de `concursos.json`, o script:
  1. baixa a branch `main` do repositório do concurso;
  2. gera o app com o `app/build.py` do próprio concurso;
  3. ajusta a cópia publicada aqui: inclui o botão "Meus concursos" e acerta o repositório do relatório e a versão do service worker.
- O site é publicado a cada push aqui, quatro vezes por dia e pelo "Run workflow". Os endereços antigos de cada concurso continuam funcionando, sem o botão "Meus concursos".
- A página inicial vem de `ferramentas/inicio.html` (modelo) e dos cartões gerados em `montar.py`.

## Padrões que valem para todos os concursos (atuais e futuros)

1. **Página inicial:**
   - título centralizado "Rumo à Aprovação", com a frase "Preparação para concursos públicos";
   - concursos em **blocos quadrados**: ícone, nome, banca e a contagem "faltam N dias";
   - barra azul no topo, com o painel **Aa** (largura da página, tamanho do texto e tema) e o botão claro/escuro;
   - as preferências ficam no `localStorage` com o prefixo `concursos:`.
2. **Botão "Meus concursos":** ícone de grade, ao lado do ☰ no topo de cada app, levando para `../`. Fica só na cópia publicada aqui e é incluído pelo `montar.py`, não pelo app do concurso.
3. **Atualização no celular:** o service worker abre o app pela cópia guardada e só a troca quando `VERSAO` muda. Qualquer ajuste feito pelo `montar.py` depois do build precisa mudar a versão (hoje ele acrescenta `-c<hash>`). Sem isso, o celular continua mostrando a cópia antiga.

## Checklist ao acrescentar um concurso

Faça na mesma tarefa em que o estudante disser que criou o concurso, junto com o robô do YouTube (AGENTS.md da raiz):

1. **Repositório público próprio** no GitHub, com a estrutura dos atuais. Parta do app do **Bombeiro** (`CBMPE-2027`), que é o mais recente.
2. **Compatibilidade que o `montar.py` exige.** Ele interrompe a montagem se faltar alguma destas:
   - `app/build.py` aceita `--saida`, `--cache`, `--audios`, `--revisoes` e `--limpar-cache`;
   - `index.html` tem no topo `<button id="menu" ` (o botão "Meus concursos" entra antes dele);
   - `app.js` tem a linha `padrao.repo = location.pathname.split('/').filter(Boolean)[0] || '';`;
   - `sw.js` define `const VERSAO = '...';`.
3. **Armazenamento separado.** Todos os apps ficam no mesmo domínio (`dijaelramos.github.io`), então o navegador mistura os dados se os nomes coincidirem:
   - **Banco local:** um IndexedDB com nome próprio, `<id>-ouvir` (o Bombeiro usa `cbmpe-ouvir`).
   - **Caches:** prefixo próprio, `<id>-ouvir-shell-`, `<id>-ouvir-dados-v1` e `<id>-ouvir-audio-v1`. Nunca use `shell-`, `dados-v1` nem `audio-v1`: são da PMPE, e o service worker dela apaga os caches `shell-*`.
   - **Limpeza:** no `activate`, apague só os caches com o seu prefixo. Nunca use `localStorage.clear()` nem apague dados de outro concurso.
4. **Cadastro em `concursos.json`:**
   - `id` estável, em minúsculas com hífen (ex.: `gcm-recife-2027`);
   - `nome`, `app`, `repo` (`dono/repositorio`), `endereco_antigo`, `banca` e `edital`;
   - `prova` no formato `AAAA-MM-DD`, ou vazio se a data não for conhecida.

   Não invente banca, cargo nem datas: consulte o edital ou pergunte.
5. **Validar:**
   - `python ferramentas/montar.py --rapido` (sem MP3);
   - confira a página com um print do Edge sem janela: `msedge --headless=new --screenshot=...`, nas larguras de computador e de celular;
   - faça o push e confirme a publicação, conferindo que o `sw.js` publicado tem a versão nova.

## Mudanças nos apps

- **Só no site único** (navegação entre concursos, aparência comum): faça no `montar.py` ou no `inicio.html`, sem tocar nos repositórios dos concursos.
- **Melhoria do app em si:** faça no repositório de cada concurso. O projeto da **PMPE (`PM-2026`) só pode ser alterado com autorização do estudante.** Hoje os apps são cópias quase iguais; a etapa planejada é juntar o código num só, com a configuração de cada concurso num arquivo.

## Repositórios privados

Os repositórios dos concursos podem ser privados; o `concursos` precisa ser público (Pages grátis). Para isso:
1. No GitHub, crie um token "fine-grained" (Settings → Developer settings → Personal access tokens) só com **Contents: Read-only** nos repositórios dos concursos.
2. No repositório `concursos`, salve-o em Settings → Secrets and variables → Actions → New repository secret, com o nome **`LEITURA_REPOS`**.
3. O `montar.py` usa o token automaticamente (variável `GH_TOKEN`); sem ele, só baixa repositórios públicos.

Os endereços antigos (Pages de cada repositório) param de funcionar quando o repositório fica privado, e o site único é público: o que os apps mostram fica visível para quem tiver o link.

## Cuidados

- Não copie para este repositório material comprado (cursos, PDFs pagos): o site é público.
- Não publique questões reservadas para os simulados de nenhum concurso.
- Commits em português, terminando com a linha `Co-Authored-By` indicada pela ferramenta.
