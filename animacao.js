'use strict';
/* animacao.js — abertura do terminal: "KITZO" girando em 3D, em azul escuro.
   Uso: node animacao.js   (qualquer tecla pula; fora de um terminal não faz nada) */
const DURACAO_MS = 4500;
const QUADRO_MS = 40;

const Fonte = {
  K: ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
  I: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'],
  T: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
  Z: ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
  O: ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
};
// do mais fundo ao mais próximo (tons de azul escuro)
const Cores = [[8, 20, 80], [12, 30, 110], [18, 42, 140], [26, 56, 170], [38, 76, 200], [58, 102, 225]];
const Brilho = [':', '=', '+', '*', '#', '@'];

/** Pontos 3D das letras extrudadas, centrados na origem. */
function criarPontos(texto) {
  const pontos = [];
  const largura = texto.length * 6 - 1;
  [...texto].forEach((letra, n) => Fonte[letra].forEach((linha, y) => [...linha].forEach((c, x) => {
    if (c !== '#') return;
    for (let dx = 0; dx < 1; dx += 0.2) {
      for (let dy = 0; dy < 1; dy += 0.2) {
        for (let z = -1; z <= 1; z += 0.25) {
          pontos.push([n * 6 + x + dx - largura / 2, y + dy - 3.5, z, z <= -1 ? 1 : 0]);
        }
      }
    }
  })));
  return pontos;
}

function desenhar(pontos, t, colunas, linhas) {
  const giro = (t / DURACAO_MS) * Math.PI * 4; // duas voltas, termina de frente
  const inclina = Math.sin(giro) * 0.35;
  const [sg, cg, si, ci] = [Math.sin(giro), Math.cos(giro), Math.sin(inclina), Math.cos(inclina)];
  const distancia = 45;
  const escala = Math.min((colunas - 2) / 34, (linhas - 2) / 7.5);
  const tela = new Array(colunas * linhas).fill(null);
  const prof = new Float64Array(colunas * linhas).fill(Infinity);

  for (const [x, y, z, frente] of pontos) {
    const x1 = x * cg + z * sg;
    const z1 = -x * sg + z * cg;
    const y1 = y * ci - z1 * si;
    const z2 = y * si + z1 * ci;
    const p = distancia / (distancia + z2);
    const col = Math.round(colunas / 2 + x1 * p * escala);
    const lin = Math.round(linhas / 2 + y1 * p * escala * 0.9);
    if (col < 0 || col >= colunas || lin < 0 || lin >= linhas) continue;
    const i = lin * colunas + col;
    if (z2 >= prof[i]) continue;
    prof[i] = z2;
    let nivel = Math.max(0, Math.min(5, Math.round(2.5 - z2 / 5)));
    if (frente) nivel = Math.min(5, nivel + 1);
    tela[i] = nivel;
  }

  let saida = '';
  for (let l = 0; l < linhas; l += 1) {
    let anterior = -1;
    for (let c = 0; c < colunas; c += 1) {
      const n = tela[l * colunas + c];
      if (n === null) { saida += ' '; continue; }
      if (n !== anterior) { saida += `\x1b[1;38;2;${Cores[n].join(';')}m`; anterior = n; }
      saida += Brilho[n];
    }
    saida += '\x1b[0m';
    if (l < linhas - 1) saida += '\n';
  }
  return saida;
}

function animar() {
  if (!process.stdout.isTTY) return;
  const pontos = criarPontos('KITZO');
  const colunas = Math.max(40, Math.min(100, (process.stdout.columns || 80) - 1));
  const linhas = Math.max(12, Math.min(26, (process.stdout.rows || 24) - 1));
  const inicio = Date.now();
  let relogio = null;

  const encerrar = (codigo = 0) => {
    clearInterval(relogio);
    process.stdout.write('\x1b[0m\x1b[?25h\n');
    if (process.stdin.isTTY) { process.stdin.setRawMode(false); process.stdin.pause(); }
    process.exitCode = codigo;
  };
  process.on('SIGINT', () => encerrar(130));
  if (process.stdin.isTTY) {
    process.stdin.setRawMode(true);
    process.stdin.once('data', (d) => encerrar(d[0] === 3 ? 130 : 0));
  }

  process.stdout.write('\x1b[?25l\x1b[2J');
  const quadro = () => {
    const t = Math.min(Date.now() - inicio, DURACAO_MS);
    process.stdout.write(`\x1b[H${desenhar(pontos, t, colunas, linhas)}`);
    if (t >= DURACAO_MS) encerrar();
  };
  quadro();
  relogio = setInterval(quadro, QUADRO_MS);
}

if (require.main === module) animar();
module.exports = { criarPontos, desenhar };
