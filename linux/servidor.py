#!/usr/bin/env python3
"""Servidor local do Kitzo para Linux (só biblioteca padrão).

Mesmo protocolo e mesmas proteções do servidor.ps1: escuta apenas em 127.0.0.1,
token novo a cada execução, lista fixa de ações, confirmação para o que altera o
sistema e encerramento automático quando o painel é fechado.
"""
import datetime as dt
import getpass
import hmac
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / 'web'
LOGS = RAIZ / 'logs'
CASA = Path.home()
TOKEN = secrets.token_hex(32)
TIPOS = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
         '.js': 'application/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
         '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon'}
CSP = ("default-src 'self'; script-src 'self'; worker-src 'self'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'")

estado = {'contato': None, 'fechando': None, 'inicio': time.time(), 'ocupado': 0}
trava = threading.Lock()   # ações que alteram o sistema rodam uma de cada vez
tarefas = {}
ACOES = {}
porta = 8080


def acao(nome, descricao='', altera=False):
    def registrar(funcao):
        ACOES[nome] = (funcao, descricao, altera)
        return funcao
    return registrar


def agora():
    return dt.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')


def pasta_logs():
    for pasta in (LOGS, CASA / '.local/state/kitzo'):
        try:
            pasta.mkdir(parents=True, exist_ok=True)
            if os.access(pasta, os.W_OK):
                return pasta
        except OSError:
            pass
    return Path('/nonexistent')


PASTA_LOGS = pasta_logs()
ARQ_HISTORICO = PASTA_LOGS / f'linux_{socket.gethostname()}.json'


def log(texto, nivel='INFO'):
    try:
        with open(PASTA_LOGS / f'linux_{dt.date.today()}.log', 'a', encoding='utf-8') as f:
            f.write(f'{agora()} [{nivel}] {texto}\n')
    except OSError:
        pass


def ler_historico():
    try:
        return json.loads(ARQ_HISTORICO.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def registrar_historico(nome, resultado):
    mapa = ler_historico()
    mapa[nome] = {'data': agora(), 'resultado': resultado, 'tecnico': ''}
    try:
        ARQ_HISTORICO.write_text(json.dumps(mapa, ensure_ascii=False, indent=1), encoding='utf-8')
    except OSError:
        log('Não foi possível gravar o histórico.', 'AVISO')


def rodar(*comando, limite=15):
    """Executa um comando fixo (sem shell). Devolve (código, saída); código None = indisponível."""
    try:
        r = subprocess.run(comando, capture_output=True, text=True, errors='replace', timeout=limite,
                           env={**os.environ, 'LC_ALL': 'C.UTF-8'})
        return r.returncode, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return None, ''


def ler(caminho, padrao=''):
    try:
        return Path(caminho).read_text(errors='replace')
    except OSError:
        return padrao


def gb(b):
    return round(b / 1024 ** 3, 1)


# ---------------------------------------------------------------- sessão
@acao('sistema.ping', 'Informações básicas da sessão')
def ping(_):
    return {'sistema': 'linux', 'computador': socket.gethostname(), 'usuario': getpass.getuser(),
            'administrador': os.geteuid() == 0, 'logsNoPendrive': True, 'pastaLogs': str(PASTA_LOGS),
            'tecnico': '', 'maquina': None}


@acao('sistema.pulso')
def pulso(_):
    return {'ok': True}


@acao('sistema.encerrar', 'Encerra o servidor local')
def encerrar(_):
    threading.Timer(0.5, servidor.shutdown).start()
    return {'mensagem': 'Servidor encerrado.'}


@acao('historico.maquina')
def historico(_):
    return {'comandosMapa': ler_historico(), 'maquina': None, 'tecnico': ''}


@acao('tarefa.listar')
def tarefa_listar(p):
    modulo = str(p.get('modulo') or '')
    lista = [t for t in tarefas.values() if not modulo or t['nome'].startswith(modulo + '.')]
    return {'tarefas': lista[::-1], 'ativas': 0}


@acao('tarefa.estado')
def tarefa_estado(p):
    t = tarefas.get(str(p.get('id')))
    if not t:
        raise ValueError('Tarefa não encontrada.')
    return t


# ---------------------------------------------------------------- início e diagnóstico
def uso_cpu():
    def amostra():
        v = [int(x) for x in ler('/proc/stat', 'cpu 0 0 0 0').split('\n')[0].split()[1:]]
        return sum(v[:8]), sum(v[3:5])
    t1, o1 = amostra()
    time.sleep(0.4)
    t2, o2 = amostra()
    return round(100 * (1 - (o2 - o1) / (t2 - t1))) if t2 > t1 else 0


def memoria():
    m = {}
    for linha in ler('/proc/meminfo').splitlines():
        chave, _, valor = linha.partition(':')
        m[chave] = int(valor.split()[0]) * 1024
    total, livre = m.get('MemTotal', 0), m.get('MemAvailable', 0)
    troca, troca_livre = m.get('SwapTotal', 0), m.get('SwapFree', 0)
    return {'totalGB': gb(total), 'livreGB': gb(livre), 'usadoGB': gb(total - livre),
            'usoPercentual': round(100 * (total - livre) / total) if total else 0,
            'trocaTotalGB': gb(troca), 'trocaUsadaGB': gb(troca - troca_livre)}


def discos():
    lista, vistos = [], set()
    for linha in ler('/proc/mounts').splitlines():
        origem, ponto, tipo = linha.split()[:3]
        if not origem.startswith('/dev/') or origem.startswith('/dev/loop') or origem in vistos:
            continue
        vistos.add(origem)
        ponto = ponto.replace('\\040', ' ')
        try:
            u = shutil.disk_usage(ponto)
        except OSError:
            continue
        if not u.total:
            continue
        # "livre" é o que o usuário comum realmente pode usar (igual ao df)
        uso = round(100 * u.used / max(1, u.used + u.free))
        lista.append({'ponto': ponto, 'origem': origem, 'tipo': tipo, 'totalGB': gb(u.total),
                      'livreGB': gb(u.free), 'usoPercentual': uso})
    return sorted(lista, key=lambda d: d['ponto'] != '/')


def unidades_com_falha():
    cod, saida = rodar('systemctl', '--failed', '--no-legend', '--plain')
    if cod != 0:
        return None
    return [linha.split()[0] for linha in saida.splitlines() if linha.strip()]


@acao('info.resumo', 'Resumo do computador')
def resumo(_):
    so = dict(l.split('=', 1) for l in ler('/etc/os-release').splitlines() if '=' in l)
    cpu_info = ler('/proc/cpuinfo')
    nome_cpu = next((l.split(':', 1)[1].strip() for l in cpu_info.splitlines() if l.startswith('model name')), 'Processador')
    mem, lista, falhas = memoria(), discos(), unidades_com_falha()
    reinicio = os.path.exists('/var/run/reboot-required')

    alertas, nota = [], 100

    def descontar(pontos, nivel, texto):
        nonlocal nota
        nota -= pontos
        alertas.append({'pontos': pontos, 'nivel': nivel, 'texto': texto})

    for d in lista:
        if d['usoPercentual'] >= 90:
            descontar(25, 'critico', f"Pouco espaço em {d['ponto']} ({d['usoPercentual']}% usado)")
        elif d['usoPercentual'] >= 80:
            descontar(10, 'atencao', f"Disco {d['ponto']} com {d['usoPercentual']}% usado")
    if mem['usoPercentual'] >= 90:
        descontar(15, 'critico', 'Memória RAM quase cheia')
    elif mem['usoPercentual'] >= 80:
        descontar(7, 'atencao', 'Uso de memória alto')
    if falhas:
        descontar(min(20, 5 * len(falhas)), 'atencao', f'{len(falhas)} serviço(s) com falha')
    if reinicio:
        descontar(5, 'atencao', 'Reinício pendente')
    nota = max(0, nota)
    classe = 'Excelente' if nota >= 85 else 'Boa' if nota >= 70 else 'Atenção' if nota >= 50 else 'Crítica'

    return {
        'nota': {'valor': nota, 'classificacao': classe, 'alertas': alertas},
        'computador': socket.gethostname(), 'coletadoEm': agora(),
        'cpu': {'nome': nome_cpu, 'threads': os.cpu_count(), 'usoPercentual': uso_cpu()},
        'memoria': mem, 'discos': lista, 'reinicio': reinicio, 'servicosComFalha': falhas,
        'sistema': {'nome': so.get('PRETTY_NAME', 'Linux').strip('"'), 'kernel': os.uname().release,
                    'arquitetura': os.uname().machine,
                    'tempoLigadoHoras': round(float(ler('/proc/uptime', '0').split()[0]) / 3600, 1),
                    'ambiente': os.environ.get('XDG_CURRENT_DESKTOP', '')},
    }


@acao('diagnostico.detalhes', 'Diagnóstico do sistema')
def diagnostico(_):
    _c, ps = rodar('ps', '-eo', 'rss=,comm=', '--sort=-rss')
    soma = {}
    for linha in ps.splitlines():
        partes = linha.split(None, 1)
        if len(partes) == 2:
            soma[partes[1]] = soma.get(partes[1], 0) + int(partes[0])
    processos = [{'nome': n, 'memoriaMB': round(k / 1024)} for n, k in sorted(soma.items(), key=lambda x: -x[1])[:12]]

    inicio = {}
    for pasta in (Path('/etc/xdg/autostart'), CASA / '.config/autostart'):
        for arq in sorted(pasta.glob('*.desktop')):
            campos = {}
            for linha in ler(arq).splitlines():
                chave, sep, valor = linha.partition('=')
                if sep:
                    campos.setdefault(chave.strip(), valor.strip())
            inicio[arq.name] = {'nome': campos.get('Name', arq.stem), 'comando': campos.get('Exec', ''),
                                'origem': 'Usuário' if CASA in arq.parents else 'Sistema',
                                'ativo': campos.get('Hidden', '').lower() != 'true'}

    cod, saida = rodar('journalctl', '-p', '3', '-b', '-n', '40', '--no-pager', '-o', 'short-iso', limite=20)
    erros = [l for l in saida.splitlines() if not l.startswith('--')] if cod == 0 else None
    return {'processos': processos, 'inicializacao': list(inicio.values()),
            'servicosComFalha': unidades_com_falha(), 'erros': erros}


# ---------------------------------------------------------------- limpeza (somente arquivos do usuário)
CATEGORIAS = {
    'miniaturas': ('Miniaturas', 'Imagens de pré-visualização; são recriadas quando preciso.',
                   [CASA / '.cache/thumbnails'], 0),
    'lixeira': ('Lixeira', 'Arquivos que você já mandou para a lixeira.',
                [CASA / '.local/share/Trash/files', CASA / '.local/share/Trash/info'], 0),
    'pip': ('Cache do pip', 'Pacotes Python baixados anteriormente.', [CASA / '.cache/pip'], 0),
    'temporarios': ('Temporários antigos', 'Seus arquivos em /tmp sem uso há mais de 7 dias.', [Path('/tmp')], 7),
}


def arquivos_de(categoria):
    """Gera (caminho, tamanho) sem seguir links simbólicos e só de arquivos do próprio usuário."""
    _n, _d, pastas, dias = CATEGORIAS[categoria]
    limite = time.time() - dias * 86400
    for pasta in pastas:
        if pasta.is_symlink() or not pasta.is_dir():
            continue
        for atual, _subpastas, nomes in os.walk(pasta, followlinks=False):
            for nome in nomes:
                caminho = os.path.join(atual, nome)
                try:
                    s = os.lstat(caminho)
                except OSError:
                    continue
                if s.st_uid != os.getuid() or not (s.st_mode & 0o170000) in (0o100000, 0o120000):
                    continue
                if dias and max(s.st_mtime, s.st_atime) > limite:
                    continue
                yield caminho, s.st_size


@acao('limpeza.analisar', 'Calcula o espaço de cada categoria')
def analisar(_):
    saida = []
    for ident, (nome, desc, _p, _d) in CATEGORIAS.items():
        tamanhos = [t for _c, t in arquivos_de(ident)]
        saida.append({'id': ident, 'nome': nome, 'descricao': desc, 'bytes': sum(tamanhos), 'arquivos': len(tamanhos)})
    return {'categorias': saida}


@acao('limpeza.executar', 'Limpeza de arquivos do usuário', altera=True)
def limpar(p):
    pedidas = p.get('categorias')
    if not isinstance(pedidas, list) or not pedidas or any(c not in CATEGORIAS for c in pedidas):
        raise ValueError('Escolha categorias válidas.')
    inicio, resultado, linhas = time.time(), [], []
    for ident in dict.fromkeys(pedidas):
        removidos = liberado = falhas = 0
        for caminho, tamanho in list(arquivos_de(ident)):
            try:
                os.remove(caminho)
                removidos += 1
                liberado += tamanho
            except OSError:
                falhas += 1
        nome = CATEGORIAS[ident][0]
        resultado.append({'nome': nome, 'removidos': removidos, 'bytes': liberado, 'falhas': falhas})
        linhas.append(f'{nome}: {removidos} removido(s), {falhas} mantido(s)')
    tid = str(time.time_ns())
    tarefas[tid] = {'id': tid, 'nome': 'limpeza.executar', 'titulo': 'Limpeza', 'estado': 'concluida',
                    'duracaoSeg': int(time.time() - inicio), 'progresso': 100, 'linhas': linhas,
                    'resultado': {'categorias': resultado, 'totalBytes': sum(r['bytes'] for r in resultado)}}
    return tarefas[tid]


# ---------------------------------------------------------------- rede
def ip_json(*args):
    cod, saida = rodar('ip', '-j', *args)
    try:
        return json.loads(saida) if cod == 0 else []
    except ValueError:
        return []


def gateway():
    return next((r.get('gateway') for r in ip_json('route', 'show', 'default') if r.get('gateway')), None)


@acao('rede.estado', 'Adaptadores de rede')
def rede(_):
    adaptadores = [{
        'nome': a.get('ifname'), 'ativo': a.get('operstate') == 'UP', 'mac': a.get('address', ''),
        'ips': [f"{i['local']}/{i['prefixlen']}" for i in a.get('addr_info', []) if 'local' in i],
    } for a in ip_json('addr', 'show') if a.get('ifname') != 'lo']
    dns = [l.split()[1] for l in ler('/etc/resolv.conf').splitlines() if l.startswith('nameserver') and len(l.split()) > 1]
    return {'adaptadores': adaptadores, 'gateway': gateway(), 'dns': dns}


@acao('rede.teste', 'Teste de internet em etapas')
def teste_rede(_):
    passos = []

    def passo(nome, ok, detalhe):
        passos.append({'nome': nome, 'ok': ok, 'detalhe': detalhe})

    g = gateway()
    passo('Roteador', bool(g) and rodar('ping', '-c', '2', '-W', '2', g)[0] == 0, g or 'Sem rota padrão')
    passo('Internet', rodar('ping', '-c', '2', '-W', '2', '1.1.1.1')[0] == 0, 'ping 1.1.1.1')
    try:
        socket.getaddrinfo('example.com', 443)
        passo('DNS', True, 'example.com resolvido')
    except OSError:
        passo('DNS', False, 'Não foi possível resolver nomes')
    try:
        with urllib.request.urlopen('http://connectivitycheck.gstatic.com/generate_204', timeout=6) as r:
            passo('Web', r.status == 204, 'Acesso normal' if r.status == 204 else 'Possível rede com login')
    except OSError:
        passo('Web', False, 'Sem resposta HTTP')
    return {'passos': passos}


# ---------------------------------------------------------------- segurança (somente leitura)
@acao('seguranca.status', 'Situação de segurança')
def seguranca(_):
    itens = []

    def item(nome, nivel, valor, detalhe=''):
        itens.append({'nome': nome, 'nivel': nivel, 'valor': valor, 'detalhe': detalhe})

    ativos = [s for s in ('ufw', 'firewalld', 'nftables') if rodar('systemctl', 'is-active', s)[0] == 0]
    if 'ufw' in ativos and 'ENABLED=yes' not in ler('/etc/ufw/ufw.conf'):
        ativos.remove('ufw')
    item('Firewall', 'ok' if ativos else 'atencao', 'Ativo' if ativos else 'Não detectado', ', '.join(ativos))

    cod, saida = rodar('mokutil', '--sb-state')
    if cod == 0:
        ligado = 'enabled' in saida.lower()
        item('Secure Boot', 'ok' if ligado else 'atencao', 'Ativado' if ligado else 'Desativado')
    else:
        item('Secure Boot', 'info', 'Não verificado', 'mokutil indisponível ou BIOS legado')

    cod, saida = rodar('lsblk', '-rno', 'TYPE')
    cifrado = 'crypt' in saida.split()
    item('Criptografia de disco', 'ok' if cifrado else 'atencao', 'LUKS em uso' if cifrado else 'Não detectada')

    aa = ler('/sys/module/apparmor/parameters/enabled').strip() == 'Y'
    selinux = ler('/sys/fs/selinux/enforce').strip() == '1'
    item('Controle de acesso', 'ok' if aa or selinux else 'atencao',
         'AppArmor' if aa else 'SELinux' if selinux else 'Inativo')

    ssh = any(rodar('systemctl', 'is-active', s)[0] == 0 for s in ('ssh', 'sshd'))
    item('Servidor SSH', 'atencao' if ssh else 'ok', 'Ligado' if ssh else 'Desligado',
         'Desligue se você não acessa este PC remotamente.' if ssh else '')

    if shutil.which('apt'):
        cod, saida = rodar('apt', 'list', '--upgradable', limite=60)
        if cod == 0:
            n = sum('upgradable' in l for l in saida.splitlines())
            item('Atualizações', 'atencao' if n else 'ok', f'{n} pendente(s)' if n else 'Em dia',
                 'Baseado na última execução de "apt update".')
    return {'itens': itens}


# ---------------------------------------------------------------- personalização (GNOME, usuário atual)
def ajuste(grupo, ident, rotulo, desc, esquema, chave, opcoes):
    """opcoes: [(texto do gsettings, rótulo)]; a tela usa o índice. Em liga/desliga, a 1ª é "Ligado"."""
    return {'grupo': grupo, 'id': ident, 'rotulo': rotulo, 'desc': desc, 'esquema': esquema,
            'chave': chave, 'opcoes': opcoes}


SIM = [('true', 'Ligado'), ('false', 'Desligado')]
IFACE = 'org.gnome.desktop.interface'
AJUSTES = [
    ajuste('Aparência', 'tema', 'Modo escuro', 'Aplicativos usam o tema escuro.', IFACE, 'color-scheme',
           [("'prefer-dark'", 'Ligado'), ("'default'", 'Desligado')]),
    ajuste('Aparência', 'animacoes', 'Animações', 'Desligar deixa PCs lentos mais ágeis.', IFACE, 'enable-animations', SIM),
    ajuste('Aparência', 'escala', 'Tamanho do texto', 'Escala das fontes do sistema.', IFACE, 'text-scaling-factor',
           [('0.9', 'Pequeno'), ('1.0', 'Normal'), ('1.25', 'Grande'), ('1.5', 'Muito grande')]),
    ajuste('Aparência', 'luz_noturna', 'Luz noturna', 'Reduz a luz azul à noite.',
           'org.gnome.settings-daemon.plugins.color', 'night-light-enabled', SIM),
    ajuste('Barra superior', 'segundos', 'Segundos no relógio', 'Mostra os segundos.', IFACE, 'clock-show-seconds', SIM),
    ajuste('Barra superior', 'dia_semana', 'Dia da semana no relógio', 'Mostra o dia ao lado da hora.', IFACE, 'clock-show-weekday', SIM),
    ajuste('Barra superior', 'bateria', 'Porcentagem da bateria', 'Mostra o número junto ao ícone.', IFACE, 'show-battery-percentage', SIM),
    ajuste('Janelas', 'botoes', 'Botões das janelas', 'Quais botões aparecem na barra de título.',
           'org.gnome.desktop.wm.preferences', 'button-layout',
           [("'appmenu:close'", 'Só fechar'), ("'appmenu:minimize,maximize,close'", 'Minimizar, maximizar e fechar'),
            ("'close,minimize,maximize:appmenu'", 'À esquerda')]),
    ajuste('Janelas', 'canto', 'Canto ativo', 'Mouse no canto superior esquerdo abre as atividades.', IFACE, 'enable-hot-corners', SIM),
    ajuste('Arquivos', 'ocultos', 'Mostrar arquivos ocultos', 'Nas janelas de abrir e salvar.',
           'org.gtk.Settings.FileChooser', 'show-hidden', SIM),
    ajuste('Mouse e touchpad', 'toque', 'Tocar para clicar', 'Um toque no touchpad vale como clique.',
           'org.gnome.desktop.peripherals.touchpad', 'tap-to-click', SIM),
    ajuste('Mouse e touchpad', 'rolagem', 'Rolagem natural no mouse', 'O conteúdo acompanha o movimento.',
           'org.gnome.desktop.peripherals.mouse', 'natural-scroll', SIM),
]


def indice_atual(a):
    """Índice da opção em uso; None se a chave não existe neste sistema."""
    cod, valor = rodar('gsettings', 'get', a['esquema'], a['chave'])
    if cod != 0:
        return None
    textos = [v for v, _r in a['opcoes']]
    if valor in textos:
        return textos.index(valor)
    return -1


@acao('personalizacao.estado', 'Lê os ajustes de personalização')
def pers_estado(_):
    lista = []
    gnome = any(n in os.environ.get('XDG_CURRENT_DESKTOP', '').upper() for n in ('GNOME', 'UNITY', 'BUDGIE'))
    if gnome and os.geteuid() != 0:
        for a in AJUSTES:
            i = indice_atual(a)
            if i is None:
                continue
            opcoes = [{'valor': n, 'rotulo': r} for n, (_v, r) in enumerate(a['opcoes'])]
            if i == -1:   # valor atual diferente das opções do painel
                if len(opcoes) == 2:
                    i = 1
                else:
                    opcoes.insert(0, {'valor': -1, 'rotulo': 'Personalizado (atual)'})
            lista.append({'id': a['id'], 'grupo': a['grupo'], 'rotulo': a['rotulo'], 'descricao': a['desc'],
                          'valor': i, 'opcoes': opcoes, 'explorer': False})
    aviso = ''
    if os.geteuid() == 0:
        aviso = 'Abra o Kitzo sem sudo para personalizar o seu usuário.'
    elif not lista:
        aviso = 'A personalização no Linux funciona por enquanto apenas em ambientes baseados no GNOME.'
    return {'windows11': True, 'aviso': aviso, 'ajustes': lista}


@acao('personalizacao.aplicar', 'Altera um ajuste de personalização', altera=True)
def pers_aplicar(p):
    a = next((x for x in AJUSTES if x['id'] == p.get('id')), None)
    v = p.get('valor')
    if not a or type(v) is not int or not 0 <= v < len(a['opcoes']) or os.geteuid() == 0:
        raise ValueError('Ajuste ou valor inválido.')
    texto, rotulo = a['opcoes'][v]
    cod, _s = rodar('gsettings', 'set', a['esquema'], a['chave'], texto)
    if cod != 0 or indice_atual(a) != v:
        raise RuntimeError(f"O sistema não aceitou a mudança de '{a['rotulo']}'.")
    return {'mensagem': f"{a['rotulo']}: {rotulo}.", 'valor': v, 'explorer': False}


# ---------------------------------------------------------------- HTTP
class Pedido(BaseHTTPRequestHandler):
    server_version = 'Kitzo'
    timeout = 30

    def log_message(self, *args):
        pass

    def enviar(self, status, tipo, dados):
        self.send_response(status)
        for chave, valor in (('Content-Type', tipo), ('Content-Length', str(len(dados))), ('Cache-Control', 'no-store'),
                             ('X-Content-Type-Options', 'nosniff'), ('X-Frame-Options', 'DENY'),
                             ('Referrer-Policy', 'no-referrer'), ('Content-Security-Policy', CSP)):
            self.send_header(chave, valor)
        self.end_headers()
        self.wfile.write(dados)

    def json(self, status, objeto):
        self.enviar(status, TIPOS['.json'], json.dumps(objeto, ensure_ascii=False).encode())

    def erro(self, status, mensagem):
        self.json(status, {'ok': False, 'erro': mensagem})

    def host_ok(self):
        # bloqueia "DNS rebinding"
        return self.headers.get('Host') == f'localhost:{porta}'

    def do_GET(self):
        if not self.host_ok():
            return self.erro(403, 'Acesso negado.')
        rel = self.path.split('?')[0].lstrip('/') or 'index.html'
        arquivo = (WEB / rel).resolve()
        if WEB not in arquivo.parents or arquivo.suffix not in TIPOS or not arquivo.is_file():
            return self.erro(404, 'Arquivo não encontrado.')
        self.enviar(200, TIPOS[arquivo.suffix], arquivo.read_bytes())

    def do_POST(self):
        origem = self.headers.get('Origin')
        if not self.host_ok() or (origem and origem != f'http://localhost:{porta}'):
            return self.erro(403, 'Origem não permitida.')
        try:
            tamanho = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            tamanho = -1
        if not 0 <= tamanho <= 65536:
            return self.erro(400, 'Requisição inválida.')
        corpo = self.rfile.read(tamanho)
        caminho = self.path.split('?')[0]

        if caminho == '/api/sinal/fechando':
            if not hmac.compare_digest(corpo.strip(), TOKEN.encode()):
                return self.erro(401, 'Token inválido.')
            estado['fechando'] = time.time()
            return self.json(200, {'ok': True})

        if not hmac.compare_digest((self.headers.get('X-Token') or '').encode(), TOKEN.encode()):
            return self.erro(401, 'Token inválido ou ausente. Abra o painel pelo iniciar.sh.')
        estado['contato'], estado['fechando'] = time.time(), None
        nome = caminho.removeprefix('/api/acao/')
        if nome not in ACOES:
            return self.erro(404, f'Ação indisponível no Linux: {nome}')
        funcao, descricao, altera = ACOES[nome]
        try:
            pedido = json.loads(corpo or b'{}')
            params = pedido.get('params') or {}
            if not isinstance(params, dict):
                raise ValueError('O campo "params" deve ser um objeto.')
        except (ValueError, AttributeError):
            return self.erro(400, 'JSON inválido.')
        if altera and pedido.get('confirmado') is not True:
            return self.erro(400, 'Esta ação altera o sistema e precisa ser confirmada na tela.')

        estado['ocupado'] += 1
        try:
            if altera:
                with trava:
                    dados = funcao(params)
                    registrar_historico(nome, 'concluida' if 'estado' in dados else 'ok')
                log(f'{descricao} ({nome})', 'ACAO')
            else:
                dados = funcao(params)
            self.json(200, {'ok': True, 'dados': dados})
        except ValueError as e:
            self.erro(400, str(e))
        except Exception as e:  # o painel precisa receber o motivo
            log(f'{nome} falhou: {e!r}', 'ERRO')
            if altera:
                registrar_historico(nome, 'erro')
            self.erro(500, str(e))
        finally:
            estado['ocupado'] -= 1
            estado['contato'] = time.time()


def vigiar():
    """Encerra quando o painel some (mas nunca no meio de uma ação)."""
    while True:
        time.sleep(1)
        t, contato, fechando = time.time(), estado['contato'], estado['fechando']
        if estado['ocupado']:
            continue
        if ((contato is None and t - estado['inicio'] > 300) or (contato and t - contato > 90)
                or (fechando and t - fechando > 20)):
            log('Painel fechado: encerrando.')
            servidor.shutdown()
            return


def main():
    global porta, servidor
    for porta in range(8080, 8090):
        try:
            servidor = ThreadingHTTPServer(('127.0.0.1', porta), Pedido)
            break
        except OSError:
            continue
    else:
        sys.exit('Nenhuma porta livre entre 8080 e 8089.')
    endereco = f'http://localhost:{porta}/?t={TOKEN}'
    print(f'\n  Kitzo (Linux) rodando. Painel: {endereco}')
    print('  O servidor fecha sozinho quando o navegador for fechado. Ctrl+C encerra.\n', flush=True)
    log('Servidor iniciado.')
    threading.Thread(target=vigiar, daemon=True).start()
    if '--sem-navegador' not in sys.argv and os.geteuid() != 0:
        threading.Thread(target=webbrowser.open, args=(endereco,), daemon=True).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == '__main__':
    main()
