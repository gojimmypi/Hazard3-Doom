Renode: od instrukcija do virtualnih LED-ova
============================================

Ova vježba predstavlja :term:`Renode`, :term:`funkcionalni simulator <Functional simulation>` koji izvršava
firmver na softverskom modelu računala. Nisu potrebni FPGA, JTAG adapter,
Doom WAD ni ključ za potpisivanje. Izvršite tri strojne instrukcije, zatim
prevedeni RISC-V firmver, upravljajte vlastitim GPIO perifernim uređajem i
automatizirajte iste provjere pomoću :term:`Robot Framework`.

Za razliku od RTL simulacije (npr. Verilator), Renode izvršava instrukcije i
modelira periferiju vidljivu softveru bez simuliranja svakog brida takta.
To omogućuje ispitivanje firmvera prije uporabe pločice, ali ne dokazuje
preciznost po ciklusima, ispunjavanje vremenskih ograničenja FPGA-a ni potpunu
usklađenost s ISA-om. Vježba koristi generički RiscV32, a ne Hazard3 RTL.

Preduvjeti i instalacija
------------------------

Koristite lokalnu kopiju repozitorija Hazard3-Doom s direktorijem ``renode/``.
Potrebni su samo Renode, .NET, Python, OpenSSL i kompatibilni samostalni
RISC-V alatni lanac. Yosys, nextpnr, Project Trellis, OpenOCD, Doom WAD i FPGA
nisu potrebni. U Windowsu za izgradnju i testove koristite WSL Bash; u izvornom
Ubuntuu iste naredbe uz stvarnu putanju repozitorija. Prilagodite putanje u
cijeloj vježbi. USB uređaj ni grafičko sučelje nisu potrebni.

Koristite GCC 12 ili noviji s odgovarajućim binutils alatima koji podržavaju
RV32IMC, Zicsr, Zifencei, :term:`Zba`, :term:`Zbb` i :term:`Zbs`. GCC 12.2 s binutils 2.40 provjeren je
lokalno; GCC 13.2 s binutils 2.42 na Ubuntu 24.04 prošao je CI. Standardni
Ubuntu 22.04 paket ``gcc-riscv64-unknown-elf`` (10.2) prestar je za sadašnje
ISA opcije. Na Ubuntu 22.04 koristite kompatibilni Linux x64 samostalni
alatni lanac, primjerice odgovarajuće izdanje `xPack RISC-V GCC <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_, umjesto standardnog
prevoditelja. Pogledajte :doc:`../getting-started/prerequisites` za opće upute.
Na Ubuntu 24.04 paketi distribucije mogu se instalirati na sljedeći način.

**WSL Ubuntu 24.04 / izvorni Ubuntu 24.04 Bash:**

.. code-block:: bash

   sudo apt update
   sudo apt install gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf

Renode (službena stranica `renode.io <https://renode.io/>`_) napisan je u
:term:`C#` i koristi :term:`.NET` izvršno okruženje na :term:`domaćinu <Host>`.
Ni .NET ni Python nisu dio :term:`gostujućeg <Guest>` RISC-V firmvera.
:term:`SDK` nije obvezan za ovu vježbu: Linux CI je prošao, uključujući
vlastitu C# periferiju, samo s .NET 10 izvršnim okruženjem. Postojeći
.NET 10 SDK također odgovara; nemojte ga deinstalirati zbog ove vježbe.
Debian paket zahtijeva kompatibilno .NET okruženje; prijenosna
izdanja Renodea uključuju ga. Druga izdanja Ubuntua mogu zahtijevati drukčije
korake instalacije. Pogledajte
`instalaciju Renodea <https://renode.readthedocs.io/en/latest/introduction/installing.html>`_
i `Microsoft .NET na Ubuntuu <https://learn.microsoft.com/en-us/dotnet/core/install/linux-ubuntu>`_.

**WSL Ubuntu 22.04 / izvorni Ubuntu 22.04 Bash (x64):** jednokratna instalacija.
Provjera SHA-256 mora uspjeti prije instalacije paketa. Zaustavite se ako
neka naredba ne uspije. Sažetak vrijedi za točno taj paket izdanja.

.. code-block:: bash

   sudo apt update
   sudo apt install software-properties-common python3-venv python3-pip wget openssl
   sudo add-apt-repository ppa:dotnet/backports
   sudo apt update
   sudo apt install dotnet-runtime-10.0

   cd /tmp
   wget https://github.com/renode/renode/releases/download/v1.17.1/renode_1.17.1_amd64.deb
   printf '%s  %s\n' 56617b19c42e1ed9d674e201cf243c05593f20f221b6377db8251adbcd69cfa0 renode_1.17.1_amd64.deb | sha256sum --check && \
       sudo apt install ./renode_1.17.1_amd64.deb

Instalirajte Python ovisnosti isporučene s instaliranim izdanjem Renodea u
zasebno :term:`Python virtualno okruženje <Python virtual environment>`. Ponovno ga aktivirajte u svakoj novoj ljusci.

**WSL / Ubuntu Bash:**

.. code-block:: bash

   mkdir -p ~/.venvs
   python3 -m venv ~/.venvs/renode-1.17.1
   source ~/.venvs/renode-1.17.1/bin/activate
   python -m pip install -r /opt/renode/tests/requirements.txt
   python -m pip check
   python -c 'import robot; print("Robot Framework", robot.__version__)'
   renode --version
   dotnet --info

Provjerene verzije: Renode 1.17.1, .NET 10.0.15, Robot Framework 6.1 i bez
neispravnih Python ovisnosti. Naredba Robot ``--version`` može vratiti 251
iako instalacija radi; uvoz modula ispravno provjerava dostupnost. Nemojte
instalirati nepovezane pakete zbog interne funkcije ``check`` u skripti.

1. Izgradnja i pregled firmvera
-------------------------------

**WSL / Ubuntu Bash:**

Skripta automatski pronalazi prevoditelj. Po potrebi postavite ``RISCV_CC``
na punu putanju instaliranog Linux GCC-a (ne Windows EXE). Primjerice,
provjereni WSL prevoditelj nalazi se na
``/opt/riscv/bin/riscv32-unknown-elf-gcc``. Prije izgradnje provjerite odabrani
alatni lanac; GCC-ov ``-print-prog-name`` odabire odgovarajuće binutils alate.

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   cc=$(bash tools/build-probes.sh --print-compiler)
   "$cc" --version
   bash tools/build-probes.sh
   objdump=$("$cc" -print-prog-name=objdump)
   readelf=$("$cc" -print-prog-name=readelf)
   "$objdump" -d build/cpu-probe.elf
   "$readelf" -h -l -A build/cpu-probe.elf

Skripta pronalazi GCC (ili prihvaća ``RISCV_CC``), asemblira svaku ``.S``
datoteku u imenovanu ``.o`` objektnu datoteku te povezuje pomoću
``examples/probe.ld``. Skripta povezivača postavlja ulaznu adresu na
``0x20400000``. ELF čuva simbole i podatke za otklanjanje pogrešaka; validator
provjerava arhitekturu, ulaznu adresu, ABI zastavice, granice, poravnanje i
nepreklapanje segmenata :term:`PT_LOAD`. Objdump prikazuje instrukcije, a readelf
zaglavlja i segmente. Prilagodite putanje binutils alata ako su drugdje.

:term:`Renode Monitor` je konzola na domaćinu, a ne rezidentni Hazard3
monitor pokretanja. Datoteka :term:`.resc` sadrži naredbe Monitora;
datoteka :term:`.repl` deklarira simulirani stroj i njegove veze.

2. Izvršavanje triju instrukcija bez prevoditelja
-------------------------------------------------

**WSL / Ubuntu Bash:** pokrenite novu konzolnu sesiju:

.. code-block:: bash

   renode --console --disable-xwt

**Renode Monitor (ne Bash):** unesite sljedeće naredbe. Referentna platforma
:term:`Mi-V` ugrađeni je primjer, a ne platforma Hazard3-Doom.

.. code-block:: text

   mach create "riscv-reference"
   machine LoadPlatformDescription @platforms/cpus/miv.repl
   sysbus WriteDoubleWord 0x80000000 0x02A00293
   sysbus WriteDoubleWord 0x80000004 0x00128313
   sysbus WriteDoubleWord 0x80000008 0x0000006F
   sysbus.cpu PC 0x80000000
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T0"
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T1"
   sysbus.cpu Step 3
   sysbus.cpu PC
   quit

Prva riječ kodira ``addi x5,x0,42`` (T0 = 42, PC = ``0x80000004``).
Druga kodira ``addi x6,x5,1`` (T1 = 43, PC = ``0x80000008``).
Treća je ``jal x0,0``: izvršavanje ostaje na ``0x80000008`` i nakon tri
dodatna koraka. Vrijednosti se mogu ispisati heksadekadski (0x2a i 0x2b).
Tako promatramo :term:`dohvat, dekodiranje i izvršavanje instrukcija <Instruction cycle>`. Monitor upisuje
instrukcije putem :term:`sysbus` izravno u gostujući RAM, bez prevoditelja ili ELF učitavača.

3. Izvršavanje CPU probe Hazard3-Doom
-------------------------------------

Pokrenite novu sesiju istom Bash naredbom. U **Renode Monitoru** učitajte
skriptu projekta i izvršite korake CPU-a:

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
   peripherals
   sysbus.cpu PC
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc4
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x0001ffd0
   quit

``cpu-probe.resc`` stvara stroj, učitava ``hazard3-minimal.repl`` i ELF u
memoriju te postavlja PC. :term:`Opis platforme <Platform description>` konfigurira RV32IMC sa Zicsr,
Zifencei, Zba, Zbb i Zbs, samo u strojnom načinu rada. Memorijska mapa vidljiva
softveru podskup je profila od 64 MiB:

* SRAM: ``0x00000000`` do ``0x0001ffff`` (128 KiB).
* Vanjski RAM: ``0x20000000`` do ``0x23ffffff`` (64 MiB).
* Ulaz firmvera: ``0x20400000`` u vanjskom RAM-u.
* Neobavezni GPIO: ``0x40008000`` do ``0x40008fff`` (sljedeća vježba).

Za fizički sustav pogledajte :doc:`../architecture/memory-map` i
:doc:`../architecture/hazard3/isa-and-configuration`. Model koristi mapiranu
memoriju, a ne simulirani SDRAM/DDR3 kontroler.

Asemblerski kod zapisuje rezultat i dijagnostičke riječi u SRAM:

.. list-table:: Riječi rezultata CPU probe
   :header-rows: 1
   :widths: 25 35 40

   * - Adresa
     - Značenje
     - Očekivano po završetku
   * - ``0x0001ffc0``
     - Rezultat
     - ``0x600d600d``
   * - ``0x0001ffc4``
     - misa (ISA CSR)
     - Zabilježite vrijednost modela
   * - ``0x0001ffc8``
     - mcause (uzrok iznimke)
     - ``0x00000000``
   * - ``0x0001ffcc``
     - Posljednja etapa
     - ``0x00000007``
   * - ``0x0001ffd0``
     - Očitana vrijednost vanjskog RAM-a
     - ``0x12345678``

Sedam etapa su čitanje/pisanje RAM-a, množenje/dijeljenje (M), komprimirana
instrukcija (C), adresna aritmetika Zba, brojanje postavljenih bitova Zbb,
postavljanje bita Zbs i instrukcijska barijera Zifencei. Usporedba koja ne
uspije uzrokuje grananje na neuspjeh, a obrađivač iznimke sprema mcause.
Rezultat je nula prije izvršavanja, ``0xbad00000`` kod neuspjeha ili iznimke
te ``0x600d600d`` tek nakon svih etapa. Završna petlja omogućuje ograničen
broj koraka. Te radne adrese samostalne probe nisu novi ABI niti sigurne
adrese u aktivnom sustavu Doom.

Lokalni model prijavio je ``misa=0x40001104``; fizički Hazard3 prethodno
``0x40801106``. Automatska maska ``0xc0001105`` zahtijeva RV32, I, M, C i
odsutnost A, ne identičan CPU. Odabrane instrukcije podskupova B provjeravaju
se izravno. Dvije vrijednosti MISA ne moraju biti jednake.

4. Upravljanje virtualnim GPIO-om i LED-ovima
---------------------------------------------

Ponovno pokrenite novu sesiju. **Renode Monitor:**

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc
   peripherals
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x40008000
   sysbus WriteDoubleWord 0x40008000 0xffffffff
   sysbus ReadDoubleWord 0x40008000
   sysbus.gpio Reset
   sysbus ReadDoubleWord 0x40008000
   quit

GPIO proba učitava drugi opis platforme ``hazard3-gpio.repl`` i vlastiti C#
model ``peripherals/Hazard3DoomGpio.cs`` preko ``gpio-platform.resc``.
CPU zapisuje ``0x00``, ``0x55`` i ``0x123456a5`` u memorijski mapirani
registar :term:`GPIO_OUT` te ih očitava. Model primjenjuje ``value & 0xff`` i zadržava samo
bitove 7:0. Rezultat mora biti ``0x600d600d``, mcause nula, etapa 3 i GPIO
``0xa5``.

.. code-block:: text

   Bit / LED:  D7 D6 D5 D4 D3 D2 D1 D0
   0xA5:        1  0  1  0  0  1  0  1

Osam logičkih LED objekata upravlja se odgovarajućim bitovima, aktivnima na
visokoj razini. Nisu grafički prikaz pločice. Zadnje naredbe Monitora izravno
upisuju sve jedinice (očitavanje ``0xff``), zatim resetiraju periferni uređaj
(očitavanje ``0x00``). Izravni upisi zaobilaze gostujuće instrukcije, pa su
CPU test i provjere pojedinačnih LED-ova zasebni. Modelirani su samo poravnani
32-bitni pristupi na pomaku nula; ostali pomaci riječi izazivaju upozorenje i
vraćaju nulu ili zanemaruju upis. Pristupi bajtu i poluriječi nisu obuhvaćeni.
Za hardverske registre pogledajte :doc:`../reference/apb-peripherals`.

.. important::

   Ovo je statički LED uzorak, ne vremenski blinky ili wolfBoot
   autentikacija. Sama vrijednost ``0xa5`` ne dokazuje odbijanje sigurnog
   pokretanja.

5. Provjera ponovljivosti i regresijski testovi
-----------------------------------------------

**WSL / Ubuntu Bash** (nakon izlaska iz Renodea):

.. code-block:: bash

   bash tools/test-reproducibility.sh

:term:`Test ponovljivosti <Reproducible build>` radi dvije neovisne izgradnje, uspoređuje ELF i izdvojene sirove binarne
podatke bajt po bajt te ispisuje SHA-256. Prije ispravka, nasumična imena
privremenih GCC objekata pojavljivala su se u ELF tablici simbola iako su
sirovi bajtovi bili isti. Izričita imena čuvaju podatke za otklanjanje
pogrešaka i uklanjaju tu razliku. Ponovljivost vrijedi za istu kopiju
repozitorija, alate i opcije; druge putanje ili verzije prevoditelja mogu
promijeniti ELF. Povijesni sažeci nisu fiksne očekivane vrijednosti testa.

**WSL / Ubuntu Bash:** pokrenite cijeli paket (bez istodobnih izgradnji):

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   source ~/.venvs/renode-1.17.1/bin/activate
   bash tools/test-renode.sh
   echo "Regression exit status: $?"

Skripta provjerava okruženje, poznati SHA-256 rezultat, pozitivne i negativne
Ed25519 slučajeve na domaćinu, Python jedinične testove, ponovljivost, novu
izgradnju, četiri Robot testa i izvještaje. Kriptografski testovi domaćina
koriste privremene ključeve; ne provjeravaju kriptografiju gosta ni dopuštenje
pokretanja uređaja. Očekivano odbijanje izmijenjenih podataka znači uspješan
negativni test. Obvezni neuspjeh daje izlazni status različit od nule;
neovisne provjere nastavljaju se kada je moguće. Neuspjela izgradnja blokira
simulaciju.

Paket je definiran u ``renode/tests/smoke.robot`` (datoteka :term:`.robot`).
Provjere domaćina moguće je zasebno pokrenuti skriptama
``tools/test-environment.sh`` i ``tools/test-crypto.sh`` iz ``renode/``.

Četiri Robot slučaja pokrivaju referentne instrukcije, CPU probu, maskiranje
i reset GPIO-a te osam LED-ova kojima upravlja firmver. Robot uspoređuje
stvarne vrijednosti provjerama, ne vremenskim odgodama domaćina. Skripta
provjerava četiri očekivana XML zapisa i neprazne HTML izvještaje. Uspješno
izvršavanje završava ovako:

.. code-block:: text

   PASS: 4 Robot test cases verified in XML
   PASS: Renode regression suite
   Regression exit status: 0

6. Čitanje izvještaja i CI rezultata
------------------------------------

Pokretač stvara ``report.html`` (sažetak), ``log.html`` (detaljni zapis
ključnih riječi i provjera) i ``robot_output.xml`` (strojno čitljivi rezultati)
u ``renode/``. Iz WSL-a otvorite izvještaje u Windows pregledniku:

.. code-block:: bash

   explorer.exe "$(wslpath -w report.html)"
   explorer.exe "$(wslpath -w log.html)"

U izvornom Ubuntuu koristite otvaranje datoteke u pregledniku. Kopirajte
izvještaje drugdje ako ih želite sačuvati; novi test ih zamjenjuje. Provjerite
da ih Git zanemaruje (**WSL / Ubuntu Bash**):

.. code-block:: bash

   git check-ignore -v robot_output.xml log.html report.html
   git status --short -- .

Radni tijek ``.github/workflows/renode.yml`` pokreće se pri izmjenama
``renode/`` ili radnog tijeka, :term:`zahtjevima za povlačenje <Pull request (PR)>` i ručno. Zasebni posao
provjere izvora obuhvaća sintaksu, savjetodavni ShellCheck, Git izvršne
dozvole, pravila zanemarivanja i Python testove. Simulacijski posao koristi
Ubuntu 24.04 x64, fiksni Renode 1.17.1 uz SHA-256 provjeru, RISC-V GCC/binutils
iz distribucije i Python 3.10 te istu lokalnu skriptu. Podmoduli ni FPGA alati
nisu potrebni. Na kartici Actions repozitorija otvorite **Renode regression
tests**, pregledajte oba posla i preuzmite artefakt. Sadrži izvještaje,
regression.log i ELF probe ako su dostupni, čak i pri neuspjehu; čuva se
14 dana. Lokalni uspjeh ne dokazuje uspjeh udaljenog CI-ja.

Lokalna WSL provjera 4. prosinca 2026. prošla je deset Python jediničnih
testova, četiri Robot testa, dvije ELF i dvije binarne usporedbe,
kriptografske provjere i izvještaje, uz izlazni status 0. Pogledajte
``renode/VALIDATION.md``. Istog dana oba udaljena Renode posla prošla su
(`CI 47424362161 <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47424362161>`_), uključujući ShellCheck, deset Python testova i četiri Robot testa.
Sirove CPU i GPIO binarne datoteke bile su identične bajt po bajt lokalnim
GCC 12.2 datotekama; potpuni ELF-ovi reproducirani su unutar svakog okruženja,
ne između alatnih lanaca. To je povijesni rezultat, a ne zahtjev za fiksnim
sažetkom ili jamstvo budućih izgradnji. Nova instalacija samo izvršnog
okruženja na Ubuntu 22.04 i izvorno Windows izvršavanje nisu ispitani u
ponovljenoj lokalnoj vježbi.

Neobavezni izvorni Windows Monitor
----------------------------------

Referentno okruženje za regresije je Linux/WSL. Za ručne pokuse Renode nudi
Windows instalacijski paket i prijenosni ZIP na stranici
`izdanja Renodea <https://github.com/renode/renode/releases>`_. Raspakirajte
prijenosno izdanje, npr. u ``C:\tools\renode-1.17.1``. Sadrži izvršno
okruženje. Najprije izgradite ELF u WSL-u. Prilagodite putanju izvršne
datoteke stvarnoj strukturi arhive.

**Windows PowerShell:**

.. code-block:: powershell

   Get-ChildItem C:\tools\renode-1.17.1 -Recurse -Filter Renode.exe
   & 'C:\tools\renode-1.17.1\Renode.exe' --version
   & 'C:\tools\renode-1.17.1\Renode.exe'

**Renode Monitor:** apsolutne Windows putanje s kosim crtama:

.. code-block:: text

   include @C:/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc

Koristite iste preostale naredbe Monitora za CPU i GPIO vježbe, uz
``C:/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc`` za GPIO. Izvorni
Windows je alternativa, ne dio provjerenog automatiziranog okruženja.
Nemojte miješati Windows i WSL izvršne datoteke ili Python ovisnosti.

Otklanjanje problema i kriteriji završetka
------------------------------------------

* ``No module named 'robot'``: aktivirajte virtualno okruženje i instalirajte
  ovisnosti instaliranog izdanja Renodea.
* Prevoditelj nije pronađen: postavite ``RISCV_CC`` i prema potrebi
  ``RISCV_OBJCOPY`` za test ponovljivosti.
* Datoteka nije pronađena: prvo izgradite probe, koristite stvarnu apsolutnu
  putanju skripte i novu sesiju za svaku vježbu.
* Rezultat nula: provjerite PC i broj koraka. ``0xbad00000``: pregledajte
  etapu i mcause prije povećanja koraka. Neuspjela usporedba nije vremenski
  problem.
* CI neuspjeh: pregledajte zapis i rezultate pojedinih poslova; nemojte
  isključivati provjere radi zelenog rezultata.

Završetak znači očekivana opažanja triju ručnih vježbi, status 0 cijele
regresije i četiri Robot zapisa. UART, prekidi, timer, SD, video, precizne
iznimke, posebni CSR-ovi, cache i pipeline, reset/boot ROM, vremensko ponašanje
memorijskih kontrolera i električno ponašanje ovdje nisu provjereni. Profil
32 MiB nije modeliran. Nastavite s fizičkom vježbom :doc:`wolfboot-blinky`
ili :doc:`../user-guide/jtag-debugging` za usporedbu sa stvarnim hardverom.

Dodatni izvori
--------------

* ``renode/README.md`` i ``renode/VALIDATION.md`` u repozitoriju.
* `Opisi platformi Renode <https://renode.readthedocs.io/en/latest/basic/describing_platforms.html>`_.
* `Modeli perifernih uređaja Renode <https://renode.readthedocs.io/en/latest/advanced/writing-peripherals.html>`_.
* `Renode API za testiranje <https://renode.readthedocs.io/en/latest/basic/renode-testing-api.html>`_.
* :doc:`../glossary`.
