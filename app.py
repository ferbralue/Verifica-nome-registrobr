#!/usr/bin/env python3
"""
Verificador de nomes no Registro.br
Uso:  python app.py
Depois abra http://localhost:8000 no navegador.
Só usa a biblioteca padrão do Python 3.8+ (nada para instalar).
""" 
import json, re, sys, time, unicodedata, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import os

PORT = int(os.environ.get("PORT", 8000))
RDAP = "https://rdap.registro.br/domain/"
TLDS_PERMITIDOS = {"com.br", "net.br", "br"}

def normalizar(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = t.lower().strip()
    t = re.sub(r"\s+", "", t)
    return re.sub(r"[^a-z0-9-]", "", t).strip("-")

def consultar(nome, tld):
    dominio = f"{nome}.{tld}"
    if not (2 <= len(nome) <= 26):
        return {"dominio": dominio, "status": "invalido",
                "detalhe": "O nome precisa ter entre 2 e 26 caracteres."}
    req = urllib.request.Request(RDAP + dominio, headers={
        "Accept": "application/rdap+json", "User-Agent": "verificador-nomes/1.0"})
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                dados = json.load(r)
            expira = next((e.get("eventDate") for e in dados.get("events", [])
                           if e.get("eventAction") == "expiration"), None)
            return {"dominio": dominio, "status": "registrado",
                    "detalhe": "Expira em " + expira[:10] if expira else "Já registrado."}
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"dominio": dominio, "status": "disponivel", "detalhe": "Livre para registro."}
            if e.code == 429 and tentativa < 2:
                time.sleep(2 * (tentativa + 1)); continue
            return {"dominio": dominio, "status": "erro", "detalhe": f"Registro.br respondeu HTTP {e.code}."}
        except Exception as e:
            if tentativa < 2:
                time.sleep(1); continue
            return {"dominio": dominio, "status": "erro", "detalhe": f"Falha de conexão: {e}"}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, tipo):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            return self._send(200, HTML, "text/html; charset=utf-8")
        if u.path == "/api/check":
            q = parse_qs(u.query)
            nome = normalizar(q.get("nome", [""])[0])
            tld = q.get("tld", ["com.br"])[0]
            if tld not in TLDS_PERMITIDOS:
                return self._send(400, json.dumps({"erro": "TLD não permitido"}), "application/json")
            return self._send(200, json.dumps(consultar(nome, tld)), "application/json")
        self._send(404, "Não encontrado", "text/plain; charset=utf-8")

HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Verificador de nomes · Registro.br</title>
<style>
:root{
  --bg:#f3f6f4; --surface:#ffffff; --ink:#14201a; --muted:#5b6b62; --line:#d5dfd9;
  --ok:#0b7a43; --ok-bg:#dff3e8; --no:#a3321f; --no-bg:#f8e2dd; --warn:#8a6100; --warn-bg:#f7ecd0;
  --accent:#0f3d2a; --accent-ink:#ffffff;
}
@media (prefers-color-scheme:dark){
  :root{--bg:#0e1511; --surface:#16201a; --ink:#e7efe9; --muted:#97a89d; --line:#2a392f;
  --ok:#6fd49a; --ok-bg:#16382a; --no:#ee9a89; --no-bg:#3b1e19; --warn:#e7c36a; --warn-bg:#3a2f12;
  --accent:#6fd49a; --accent-ink:#0e1511;}
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Segoe UI",system-ui,-apple-system,sans-serif}
main{max-width:860px;margin:0 auto;padding:40px 20px 80px}
h1{font:700 2rem/1.15 Georgia,"Times New Roman",serif;margin:0 0 8px;letter-spacing:-.01em}
p.sub{margin:0 0 28px;color:var(--muted);max-width:60ch}
.painel{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:20px}
label.t{display:block;font-weight:600;margin-bottom:6px}
textarea{width:100%;min-height:160px;resize:vertical;padding:12px;border:1px solid var(--line);border-radius:8px;
  background:var(--bg);color:var(--ink);font:inherit}
textarea:focus,button:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.linha{display:flex;flex-wrap:wrap;gap:16px;align-items:center;margin-top:14px}
.tlds{display:flex;gap:14px;flex-wrap:wrap}
.tlds label{display:flex;gap:6px;align-items:center;cursor:pointer}
button{font:inherit;font-weight:600;border:0;border-radius:8px;padding:10px 20px;cursor:pointer;
  background:var(--accent);color:var(--accent-ink)}
button.sec{background:transparent;color:var(--ink);border:1px solid var(--line)}
button:disabled{opacity:.5;cursor:wait}
.espaco{flex:1}
#resumo{margin:28px 0 10px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.chip{padding:3px 12px;border-radius:99px;font-weight:600;font-size:.9rem}
.chip.ok{background:var(--ok-bg);color:var(--ok)} .chip.no{background:var(--no-bg);color:var(--no)}
.chip.warn{background:var(--warn-bg);color:var(--warn)}
.tabela{overflow-x:auto}
table{width:100%;border-collapse:collapse;background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line)}
th{font-size:.85rem;color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:0}
td.dom{font-weight:600;word-break:break-all}
td.det{color:var(--muted);font-size:.92rem}
.vazio{color:var(--muted);padding:24px;text-align:center}
.barra{height:4px;background:var(--line);border-radius:4px;overflow:hidden;margin-top:18px}
.barra i{display:block;height:100%;width:0;background:var(--accent);transition:width .2s}
.nota{margin-top:28px;color:var(--muted);font-size:.88rem;max-width:68ch}
a{color:inherit}
</style>
</head>
<body>
<main>
  <h1>Verificador de nomes no Registro.br</h1>
  <p class="sub">Cole uma sugestão de nome por linha. O programa tira acentos e espaços e consulta cada domínio no Registro.br.</p>

  <section class="painel">
    <label class="t" for="nomes">Sugestões de nome</label>
    <textarea id="nomes" placeholder="Padaria Estrela&#10;Café do Vale&#10;Solar Contábil"></textarea>
    <div class="linha">
      <div class="tlds" role="group" aria-label="Extensões">
        <label><input type="checkbox" value="com.br" checked> .com.br</label>
        <label><input type="checkbox" value="net.br"> .net.br</label>
        <label><input type="checkbox" value="br"> .br</label>
      </div>
      <span class="espaco"></span>
      <button class="sec" id="csv" disabled>Baixar CSV</button>
      <button id="ir">Verificar</button>
    </div>
    <div class="barra" aria-hidden="true"><i id="prog"></i></div>
  </section>

  <div id="resumo"></div>
  <div class="tabela">
    <table>
      <thead><tr><th>Domínio</th><th>Situação</th><th>Detalhe</th></tr></thead>
      <tbody id="corpo"><tr><td colspan="3" class="vazio">Os resultados aparecem aqui.</td></tr></tbody>
    </table>
  </div>
  <p class="nota">Disponível no Registro.br indica que o domínio não consta como registrado. Antes de abrir a empresa, confira também o nome na Junta Comercial e a marca no INPI, que são verificações separadas.</p>
</main>

<script>
const $ = s => document.querySelector(s);
const ROTULO = {disponivel:["Disponível","ok"], registrado:["Registrado","no"], invalido:["Inválido","warn"], erro:["Erro","warn"]};
let resultados = [];

function normalizar(t){
  return t.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/\s+/g,"").replace(/[^a-z0-9-]/g,"").replace(/^-+|-+$/g,"");
}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}

function desenhar(){
  const ordem = {disponivel:0, erro:1, invalido:2, registrado:3};
  const lista = [...resultados].sort((a,b)=>ordem[a.status]-ordem[b.status]);
  $("#corpo").innerHTML = lista.length ? lista.map(r=>{
    const [txt,cls] = ROTULO[r.status];
    return `<tr><td class="dom">${esc(r.dominio)}</td><td><span class="chip ${cls}">${txt}</span></td><td class="det">${esc(r.detalhe)}</td></tr>`;
  }).join("") : `<tr><td colspan="3" class="vazio">Os resultados aparecem aqui.</td></tr>`;
  const cont = k => resultados.filter(r=>r.status===k).length;
  $("#resumo").innerHTML = resultados.length ?
    `<span class="chip ok">${cont("disponivel")} disponíveis</span><span class="chip no">${cont("registrado")} registrados</span>` +
    (cont("erro")+cont("invalido") ? `<span class="chip warn">${cont("erro")+cont("invalido")} com problema</span>` : "") : "";
}

async function consultar(nome, tld){
  try{
    const r = await fetch(`/api/check?nome=${encodeURIComponent(nome)}&tld=${encodeURIComponent(tld)}`);
    return await r.json();
  }catch(e){
    return {dominio:`${nome}.${tld}`, status:"erro", detalhe:"Servidor local não respondeu."};
  }
}

$("#ir").onclick = async () => {
  const nomes = [...new Set($("#nomes").value.split("\n").map(normalizar).filter(Boolean))];
  const tlds = [...document.querySelectorAll(".tlds input:checked")].map(i=>i.value);
  if(!nomes.length || !tlds.length){ alert("Digite ao menos um nome e escolha uma extensão."); return; }
  const fila = nomes.flatMap(n => tlds.map(t => [n,t]));
  resultados = []; desenhar();
  $("#ir").disabled = true; $("#csv").disabled = true; $("#prog").style.width = "0";
  let feitos = 0;
  async function trabalhador(){
    while(fila.length){
      const [n,t] = fila.shift();
      resultados.push(await consultar(n,t));
      feitos++; $("#prog").style.width = (100*feitos/(feitos+fila.length)) + "%";
      desenhar();
    }
  }
  await Promise.all([trabalhador(), trabalhador(), trabalhador()]);
  $("#ir").disabled = false; $("#csv").disabled = false;
};

$("#csv").onclick = () => {
  const linhas = ["dominio;situacao;detalhe", ...resultados.map(r=>[r.dominio,r.status,r.detalhe].join(";"))];
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob(["\ufeff"+linhas.join("\n")],{type:"text/csv;charset=utf-8"}));
  a.download = "dominios.csv"; a.click();
};
</script>
</body>
</html>
"""

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Servidor iniciado na porta {PORT}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)
