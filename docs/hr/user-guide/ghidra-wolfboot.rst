Analiza wolfBoot firmwarea u Ghidri
===================================

Ghidra proširenje za wolfBoot uvozi samostalne nešifrirane slike wolfBoot
firmwarea, dekodira manifest i odvaja izvorne korisne podatke od zaglavlja.
Održava se u ``ghidra/wolfBoot`` i ne ovisi o proširenju Hazard3H3IMG,
ciljnom hardveru ili Doomu. Za sintetičku vježbu nisu potrebni FPGA,
RISC-V alatni lanac, wolfBoot repozitorij ni potpisni ključ.

Za H3IMG datoteke vidi :doc:`ghidra`. Za potpisivanje i autentificirano
izvršavanje na hardveru vidi :doc:`../walkthroughs/wolfboot-blinky`.

.. important::

   Učitavač automatski provjerava podržane SHA-256 sažetke firmwarea.
   Provjera Ed25519 potpisa zahtijeva i javni ključ koji korisnik izričito
   zada. Podudaranje sažetka samo ne utvrđuje autentičnost. Ni valjan potpis
   ne dokazuje podrijetlo ključa ili dopuštenje pokretanja uređaja. Ovo je
   alat za statičku analizu, a ne implementacija sigurnog pokretanja.

Opseg i preduvjeti
------------------

Proširenje podržava uobičajene samostalne nešifrirane wolfBoot slike,
provjeru SHA-256 sažetka i opcionalnu provjeru Ed25519/SHA-256 potpisa.
SHA-384, SHA3-384 i drugi algoritmi potpisa još se ne provjeravaju.
Uobičajeni paketi ažuriranja šifrirani s ChaCha20 ili AES-CTR mogu se
izričito dešifrirati i provjeriti izravno u Ghidri ručnim odabirom
šifriranog učitavača ili samostalnim alatom prije uvoza nešifrirane slike.
Nepodržan sažetak ili nepodudaranje samo po sebi ne sprječava forenzički
pregled nešifriranih slika. Šifrirani uvoz zahtijeva MATCH i uspješnu
zatraženu provjeru potpisa. Dopuštenja mapiranja ostaju izričito odabrana.

Za samostalne alate koristite JDK 21 ili noviji. Proširenje podržava
Ghidru 12.1.x i 12.2.x; testirane su verzije 12.1.3 i 12.2.
Nisu potrebni fizički cilj, privatni ključ ni izvorna kriptografska
biblioteka. Repozitorij sadrži dva potpisana testna uzorka sa samo javnim
ključevima: jedan iz fiksirane upstream verzije wolfBoot v2.10.0 alata
za potpisivanje, drugi neovisno potpisan OpenSSL-om. Oba sadrže iste
male RISC-V korisne podatke.

Izgradnja i instalacija
-----------------------

Za preuzimanje Ghidre, instalaciju JDK-a, prvo pokretanje i rješavanje
problema vidi :doc:`ghidra`. Dovršite taj postupak prije nastavka.

Odaberite jednu od testiranih kombinacija:

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Izdanje Ghidre
     - JDK (64-bitni)
     - Najmanji Gradle
     - Wrapper
   * - `12.1.3 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.1.3_build>`_
     - 21
     - 8.5
     - 9.1.0
   * - `12.2 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build>`_
     - 25
     - 9.1
     - 9.1.0

Isti izvorni kod može se izgraditi za obje verzije. Gradle odabire točno
jedan prilagodnik opcija učitavača (``src/ghidra12_1/java`` ili
``src/ghidra12_2/java``) prema ciljnoj verziji Ghidre. Ghidra 12.2 promijenila
je API uređivača i argumenata naredbenog retka; prilagodnici odvajaju te
razlike od zajedničkog parsera i kriptografskog koda. Izgradite zaseban
instalacijski ZIP za svaku verziju. Priloženi Gradle Wrapper po potrebi
preuzima Gradle 9.1.0; zasebna instalacija Gradlea nije potrebna.

Odaberite odgovarajući JDK u ljusci za izgradnju, ne samo u Ghidrinom GUI-u.
Primjeri zadano koriste 12.1.3; za 12.2 zamijenite dva retka odabira verzije
komentiranim alternativama. Putove JDK-a i Ghidre zamijenite stvarnim
instalacijskim direktorijima. Promjene okruženja vrijede samo u trenutačnoj
ljusci.

Izvorni kod proširenja i detaljne upute nalaze se u
`ghidra/wolfBoot <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/wolfBoot>`_.
Njegov ``README.md`` povezuje arhitekturu, format slike, regresijske testove
i plan razvoja. Uobičajena Hazard3-Doom izgradnja ne zahtijeva te alate.

**Windows PowerShell**, iz korijena repozitorija Hazard3-Doom:

.. code-block:: powershell

   Set-Location .\ghidra\wolfBoot
   $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
   $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-21.0.12.101-hotspot'
   # Ghidra 12.2:
   # $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.2_PUBLIC'
   # $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
   $env:Path = "$env:JAVA_HOME\bin;$env:Path"
   Test-Path "$env:GHIDRA_INSTALL_DIR\support\buildExtension.gradle"
   java -version
   javac -version
   .\gradlew.bat --version
   .\gradlew.bat --no-daemon clean check buildExtension

**Izvorni Linux Bash**, iz korijena repozitorija Hazard3-Doom:

.. code-block:: bash

   cd ghidra/wolfBoot
   export GHIDRA_INSTALL_DIR=/opt/ghidra_12.1.3_PUBLIC
   export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
   # Ghidra 12.2:
   # export GHIDRA_INSTALL_DIR=/opt/ghidra_12.2_PUBLIC
   # export JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
   export PATH="$JAVA_HOME/bin:$PATH"
   test -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle"
   java -version
   javac -version
   ./gradlew --version
   ./gradlew --no-daemon clean check buildExtension

Po potrebi promijenite put do Ghidra instalacije. PowerShell provjera mora
vratiti ``True``, a Bash provjera mora uspjeti. Izgradnja pokreće regresijske
testove parsera i generira instalacijski ZIP u ``dist/`` unutar direktorija
proširenja. Korisnici WSL-a koji imaju samo izvornu Windows Ghidru trebaju
izvršiti gornju PowerShell izgradnju, a ne usmjeravati Linux headless
pokretač na Windows instalaciju. Samostalni Bash testovi rade u WSL-u bez
Ghidre. Za punu Linux izgradnju u WSL-u instalirajte izvornu Linux Ghidru.

Direktoriji Ghidre i JDK-a moraju postojati; primjeri putova nisu naredbe
za instalaciju. Provjerite ``java -version``, ``javac -version`` te JVM
pokretača i daemona u ispisu verzije Gradle Wrappera. Ako nedostaje skripta
izgradnje, pronađite raspakirani direktorij Ghidre umjesto izmjene izvornog
koda. Gradleova upozorenja o izvornom pristupu uz JDK 25 sama po sebi nisu
pogreške izgradnje.

Primjeri generiranih arhiva (datum određuje izgradnja):

* ``dist/ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip``
* ``dist/ghidra_12.2_PUBLIC_20261202_ghidra-wolfboot.zip``

Ne instalirajte arhivu jedne verzije u drugu. Koristite zaseban Ghidra
projekt za svako izdanje. O ograničenju kompatibilnosti baza podataka
programa vidi :doc:`ghidra`.

Pokrenite Ghidru (``ghidraRun.bat`` u Windowsu, ``ghidraRun`` u Linuxu).
U prozoru projekta odaberite **File > Install Extensions**, kliknite
kontrolu za dodavanje (+), odaberite generirani ZIP, uključite proširenje
i ponovno pokrenite Ghidru. Ne raspakiravajte instalacijski ZIP u izvorni kod.

Deinstalacija, ponovna izgradnja i instalacija
----------------------------------------------

Za uklanjanje instaliranog wolfBoot proširenja bez utjecaja na druga
proširenja ili postojeće Ghidra projekte:

1. Spremite otvorene programe i zatvorite CodeBrowser. U prozoru projekta
   odaberite **Help > Runtime Information > Application Layout** i zapišite
   **Settings Directory** pokrenute Ghidra verzije.
2. Odaberite **File > Install Extensions**, isključite samo
   ``ghidra-wolfboot``, potvrdite, potpuno zatvorite Ghidru i ponovno je pokrenite.
3. Provjerite da proširenje nije instalirano. Neoznačena stavka dostupnog
   ZIP-a ne znači da je instalirana. Pokušajte novi uvoz poznate wolfBoot
   slike i provjerite da **wolfBoot Firmware Image** nije među formatima;
   otkažite uvoz.
4. Za potpuno uklanjanje ponovno zatvorite sve Ghidra procese. Provjerite
   ``Extensions/ghidra-wolfboot`` ispod zabilježenog direktorija postavki i
   ``Ghidra/Extensions/ghidra-wolfboot`` ispod Ghidra instalacije. Ako neki
   postoji, pregledajte i uklonite samo potvrđeni direktorij proširenja.
   Ne brišite druga proširenja, cijeli Extensions direktorij, izvorni kod
   ili spremljene projekte. Po potrebi ponovno pokrenite i provjerite.

Vidi upstream `upute za Ghidra 12.1.3 proširenja
<https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.3_build/GhidraDocs/GettingStarted.md#ghidra-extension-notes>`_.

Za kasnija Windows ažuriranja pokrenite pomoćnu skriptu za ponovnu
izgradnju iz korijena repozitorija Hazard3-Doom:

Prije pokretanja pomoćne skripte za izgradnju ili headless testova
odaberite verziju i JDK kao u prethodnim uputama za izgradnju.

.. code-block:: powershell

   .\ghidra\wolfBoot\tools\rebuild.ps1

Skripta koristi direktorij vlastitog izvornog koda, izvršava čistu Gradle
izgradnju i regresijske testove, generira sintetički uzorak, pregledava ga,
izdvaja i uspoređuje korisne podatke te ispisuje put do ZIP-a i SHA-256.
Ne mijenja instalirana proširenja ni ne pokreće ponovno Ghidru. Ako Windows
blokira pojedinačnu pregledanu skriptu i lokalna pravila dopuštaju, odblokirajte
samo tu skriptu (i test parsera ako treba). Za Linux/WSL koristite ručne
naredbe izgradnje i testnih uzoraka iz ovog vodiča.

Instalirajte novi navedeni ZIP kroz upravitelj proširenja i ponovno pokrenite
Ghidru. Ako je skripta uspjela, uzorak već postoji; nastavite vježbom uvoza
s novim projektom ili nazivom programa. Ne otvarajte stari uvezeni program
kao zamjenu za test novog učitavača. Skripta provjerava izgradnju i samostalni
parser; ispravan uvoz potvrđuje se ponavljanjem vježbe u Ghidri.

Za provjeru instaliranog JAR-a i skripti prema određenoj izgradnji upotrijebite
stvarni naziv arhive iz skripte. Iz ``ghidra/wolfBoot`` u izvornom Windows
PowerShellu:

.. code-block:: powershell

   $archive = 'dist\ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip'
   .\tools\extension-status.ps1 -RequireInstalled -Archive $archive
   .\tools\test-headless.ps1 -ExtensionArchive $archive

Za 12.2 odaberite odgovarajuću arhivu za 12.2.

Zamijenite primjer naziva arhive nazivom trenutne izgradnje. Ako postoji više
arhiva, alat statusa ne može jednoznačno odabrati; izričit naziv izbjegava
upozorenje. Provjera identiteta datoteka nadopunjuje, ali ne zamjenjuje
headless testove uvoza. Ako učitavač nije ponuđen za poznati uzorak,
provjerite instalaciju i ponovno pokrenite Ghidru.

Generiranje sintetičke slike
----------------------------

Izvršite sljedeće naredbe iz ``ghidra/wolfBoot``. Za samostalni parser i
generator testnih uzoraka dovoljan je Java 21.

**Windows PowerShell**:

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures

Ako Windows blokira preuzetu skriptu, prije izvršavanja pregledajte njezin
sadržaj i pravila izvršavanja. Ako pravila dopuštaju, uklonite oznaku
internetske zone samo s te pouzdane skripte naredbom
``Unblock-File .\tools\test-parser.ps1``. Ne isključujte sustavna pravila.

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures

Obje skripte prevode samostalne alate i izvršavaju cijelu regresijsku zbirku.
Očekivani izlaz:

.. code-block:: text

   PASS: 36 regression checks (including 1000 mutations)
   PASS: 11 upstream-signed fixture checks
   PASS: 35 digest verification checks
   PASS: 43 signature verification checks
   PASS: 9 upstream signature interoperability checks
   PASS: 71 encrypted firmware checks

Uzorak sadrži manifest od 256 bajtova i RISC-V korisne podatke od 8 bajtova.
Odgovarajući sirovi sadržaj je ``build/fixtures/synthetic-payload.bin``.
Manifest sadrži zamjenske bajtove sažetka i potpisa, ne valjan potpis.

Uvoz sintetičke slike
---------------------

1. Izradite ili otvorite Ghidra projekt i odaberite **File > Import File**.
2. Odaberite ``build/fixtures/synthetic-wolfboot.bin`` u proširenju.
   Potvrdite format **wolfBoot Firmware Image**.
3. Otvorite odabir jezika. Filtrirajte prema ``RISCV``, a ne cijelom
   identifikatoru odvojenom dvotočkama. Po potrebi isključite
   **Show Only Recommended Language/Compiler Specs**.
4. Odaberite procesor ``RISCV``, varijantu ``default``, veličinu ``32``,
   endian ``little`` i prevoditelj ``gcc``. Interni identifikator jezika
   je ``RISCV:LE:32:default``.
5. Otvorite **Options** i unesite postavke iz tablice za ovaj uzorak.
6. Završite uvoz, otvorite program u CodeBrowseru i pregledajte memorijsku
   mapu. Automatsku analizu možete najprije odbiti radi pregleda rasporeda
   prije disasembliranja.

.. list-table:: Postavke uvoza sintetičkog uzorka
   :header-rows: 1
   :widths: 65 35

   * - Option
     - Vrijednost
   * - Header size (bytes; auto for inspection)
     - ``256``
   * - Payload address (hex)
     - ``0x10000``
   * - Entry address (hex; optional)
     - ``0x10000``
   * - Map raw payload as executable
     - Označeno
   * - Trusted Ed25519 public key file (optional)
     - Ostaviti prazno

Sažetak rezultata uvoza treba prijaviti zaglavlje od 256 bajtova i korisne
podatke od 8 bajtova. U **Additional Information** očekuju se ova stanja:

.. code-block:: text

   Integrity: MISMATCH (SHA-256)
   Authenticity: NOT CHECKED
   Boot authorization: NOT CHECKED

Nepodudaranje je namjerno: uzorak ima pohranjeni sažetak popunjen nulama.
Uvoz ipak mora uspjeti. Prefiks zaglavlja i korisni podaci dobivaju jantarnu
pozadinu. Pohranjeni sažetak i potpis nisu obojeni. Vježba testira učitavač,
a ne potpisivanje ili sigurno pokretanje.

Pregled memorijske mape i korisnih podataka
-------------------------------------------

U CodeBrowseru odaberite **Window > Memory Map**. Očekivani blokovi za
ovaj RISC-V uzorak:

.. list-table:: Memorijska mapa sintetičkog uzorka
   :header-rows: 1
   :widths: 28 18 14 14 14 32

   * - Blok
     - Duljina
     - Čitanje
     - Pisanje
     - Izvršavanje
     - Namjena
   * - ``wolfboot_payload``
     - ``0x8``
     - Da
     - Ne
     - Da
     - Firmware pri ``0x10000``
   * - ``wolfboot_manifest``
     - ``0x100``
     - Da
     - Ne
     - Ne
     - Preklop zaglavlja u prostoru OTHER
   * - ``csr``
     - ``0x4000``
     - Da
     - Da
     - Ne
     - Prostor registara RISC-V procesora

Dodatni neinicijalizirani blok ``csr`` stvara Ghidra definicija RISC-V
jezika. Nije dio izvorne datoteke od 264 bajta.

.. figure:: ../images/Ghidra-wolfBoot-memory-map.png
   :alt: Ghidra memorijska mapa: korisni podaci, CSR i manifest

   Manifest nije izvršiv, a korisni podaci jesu.

U **Program Trees** dvaput kliknite ``wolfboot_manifest`` za pregled
napomena. Manifest se dekodira u little-endian poretku bez obzira na jezik
korisnih podataka. Idite na ``0x10000`` i po potrebi disasemblirajte.
Uzorak sadrži ``13 00 00 00`` (``nop``), zatim ``6f 00 00 00`` (skok na
samog sebe pri ``0x10004``). Dekompilator treba prepoznati beskonačnu
petlju nakon analize.

Proširenje uključuje ``ghidra_scripts/CheckWolfBootImport.java`` i
``ghidra_scripts/CheckWolfBootArchitecture.java``. Headless skripte ih
pokreću nad novim uvozima radi provjere rasporeda memorije, bajtova,
napomena, rezultata provjere, točnih raspona boja i disasembliranja za
odabranu arhitekturu. Vidi automatizirane testove u nastavku.

Provjera stvarnog wolfBoot potpisa
----------------------------------

Koristite ``src/test/fixtures/riscv32-signed.bin`` u ``ghidra/wolfBoot``.
Uzorak je proizveo upstream wolfBoot v2.10.0 alat za potpisivanje na
commitu ``eb710fe1656f20addb736b5c205f18bf53fa2998``. Odgovarajuća datoteka
``riscv32-signed-public.bin`` sadrži samo sirovi 32-bajtni javni Ed25519
ključ. Dobiven je iz javnog keystorea, a njegov je otisak potvrđen prema
manifestu. Privatni ključ nije potreban. Testni ključ nije produkcijsko
sidro povjerenja.

Najprije pokrenite samostalni alat za pregled. Opcija ``--verify-signature``
traži provjeru sažetka i potpisa.

**Windows PowerShell**, iz ``ghidra/wolfBoot``:

.. code-block:: powershell

   .\tools\test-parser.ps1
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-signed.bin --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

**Ubuntu / Linux / WSL Bash**, iz ``ghidra/wolfBoot``:

.. code-block:: bash

   bash tools/test-parser.sh
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-signed.bin \
       --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

Očekivani izlaz provjere uključuje:

.. code-block:: text

   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Signature detail: Valid signature against explicitly supplied public key
   Boot authorization: NOT CHECKED

Pohranjeni i izračunati sažetak firmwarea moraju biti jednaki:

.. code-block:: text

   7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae

SHA-256 zadanog sirovog javnog ključa mora odgovarati ``HDR_PUBKEY``:

.. code-block:: text

   9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e

SHA-256 cijele datoteke u informacijama o Ghidra programu drugi je sažetak;
uključuje cijelo zaglavlje i korisne podatke, uključujući pohranjeni sažetak
i potpis. Ne uspoređujte ga s wolfBoot sažetkom firmwarea.

Uvoz potpisane slike s javnim ključem
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. U prozoru projekta odaberite **File > Import File**. Odaberite
   ``src/test/fixtures/riscv32-signed.bin`` (firmware, ne javni ključ).
   Format mora biti **wolfBoot Firmware Image**.
2. Odaberite isti RISC-V jezik i prevoditelj kao za sintetički uzorak.
3. U **Options** postavite zaglavlje ``256``, adresu korisnih podataka i
   ulaznu adresu ``0x10000`` te označite **Map raw payload as executable**.
4. U **Trusted Ed25519 public key file (optional)** pomoću **Browse...**
   odaberite apsolutni put do ``src/test/fixtures/riscv32-signed-public.bin``.
   Primjerice u Windows PowerShellu iz ``ghidra/wolfBoot`` dohvatite put:

   .. code-block:: powershell

      (Resolve-Path .\src\test\fixtures\riscv32-signed-public.bin).Path

   U izvornom Linux Bashu:

   .. code-block:: bash

      realpath src/test/fixtures/riscv32-signed-public.bin

   Koristite put valjan za operacijski sustav koji pokreće Ghidru. Ne
   lijepite WSL put ``/mnt/c/...`` u izvornu Windows Ghidru.
5. Završite uvoz pod novim nazivom programa. U sažetku pročitajte
   **Additional Information** (pomaknite prikaz po potrebi). Očekujte
   ``Integrity: MATCH``, ``Authenticity: VERIFIED`` i
   ``Boot authorization: NOT CHECKED``.
6. Otvorite CodeBrowser. U **Program Trees** dvaput kliknite
   ``wolfboot_manifest``. Komentar na početku bloka prikazuje rezultate,
   otiske, raspone i legendu. Dugi sažeci mogu biti skraćeni u Listingu;
   sažetak uvoza ili samostalni alat daje cijele vrijednosti.
7. Dvaput kliknite ``wolfboot_payload``. Obje instrukcije trebaju imati
   plavu pozadinu. Spremite, zatvorite i ponovno otvorite program da biste
   provjerili trajnost rezultata i boja.

Datoteka javnog ključa nije firmware slika. Ghidra je ispravno prepoznaje kao
Raw Binary pri zasebnom uvozu. Nije potrebno uvoziti je u projekt. Instalacija
ažuriranog proširenja neće osvježiti provjeru ni boje već uvezenog programa;
ponovno uvezite izvorni firmware sa željenim ključem.

Integritet, autentičnost i dopuštenje pokretanja
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Manifest sadrži polja vrste, duljine i vrijednosti (TLV). Za uobičajene
SHA-256 slike wolfBoot sažima izvorne bajtove zaglavlja do, ali bez, TLV-a
sažetka, zatim sve deklarirane korisne podatke. Pohranjeni SHA-256 uspoređuje
se s izračunatim. U Ed25519 konfiguraciji ``HDR_PUBKEY`` sadrži SHA-256
otisak sirovog javnog ključa, ne sam ključ. Provjeravatelj uspoređuje otisak
zadanog ključa i provjerava Ed25519 potpis nad binarnim sažetkom firmwarea.

.. list-table:: Rezultati provjere
   :header-rows: 1
   :widths: 35 65

   * - Rezultat
     - Značenje
   * - Integrity: MATCH
     - Izračunati sažetak odgovara pohranjenom. Svatko tko promijeni sliku može zamijeniti i sažetak.
   * - Integrity: MISMATCH
     - Izračunati sažetak razlikuje se od pohranjenog.
   * - Authenticity: VERIFIED
     - Provjere sažetka, otiska javnog ključa i Ed25519 potpisa uspjele su sa zadanim ključem.
   * - Authenticity: KEY_MISMATCH
     - Zadani ključ ne odgovara ugrađenom otisku; potpis nije provjeren.
   * - Authenticity: INVALID_SIGNATURE
     - Potpis se ne može potvrditi zadanim odgovarajućim ključem.
   * - Authenticity: INTEGRITY_FAILED
     - Usporedba sažetka nije uspjela; potpis nije provjeren.
   * - NOT CHECKED, UNSUPPORTED or ERROR
     - Provjera nije zatražena, nije podržana ili nije dovršena. Pročitajte dijagnostiku.
   * - Boot authorization: NOT CHECKED
     - Sidra povjerenja uređaja, dopuštenja particija, pravila povrata i stanje sigurnosti hardvera izvan su opsega.

Produkcijske javne ključeve uvijek pribavite iz neovisnog pouzdanog izvora.
Ugrađeni otisak sam ne uspostavlja povjerenje. Proširenje provjerava izvorne
uvezene bajtove, a ne kasnije izmjene mapirane Ghidra memorije.

Tumačenje boja u Listingu
~~~~~~~~~~~~~~~~~~~~~~~~~

Listing koristi trajne boje pozadine za razlikovanje ulaznih raspona
sažetka od provjerenih kriptografskih vrijednosti. Sljedeća legenda opisuje
isticanje polja. Ghidra prihvatni testovi prošli su kako je opisano u
odjeljku automatiziranih testova.

.. list-table:: Kriptografske boje pri uvozu
   :header-rows: 1
   :widths: 25 75

   * - Boja
     - Značenje
   * - Plava (``#C9D8F5``)
     - Izvorni bajtovi obuhvaćeni podudarnim sažetkom.
   * - Jantarna (``#F5D7A3``)
     - Izvorni bajtovi obuhvaćeni nepodudarnim sažetkom.
   * - Lavanda (``#DCCEF3``)
     - Pohranjeni SHA-256 sažetak odgovara izračunatom.
   * - Zelena (``#C4E5CF``)
     - Ed25519 potpis provjeren zadanim javnim ključem.
   * - Crvena (``#F4C4C4``)
     - Ed25519 potpis nije potvrđen nakon provjere sažetka i otiska ključa.
   * - Normalna pozadina
     - Za te bajtove nema prikazanog kriptografskog rezultata.

Za stvarni uzorak s odgovarajućim javnim ključem očekujte sljedeće uključive
raspone pomaka u datoteci i boje Listinga:

.. list-table:: Rasponi bajtova stvarnog uzorka
   :header-rows: 1
   :widths: 28 47 25

   * - Pomaci u datoteci
     - Sadržaj
     - Boja
   * - ``0x0000 - 0x0053``
     - Prefiks zaglavlja, otisak ključa i obuhvaćena ispuna
     - Plava (84 bajtova)
   * - ``0x0054 - 0x0057``
     - Vrsta i duljina sažetka
     - Nema
   * - ``0x0058 - 0x0077``
     - Pohranjena vrijednost sažetka
     - Lavanda (32 bajtova)
   * - ``0x0078 - 0x007F``
     - Isključena ispuna i vrsta/duljina potpisa
     - Nema
   * - ``0x0080 - 0x00BF``
     - Vrijednost potpisa
     - Zelena (64 bajtova)
   * - ``0x00C0 - 0x00FF``
     - Preostala ispuna zaglavlja
     - Nema
   * - ``0x0100 - 0x0107``
     - Korisni podaci (mapirani pri ``0x10000 - 0x10007``)
     - Plava (8 bajtova)

TLV-ovi sažetka i potpisa nisu dio ulaza sažimanja. Odvojeno bojenje
njihovih vrijednosti ne proširuje obuhvat sažimanja. Pozadina trenutne
lokacije ili odabira može privremeno prekriti boje; pomaknite pokazivač
izvan polja. CSR memorija definirana procesorom ne smije dobiti kriptografske
boje. Legenda i boje rezultati su uvoza, ne provjera uživo.

Vježba negativnih rezultata provjere
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Generirajte testne uzorke samostalnom naredbom s ``build/fixtures`` kao
ranije. Svi primjeri koriste isto zaglavlje, procesor i adrese izvršavanja
kao stvarni uzorak. Za svaki slučaj uvezite novi program. Neovisni OpenSSL
uzorak i njegov ključ nalaze se u ``src/test/fixtures``, negativni uzorci
i pogrešan javni ključ u ``build/fixtures``.

.. list-table:: Očekivani rezultati negativnih slučajeva
   :header-rows: 1
   :widths: 32 30 38

   * - Firmware
     - Javni ključ
     - Očekivani rezultat i boje
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-test-public.bin``
     - VERIFIED; plava, lavanda, zelena
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-wrong-public.bin``
     - KEY_MISMATCH; samo plava i lavanda
   * - ``ed25519-corrupt-signature.bin``
     - ``ed25519-test-public.bin``
     - INVALID_SIGNATURE; plava, lavanda, crvena
   * - ``ed25519-tampered-payload.bin``
     - ``ed25519-test-public.bin``
     - INTEGRITY_FAILED; samo jantarna
   * - ``riscv32-signed.bin``
     - Ostaviti prazno
     - Autentičnost NOT CHECKED; samo plava i lavanda
   * - ``unsupported-sha384.bin``
     - Ostaviti prazno
     - Integritet UNSUPPORTED; bez boja

Učitavač dopušta te uvoze radi forenzičke analize. Nijedan rezultat ne mijenja
memorijska dopuštenja. Nasuprot tome, CLI provjera izričito zatražena s
``--verify-digest`` ili ``--verify-signature`` vraća izlazni status različit
od nule ako ne uspije i ne stvara izdvojenu datoteku.

Automatizirani regresijski testovi
----------------------------------

Samostalna zbirka ima 205 provjera, uključujući neovisne OpenSSL i upstream
wolfBoot potpisne vektore, šifrirane vektore za sva tri algoritma, negativne
slučajeve potpisa, sažetka i dešifriranja te 1.000 determinističkih mutacija
parsera. Ghidra headless testovi dodatno obuhvaćaju osnovni test, četiri
arhitekture (uključujući 64-bitnu adresu iznad 4 GiB i big-endian korisne
podatke), pet uvoza s ključem, jedan nepodržani SHA-384 i jedan dešifrirani
AES-256 uvoz. Provjeravaju točne skupove boja, ne samo statusne poruke.

Nakon instalacije trenutne arhive i ponovnog pokretanja Ghidre izvršite iz
``ghidra/wolfBoot`` u izvornom Windows PowerShellu:

Prije pokretanja pomoćne skripte za izgradnju ili headless testova
odaberite verziju i JDK kao u prethodnim uputama za izgradnju.

.. code-block:: powershell

   .\tools\test-headless.ps1

Ili iz istog direktorija u izvornom Linux Bashu s Linux Ghidra instalacijom:

.. code-block:: bash

   bash tools/test-headless.sh

Svi testovi moraju proći, uključujući stvarni upstream uvoz s ključem
(``riscv32-upstream-verified``), nepodržani sažetak, dešifrirani uvoz
(``riscv32-decrypted``), četiri izravna šifrirana uvoza i četiri očekivana
odbijanja. Skripte ispisuju zaseban dnevnik za svaki uvoz.

Osnovni test ispituje stvarnu ploču opcija oba učitavača, uključujući
tekstna polja, potvrdne okvire, gumbe Browse, odabir šifriranja, kopiranje
opcija i pretvorbu argumenata naredbenog retka. Zahtijevajte ovu poruku u
dnevniku ``headless.log`` sintetičkog osnovnog testa:

.. code-block:: text

   PASS: wolfBoot plaintext and encrypted import option editors and arguments

Tijek rada ``.github/workflows/ghidra-wolfboot.yml`` konfiguriran je za
samostalne testove parsera na Windowsu i Linuxu s JDK-om 21 te dva neovisna
Linux zadatka proširenja: Ghidra 12.1.3/JDK 21 i Ghidra 12.2/JDK 25, oba s
Gradleom 9.1.0. Svaki provjerava kontrolni zbroj preuzete Ghidre, izgrađuje
i instalira vlastitu arhivu, pokreće headless testove i izričito zahtijeva
poruku testa uređivača opcija. Neuspjeh jednog zadatka ne otkazuje drugi.
Arhive proširenja i headless dnevnici za svaku verziju objavljuju se kao
artefakti (dijagnostički dnevnici i pri neuspjehu). Nova matrica još nije
potvrđena izvođenjem na GitHub Actions. Rutinski CI ne zahtijeva privatni
ključ ni upstream okruženje za potpisivanje.

Dana 2026-12-02 obje verzije prošle su čistu izvornu Windows izgradnju
(37 sekundi za 12.1.3 i 43 sekunde za 12.2), provjeru instaliranog JAR-a
prema arhivi, svih 205 samostalnih provjera uključujući 1.000 mutacija
parsera i cijeli headless skup. Novi AES-256 GUI uvozi potvrdili su sažetak
i Ed25519 potpis, obnovili 8 bajtova RISC-V korisnih podataka i dekompilirali
beskonačnu petlju u obje verzije. Poruka testa uređivača opcija izričito je
zabilježena za 12.2; osnovni test za 12.1.3 prošao je. Ghidra 12.1.3 odbila
je otvoriti program stvoren u 12.2, ali novi uvoz izvornog firmwarea uspio
je. To nije pogreška wolfBoot učitavača. Testovi potvrđuju dvije konkretne
verzije, ne svaku zakrpu ni izvršavanje na stvarnom hardveru.

Osnovni testovi sažetka, obuhvata i potpisa prošli su na Windowsu i Linuxu
na commitu ``b05be1b3d9d6354090acbe83908dbe4fdc228c10``. Isticanje
kriptografskih polja prošlo je izvorni Windows GUI/headless i Linux CI na
commitu ``ca0cf9f723abbc5291fc8479e1f8f33413d4942a``. Šifrirani firmware
prošao je samostalne Windows i WSL testove, Windows GUI uvoz dešifriranih
podataka i dvanaest Windows headless uvoza. Izravni šifrirani uvoz (etapa 7.1)
dodaje četiri uspješna uvoza i četiri odbijanja. Ghidra i Linux CI prihvatni
testovi prošli su na commitu ``a597f1196bb3de028149c36adf91ba109eb7679b``
(2026-12-02): 205 samostalnih provjera, 20 izvornih Windows headless slučajeva,
tri CI zadatka, četiri ponovne izgradnje i tri izgradnje dokumentacije.
Potvrđeni su izravni šifrirani uvoz/izvoz, provjera, boje i disasembliranje.
Šifrirani uzorci proizvedeni su neovisno OpenSSL-om; interoperabilnost sa
šifriranim slikama iz fiksirane upstream wolfBoot verzije još treba potvrditi.
Ovi testovi ne potvrđuju izvršavanje šifriranog firmwarea na Hazard3 hardveru.
Vidi ``docs/testing.md`` i ``docs/digest-coverage.md`` proširenja.

Pregled drugih wolfBoot slika
-----------------------------

Za razliku od H3IMG-a, wolfBoot manifest uglavnom ne kodira procesor,
adresu učitavanja, ulaznu adresu ni konfiguriranu veličinu zaglavlja.
Dohvatite ih iz stvarne konfiguracije cilja, izlaza alata za potpisivanje
i izvornog ELF-a ili linker mape. Ne koristite sintetičke postavke za druge slike.

Samostalna nešifrirana slika počinje ASCII oznakom ``WOLF`` i 32-bitnom
little-endian duljinom korisnih podataka, zatim TLV metapodacima i ispunom.
Korisni podaci počinju na konfiguriranoj veličini zaglavlja. Učitavač čuva
nepoznata polja i prijavljuje duplicirana ili nejasna polja.

Zadani je pregled samo podataka. Automatski zaključak o veličini zaglavlja
pretpostavlja jedno zaglavlje i jedne korisne podatke bez dodatka na kraju.
Potvrdite stvarnu veličinu i adresu prije izvršivog mapiranja. Ne koristite
zaključivanje za cijeli flash dump ili particiju s ispunom.

Iz ``ghidra/wolfBoot``, nakon izgradnje samostalnog parsera, obje ljuske
mogu pregledati firmware:

.. code-block:: text

   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin
   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin --header-size 256 --extract payload.bin

Zamijenite ``firmware.bin`` i ``256`` stvarnim putem i veličinom zaglavlja.
Izdvajanje odbija prepisati postojeću datoteku. Usporedite izdvojene bajtove
s izvornom binarnom datotekom iz iste izgradnje.

Za podržane slike dodajte ``--verify-digest`` za SHA-256 ili
``--verify-signature PUBLIC_KEY`` za Ed25519/SHA-256. Podržani javni ključevi
su sirovi Ed25519 od 32 bajta ili X.509 SubjectPublicKeyInfo DER od 44 bajta.
PEM i cijeli wolfBoot keystore spremnici nisu izravno podržani. Alat za
izdvajanje samo javnog ključa opisan je u ``docs/signature-verification.md``
proširenja. Nikad ne zadajte privatni ključ ili seed. Za podržani uobičajeni
Ed25519 javni keystore od 48 bajtova s jednim utorom, alat provjerava raspored
ključa i očekivani SHA-256 otisak zadan od korisnika te zapisuje samo
sirovi 32-bajtni javni ključ u novu datoteku. Otisak pribavite iz neovisnog
pouzdanog izvora. Alat odbija prepisivanje. Iz ``ghidra/wolfBoot`` pokrenite
pomoć za detalje argumenata.

**Windows PowerShell** (instaliran Python 3):

.. code-block:: powershell

   python .\tools\extract-keystore-public-key.py --help

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   python3 tools/extract-keystore-public-key.py --help

Verzionirani testni uzorci već uključuju odgovarajuće javne ključeve; za
ove vježbe nije potrebno izdvajanje iz keystorea niti potpisivanje.

Pregled šifriranog firmwarea
----------------------------

wolfBoot može šifrirati cijeli potpisani paket ažuriranja, uključujući
manifest i njegovu oznaku ``WOLF``. Šifrirani sadržaj nema pouzdano
prepoznatljivo zaglavlje. Ne uvozite ga kao izvršni kod. Izričito odaberite
šifrirani učitavač ili samostalni alat za dešifriranje i provjeru prije
uvoza nove nešifrirane datoteke. Ključ šifriranja i javni ključ za provjeru
potpisa razlikuju se. Privatni potpisni ključ nije potreban.

Algoritam i konfigurirana veličina manifesta moraju biti poznati iz izvornog
pakiranja. Podržani načini i binarni formati datoteka ključa:

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20 20

   * - Način
     - Bajtovi ključa
     - Bajtovi IV/noncea
     - Ukupno bajtova
     - Ispuna
   * - ``chacha20``
     - 32
     - 12
     - 44
     - Nema
   * - ``aes128``
     - 16
     - 16
     - 32
     - FF do granice od 16 bajtova
   * - ``aes256``
     - 32
     - 16
     - 48
     - FF do granice od 16 bajtova

Datoteka ključa sadrži sirovi simetrični ključ odmah praćen nonceom ili IV-om.
Nije javni ključ, keystore, lozinka ni heksadecimalni tekst. Alat zahtijeva
točnu duljinu i ispunu šifriranih podataka, uspješnu SHA-256 provjeru te,
ako je zatražena, uspješnu provjeru potpisa prije izvoza nove nešifrirane
potpisane slike.

Vježba: izravni uvoz šifriranog firmwarea u Ghidru
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Instalirajte ažurirano proširenje i ponovno pokrenite Ghidru. Vježba koristi
javni AES-256 uzorak repozitorija isključivo za testiranje. Nije potrebna
predobrada u naredbenom retku.

#. U prozoru projekta odaberite **File > Import File**. Pronađite
   ``ghidra/wolfBoot/src/test/fixtures/riscv32-aes256-encrypted.bin`` u
   repozitoriju. Ne uvozite simetrični ni javni ključ.
#. U izborniku **Format** ručno odaberite **wolfBoot Encrypted Firmware
   Image**. Raw Binary obično je zadani format jer šifrirani podaci nemaju
   prepoznatljivo zaglavlje. Šifrirani učitavač namjerno je rezervni izbor
   nižeg prioriteta, a ne automatski detektor.
#. Odaberite ``RISCV:LE:32:default:gcc``. Otvorite **Options...** i unesite
   postavke u nastavku. Relativni putovi uzoraka u tablici odnose se na
   ``ghidra/wolfBoot``; koristite **Browse...** za odabir lokalnih datoteka.
   U izvornom Windowsu odaberite datoteke na Windows datotečnom sustavu.

   .. list-table::
      :header-rows: 1
      :widths: 45 55

      * - Option
        - Vrijednost za referentni uzorak
      * - Header size
        - ``256`` (izričito; ne ``auto``)
      * - Payload address
        - ``0x10000``
      * - Entry address
        - ``0x10000``
      * - Map raw payload as executable
        - Označeno
      * - Encryption algorithm
        - ``aes256``
      * - Symmetric key and nonce/IV file
        - ``src/test/fixtures/aes256-test-key.bin``
      * - Trusted Ed25519 public key file (optional)
        - ``src/test/fixtures/riscv32-signed-public.bin``
      * - Export decrypted image (optional new file)
        - Ostaviti prazno za analizu bez zasebne izlazne datoteke

#. Kliknite **OK** za potvrdu opcija, zatim **OK** za uvoz. Sažetak rezultata
   uvoza mora prijaviti sljedeće u **Additional Information**:

   .. code-block:: text

      Integrity: MATCH (SHA-256)
      Authenticity: VERIFIED (Ed25519/SHA-256)
      Boot authorization: NOT CHECKED
      Decryption: COMPLETED (aes256)
      Ciphertext: 272 bytes; plaintext: 264 bytes

#. Otvorite uvezeni program i po želji prihvatite analizu. Dvaput kliknite
   ``wolfboot_manifest`` u Program Trees za trajne rezultate provjere i
   ``wolfboot_payload`` za disasembliranje. Iste plave, lavanda i zelene
   boje primjenjuju se na dešifrirane podatke. Izvorna šifrirana datoteka
   nije izmijenjena.

Ako javni potpisni ključ nije zadan, autentičnost ostaje NOT CHECKED.
Pogrešan simetrični ključ, pogrešan zadani javni ključ, nepodudaranje sažetka
ili nevaljan zatraženi potpis uzrokuju neuspjeh uvoza. Učitavač ne prelazi
na uvoz šifriranog sadržaja ili neprovjerenih nešifriranih podataka.

Za izvoz zasebne nešifrirane potpisane slike odaberite slobodan naziv u
**Export decrypted image (optional new file)**. Koristite postojeći privatni
direktorij. Izvoz je opcionalan i ne zahtijeva drugi uvoz; datoteka nastaje
nakon provjerenog mapiranja neovisno o kasnijem spremanju projekta.
Izvorna potpisana referenca ima 264 bajta.

Pri izravnom šifriranom uvozu Ghidra put izvršne datoteke i sažeci cijele
datoteke označavaju izvorni šifrirani sadržaj; mapirani bajtovi, rasponi
sažetka i boje odnose se na dešifrirane podatke. Razlika je zabilježena
u manifestu.

.. warning::

   Ghidra projekti sadrže nešifrirane podatke i bez zasebnog izvoza. Izravni
   uvoz koristi privremeni direktorij nešifriranih podataka unutar Java
   privremenog direktorija. Uobičajeni završetak, neuspjeh i otkazivanje
   čiste ga, ali pad programa može ostaviti ``wolfboot-import-*``.
   Obično brisanje nije sigurno brisanje. Koristite privatne privremene,
   projektne i izlazne direktorije s ograničenim dopuštenjima ili ACL-ovima.
   Ne šaljite produkcijske ključeve u CI niti dijelite ključeve ili povjerljive
   projekte. Proširenje namjerno ne sprema bajtove ili putove ključeva u
   metapodatke programa ni spremljene opcije; putovi se mogu pojaviti u
   dijalozima i dijagnostici.

Vježba: dešifriranje i pregled AES-256 reference iz CLI-ja
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Repozitorij sadrži AES-256 šifrirani sadržaj od 272 bajta neovisno izrađen
OpenSSL-om iz stvarnog wolfBoot potpisanog uzorka od 264 bajta. Simetrični
ključ je javni materijal samo za testiranje. Nikad ga ne koristite u
produkciji. Osam bajtova transportne ispune uklanja se pri dešifriranju;
potpisani manifest i korisni podaci ostaju jednaki bajt po bajt.

Iz ``ghidra/wolfBoot``, **Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures
   bash tools/inspect-wolfboot.sh \
       src/test/fixtures/riscv32-aes256-encrypted.bin \
       --header-size 256 --decrypt aes256 \
       --decrypt-key src/test/fixtures/aes256-test-key.bin \
       --decrypted-image build/fixtures/riscv32-decrypted.bin \
       --verify-signature src/test/fixtures/riscv32-signed-public.bin
   cmp build/fixtures/riscv32-decrypted.bin src/test/fixtures/riscv32-signed.bin

**Izvorni Windows PowerShell**, iz istog direktorija:

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin --header-size 256 --decrypt aes256 --decrypt-key src/test/fixtures/aes256-test-key.bin --decrypted-image build/fixtures/riscv32-decrypted.bin --verify-signature src/test/fixtures/riscv32-signed-public.bin
   Get-FileHash -Algorithm SHA256 build/fixtures/riscv32-decrypted.bin,src/test/fixtures/riscv32-signed.bin

Pri ponavljanju vježbe koristite slobodan naziv izlazne datoteke. Zahtijevajte
sljedeće rezultate (ispisuju se i dodatni detalji sažetka i javnog ključa):

.. code-block:: text

   Decryption: COMPLETED (aes256)
   Ciphertext: 272 bytes; plaintext: 264 bytes
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

U prozoru Ghidra projekta odaberite **File > Import File** i zatim
``build/fixtures/riscv32-decrypted.bin``. Koristite iste postavke i put do
``riscv32-signed-public.bin`` kao u vježbi stvarne potpisane slike. Učitavač
nešifriranih slika treba samo javni potpisni ključ, ne simetrični ključ.
Manifest, korisni podaci, rezultati i boje trebaju odgovarati izvornom
potpisanom uzorku. Za ChaCha20 ili AES-128 odaberite odgovarajući
``riscv32-chacha20-encrypted.bin`` ili ``riscv32-aes128-encrypted.bin``, način
i ``chacha20-test-key.bin`` ili ``aes128-test-key.bin``. Koristite novi
izlazni put za svako pokretanje.

.. warning::

   Samo dešifriranje ne utvrđuje autentičnost. Simetrični algoritmi ne
   autentificiraju šifrirane podatke. Podudaranje sažetka bez provjere
   potpisa samo je dosljednost s ugrađenim nepouzdanim sažetkom. Odaberite
   javni ključ iz neovisnog pouzdanog izvora.

   Dešifrirani firmware, privremene datoteke i Ghidra projekti sadrže
   nešifrirane podatke. Koristite privatni direktorij s ograničenim
   dopuštenjima/ACL-ovima, uključujući privremene datoteke. Prekid može
   ostaviti ``.wolfboot-decrypt-*.tmp``; obično brisanje nije sigurno
   brisanje. Ne učitavajte niti commitajte stvarne tajne ključeve za
   šifriranje ili povjerljivi firmware.

Samostalni alat odbija postojeće izlazne datoteke, zahtijeva izričitu veličinu
zaglavlja i ne spaja dešifriranje s izdvajanjem. Po potrebi izdvojite korisne
podatke u drugoj operaciji nad dešifriranom potpisanom slikom. Pogrešni
ključevi, veličine, nevaljana ispuna i neuspješna obavezna provjera vraćaju
izlazni status različit od nule. Dokument ``docs/encrypted-firmware.md``
proširenja sadrži pregled fiksiranog upstream izvora, dodatne primjere,
podrijetlo testnih uzoraka i zaseban postupak prihvaćanja upstream šifriranja.

Automatsko prepoznavanje šifriranog sadržaja, cijeli dumpovi particija,
rekonstrukcija delta/kompresije, ugrađeni izvršni učitavači, ostali algoritmi
sažetka i potpisa te dopuštenje pokretanja specifično za uređaj ostaju
izvan podržanog opsega.