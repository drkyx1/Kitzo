'use strict';
/* linux.js — páginas específicas do Linux (usa os componentes do app.js). */

function linuxCards(d) {
  const sis = d.discos[0];
  const s = d.sistema;
  const falhas = d.servicosComFalha;
  return [
    cardCpu({ ...d.cpu, nucleos: '—' }).replace('— núcleos · ', ''),
    cardMemoria(d.memoria),
    sis ? card({ titulo: 'Disco principal', nomeIcone: 'disco', nivel: nivelPorUso(sis.usoPercentual, 80, 90), barra: sis.usoPercentual,
      valor: `${fmt(sis.livreGB)} GB <small>livres</small>`, sub: `${esc(sis.ponto)} · ${fmt(sis.totalGB)} GB no total` }) : '',
    card({ titulo: 'Sistema', nomeIcone: 'janela', valor: `<span class="card-valor-menor">${esc(s.nome)}</span>`,
      sub: `Kernel ${esc(s.kernel)} · ${esc(s.arquitetura)}<br>${esc(s.ambiente)} · ligado há ${fmtDuracao(s.tempoLigadoHoras)}` }),
    card({ titulo: 'Serviços', nomeIcone: 'pulso', nivel: falhas && falhas.length ? 'atencao' : 'ok',
      valor: falhas ? selo(falhas.length ? `${falhas.length} com falha` : 'Tudo certo', falhas.length ? 'atencao' : 'ok') : '—',
      sub: falhas ? esc(falhas.slice(0, 4).join(', ')) : 'systemd indisponível' }),
    card({ titulo: 'Reinício pendente', nomeIcone: 'reiniciar', nivel: d.reinicio ? 'atencao' : 'ok',
      valor: selo(d.reinicio ? 'Sim' : 'Não', d.reinicio ? 'atencao' : 'ok') }),
  ].join('');
}

async function linuxInicio(el, ativa) {
  botaoTopo('Atualizar', 'reiniciar', () => navegar());
  el.innerHTML = esqueletoInicio();
  const d = await api('info.resumo');
  if (!ativa()) return;
  el.innerHTML = `<section class="painel-saude">${blocoNota(d.nota)}</section>
    <section class="grade-cards">${linuxCards(d)}</section>
    <p class="rodape-coleta">Coletado em ${fmtData(d.coletadoEm)} · ${esc(d.computador)}</p>`;
  animarIndicadores(el);
}

async function linuxDiagnostico(el, ativa) {
  botaoTopo('Atualizar', 'reiniciar', () => navegar());
  el.innerHTML = bloco('Diagnóstico', carregandoMini('Coletando…'), { id: 'lxDiag' });
  const [r, d] = await Promise.all([api('info.resumo'), api('diagnostico.detalhes')]);
  if (!ativa()) return;
  el.innerHTML = [
    bloco('Discos', tabela([
      { titulo: 'Montado em', campo: 'ponto' }, { titulo: 'Dispositivo', campo: 'origem', classe: 'mono' },
      { titulo: 'Formato', campo: 'tipo' }, { titulo: 'Total', html: (x) => `${fmt(x.totalGB)} GB` },
      { titulo: 'Livre', html: (x) => `${fmt(x.livreGB)} GB` },
      { titulo: 'Uso', html: (x) => selo(`${x.usoPercentual}%`, nivelPorUso(x.usoPercentual, 80, 90)) },
    ], r.discos)),
    bloco('Programas que mais usam memória', tabela([
      { titulo: 'Processo', campo: 'nome' }, { titulo: 'Memória', html: (x) => `${fmt(x.memoriaMB, 0)} MB`, classe: 'num' },
    ], d.processos)),
    bloco('Programas que iniciam com a sessão', tabela([
      { titulo: 'Programa', html: (x) => `<strong>${esc(x.nome)}</strong><div class="mono pequeno suave quebra">${esc(x.comando)}</div>` },
      { titulo: 'Origem', campo: 'origem' },
      { titulo: 'Situação', html: (x) => selo(x.ativo ? 'Ativo' : 'Desativado', x.ativo ? 'ok' : 'atencao') },
    ], d.inicializacao)),
    bloco('Erros desde a última inicialização', d.erros === null
      ? '<p class="vazio-mini">Sem acesso ao journal.</p>'
      : d.erros.length ? `<pre class="console">${esc(d.erros.join('\n'))}</pre>` : '<p class="vazio-mini">Nenhum erro visível para este usuário.</p>'),
  ].join('');
}

function linuxRenderRede(d) {
  return `${listaDados([['Gateway', esc(d.gateway || '—')], ['DNS', esc(d.dns.join(', ') || '—')]])}
    <h3>Adaptadores</h3>${tabela([
      { titulo: 'Nome', campo: 'nome' },
      { titulo: 'Estado', html: (a) => selo(a.ativo ? 'Conectado' : 'Inativo', a.ativo ? 'ok' : 'atencao') },
      { titulo: 'Endereços', html: (a) => a.ips.map(esc).join('<br>') || '—' },
      { titulo: 'MAC', campo: 'mac', classe: 'mono' },
    ], d.adaptadores)}`;
}

async function linuxRede(el, ativa) {
  botaoTopo('Atualizar', 'reiniciar', () => navegar());
  el.innerHTML = `${bloco('Teste de internet', `<div class="linha-botoes"><button type="button" class="botao" id="lxTeste">Testar conexão</button></div><div id="lxPassos"></div>`)}
    ${bloco('Rede', '', { id: 'lxRede' })}`;
  $('#lxTeste').addEventListener('click', () => carregarEm($('#lxPassos'), 'rede.teste', (d) => `<ul class="passos">${
    d.passos.map((p) => `<li class="${p.ok ? 'ok' : 'falha'}"><span class="passo-icone">${p.ok ? '✓' : '✗'}</span><strong>${esc(p.nome)}</strong><span class="suave">${esc(p.detalhe)}</span></li>`).join('')}</ul>`, ativa));
  await carregarEm($('#lxRede .bloco-corpo', el), 'rede.estado', linuxRenderRede, ativa);
}

async function linuxSeguranca(el, ativa) {
  botaoTopo('Atualizar', 'reiniciar', () => navegar());
  el.innerHTML = bloco('Situação de segurança', '', { id: 'lxSeg' });
  await carregarEm($('#lxSeg .bloco-corpo', el), 'seguranca.status', (d) => `<div class="grade-cards">${
    d.itens.map((i) => card({ titulo: i.nome, nomeIcone: 'escudo', nivel: i.nivel === 'info' ? 'ok' : i.nivel, valor: selo(i.valor, i.nivel), sub: esc(i.detalhe) })).join('')}</div>`, ativa);
}

/** Troca o painel para o modo Linux. */
function ativarModoLinux() {
  ['reparo', 'programas', 'relatorio', 'historico'].forEach((id) => {
    delete Paginas[id];
    document.querySelector(`.menu a[data-pagina="${id}"]`)?.remove();
  });
  Paginas.inicio.render = linuxInicio;
  Paginas.diagnostico.render = linuxDiagnostico;
  Paginas.rede.render = linuxRede;
  Paginas.seguranca.render = linuxSeguranca;
}
