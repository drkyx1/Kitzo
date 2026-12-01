'use strict';
/* escolha.js — antes de abrir o painel, pergunta "Windows ou Linux?". */
const Sistemas = {
  windows: {
    nome: 'Windows', lancador: 'Iniciar.bat',
    icone: '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#2f8fe8" d="M4 9l17-2.5V23H4zM23 6.2L44 3v20H23zM4 25h17v16.5L4 39zM23 25h21v20l-21-3.2z"/></svg>',
  },
  linux: {
    nome: 'Linux', lancador: 'iniciar.sh',
    icone: `<svg viewBox="0 0 48 48" aria-hidden="true">
      <path fill="#1d222b" stroke="#7d8798" stroke-width="1" d="M24 3c-6 0-9 4.5-9 10v6c-3 4-8 10-8 16 0 3 2 4 4 4l5 3h16l5-3c2 0 4-1 4-4 0-6-5-12-8-16v-6c0-5.500-3-10-9-10z"/>
      <path fill="#fff" d="M24 19c-5 5-9 11-9 17 0 5 4 7 9 7s9-2 9-7c0-6-4-12-9-17z"/>
      <ellipse cx="20.500" cy="13" rx="2.600" ry="3.400" fill="#fff"/><ellipse cx="27.500" cy="13" rx="2.600" ry="3.400" fill="#fff"/>
      <circle cx="21" cy="13.500" r="1.300" fill="#000"/><circle cx="27" cy="13.500" r="1.300" fill="#000"/>
      <path fill="#f5a623" d="M19 18.500l5-3 5 3-5 3.500zM7 41c0-3 4-7 7-5l5 7c1 3-3 4-6 3-3-1.500-6-2-6-5zM41 41c0-3-4-7-7-5l-5 7c-1 3 3 4 6 3 3-1.500 6-2 6-5z"/></svg>`,
  },
};

/** Resolve quando o usuário escolher o sistema em que o servidor está rodando. */
function escolherSistema(real) {
  const chave = 'kitzo.sistema';
  if (sessionStorage.getItem(chave) === real) return Promise.resolve(real);
  return new Promise((resolver) => {
    const tela = document.createElement('dialog');
    tela.className = 'escolha';
    tela.innerHTML = `
      <h2>Qual é o sistema deste computador?</h2>
      <p class="suave">Escolha para abrir o painel certo.</p>
      <div class="escolha-opcoes">${Object.entries(Sistemas).map(([id, s]) => `
        <button type="button" class="escolha-card" data-so="${id}">${s.icone}<strong>${s.nome}</strong>
          <span class="suave">${id === real ? 'Detectado neste PC' : '&nbsp;'}</span></button>`).join('')}
      </div>
      <p class="escolha-aviso" role="alert" hidden></p>`;
    tela.addEventListener('cancel', (e) => e.preventDefault()); // Esc não fecha
    tela.querySelectorAll('[data-so]').forEach((b) => b.addEventListener('click', () => {
      const so = b.dataset.so;
      if (so !== real) {
        const aviso = tela.querySelector('.escolha-aviso');
        aviso.hidden = false;
        aviso.textContent = `Este painel está rodando em um ${Sistemas[real].nome}. Para usar no ${Sistemas[so].nome}, abra o Kitzo nesse computador com o ${Sistemas[so].lancador}.`;
        return;
      }
      sessionStorage.setItem(chave, so);
      tela.close();
      tela.remove();
      resolver(so);
    }));
    document.body.append(tela);
    tela.showModal();
  });
}
