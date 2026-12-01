# abertura.ps1 - nome KITZO em azul escuro, no tamanho da janela, com um brilho passando.
# Qualquer tecla pula. (arquivo sem acentos de proposito)
$ErrorActionPreference = 'Stop'

$fonte = @(
    @('#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'),  # K
    @('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'),  # I
    @('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'),  # T
    @('#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'),  # Z
    @('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.')   # O
)
# niveis: 0 = azul escuro ... 3 = centro do brilho
$tons = @('16;40;140', '35;80;200', '90;150;245', '225;240;255')
$simples = @('DarkBlue', 'Blue', 'Cyan', 'White')   # consoles antigos

try {
    # Escala conforme o tamanho da janela (29 x 7 e o tamanho base do nome)
    $janelaL = [Console]::WindowWidth
    $janelaA = [Console]::WindowHeight
    $sx = [int][Math]::Floor(($janelaL - 4) / 29.0)
    if ($sx -lt 1 -or $janelaA -lt 9) { Write-Host 'KITZO' -ForegroundColor DarkBlue; Start-Sleep -Seconds 1; exit 0 }
    $sy = [int][Math]::Max(1.0, [Math]::Min([Math]::Floor(($janelaA - 4) / 7.0), [Math]::Ceiling($sx / 2.0)))
    $sx = [int][Math]::Min($sx, $sy * 2)

    $desenho = @(foreach ($y in 0..6) {
        $linha = (@(foreach ($letra in $fonte) { $letra[$y] }) -join '.')
        $larga = -join ($linha.ToCharArray() | ForEach-Object {
            if ($_ -eq '#') { [string]::new([char]0x2588, $sx) } else { ' ' * $sx }
        })
        foreach ($k in 1..$sy) { $larga }
    })
    $largura = $desenho[0].Length
    $altura = $desenho.Count
    $margem = ' ' * [int][Math]::Max(0.0, [Math]::Floor(($janelaL - $largura) / 2.0))
    $topo = [int][Math]::Max(0.0, [Math]::Floor(($janelaA - $altura) / 2.0) - 1)

    $cores24 = [bool]$Host.UI.SupportsVirtualTerminal
    $e = [string][char]27
    $faixa = [Math]::Max(3, $sx * 2)   # largura do brilho

    function Desenhar([double]$centro) {
        [Console]::SetCursorPosition(0, $topo)
        for ($r = 0; $r -lt $altura; $r++) {
            $texto = $desenho[$r]
            $sb = New-Object Text.StringBuilder
            [void]$sb.Append($margem)
            $inicio = 0
            while ($inicio -lt $largura) {
                # junta os caracteres vizinhos que tem a mesma cor
                $nivel = -1
                $fim = $inicio
                while ($fim -lt $largura) {
                    $d = [Math]::Abs($fim + ($r * 2) - $centro)   # brilho inclinado
                    $n = 0
                    if ($d -le $faixa / 3) { $n = 3 } elseif ($d -le $faixa * 2 / 3) { $n = 2 } elseif ($d -le $faixa) { $n = 1 }
                    if ($nivel -lt 0) { $nivel = $n } elseif ($n -ne $nivel) { break }
                    $fim++
                }
                $trecho = $texto.Substring($inicio, $fim - $inicio)
                if ($cores24) {
                    [void]$sb.Append("$e[38;2;$($tons[$nivel])m$trecho")
                } else {
                    if ($sb.Length) { Write-Host $sb.ToString() -NoNewline; [void]$sb.Clear() }
                    Write-Host $trecho -NoNewline -ForegroundColor $simples[$nivel]
                }
                $inicio = $fim
            }
            if ($cores24) { [void]$sb.Append("$e[0m") }
            [Console]::WriteLine($sb.ToString())
        }
    }

    Clear-Host
    [Console]::CursorVisible = $false

    $de = -$faixa
    $ate = $largura + ($altura * 2) + $faixa
    $passadas = 2
    $duracao = 1400.0   # milissegundos por passada
    $pular = $false
    for ($p = 0; $p -lt $passadas -and -not $pular; $p++) {
        $relogio = [Diagnostics.Stopwatch]::StartNew()
        do {
            $parte = [Math]::Min(1.0, $relogio.ElapsedMilliseconds / $duracao)
            Desenhar ($de + ($ate - $de) * $parte)
            try { if ([Console]::KeyAvailable) { [void][Console]::ReadKey($true); $pular = $true } } catch { }
            Start-Sleep -Milliseconds 15
        } while ($parte -lt 1 -and -not $pular)
    }
    Desenhar (-10 * $faixa)   # quadro final, sem brilho
    Start-Sleep -Milliseconds 600
}
catch {
    # A abertura nunca pode impedir a ferramenta de iniciar
    Write-Host 'KITZO' -ForegroundColor DarkBlue
}
finally {
    try { [Console]::CursorVisible = $true; Write-Host '' } catch { }
}
exit 0
