# Kitzo

**Kit de diagnóstico, manutenção e personalização para Windows e Linux que roda direto do pendrive.**
Um painel abre no navegador para checar, limpar, personalizar e, no Windows, reparar e documentar o computador.
O Kitzo não se instala na máquina: usa o que o sistema já tem.

![Tela inicial com a nota de saúde do PC](docs/img/01-inicio.png)

> As imagens deste documento mostram a versão **Windows** com **dados fictícios** de demonstração.
> A aparência atual pode ter pequenas diferenças.

---

## Sumário

- [Para que serve](#para-que-serve)
- [Destaques](#destaques)
- [Windows ou Linux](#windows-ou-linux)
- [Como usar](#como-usar)
  - [No Windows](#no-windows)
  - [No Linux](#no-linux)
  - [Escolha do sistema](#escolha-do-sistema)
- [Funcionalidades no Windows](#funcionalidades-no-windows)
  - [Início: nota de saúde](#início-nota-de-saúde)
  - [Diagnóstico](#diagnóstico)
  - [Reparo](#reparo)
  - [Limpeza](#limpeza)
  - [Programas](#programas)
  - [Rede](#rede)
  - [Segurança](#segurança)
  - [Personalizar](#personalizar)
  - [Histórico por máquina](#histórico-por-máquina)
  - [Relatório](#relatório)
- [Funcionalidades no Linux](#funcionalidades-no-linux)
- [Aparência do painel](#aparência-do-painel)
- [Funcionamento em segundo plano](#funcionamento-em-segundo-plano)
- [Proteções](#proteções)
- [Registros gerados](#registros-gerados)
- [Requisitos](#requisitos)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Para desenvolvedores](#para-desenvolvedores)
- [Solução de problemas](#solução-de-problemas)

---

## Para que serve

Para o **técnico de TI** que atende vários computadores e quer, em poucos minutos:

- saber **como o PC está** (nota de 0 a 100 com o motivo de cada desconto);
- encontrar a causa de lentidão e falhas (discos, memória, inicialização, erros do sistema);
- **liberar espaço** com segurança e testar a rede;
- conferir a proteção do PC e **personalizar** o sistema do usuário;
- no Windows: **corrigir** o sistema (SFC, DISM, CHKDSK), atualizar programas, **saber se aquele PC já foi atendido**
  e entregar um **relatório** para o cliente ou para o chamado.

## Destaques

| | |
|---|---|
| 🔌 **Portátil** | Roda da própria pasta: PowerShell 5.1 no Windows, Python 3 no Linux |
| 🪟🐧 **Windows e Linux** | O mesmo painel, com as funções de cada sistema |
| 🖥️ **Painel ajustável** | Tema escuro/claro, cor de destaque, menu recolhível, responsivo, em português do Brasil |
| 🎨 **Personalização** | Tema, barra de tarefas e Explorador (Windows) ou ajustes do GNOME (Linux) em uma tela |
| ⏱️ **Saída ao vivo** | No Windows, comandos demorados mostram console, progresso e cronômetro |
| 🗂️ **Histórico por máquina** | No Windows, reconhece o PC pelo hardware e lembra o que já foi feito nele |
| 👻 **Encerra sozinho** | O servidor fecha quando o navegador é fechado |
| 🔒 **Seguro** | Só aceita conexões do próprio PC, exige token, lista fixa de ações e confirmação para alterar o sistema |

## Windows ou Linux

| Página | Windows | Linux |
|---|:---:|:---:|
| Início | ✅ | ✅ |
| Diagnóstico | ✅ completo (SMART, eventos) | ✅ básico |
| Reparo | ✅ | — |
| Limpeza | ✅ | ✅ arquivos do usuário |
| Programas | ✅ | — |
| Rede | ✅ | ✅ consulta e teste |
| Segurança | ✅ com ações | ✅ somente leitura |
| Personalizar | ✅ | ✅ GNOME |
| Relatório | ✅ | — |
| Histórico | ✅ | registro simples da última execução |

## Como usar

Copie a **pasta inteira** da ferramenta para o pendrive ou para o computador.

### No Windows

1. Dê dois cliques em **`Iniciar.bat`**.
2. A janela mostra o nome **KITZO** em azul escuro, ajustado ao tamanho da tela, com um brilho passando
   (qualquer tecla pula).
3. Aceite o aviso de administrador. O servidor roda oculto e o painel abre no navegador.
4. Ao terminar, **feche o navegador**: a ferramenta se encerra sozinha.

> Fechou a aba sem querer? Rode o `Iniciar.bat` de novo: ele reabre o painel, sem perder o que está em andamento.

### No Linux

```bash
./iniciar.sh
```

Se o pendrive for FAT/exFAT e não permitir executar o arquivo, use `bash iniciar.sh`.

1. O terminal mostra **KITZO** girando em 3D, em azul escuro (precisa do Node.js; qualquer tecla pula, `Ctrl+C` cancela).
2. O servidor sobe e o navegador abre. Se não abrir, copie o endereço completo mostrado no terminal, com o `?t=...`.
3. O terminal **fica aberto** enquanto o painel está em uso. Para encerrar: feche o navegador, use o botão
   **Encerrar servidor** ou pressione `Ctrl+C`.

**Rode sem `sudo`.** A versão Linux trabalha com as permissões do seu usuário. Com `sudo`, o navegador não é aberto
automaticamente e a personalização fica indisponível.

Para ver só a animação: `node animacao.js`.

### Escolha do sistema

Antes de entrar, o painel pergunta **Windows ou Linux?**, com o ícone de cada um e a indicação do sistema detectado.
Só é possível entrar no sistema em que o servidor está rodando; ao escolher o outro, a tela explica como abrir a
ferramenta nele. A pergunta não se repete ao recarregar a página, só em uma nova aba.

---

## Funcionalidades no Windows

### Início: nota de saúde

Resumo do PC em uma tela: **nota de 0 a 100** e a lista do que a reduziu (pouco espaço, reinício pendente,
antivírus desligado, disco com falha…). Os cards mostram processador, memória, disco, versão do Windows,
Windows Defender, reinício pendente, última manutenção e o **histórico deste PC**.

![Tela Início](docs/img/01-inicio.png)

### Diagnóstico

- **Discos:** saúde, temperatura, desgaste do SSD, horas ligado e erros (SMART);
- **Memória:** pentes instalados, slots e os programas que mais consomem;
- **Inicialização:** o que abre junto com o Windows e o que está desativado;
- **Eventos:** erros e falhas críticas recentes, os mais frequentes e a contagem de **desligamentos inesperados e telas azuis**.

![Tela Diagnóstico](docs/img/02-diagnostico.png)

### Reparo

**SFC /scannow**, **DISM** (verificar e reparar a imagem do Windows) e **CHKDSK** (verificação online ou
correção completa agendada para o próximo reinício). Cada comando mostra a saída **ao vivo**, a barra de
progresso e o tempo decorrido. Ao lado de cada botão aparece **quando o comando foi executado pela última vez neste PC**.

![Tela Reparo com SFC concluído e DISM em execução](docs/img/03-reparo.png)

Ações que alteram o sistema pedem confirmação. Se o comando **já foi executado neste PC**, a confirmação avisa quando e com qual resultado:

![Confirmação avisando que o comando já foi executado](docs/img/04-confirmacao.png)

### Limpeza

Primeiro **analisa e mostra quanto será liberado**; só apaga o que for selecionado e confirmado.
Categorias: temporários dos usuários, temporários do Windows, Lixeira, cache do Windows Update e relatórios de erro.
Arquivos em uso são mantidos, e temporários com menos de 24 horas não são tocados.

![Tela Limpeza com análise e resultado](docs/img/05-limpeza.png)

### Programas

Usa o **winget** (gerenciador oficial do Windows) para **procurar atualizações**, **atualizar um ou todos**,
**buscar e instalar** programas e **listar os instalados** com filtro. Sem winget, a lista vem do Registro do Windows.

![Tela Programas](docs/img/06-programas.png)

### Rede

Adaptadores com IP, gateway, DNS, MAC e velocidade; **teste de internet em etapas** (roteador → internet → DNS → web,
detectando inclusive redes que exigem login); **ping**, **renovar IP** e **limpar cache DNS**.

![Tela Rede com teste de internet](docs/img/07-rede.png)

### Segurança

Windows Defender (proteção em tempo real, definições, varreduras), **firewall** por perfil (com botão para ativar),
UAC, Secure Boot, BitLocker, última atualização instalada e **ameaças dos últimos 30 dias**.
Ações: **varredura rápida**, **atualizar definições de vírus** e **procurar atualizações pendentes do Windows**.

![Tela Segurança](docs/img/08-seguranca.png)

### Personalizar

Além da [aparência do painel](#aparência-do-painel), altera o Windows **do usuário atual**. Os ajustes podem ser
desfeitos na mesma tela, e há um campo para filtrá-los.

| Grupo | Ajustes |
|---|---|
| **Aparência** | modo escuro nos aplicativos e no sistema, transparência, cor de destaque nas barras de título |
| **Barra de tarefas** | alinhamento (centro/esquerda), caixa de pesquisa, botões Visão de Tarefas, Widgets e Chat |
| **Explorador de Arquivos** | extensões, arquivos ocultos e protegidos, pasta de abertura, espaçamento compacto, barra de status, menu de clique direito clássico |
| **Área de trabalho** | ícones de Este Computador, pasta do usuário, Rede e Lixeira |

- A confirmação aparece uma vez por visita à página.
- Quando um ajuste precisa **reiniciar o Explorador de Arquivos**, a tela oferece o botão.
- Ajustes marcados como "Windows 11" não têm efeito no Windows 10.
- O Windows pode bloquear alguns ajustes (ex.: Widgets) em certas versões; o painel mostra o erro.
- Cada mudança é conferida depois de aplicada e entra no histórico da máquina.

### Histórico por máquina

Responde "**este PC já passou por aqui? O que já foi feito nele? Em que situação está?**"

- Cada PC é reconhecido pelo **hardware** (UUID da placa-mãe + número de série), não pelo nome. Se for renomeado, o histórico continua.
- São registrados automaticamente: sessões, início e resultado de cada comando, ações rápidas e relatórios, com data e técnico.
- **Situação da máquina:** *Em revisão, Revisada, Locada, Disponível* ou *Com defeito*, com observação livre.
- Lista de **todas as máquinas atendidas com o pendrive** e planilha geral (CSV) para abrir no Excel.

![Tela Histórico](docs/img/10-historico.png)

### Relatório

Gera, na pasta `logs` do pendrive, um relatório **HTML** (para o cliente, pode ser impresso em PDF) e um **TXT**
(para colar em chamados) com nota de saúde, hardware, discos, segurança, rede, erros recentes, programas instalados e
o histórico da máquina.

![Tela Relatório](docs/img/09-relatorio.png)

Exemplo do relatório HTML gerado:

![Exemplo de relatório HTML](docs/img/13-relatorio-exemplo.png)

---

## Funcionalidades no Linux

### Início

Nota de saúde (disco cheio, memória alta, serviços com falha, reinício pendente), processador, memória, disco
principal, distribuição, kernel, ambiente gráfico e tempo ligado.

### Diagnóstico

Discos montados e uso, programas que mais consomem memória, programas que iniciam com a sessão e erros do journal
desde a última inicialização (conforme a permissão do seu usuário).

### Limpeza

Analisa primeiro e apaga só o que for selecionado e confirmado. Considera apenas **arquivos do seu usuário**.

| Categoria | O que apaga |
|---|---|
| Miniaturas | `~/.cache/thumbnails` |
| Lixeira | `~/.local/share/Trash` |
| Cache do pip | `~/.cache/pip` |
| Temporários antigos | seus arquivos em `/tmp` sem uso há mais de 7 dias |

> ⚠️ Categorias com conteúdo já vêm **marcadas**, inclusive a **Lixeira**. Confira antes de confirmar: não há como desfazer.

### Rede

Adaptadores (estado, endereços, MAC), gateway, DNS e **teste de internet em etapas** (roteador, internet, DNS e web).

### Segurança

Somente leitura: firewall (serviços `ufw`, `firewalld` ou `nftables`), Secure Boot (precisa do `mokutil`),
criptografia de disco, AppArmor/SELinux, servidor SSH e atualizações pendentes em sistemas com `apt`
(baseado no último `apt update`).

### Personalizar

Em ambientes baseados no **GNOME** (GNOME, Unity, Budgie). Itens que não existem no sistema não aparecem.

| Grupo | Ajustes |
|---|---|
| **Aparência** | modo escuro, animações, tamanho do texto, luz noturna |
| **Barra superior** | segundos e dia da semana no relógio, porcentagem da bateria |
| **Janelas** | botões da barra de título, canto ativo |
| **Arquivos** | arquivos ocultos nas janelas de abrir e salvar |
| **Mouse e touchpad** | tocar para clicar, rolagem natural |

---

## Aparência do painel

Disponível nos dois sistemas, na página **Personalizar**. Fica salva só no navegador e não altera o computador.

- tema **escuro, claro ou automático** (há também um botão de lua/sol no topo);
- **cor de destaque** (9 cores prontas ou qualquer cor);
- **perfis prontos:** Padrão Kitzo, Oceano, Floresta, Pôr do sol, Violeta neon e Claro limpo;
- fundo liso ou em gradiente, densidade, tamanho do texto e arredondamento dos cantos;
- animações ligadas ou desligadas;
- **menu lateral recolhido** (só ícones), também pelo botão no topo.

O painel também se adapta a telas pequenas:

| Tela inicial | Menu aberto |
|---|---|
| ![Painel em tela de celular](docs/img/11-celular.png) | ![Menu lateral aberto no celular](docs/img/12-celular-menu.png) |

---

## Funcionamento em segundo plano

Enquanto o painel está aberto, ele envia um sinal a cada 8 segundos, e o servidor decide quando encerrar:

| Situação | Comportamento |
|---|---|
| Aba do painel fechada | Encerra após 20 s (um F5 não derruba nada) |
| Navegador fechado ou travado | Encerra após 90 s sem sinal |
| Painel nunca aberto | Encerra após 5 min |
| **Ação em andamento** (SFC, DISM, limpeza…) | **Espera terminar** e só então encerra |

| | Windows | Linux |
|---|---|---|
| Janela do servidor | Oculta | O terminal permanece aberto |
| Abrir de novo | Reabre o painel já em execução | Inicia outro servidor, na próxima porta livre |
| Porta | 8080 | A primeira livre entre 8080 e 8089 |

No Windows, para diagnosticar problemas use o **`Iniciar-Console.bat`**, que mostra a janela do servidor.

## Proteções

- Servidor acessível **somente pelo próprio PC**; conexões da rede são recusadas.
- **Token aleatório** novo a cada execução, exigido em toda chamada à API; outros sites abertos no navegador não conseguem usar o painel.
- O navegador **nunca envia comandos**: só pede ações de uma **lista fixa**, e os parâmetros são validados.
- **Confirmação** para o que altera o sistema, verificada também no servidor.
- A limpeza não segue atalhos ou links de pasta. Arquivos que não podem ser apagados são mantidos.
- No Windows, a limpeza nunca apaga a própria ferramenta.
- Ações que alteram o sistema ficam registradas.

## Registros gerados

### Windows (pasta `logs` do pendrive)

| Arquivo | Conteúdo |
|---|---|
| `maquinas\<id>.json` | Ficha de cada máquina: identificação, visitas, situação, última execução de cada comando e eventos |
| `historico_geral.csv` | Uma linha por evento, de todas as máquinas (abre no Excel) |
| `acoes_<PC>_<data>.log` | Log técnico detalhado, por computador e por dia |
| `tarefas\` | Saída completa de cada comando (guardada por 15 dias) |
| `relatorio_<PC>_<data>.html` / `.txt` | Relatórios gerados |

Se o pendrive estiver protegido contra gravação, os registros vão para a pasta temporária do Windows e o painel avisa.

### Linux (pasta `logs`)

| Arquivo | Conteúdo |
|---|---|
| `linux_<PC>.json` | Data e resultado da última execução de cada ação que altera o sistema |
| `linux_<data>.log` | Início do servidor, ações executadas e erros |

Se a pasta não puder ser gravada, os registros vão para `~/.local/state/kitzo`.

> Os registros e relatórios contêm dados dos computadores atendidos. A pasta `logs` fica fora do Git (`.gitignore`).

## Requisitos

| Windows | Linux |
|---|---|
| Windows 10 ou 11 (PowerShell 5.1 já incluído) | Python 3.9 ou mais novo |
| Permissão de administrador | Usuário comum (sem `sudo`) |
| Navegador (Edge, Chrome, Firefox…) | Navegador |
| winget, para a página Programas | Node.js, opcional, só para a animação |
| | GNOME, para a personalização do sistema |

Internet só para o que precisa dela: DISM RestoreHealth, winget, definições de vírus, Windows Update e teste de rede.

## Estrutura do projeto

```
Ferramenta/
├─ Iniciar.bat              Windows: inicia (pede administrador, roda oculto)
├─ Iniciar-Console.bat      Windows: mesma coisa, com a janela visível
├─ abertura.ps1             Windows: nome KITZO com brilho na abertura
├─ servidor.ps1             Windows: núcleo (servidor, segurança, tarefas, histórico)
├─ modulos/                 Windows: uma área por arquivo
│   ├─ info.ps1             Início e nota de saúde
│   ├─ diagnostico.ps1      discos, memória, inicialização, eventos
│   ├─ reparo.ps1           SFC, DISM, CHKDSK
│   ├─ limpeza.ps1          análise e limpeza
│   ├─ programas.ps1        winget
│   ├─ rede.ps1             rede
│   ├─ seguranca.ps1        segurança
│   ├─ personalizacao.ps1   ajustes do Windows
│   ├─ relatorio.ps1        relatórios
│   ├─ historico.ps1        histórico por máquina
│   └─ tarefas/             scripts que rodam em processo separado
├─ iniciar.sh               Linux: inicia
├─ animacao.js              Linux: KITZO em 3D no terminal
├─ linux/
│   └─ servidor.py          Linux: servidor e todas as funções
├─ web/                     painel (HTML, CSS e JavaScript puros)
│   ├─ index.html           estrutura da página
│   ├─ estilo.css           temas e layout
│   ├─ app.js               painel e páginas do Windows
│   ├─ linux.js             páginas do Linux
│   ├─ escolha.js           tela "Windows ou Linux?"
│   ├─ tema.js              aplica a aparência salva
│   └─ pulso.js             sinal de "painel aberto"
├─ docs/img/                imagens deste README
└─ logs/                    registros
```

## Para desenvolvedores

Os dois servidores usam o mesmo protocolo: `POST /api/acao/<modulo.acao>`, cabeçalho `X-Token` e corpo
`{ "params": {…}, "confirmado": true|false }`.

### Nova ação no Windows

Todo arquivo `.ps1` em `modulos\` é carregado automaticamente:

```powershell
# modulos\exemplo.ps1
Registrar-Acao -Nome 'exemplo.reiniciar_spooler' -AlteraSistema -Descricao 'Reiniciar o spooler de impressão' -Bloco {
    param($P)
    Restart-Service -Name Spooler -Force
    [ordered]@{ mensagem = 'Spooler reiniciado.' }
}
```

- `-AlteraSistema` exige confirmação e registra a ação no histórico da máquina.
- Comandos demorados usam `Iniciar-Tarefa`: saída ao vivo, progresso e histórico automáticos.
- Entradas do navegador são validadas com `Ler-Parametro` (lista de valores ou expressão regular).

### Nova ação no Linux

Em `linux/servidor.py`:

```python
@acao('exemplo.tempo_ligado', 'Tempo ligado')
def tempo_ligado(params):
    return {'segundos': float(ler('/proc/uptime', '0').split()[0])}
```

- `altera=True` exige confirmação e registra a execução.
- `ValueError` vira resposta de entrada inválida (400).
- Execute comandos com `rodar()`, com argumentos separados e sem shell.

### Painel

Cada tela é uma função registrada em `Paginas` (`web/app.js`), com componentes prontos: `bloco()`, `tabela()`,
`card()`, `iniciarTarefa()`, `marcadorUltima()` e `confirmar()`. As telas do Linux ficam em `web/linux.js` e
substituem as do Windows em `ativarModoLinux()`. A política de segurança da página não permite scripts embutidos
no HTML.

### Cuidados ao editar

- Salve os `.ps1` de `modulos\` e o `servidor.ps1` em **UTF-8 com BOM** (senão os acentos quebram no PowerShell 5.1).
- Mantenha os `.bat` e o `abertura.ps1` sem acentos.
- Não use recursos exclusivos do PowerShell 7.
- Finais de linha: CRLF em `.ps1` e `.bat`, LF em `.sh` (definido no `.gitattributes`).
- Teste o Linux sem abrir o navegador com `./iniciar.sh --sem-navegador`.

## Solução de problemas

### Geral

| Sintoma | O que fazer |
|---|---|
| "Sessão expirada" ou "Servidor desconectado" | A ferramenta foi encerrada: feche a aba e abra de novo. |
| Painel com aparência antiga | Recarregue com `Ctrl+Shift+R`. |

### Windows

| Sintoma | O que fazer |
|---|---|
| O painel não abriu | Rode o `Iniciar.bat` de novo. Se persistir, use o `Iniciar-Console.bat` e veja as mensagens. |
| Aviso de porta 8080 em uso | Outro programa usa a porta: feche-o e tente de novo. |
| Aparece só "KITZO" pequeno | A janela é pequena demais para o nome ampliado. |
| Defender "Indisponível" | Há outro antivírus instalado; ele aparece listado no card. |
| Programas sem winget | Instale ou atualize o "Instalador de Aplicativo" pela Microsoft Store. |
| Temperatura do disco "—" | O disco ou o controlador (USB, RAID) não informa SMART ao Windows. |
| Antivírus bloqueia os scripts | Libere a pasta da ferramenta no antivírus. |

### Linux

| Sintoma | O que fazer |
|---|---|
| `Permissão negada` ao rodar `./iniciar.sh` | Use `bash iniciar.sh`. |
| Sem animação | Instale o Node.js (ex.: `sudo apt install nodejs`). |
| "Nenhuma porta livre" | Feche outros servidores nas portas 8080 a 8089. |
| O navegador não abriu | Copie o endereço mostrado no terminal. |
| Personalização vazia | Use um ambiente baseado no GNOME e rode sem `sudo`. |
| Outro erro | Veja `logs/linux_<data>.log` e o console do navegador (`F12`). |
