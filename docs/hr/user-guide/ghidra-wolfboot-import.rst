Konfiguracija uvoza wolfBoot i analiza blinky aplikacije
========================================================

Ovaj vodič koristite s Ghidrom 12.2 nakon instalacije proširenja prema
:doc:`ghidra-wolfboot`. Prateća konfiguracijska datoteka je opcionalna; u
Ghidri 12.1.x zadržan je ručni uvoz. Proširenje ne ovisi o hardveru
Hazard3-Doom ni o izgradnji blinky aplikacije za svoje testove.

Prateća konfiguracijska datoteka
--------------------------------

Za lokalni firmware ``firmware.bin`` stvorite
``firmware.bin.ghidra-wolfboot.properties`` u istom direktoriju. Koristite
doslovne zapise ključ=vrijednost, jedan po retku, i komentare koji počinju
znakom ``#``. Slijedi konfiguracija verzioniranog AES-256 regresijskog uzorka s
izričitim zadanim oznakama u ``ghidra/wolfBoot/src/test/fixtures``. Prva tri
svojstva postavljaju početni dijalog Import, a ostala Options. Sva se mogu
ručno promijeniti.

.. code-block:: ini

   format=encrypted
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x10000
   entryAddress=0x10000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   encryptionAlgorithm=aes256
   trustedPublicKeyFile=riscv32-signed-public.bin
   symmetricKeyFile=aes256-test-key.bin
   # exportDecryptedImage=riscv32-aes256-decrypted.bin

Valjani profil šifrirane slike odabire **wolfBoot Encrypted Firmware Image
(configured)** i zadani jezik/prevoditelj. Bez primjenjivog profila Raw Binary
ostaje uobičajen izbor za šifrirane podatke; ručno odaberite **wolfBoot
Encrypted Firmware Image**. Nešifrirana slika s oznakom WOLF koristi **wolfBoot
Firmware Image**. Nevaljana ili nepoznata svojstva, proturječne adrese i
nepodržani odabiri prijavljuju se; ne zaključujte arhitekturu iz šifriranih
podataka. Pregledajte opcije pri promjeni jezika ili učitavača.

Zaglavlje je za ove uzorke 256 bajtova, ne za svaku sliku. Za uobičajeni XIP
firmware ``bootPartitionAddress`` i izričita veličina zaglavlja daju adresu
korisnih podataka. Za izvršavanje iz RAM-a koristite ``payloadAddress``. Ulazna
adresa može biti različita od baze. Stvarne adrese provjerite u izvornom ELF-u,
skripti povezivača i konfiguraciji izgradnje; automatsko izdvajanje iz ELF-a/C
zaglavlja nije implementirano.

Putovi u pratećoj datoteci relativni su njezinu direktoriju, s kosim crtama,
bez apsolutnih putova ili Windows oznaka pogona. Browse prikazuje razriješene
izvorne putove i puni put u opisu pri prelasku mišem. Provjerite neovisno
pouzdani javni ključ i datoteku simetričnog ključa/IV-a. Ghidra koristi zadane
putove bez posebne potvrde. Izvoz je opcionalan i ne prepisuje postojeću
datoteku; za analizu ostavite polje prazno. Nepouzdana prateća datoteka nije
sidro povjerenja i može zatražiti izvoz nešifriranih podataka. Ne uvozite bez
nadzora s nepregledanim konfiguracijama. Zaštitite ključeve, dešifrirani
firmware i projekte.

Izričiti odabiri u GUI-ju ili CLI argumenti imaju prednost pred pratećom
datotekom, zatim pred zapamćenim postavkama i općim zadanim vrijednostima.
**Remember non-secret settings for this image** nakon uspješnog uvoza sprema
format, jezik/prevoditelj, mapiranje, zaglavlje, algoritam i opcije oznaka za
tu sliku i odabir. Poništite okvir i uspješno dovršite uvoz da biste uklonili
zapamćeni profil. Ključevi, putovi ključeva i odredišta izvoza ne pamte se.
Prateća datoteka vrijedi dok je ne promijenite ili uklonite.

Za šifrirani uvoz zadano zaglavlje je 256 (provjerite veličinu), a ``auto``
filtrira registar algoritama prema duljini sirovog ključa/IV-a: AES-128-CTR 32
bajta, ChaCha20 44 bajta, AES-256-CTR 48 bajtova. Jedan kandidat dopušta
pokušaj; nula ili više kandidata zahtijeva ispravak ili izričit odabir.
Dešifriranje, duljina/popuna, sažetak i zatraženi potpis i dalje se
provjeravaju. Veličina nije dokaz identiteta algoritma.

Oznake procesora i memorija
---------------------------

**Apply Processor Defined Labels** stvara opcionalne nazive iz specifikacije odabranog procesora. **Anchor Processor Defined Labels** zadržava oznake na apsolutnim adresama pri premještanju memorije. Opće zadane vrijednosti su false i true; obavezne oznake mogu se i dalje pojaviti. U RISC-V-u blok ``csr`` predstavlja kontrolne i statusne registre, obično 16.384 bajta, a ne firmware. Nepoznate vrijednosti ``??`` nisu pogreška dešifriranja. Options ostaje u jednom stupcu. Sažetak uvoza bilježi stvarne odabire oznaka. Novi program može imati nula instrukcija i funkcija prije analize; otvorite ga u CodeBrowseru i prihvatite analizu.

Headless i samostalni uvoz
--------------------------

Iz ``ghidra/wolfBoot`` odaberite izvornu instalaciju Ghidre 12.2 i JDK 25
(postavite ``GHIDRA_INSTALL_DIR`` za ove izravne naredbe). Potpuna pouzdana
prateća datoteka daje sve opcije, uključujući ključeve. Ghidra ne zahtijeva
dodatni argument potvrde.

**Windows PowerShell**

.. code-block:: powershell

   New-Item -ItemType Directory -Force build/headless | Out-Null
   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-profile `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   mkdir -p build/headless
   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-profile \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -noanalysis -deleteProject

Za kombinirani uvoz dodajte ``-loader-publicKey`` i ``-loader-decryptKey`` s
izričitim putovima ili promijenite algoritam s ``-loader-decryptMode auto``.

**Windows PowerShell**

.. code-block:: powershell

   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-hybrid `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-hybrid \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
       -noanalysis -deleteProject

Za potpuno izričit uvoz kopirajte sliku na novu lokaciju bez prateće datoteke.
Sljedeće naredbe zadaju mapiranje, format, algoritam i ključeve; pri
ponavljanju koristite novi naziv projekta i odredište.

**Windows PowerShell**

.. code-block:: powershell

   New-Item -ItemType Directory -Force build/headless | Out-Null
   Copy-Item src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-explicit `
       -import build/headless/manual-aes256.bin `
       -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc `
       -loader-headerSize 256 -loader-payloadAddress 0x10000 `
       -loader-entryAddress 0x10000 -loader-executable true `
       -loader-decryptMode aes256 `
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   mkdir -p build/headless
   cp src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-explicit \
       -import build/headless/manual-aes256.bin \
       -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc \
       -loader-headerSize 256 -loader-payloadAddress 0x10000 \
       -loader-entryAddress 0x10000 -loader-executable true \
       -loader-decryptMode aes256 \
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
       -noanalysis -deleteProject

Samostalni alat ne čita automatski susjedne profile. Koristite
``--ghidra-config FILE`` i za uporabu njegovih putova ``--use-profile-paths``.
Izričiti argumenti imaju prednost. Alat provjerava metapodatke mapiranja, ali
ne mapira memoriju Ghidre. Za dešifriranje zahtijeva novo odredište
nešifriranog sadržaja. Ta zasebna CLI potvrda nije opcija Ghidra učitavača.

Pri svakom pokretanju koristite novi naziv izlazne datoteke:

**Windows PowerShell**

.. code-block:: powershell

   .\tools\test-parser.ps1
   New-Item -ItemType Directory -Force build/fixtures | Out-Null
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin `
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties `
       --use-profile-paths `
       --decrypted-image build/fixtures/profile-decrypted.bin

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   bash tools/test-parser.sh
   mkdir -p build/fixtures
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-aes256-encrypted.bin \
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties \
       --use-profile-paths \
       --decrypted-image build/fixtures/profile-decrypted.bin

Neovisni regresijski uzorak prevedenog firmwarea
------------------------------------------------

Datoteke u ``ghidra/wolfBoot/src/test/fixtures/compiled-riscv`` fiksni su
regresijski ulazi, ne druga obrazovna aplikacija. Zadržite izvor, generator,
referentne binarne datoteke, javni i simetrični testni ključ te prateću
datoteku u repozitoriju. Prefiks telemetry opisuje generiranje uzoraka i
izračun kontrolnog zbroja, bez stvarnog prijenosa. RV32IM korisni podaci od 408
bajtova neovisno su potpisani i šifrirani OpenSSL-om (664 bajta potpisane
slike, 672 bajta šifrirane slike). Za testiranje nije potreban prevoditelj.
Proširenje se može izgraditi bez primjera Hazard3. Uvezite
``telemetry-aes256-encrypted.bin`` i prihvatite analizu; očekivani rasponi
sažetka su [0x0, 0x54) i [0x100, 0x298). Potpis mora biti VERIFIED s
referentnim ključem. Prateća datoteka odabire apply=true i anchor=false.
Izvorni uzorci od osam bajtova ostaju korisni za precizne negativne testove.

Vježba: analiza postojećeg potpisanog Hazard3 blinky firmwarea
--------------------------------------------------------------

Slijedite :doc:`../walkthroughs/wolfboot-blinky` do koraka potpisivanja kako
biste stvorili ``examples/wolfboot/keys/trusted/blinky_v1_signed.bin`` i
odgovarajući ``keystore.der``. Koristite postojeću aplikaciju blinky, bez
kopiranja izvora. Primjer koristi 158 bajtova korisnih podataka i zaglavlje od 256
bajtova. Skripta ``examples/wolfboot/blinky/link.ld`` postavlja ulaz i bazu na
0x20400000, a vrh stoga na 0x20410000. Provjerite stvarne adrese pri drugačijoj
izgradnji. Ne uvozite cijeli staging međuspremnik ni privatni ključ.

Proširenje već ima ``tools/extract-keystore-public-key.py``. Provjerava
uobičajeni little-endian javni Ed25519 keystore s jednim zapisom, očekivani
SHA-256 otisak i stvara novu sirovu datoteku javnog ključa od 32 bajta.
Pokrenite iz korijena repozitorija. Naredbe računaju očekivani otisak iz
lokalno generiranog pouzdanog javnog keystorea, a ne manifesta. Koristite
postupak samo ako je keystore neovisno pouzdan. Novi ključevi imaju različite
otiske. Ne koristite postojeću izlaznu datoteku; ako je ključ već izdvojen,
provjerite njegov otisak.
**Windows PowerShell**

.. code-block:: powershell

   $store = 'examples/wolfboot/keys/trusted/keystore.der'
   $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path $store).Path)
   if ($bytes.Length -ne 48) { throw 'Unexpected keystore size' }
   $sha = [System.Security.Cryptography.SHA256]::Create()
   try {
       $expected = [BitConverter]::ToString($sha.ComputeHash([byte[]]($bytes[16..47]))).Replace('-', '').ToLowerInvariant()
   } finally { $sha.Dispose() }
   python .\ghidra\wolfBoot\tools\extract-keystore-public-key.py `
       $store examples/wolfboot/keys/trusted/blinky-public.bin `
       --expected-sha256 $expected

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   store=examples/wolfboot/keys/trusted/keystore.der
   expected=$(python3 -c 'import hashlib,sys; from pathlib import Path; b=Path(sys.argv[1]).read_bytes(); assert len(b)==48; print(hashlib.sha256(b[16:48]).hexdigest())' "$store")
   python3 ghidra/wolfBoot/tools/extract-keystore-public-key.py \
       "$store" examples/wolfboot/keys/trusted/blinky-public.bin \
       --expected-sha256 "$expected"

U ``examples/wolfboot/keys/trusted`` spremite sljedeće pod točnim nazivom
``blinky_v1_signed.bin.ghidra-wolfboot.properties`` (bez nastavka .txt).
Generirani javni ključ mora biti pokraj nje. Ne dodajte lokalni direktorij
ključeva, privatne ključeve ni generirane slike u Git.

.. code-block:: ini

   format=plaintext
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x20400000
   entryAddress=0x20400000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   trustedPublicKeyFile=blinky-public.bin

Uvezite potpisanu sliku u Ghidru 12.2. Potvrdite format **wolfBoot Firmware
Image**, jezik ``RISCV:LE:32:default:gcc`` te adrese i javni ključ u Options.
Koristite novi naziv programa, uvezite i pregledajte Additional Information.
Očekivani rezultat:

.. code-block:: text

   wolfBoot: header 256 bytes; payload 158 bytes.
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

Za korisne podatke od 158 bajtova raspon izvršavanja je 0x20400000-0x2040009D.
Manifest ima vlastiti adresni prostor; ukupna memorija uključuje CSR blok.
Bez javnog ključa, ``Authenticity: NOT CHECKED`` i ``Signature detail: No public key selected``
znače da provjera potpisa nije izvršena, a ne da je neuspjela. Ako su korisni
podaci mapirani na 0x10000 umjesto povezane adrese, ispravite opcije i ponovno
uvezite izvornu datoteku. U CodeBrowseru prihvatite analizu, otvorite
``wolfboot_payload`` i pregledajte pokretanje na
0x20400000, aplikaciju na 0x20400048, GPIO na 0x40008000 i timer na 0x40000008.
Usporedite s ``blinky/start.S`` i ``blinky/hazard3.c``. Upozorenje o stogu i
rezervna beskonačna petlja očekivani su; ne dokazuju izvršavanje na pločici.

Opcionalna negativna provjera: uvezite potpisanu sliku iz ``keys/wrong`` s
pouzdanim javnim ključem; očekujte KEY_MISMATCH za nešifrirani forenzički uvoz.
Koristite ispravno mapiranje; ne zamijenite sliku s pogrešnim ključem za
pouzdanu.

Nakon analize otvorite :doc:`ghidra-wolfboot-inspector` za pregled stvarnog
Blinky manifesta, zabilježene provjere i mapiranja bez ponovnog uvoza.
