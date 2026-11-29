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
import hashlib
import html
import json
import os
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
    # Repositório privado: o workflow passa o segredo LEITURA_REPOS (token só de leitura) na variável GH_TOKEN.
    token = os.environ.get("GH_TOKEN", "")
    url = f"https://x-access-token:{token}@github.com/{c['repo']}.git" if token else f"https://github.com/{c['repo']}.git"
    print("$ git clone", c["repo"], flush=True)
    subprocess.run(["git", "clone", "--depth", "1", "--quiet", url, str(destino)], check=True)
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
    # Botão no topo do app para voltar à lista de concursos (só nesta cópia; o app do projeto não muda).
    pag = saida / "index.html"
    h = pag.read_text(encoding="utf-8")
    alvo = '<button id="menu" '
    if alvo not in h:
        raise SystemExit(f"{c['id']}: não achei o botão do menu em index.html; revise montar.py")
    botao = ('<a id="ir-concursos" class="icone-btn tema" href="../" aria-label="Meus concursos: voltar para a lista de concursos" '
             'title="Meus concursos" style="text-decoration:none;color:inherit">'
             '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
             '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg></a>\n  ')
    pag.write_text(h.replace(alvo, botao + alvo, 1), encoding="utf-8")
    # O service worker abre o app pela cópia guardada e só a troca quando VERSAO muda. Como os ajustes acima
    # são feitos depois do build, a versão ganha um sufixo calculado sobre os arquivos já ajustados; assim o
    # celular baixa a cópia nova (com o botão) na próxima abertura.
    sw = saida / "sw.js"
    s = sw.read_text(encoding="utf-8")
    m = re.search(r"const VERSAO = '([^']*)';", s)
    if not m:
        raise SystemExit(f"{c['id']}: não achei VERSAO em sw.js; revise montar.py")
    marca = hashlib.sha1(pag.read_bytes() + js.read_bytes()).hexdigest()[:6]
    sw.write_text(s.replace(m.group(0), f"const VERSAO = '{m.group(1)}-c{marca}';", 1), encoding="utf-8")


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
            prazo = f"faltam <b>{d}</b> dias · {dt.date.fromisoformat(c['prova']):%d/%m/%Y}"
            if c.get("prova_obs"):
                prazo += f' <span title="{html.escape(c["prova_obs"])}">(provável)</span>' if "provável" in c["prova_obs"] else ""
        elif d >= 0:
            prazo = f"prova em {dt.date.fromisoformat(c['prova']):%d/%m/%Y}"
        else:
            prazo = f"prova realizada em {dt.date.fromisoformat(c['prova']):%d/%m/%Y}"
        e = html.escape
        cartoes.append(f"""
    <a class="cartao" href="{e(c['id'])}/" style="--cor:{e(cor)}" aria-label="Abrir {e(c['app'])}: {e(c['nome'])}">
      {f'<img src="{e(icone)}" alt="" width="64" height="64">' if icone else '<span class="sem-icone"></span>'}
      <span class="nome">{e(c['nome'])}</span>
      <span class="meta">{e(c['banca'])}</span>
      <span class="prazo">{prazo}</span>
      <span class="abrir">Abrir ›</span>
    </a>""")
    gerado = dt.datetime.now(FUSO).strftime("%d/%m/%Y %H:%M")
    modelo = (RAIZ / "ferramentas" / "inicio.html").read_text(encoding="utf-8")
    return modelo.replace("{{CARTOES}}", "".join(cartoes)).replace("{{GERADO}}", gerado)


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
