# ordem.ps1 "sente a; materia b"  [-Limite segundos]   manda ordens ao plugin e mostra a resposta
param([Parameter(Mandatory)][string]$Ordens,[int]$Limite=120)
$p=if($env:PERCEPCAO){$env:PERCEPCAO}else{'C:\Percepcao'}; if(-not (Test-Path $p)){"a pasta $p nao existe: abra o jogo com o plugin uma vez";exit 1}
$r="$p\resposta.txt"; Remove-Item $r -EA 0; [IO.File]::WriteAllText("$p\ordens.tmp",$Ordens); Move-Item "$p\ordens.tmp" "$p\ordens.txt" -Force
$t=Get-Date; while(((Get-Date)-$t).TotalSeconds -lt $Limite){Start-Sleep -Milliseconds 300; if((Test-Path $r) -and ((Get-Content $r -Tail 1 -EA 0) -match 'FIM$')){Get-Content $r;exit 0}}
'sem resposta: o jogo esta aberto, com o personagem carregado?'; Get-Content $r -EA 0; exit 1
