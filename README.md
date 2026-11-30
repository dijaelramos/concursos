# Concursos — site único de estudo

Endereço: **https://dijaelramos.github.io/concursos/**

Uma página inicial com um cartão para cada concurso. Cada cartão abre o app de estudo daquele concurso:

| Concurso | App | Projeto (fonte do conteúdo) |
|---|---|---|
| CBMPE — Soldado Bombeiro | `concursos/cbmpe-2027/` | [dijaelramos/CBMPE-2027](https://github.com/dijaelramos/CBMPE-2027) |
| PMPE — Soldado PM | `concursos/pmpe-2026/` | [dijaelramos/PM-2026](https://github.com/dijaelramos/PM-2026) |

## Como funciona (etapa 1 da unificação)

- **O conteúdo continua nos repositórios dos projetos.** Materiais do dia, banco de provas, plano e perfil seguem sendo editados lá, como sempre. Este repositório não guarda conteúdo: o GitHub Actions (`.github/workflows/publicar.yml`) baixa a branch `main` de cada projeto, gera o app com o `app/build.py` do próprio projeto e publica tudo junto.
- **Atualização:** quatro vezes por dia, a cada push aqui e quando você roda o workflow à mão (Actions → "Publicar o site dos concursos" → Run workflow). Os sites antigos continuam sendo atualizados pelos repositórios deles.
- **Progresso:** os sites antigos e este ficam no mesmo domínio (`dijaelramos.github.io`), e o navegador guarda os dados por domínio. Por isso o app de cada concurso aqui abre com o mesmo progresso do endereço antigo, no mesmo celular e no mesmo navegador. O app do Bombeiro guarda no IndexedDB (`cbmpe-ouvir`) e o da PMPE no localStorage, então um não apaga o do outro.
- **Relatório para o GitHub:** o app de cada concurso continua mandando o relatório para o repositório do próprio projeto.

## Acrescentar um concurso

O checklist completo, com o que o app precisa ter para entrar no site, está em [AGENTS.md](AGENTS.md).


1. Crie o projeto num repositório próprio, com a mesma estrutura dos atuais (`app/build.py`, `Material_do_Dia/`, `Banco_de_Provas/`…).
2. Acrescente um item em `concursos.json` (`id`, `nome`, `app`, `repo`, `banca`, `edital`, `prova` no formato AAAA-MM-DD e, se a data for provável, `prova_obs`).
3. Faça o push. O site ganha o cartão novo na próxima publicação.

## Próximas etapas (planejadas)

2. Juntar o código dos dois apps num só, com a configuração de cada concurso (disciplinas, blocos, notas de corte) num arquivo.
3. Trazer o conteúdo para dentro deste repositório e compartilhar o banco de provas entre os concursos.
4. Redirecionar os endereços antigos para este, depois de tudo testado.

## Testar no PC

```bash
python ferramentas/montar.py --rapido   # gera os apps sem MP3 em site/
python -m http.server -d site 8000      # abra http://localhost:8000
```


## Acervo da PCPE e PPPE atualizado em 30/11/2026

Foram acrescentados quatro cadernos oficiais com gabarito definitivo: PF 2018 e 2025, PCRO 2022 (Cebraspe) e SEAP/BA 2024 tipo 1 (FGV). As seleções são próprias de cada edital: **227 itens novos para PCPE** e **170 para PPPE**, sendo **254 questões distintas** entre os dois projetos. As 74 transcrições distribuídas nos apps são parte dessas seleções; os demais itens selecionados ficam nos PDFs originais.

- [Catálogo e downloads da PCPE](https://github.com/dijaelramos/PCPE-2027/tree/main/Banco_de_Provas): 806 questões disponíveis para treino no app.
- [Catálogo e downloads da PPPE](https://github.com/dijaelramos/PPPE-2027/tree/main/Banco_de_Provas): 785 questões disponíveis para treino no app.

Os robôs destes dois concursos também podem selecionar questões oficiais A–E revisadas de acordo com o assunto do material do dia. As escolhas automáticas são preservadas por aula e não se repetem entre aulas. A liberação inicial é não jurídica; questões jurídicas antigas continuam identificadas como históricas no acervo de estudo. Os progressos dos quatro apps permanecem separados.
