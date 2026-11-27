"""Monta o site único dos concursos.

Para cada concurso de concursos.json: baixa o repositório do projeto, gera o app com o próprio build.py
dele e copia o resultado para site/<id>/. Depois gera a página inicial (site/index.html).

Os repositórios dos projetos não são alterados: este script só lê o que está na branch main deles.

    python ferramentas/montar.py             # completo, com os MP3 (como no GitHub Actions)
    python ferramentas/montar.py --rapido    # sem MP3, para testar no PC
    python ferramentas/montar.py --so-inicio # só a página inicial (usa o que já está em site/)
"""
import argparse
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITE = RAIZ / "site"
FONTES = RAIZ / "fontes"
CACHE = RAIZ / ".cache-audio"
FUSO = dt.timezone(dt.timedelta(hours=-3))


def apagar(pasta):
    """Apaga a pasta, inclusive arquivos somente leitura do .git (comum no Windows)."""
    import os
    import stat

    def liberar(func, caminho, _erro):
        os.chmod(caminho, stat.S_IWRITE)
        func(caminho)
    shutil.rmtree(pasta, onexc=liberar) if sys.version_info >= (3, 12) else shutil.rmtree(pasta, onerror=liberar)


def rodar(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def baixar(c):
    destino = FONTES / c["id"]
    if destino.exists():
        apagar(destino)
    rodar(["git", "clone", "--depth", "1", "--quiet", f"https://github.com/{c['repo']}.git", str(destino)])
    return destino


def gerar_app(c, fonte, rapido):
    saida = SITE / c["id"]
    if saida.exists():
        apagar(saida)
    cmd = [sys.executable, str(fonte / "app" / "build.py"), "--saida", str(saida),
           "--cache", str(CACHE / c["id"] / "audio")]
    cmd += ["--audios", "0", "--revisoes", "0"] if rapido else ["--limpar-cache"]
    rodar(cmd, cwd=fonte)
    # O relatório enviado pelo app vai para o repositório do projeto. Fora do endereço antigo, o app deduziria
    # o repositório pelo caminho da página ("concursos"); aqui ele recebe o nome certo.
    js = saida / "app.js"
    txt = js.read_text(encoding="utf-8")
    antigo = "padrao.repo = location.pathname.split('/').filter(Boolean)[0] || '';"
    if antigo not in txt:
        raise SystemExit(f"{c['id']}: não achei a detecção do repositório em app.js; revise montar.py")
    js.write_text(txt.replace(antigo, f"padrao.repo = {json.dumps(c['repo'].split('/')[1])};"), encoding="utf-8")


def dias_ate(data):
    if not data:
        return None
    return (dt.date.fromisoformat(data) - dt.datetime.now(FUSO).date()).days


def pagina_inicial(concursos):
    cartoes = []
    for c in concursos:
        man = SITE / c["id"] / "manifest.webmanifest"
        cor = c.get("cor", "#14365c")
        if man.exists():
            cor = json.loads(man.read_text(encoding="utf-8")).get("theme_color", cor)
        icone = f"{c['id']}/icons/icon-192.png" if (SITE / c["id"] / "icons" / "icon-192.png").exists() else ""
        d = dias_ate(c.get("prova"))
        if d is None:
            prazo = "data da prova a definir"
        elif d > 1:
            prazo = f"prova em {dt.date.fromisoformat(c['prova']):%d/%m/%Y} · faltam <b>{d}</b> dias"
        elif d >= 0:
            prazo = f"prova em {dt.date.fromisoformat(c['prova']):%d/%m/%Y}"
        else:
            prazo = f"prova realizada em {dt.date.fromisoformat(c['prova']):%d/%m/%Y}"
        e = html.escape
        cartoes.append(f"""
    <a class="cartao" href="{e(c['id'])}/" style="--cor:{e(cor)}">
      {f'<img src="{e(icone)}" alt="" width="56" height="56">' if icone else '<span class="sem-icone"></span>'}
      <span class="texto">
        <span class="nome">{e(c['nome'])}</span>
        <span class="meta">{e(c['banca'])} · {e(c['edital'])}</span>
        <span class="prazo">{prazo}</span>
      </span>
      <span class="abrir">Abrir {e(c['app'])} ›</span>
    </a>""")
    gerado = dt.datetime.now(FUSO).strftime("%d/%m/%Y %H:%M")
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Concursos — estudo</title>
<meta name="theme-color" content="#14365c">
<style>
  :root {{ color-scheme: light dark; --fundo: #f4f6f9; --cartao: #fff; --texto: #1b2430; --fraco: #5b6675; --borda: #dde3ea; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --fundo: #0f141a; --cartao: #18202a; --texto: #e7edf3; --fraco: #9aa7b5; --borda: #2a3542; }} }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font: 16px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; background: var(--fundo); color: var(--texto); }}
  main {{ max-width: 640px; margin: 0 auto; padding: 28px 16px 40px; }}
  h1 {{ font-size: 1.5rem; margin: 0 0 4px; }}
  p.sub {{ margin: 0 0 22px; color: var(--fraco); }}
  .cartao {{ display: grid; grid-template-columns: 56px 1fr; gap: 6px 14px; align-items: center; padding: 16px;
            margin-bottom: 14px; border-radius: 14px; background: var(--cartao); border: 1px solid var(--borda);
            border-left: 6px solid var(--cor); color: inherit; text-decoration: none; }}
  .cartao:hover, .cartao:focus-visible {{ border-color: var(--cor); outline: none; }}
  .cartao img, .sem-icone {{ width: 56px; height: 56px; border-radius: 12px; background: var(--cor); }}
  .texto {{ display: flex; flex-direction: column; min-width: 0; }}
  .nome {{ font-weight: 700; font-size: 1.1rem; }}
  .meta, .prazo {{ color: var(--fraco); font-size: .9rem; }}
  .prazo b {{ color: var(--texto); }}
  .abrir {{ grid-column: 1 / -1; justify-self: end; font-weight: 600; color: var(--cor); }}
  @media (prefers-color-scheme: dark) {{ .abrir {{ color: var(--texto); }} }}
  footer {{ margin-top: 26px; color: var(--fraco); font-size: .85rem; }}
</style>
</head>
<body>
<main>
  <h1>Meus concursos</h1>
  <p class="sub">Escolha o concurso para abrir o app de estudo. O progresso de cada app fica salvo neste celular.</p>
  {''.join(cartoes)}
  <footer>Atualizado em {gerado}. Cada app vem do repositório do próprio projeto.</footer>
</main>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapido", action="store_true", help="gera os apps sem MP3")
    ap.add_argument("--so-inicio", action="store_true", help="gera só a página inicial")
    a = ap.parse_args()
    concursos = json.loads((RAIZ / "concursos.json").read_text(encoding="utf-8"))
    SITE.mkdir(exist_ok=True)
    if not a.so_inicio:
        for c in concursos:
            fonte = baixar(c)
            req = fonte / "app" / "requirements.txt"
            if req.exists():
                rodar([sys.executable, "-m", "pip", "install", "-q", "-r", str(req)])
            gerar_app(c, fonte, a.rapido)
    (SITE / "index.html").write_text(pagina_inicial(concursos), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print("Pronto:", ", ".join(c["id"] for c in concursos), "em", SITE)


if __name__ == "__main__":
    main()
