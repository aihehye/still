$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$sdk="$env:LOCALAPPDATA\Android\Sdk"
$bin="$sdk\build-tools\36.0.0"
$api="$sdk\platforms\android-35\android.jar"
function Invoke-BuildStep($exe,[string[]]$arguments) {
 & $exe @arguments
 if($LASTEXITCODE -ne 0){throw "$exe failed"}
}
New-Item -ItemType Directory -Force build | Out-Null
Invoke-BuildStep "$bin\aapt2.exe" @('link','-I',$api,'--manifest','AndroidManifest.xml','-o','build/raw.apk')
Invoke-BuildStep javac @('-encoding','UTF-8','--release','11','-classpath',$api,'-d','build','Home.java','Glass.java','Optics.java')
Invoke-BuildStep jar @('cf','build/code.jar','-C','build','in')
Invoke-BuildStep "$bin\d8.bat" @('--lib',$api,'--min-api','33','--output','build','build/code.jar')
Push-Location build
try {Invoke-BuildStep "$bin\aapt.exe" @('add','raw.apk','classes.dex')} finally {Pop-Location}
Invoke-BuildStep "$bin\zipalign.exe" @('-f','4','build/raw.apk','build/aligned.apk')
Invoke-BuildStep "$bin\apksigner.bat" @('sign','--ks',"$HOME\.android\debug.keystore",'--ks-pass','pass:android','--out','ClearHome.apk','build/aligned.apk')
Invoke-BuildStep "$bin\apksigner.bat" @('verify','ClearHome.apk')
