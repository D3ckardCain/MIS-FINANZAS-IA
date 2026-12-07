# Entorno local de Tesseract en Windows

Procedimiento validado en la rama `codex-crypto-deposits-withdrawals`, el 2 de diciembre de 2026. No instala Python ni Tesseract en el sistema. Los binarios, compilador, cachés y modelos viven bajo `.venv` (ignorado por Git); preparar el entorno necesita Internet, el OCR ya instalado funciona localmente y offline.

## Versiones verificadas

| Componente | Versión/identificador |
| --- | --- |
| Python del proyecto | Python del venv; no se fija ni modifica Python global |
| Pillow / zona horaria Windows | Pillow 13.0.0 / tzdata 2026.6 |
| Tesseract | 5.5.5, código fuente en commit `4292f6890aa86ef64eba32090358f40f69dd6d28` |
| Leptonica | 1.87.0 (`mingw-w64-x86_64-leptonica` 1.87.0-2) |
| MSYS2 | instalador oficial 2026-11-20; SHA-256 `8B715FA9E2A667F5C21B34A02D75185EEAD325370B9A7E5851CF56AE09160370` |
| GCC / make | GCC 16.2.0-7 / make 4.4.1-3 |
| Otros paquetes comprobados | Cairo 1.18.6-2, curl 8.23.0-3, ICU 78.3-4, libarchive 3.8.11-3, Pango 1.58.2-1, pkgconf 3.0.11-2, zlib 1.4-2 |
| Paquetes Python | Python 3.11.9 del venv, pip 24.0, Pillow 13.0.0, pypdf 6.10.0, tzdata 2026.6 |
| Modelos | `tessdata_fast` commit `87416418657359cb625c412a48b6e1d6d41c29bd`, `eng` y `spa` |

La publicación oficial de Tesseract 5.5.5 muestra el tag firmado y verificado por GitHub (clave `E08C21D5677450AD`) y apunta al commit indicado. El equipo de esta validación no tenía esa clave GPG importada localmente, por lo que no se afirma una segunda verificación local del tag. MSYS2 se verificó con SHA-256, firma Authenticode y firma GPG; la huella primaria GPG debe coincidir con `0EBF 782C 5D53 F7E5 FB02 A667 46BD 761F 7A49 B0EC`. Mantén `SigLevel = Required` en pacman.

Para verificar el tag fuente en otra máquina, importa la clave `E08C21D5677450AD`, comprueba que GitHub muestra la publicación 5.5.5 como `Verified` por Stefan Weil, y ejecuta `git verify-tag 5.5.5`; detén la preparación si el firmante o commit no coinciden. La página oficial es [Tesseract 5.5.5](https://github.com/tesseract-ocr/tesseract/releases/tag/5.5.5).

## Preparar un venv y las descargas

Desde la raíz del repositorio en PowerShell:

```powershell
$repo = (Get-Location).Path
$build = Join-Path $repo '.venv\build'
$downloads = Join-Path $build 'downloads'
New-Item -ItemType Directory -Force $downloads | Out-Null
python -m venv .venv
```

Exporta al PEM local las raíces confiables del almacén Windows (solo certificados públicos; nunca claves privadas) y úsalo antes de pip/curl si el entorno no confía automáticamente en el proxy TLS:

```powershell
$caBundle = Join-Path $repo '.venv\windows-root-ca.pem'
$stores = @(
  [System.Security.Cryptography.X509Certificates.X509Store]::new('Root','CurrentUser'),
  [System.Security.Cryptography.X509Certificates.X509Store]::new('Root','LocalMachine')
)
$pem = [System.Collections.Generic.List[string]]::new()
foreach ($store in $stores) {
  $store.Open([System.Security.Cryptography.X509Certificates.OpenFlags]::ReadOnly)
  try {
    foreach ($certificate in $store.Certificates) {
      $pem.Add('-----BEGIN CERTIFICATE-----')
      $pem.Add([Convert]::ToBase64String($certificate.RawData,[Base64FormattingOptions]::InsertLineBreaks))
      $pem.Add('-----END CERTIFICATE-----')
    }
  } finally { $store.Close() }
}
[IO.File]::WriteAllText($caBundle,($pem -join [Environment]::NewLine),[Text.UTF8Encoding]::new($false))
$env:PIP_CERT = $caBundle
$env:SSL_CERT_FILE = $caBundle
$env:CURL_CA_BUNDLE = $caBundle
.\.venv\Scripts\python.exe -m pip install -r requirements-pdf.txt -r requirements-image.txt
```

No desactives TLS ni uses `trusted-host`. Si la CA raíz no aparece en el almacén confiable, detén la conexión y solicita el certificado correcto; no agregues uno por aceptar una advertencia.

Descarga únicamente desde las publicaciones oficiales y comprueba los valores antes de instalar:

```powershell
$installer = Join-Path $downloads 'msys2-x86_64-20261120.exe'
$url = 'https://github.com/msys2/msys2-installer/releases/download/2026-11-20/msys2-x86_64-20261120.exe'
Invoke-WebRequest $url -OutFile $installer
Invoke-WebRequest ($url + '.sig') -OutFile ($installer + '.sig')
Get-FileHash $installer -Algorithm SHA256
(Get-AuthenticodeSignature $installer).Status
```

El hash debe coincidir con la tabla y Authenticode debe mostrar `Valid`. La distribución publica firma GPG como archivo `.sig`; verifícala con la guía oficial de [instalación/verificación de MSYS2](https://www.msys2.org/docs/installer/). Descarga/importa la clave en un `GNUPGHOME` dentro de `.venv\build`, verifica su huella primaria exacta y ejecuta `gpg --verify <installer>.sig <installer>`. No uses la confianza del keyserver como sustituto de comprobar la huella publicada por MSYS2.

Ejemplo de comprobación aislada, usando GnuPG disponible localmente:

```powershell
$env:GNUPGHOME = Join-Path $build 'gnupg-msys2'
New-Item -ItemType Directory -Force $env:GNUPGHOME | Out-Null
gpg --keyserver keyserver.ubuntu.com --recv-keys '0EBF782C5D53F7E5FB02A66746BD761F7A49B0EC'
gpg --fingerprint '0EBF782C5D53F7E5FB02A66746BD761F7A49B0EC'
gpg --verify ($installer + '.sig') $installer
```

Instala la herramienta solo bajo el repositorio:

```powershell
$msys = (Join-Path $build 'msys64').Replace('\', '/')
& $installer in --confirm-command --accept-messages --root $msys
```

## Compilar Tesseract

En la instalación de esta rama se configuró su descargador `/usr/bin/curl` con `SSL_CERT_FILE` apuntando al PEM de raíces confiables del sistema, porque la CA no estaba disponible para libcurl de pacman. Es un ajuste solo para la copia dentro de `.venv`; no cambies `SigLevel`:

```powershell
$pacmanConf = Join-Path $msys 'etc\pacman.conf'
$pacmanText = [IO.File]::ReadAllText($pacmanConf)
$pacmanText = [regex]::Replace($pacmanText,'(?m)^#XferCommand = /usr/bin/wget.*$', 'XferCommand = /usr/bin/curl --fail --location --output %o %u')
[IO.File]::WriteAllText($pacmanConf,$pacmanText,[Text.UTF8Encoding]::new($false))
```

Actualiza MSYS2 hasta que `pacman -Syu` termine sin actualizaciones pendientes; si pacman solicita cerrar el shell para actualizarse, ciérralo, vuelve a abrir MINGW64 y repite la actualización. La comprobación TLS y la validación obligatoria de firmas de paquetes permanecen activas.

Desde PowerShell, abre el shell MINGW64 con la CA confiable de esta sesión y prepara los paquetes requeridos por el flujo oficial de compilación MSYS2 de Tesseract:

```powershell
$env:SSL_CERT_FILE = Join-Path $repo '.venv\windows-root-ca.pem'
$bash = Join-Path $build 'msys64\usr\bin\bash.exe'
& $bash -lc 'export MSYSTEM=MINGW64; pacman -S --needed --noconfirm autoconf automake automake-wrapper git libtool make mingw-w64-x86_64-git-lfs mingw-w64-x86_64-gcc mingw-w64-x86_64-cairo mingw-w64-x86_64-curl mingw-w64-x86_64-gcc-libs mingw-w64-x86_64-icu mingw-w64-x86_64-leptonica mingw-w64-x86_64-libarchive mingw-w64-x86_64-pango mingw-w64-x86_64-pkg-config mingw-w64-x86_64-zlib'
```

Obtén el código y modelos oficiales en los commits indicados; los modelos usan Git LFS. Sustituye `<raiz-msys>` por la ruta MSYS2 del venv, por ejemplo `/c/Users/usuario/source/repos/MIS-FINANZAS-IA/.venv/build/msys64`:

```sh
git clone https://github.com/tesseract-ocr/tesseract.git tesseract-source
cd tesseract-source
git checkout 5.5.5
git checkout 4292f6890aa86ef64eba32090358f40f69dd6d28
gpg --recv-keys E08C21D5677450AD
git verify-tag 5.5.5
git submodule update --init --recursive
./autogen.sh
./configure --prefix=/c/Users/usuario/source/repos/MIS-FINANZAS-IA/.venv/tesseract --disable-shared --disable-openmp --disable-doc CXX=x86_64-w64-mingw32-g++ CXXFLAGS='-O2'
make -j4
make install
cd ..
git clone https://github.com/tesseract-ocr/tessdata_fast.git tessdata-fast
cd tessdata-fast
git checkout 87416418657359cb625c412a48b6e1d6d41c29bd
git lfs pull --include='eng.traineddata,spa.traineddata'
```

Ejecuta esos comandos desde `/c/Users/usuario/source/repos/MIS-FINANZAS-IA/.venv/build` dentro del shell MINGW64. Ajusta únicamente el prefijo de instalación para que apunte a `<raíz-del-repo>/.venv/tesseract`; prefiere rutas cortas ASCII sin espacios, como recomienda MSYS2. Copia los modelos `eng.traineddata` y `spa.traineddata` a `.venv/tesseract/share/tessdata`.

Las huellas SHA-256 esperadas de los modelos son:

| Modelo | SHA-256 |
| --- | --- |
| `eng.traineddata` | `7D4322BD2A7749724879683FC3912CB542F19906C83BCC1A52132556427170B2` |
| `spa.traineddata` | `6F2E04D02774A18F01BED44B1111F2CD7F3BA7AC9DC4373CD3F898A40EA6B464` |

## Verificar y ejecutar

```powershell
$env:PATH = (Join-Path $repo '.venv\tesseract\bin') + ';' + (Join-Path $build 'msys64\mingw64\bin') + ';' + $env:PATH
$env:TESSDATA_PREFIX = Join-Path $repo '.venv\tesseract\share\tessdata'
.\.venv\tesseract\bin\tesseract.exe --version
.\.venv\tesseract\bin\tesseract.exe --list-langs
.\.venv\Scripts\python.exe -m unittest discover -v
```

Se espera Tesseract 5.5.5, Leptonica 1.87.0 y los idiomas `eng`/`spa`. `iniciar.bat` pone esas rutas solo en el proceso local cuando encuentra el ejecutable. No copies `.venv`, instaladores, certificados, binarios ni datos de usuario al repositorio. Si una huella o firma no coincide, detén la instalación y deja OCR pendiente.

## Validación de Plata Crédito en Windows — 2026-12-06

En el worktree de validación se usó Python 3.11.9, pip 24.0, pypdf 6.10.0, Pillow 13.0.0 y tzdata 2026.6 en un venv temporal; Tesseract 5.4.0.20240606 con Leptonica 1.84.1. El binario Tesseract ya estaba instalado. El venv se creó bajo `$env:TEMP` porque Windows denegó escritura en `.venv`; no se cambió Python global ni permisos.

Pip 24.0 validó TLS mediante el almacén de raíces de Windows con `--use-feature=truststore`. No uses `--trusted-host`, `--cert` improvisados ni opciones que omitan la verificación. La fecha del equipo era correcta.

Para reproducir las dependencias y modelos en una carpeta temporal, desde la raíz del repositorio:

```powershell
$venv = Join-Path $env:TEMP 'mis-finanzas-plata-credit-venv'
python -m venv $venv
$py = Join-Path $venv 'Scripts\python.exe'
& $py -m pip install --use-feature=truststore -r requirements-pdf.txt -r requirements-image.txt
$data = Join-Path $env:TEMP 'MIS-FINANZAS-IA-tessdata'
New-Item -ItemType Directory -Force $data | Out-Null
$systemData = Join-Path $env:ProgramFiles 'Tesseract-OCR\tessdata'
Copy-Item (Join-Path $systemData 'eng.traineddata') $data -Force
Copy-Item (Join-Path $systemData 'osd.traineddata') $data -Force
Copy-Item (Join-Path $systemData 'configs') (Join-Path $data 'configs') -Recurse -Force
Copy-Item (Join-Path $systemData 'tessconfigs') (Join-Path $data 'tessconfigs') -Recurse -Force
$model = Join-Path $data 'spa.traineddata'
$url = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/spa.traineddata'
Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $model
$env:MODEL_PATH = $model
& $py -c "import hashlib,os,pathlib; b=pathlib.Path(os.environ['MODEL_PATH']).read_bytes(); sha=hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest(); print(sha); assert sha=='72e901f13ca52cfe34cf239a368b9ed3c0ddaf26'"
$env:TESSDATA_PREFIX = $data
$env:PATH = (Join-Path $env:ProgramFiles 'Tesseract-OCR') + ';' + $env:PATH
& (Join-Path $env:ProgramFiles 'Tesseract-OCR\tesseract.exe') --version
& (Join-Path $env:ProgramFiles 'Tesseract-OCR\tesseract.exe') --list-langs
```

La descarga está fijada al commit oficial `tessdata_fast` `87416418657359cb625c412a48b6e1d6d41c29bd`; el SHA Git del blob de `spa.traineddata` debe ser `72e901f13ca52cfe34cf239a368b9ed3c0ddaf26`. El directorio temporal debe contener también las carpetas `configs` y `tessconfigs`: Tesseract necesita la configuración `tsv` para entregar las citas estructuradas que consume el lector. La suite usó `eng`, `spa` y `osd`; no necesita Internet después de preparar esos archivos.
