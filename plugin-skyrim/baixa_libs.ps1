# baixa as bibliotecas nas versoes testadas (precisa do Git)
$v="$PSScriptRoot\vendor"; New-Item -ItemType Directory -Force $v | Out-Null
$L=@(
 @('CommonLibSSE-NG','https://github.com/alandtse/CommonLibSSE-NG.git','94faaed0c60eddd8347767f2d4d29a97c93bde8c'),
 @('DirectXTK','https://github.com/microsoft/DirectXTK.git','5a8f5d01cc1328e6451b588617c9985fa5a2a8ab'),
 @('minhook','https://github.com/TsudaKageyu/minhook.git','c3fcafdc10146beb5919319d0683e44e3c30d537'),
 @('spdlog','https://github.com/gabime/spdlog.git','27cb4c76708608465c413f6d0e6b8d99a4d84302'),
 @('rapidcsv','https://github.com/d99kris/rapidcsv.git','a98b85e663114b8fdc9c0dc03abf22c296f38241'))
foreach($x in $L){$d="$v\$($x[0])"; if(Test-Path "$d\.git"){"ja existe $($x[0])";continue}
 git init -q $d; git -C $d remote add origin $x[1]; git -C $d fetch -q --depth 1 origin $x[2]; git -C $d checkout -q FETCH_HEAD
 if($LASTEXITCODE){"FALHOU $($x[0])";exit 1}; git -C $d submodule update --init --depth 1 -q; "ok $($x[0])"}
