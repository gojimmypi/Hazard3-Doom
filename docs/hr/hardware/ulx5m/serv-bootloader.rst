ULX5M-GS SERV bootloader: instalacija, rad i oporavak
=====================================================

Priloženi bootloader i runtime
------------------------------

Priložene slike za ULX5M-GS V005 koriste sjeme 160 i OSS CAD Suite
``2026-12-05``:

.. list-table:: Priložene FPGA slike
   :header-rows: 1
   :widths: 45 20 35

   * - Datoteka
     - Početak flasha
     - Namjena
   * - ``bin/fpga_ulx5m_gs_bootloader.bit``
     - ``0x000000``
     - USB DFU bootloader, USB revizija ``0002``, 357524 bajtova
   * - ``bin/fpga_ulx5m_gs_runtime.bit``
     - ``0x201000``
     - USB runtime aplikacija, revizija ``0100``, 297018 bajtova
   * - ``bin/fpga_ulx5m_gs_FWPM-SRAM-ONLY.bit``
     - SRAM
     - Program za održavanje samo u SRAM-u, USB ``0003``, 361610 B
   * - ``bin/fpga_ulx5m_gs_blinky.bit``
     - ``0x201000``
     - Minimalna sekundarna dijagnostika, bez USB DETACH

Primar i runtime odgovaraju izlaznim datotekama kompilacije
``bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit`` i
``runtime-secondary/top_ulx5m_gs_runtime_secondary-SOURCE-CANDIDATE.bit``
u direktoriju ``bootloader-serv/build-ulx5m-gs/``. Točne sažetke potražiti u
``bin/README.md`` i ``bin/INVENTORY.sha256``. Ne zamjenjivati primarnu i
sekundarnu sliku. PicoRV32 USB sonda više nije priložena.

Koristiti ``scripts/factory-install-ulx5m-bootloader.py`` za zaštićenu
instalaciju. Skripta prema zadanim postavkama provjerava referentne SHA-256
vrijednosti i zapise inventara obje priložene slike. Opcija ``--from-build``
odabire obje lokalno kompilirane i kvalificirane slike. Oba načina
zahtijevaju provjere hardvera, sigurnosne kopije i zasebna odobrenja pisanja.

Nikada ne upisujte program za održavanje SRAM-a u flash. Za samostalno SPI
pokretanje iskljucite napajanje i fizicki odspojite Tigard, Saleae i ostale
sonde. Pricekajte deset sekundi sa svim ugasenim LED diodama. Koristite
samo izvorni USB modul.

``bootloader-serv/ulx5m-gs-dfu-runtime.md`` (V005, 2026-12-15)

Normalno pokretanje
~~~~~~~~~~~~~~~~~~~

Uz isključeno napajanje odspojite Tigard, Saleae i ostale sonde.
Postavite SW1 na OFF/OFF, pričekajte deset sekundi dok su sve LED diode
ugašene, zatim spojite USB kabel modula bez pritiskanja BTN2.
Uz priloženi runtime očekuje se pomični LED uzorak i USB revizija
``0100`` (runtime, ne DFU).

Ulazak u DFU pomoću BTN2
~~~~~~~~~~~~~~~~~~~~~~~~

Ovaj postupak oporavka zahtijeva instalirani USB DFU bootloader,
ali ne zahtijeva funkcionalni sekundar.

#. Odspojite napajanje i sve ispitne sonde s ULX5M.
#. Postavite oba prekidača SW1 na OFF/OFF uz isključeno napajanje.
#. Pričekajte deset sekundi dok su sve LED diode ugašene.
#. Pritisnite i držite BTN2.
#. Ponovno spojite USB kabel modula dok držite BTN2.
#. Pričekajte da D4 zasvijetli i D7 treperi, zatim otpustite BTN2.

D4/D5/D6 trebaju svijetliti, D3 biti ugašena, a D7 treperiti, bez pomičnog
LED uzorka. Provjerite USB VID:PID ``1D50:614B``, reviziju ``0002``.
Samo D7 ne dokazuje USB komunikaciju. Ako očekivano stanje izostane,
zaustavite postupak bez upisa u flash. Za povratak u runtime hladno
pokrenite pločicu bez BTN2.

Ulazak u DFU samo putem USB-a
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Uz SW1 OFF/OFF hladno pokrenuti bez BTN2 i pričekati pomični LED uzorak.
To je runtime, a ne DFU. Iz korijena repozitorija u WSL-u:

.. code-block:: bash

   python3 scripts/factory-install-ulx5m-bootloader.py enter-dfu --verbose && \
       sleep 20 && \
       python3 scripts/factory-install-ulx5m-bootloader.py claim

Obje operacije ne programiraju flash. Računalo šalje DETACH samo jednom,
ponovno otkriva reviziju ``0002`` na istom fizičkom USB priključku i zadržava
primar u ``dfuIDLE``. WSL interno koristi izvorni Windows Python. Primar
ostaje u DFU nakon claim; prije novog testa hladno pokrenuti bez BTN2.
Minimalni blinky ne podržava povratak u DFU samo putem USB-a; koristiti BTN2.

Zaštićena instalacija bootloadera i runtimea
--------------------------------------------

.. warning:: Trajno programiranje flash memorije.

   Potpuna kvalifikacija ovog postupka na hardveru još nije dovršena.
   Svako trajno pisanje zahtijeva zasebno odobrenje.

   Samo za ULX5M-GS V005. Podržani su nov ili obrisan flash te postojeći
   GateMate primar sa sekundarom ili bez njega na ``0x201000``. Neprazan
   i neprepoznat primarni sadržaj zahtijeva zasebnu analizu oporavka.
   Prethodna instalacija bootloadera ili blinkyja nije potrebna.

Koristiti Tigard s logikom 1,8 V, zajedničkom masom i odspojenim VTGT
(:doc:`index`). Instalirati Python 3 i PyUSB. Koristiti priloženu kvalificiranu prilagođenu Windows verziju
openFPGALoadera uz PyUSB i libusb DLL iz repozitorija, ili provjereni
openFPGALoader v1.2.0 i USB dozvole na izvornom Linuxu. U WSL-u repozitorij mora biti na Windows
pogonu (npr. ``/mnt/c``); USB i JTAG pristup izvršava Windows. Instalacija
priloženih slika na izvornom Windowsu ne zahtijeva WSL, ali također
zahtijeva provjeru na hardveru.

Iz korijena repozitorija zadana naredba provjerava obje slike izvan mreže,
bez pristupa hardveru. Samo izričita naredba ``install`` pokreće instalaciju.

**Ubuntu u WSL-u (Bash)**

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom
   python3 scripts/factory-install-ulx5m-bootloader.py

Za provjeru flasha bez pisanja (privremeni SRAM i čitanje):

.. code-block:: bash

   python3 scripts/factory-install-ulx5m-bootloader.py test-factory-flash

Za izričito odobrenu instalaciju:

.. code-block:: bash

   python3 scripts/factory-install-ulx5m-bootloader.py install

**Windows PowerShell (priložene slike)**

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom
   py -3 .\scripts\factory-install-ulx5m-bootloader.py preflight

Windows naredba za vođenu instalaciju je
``py -3 .\scripts\factory-install-ulx5m-bootloader.py install``.
Na izvornom Linuxu koristiti iste Python naredbe kao u WSL-u, iz lokalnog
repozitorija.

Za razvoj koristiti ``build --seed 160`` u WSL-u ili izvornom Linuxu za
kompilaciju i kvalifikaciju obje slike, a zatim ``install --from-build``
za njihov odabir. Opcija vrijedi i za pojedinačne faze koje koriste slike.
Nedostajući ili zastarjeli zapis kompilacije zaustavlja kvalifikaciju.
Ne generirati inventar ponovno radi zaobilaženja nepodudarnosti.

Slijediti upute za napajanje, SW1 i BTN2. Prije učitavanja SRAM-a ne smije
biti prisutan odgovarajući ULX5M USB uređaj. Potvrditi ``PRIMARY-RUNNING``
samo ako D4 svijetli i D7 treperi; inače pritisnuti Enter za prekid.
Konfiguracijske LED-ice i završetak prijenosa ne dokazuju izvršavanje.
Primar se zadržava u DFU načinu i svih 4 MiB čita se izvornim USB SPI
sučeljem. Za hladno JTAG čitanje ostaviti SW1 ON/ON; korisničke LED-ice
mogu ostati ugašene. Prije odobrenja primarnog pisanja provjerava se šest jednakih
JTAG čitanja od 4 KiB i JEDEC AT25QL321 ``1F 42 16``. Dvije potpune JTAG
kopije moraju odgovarati neovisnom izvornom SPI čitanju, čak i za potpuno
obrisan flash. Svaki blok od 128 KiB odmah se uspoređuje; nepodudarnost
ili pogreška programatora prekida postupak. Sačuvati dnevnike ``jtag.log``
za SRAM i flash u direktorijima ``factory-sram-*``, ``factory-jtag-probe-*``
i ``flash-install-*``. Piše se samo primarna particija od 512 KiB, a zatim se
cijeli flash uspoređuje s očekivanim sadržajem. Sekundar se ažurira
izvornim USB DFU na ``0x201000``, uz zasebno odobrenje vezano uz SHA-256
i usporedbu cijelog flasha prije i nakon ažuriranja. Sektori izvan područja
ažuriranja ostaju nepromijenjeni; neiskorišteni bajtovi zadnjeg obrisanog
sektora moraju ostati ``0xFF``.
Ažuriranje nije atomsko. Završni test hladno pokreće runtime i provjerava
USB povratak i zadržavanje DFU načina tijekom 20 sekundi.

Koristiti ``--help`` za zasebne faze: ``test-primary``,
``test-jtag-flash`` (postojeći GateMate primar), ``test-factory-flash``,
``install-primary``, ``resume-primary`` s prethodno provjerenim SHA-256
primara u SRAM-u na istoj pločici (ponavlja SRAM test i usporedbe), ``install-secondary``,
``test-return``, ``enter-dfu`` i ``claim``. Sačuvati sesije oporavka
``bootloader-serv/build-ulx5m-gs/flash-install-*``, ``factory-native-*``
i ``factory-secondary-*`` u istom direktoriju kompilacije te ih kopirati
izvan njega prije čišćenja. Kod pogreške stati; instalacijski
program ne ponavlja pisanje niti automatski vraća sadržaj. Oporavak
zahtijeva zasebnu analizu i odobrenje. Ne koristiti Python -O.

Povijest razvoja i tehnička referenca
-------------------------------------

Sljedeći odjeljci su povijesni zapisi razvoja i tehnička referenca za
razvojne programere, a ne upute za instalaciju priloženog izdanja.
Za normalan rad slijedite prethodne upute.

.. important:: Opseg sljedećih postupaka

   Postupci za ograničeni bootloader i eksperimentalni zapisivač cijele slike
   u SRAM-u (v2d) odnose se samo na odgovarajuće starije izdanje i njegove
   izvorne slike, ne na priloženi USB DFU bootloader. Ne preimenovati niti zamjenjivati nove slike radi
   pokretanja starog tvorničkog instalacijskog programa ili starih naredbi
   za ažuriranje flasha. Ti postupci ne kvalificiraju instalaciju novog para
   na tvornički novoj pločici.

.. important:: Stanje provjerenih funkcija

   Stariji trajni ograničeni bootloader (sjeme 160) potvrđen je za DFU oporavak i
   autonomno pokretanje sekundarne slike. Eksperimentalni zapisivač cijele slike (v2d), učitan samo u
   SRAM, potvrđen je za USB ponovno pisanje iste sekundarne slike od
   3 026 bajtova, uključujući FINISH, USB povratno čitanje i neovisnu
   JTAG usporedbu cijelog flasha. Ažuriranje nije atomsko; veće slike i
   oporavak nakon prekida nisu kvalificirani.

Ovaj vodič opisuje direktorij ``bootloader-serv/`` projekta Hazard3-Doom
za pločicu Intergalaktik ULX5M-GS **V005**. Mali RV32I procesor SERV
unutar bootloadera nije isto što i procesor Hazard3 koji pokreće Doom.
Provjerena sekundarna aplikacija je primjer s pomičnim LED uzorkom,
a ne Doom.

Dostupne funkcije
-----------------

.. list-table:: Funkcije i razina provjere
   :header-rows: 1
   :widths: 62 38

   * - Funkcija
     - Status
   * - Trajni primarni bitstream, sjeme 160, iz SPI flasha
     - Hardver: PASS
   * - USB DFU s BTN2 pritisnutim i zatim otpuštenim
     - Hardver: PASS (``FWTN``)
   * - Automatsko pokretanje sekundarne slike s ``0x201000``
     - Hardver: PASS (pomični LED uzorak)
   * - USB enumeracija ``1D50:614B``
     - Hardver: PASS (``FWTN`` i SRAM-učitani ``FWTF``)
   * - Čitanje svih 3026 bajtova i provjera SHA-256
     - Hardver: PASS u oba profila
   * - Puni DFU tok i provjera flash memorije
     - Izvanmrežni testovi: PASS
   * - Ponovni upis iste slike od 3 026 bajtova i JTAG provjera 4 MiB
     - Hardver: PASS (``FWTF`` v2d)
   * - Atomsko ažuriranje i automatski povratak
     - Nisu implementirani

Načini pokretanja
-----------------

SW1 bira izvor početne FPGA konfiguracije. BTN2 zatim određuje što radi
primarna konfiguracija. SW1 mijenjajte samo uz isključeno napajanje.

* **SW1 OFF/OFF, BTN2 pritisnut prije uključivanja:** trajna primarna
  konfiguracija učitava se iz SPI flasha i ostaje u USB DFU načinu.
* **SW1 OFF/OFF, BTN2 otpušten:** trajni primarni bitstream pokreće
  izvornu sekundarnu konfiguraciju s adrese ``0x201000``.
* **SW1 ON/ON, BTN2 pritisnut tijekom JTAG učitavanja:** privremeno
  učitavanje ispitnog primarnog bitstreama u SRAM uz izbor DFU načina.

Stanje BTN2 zaključava se pri pokretanju primarne konfiguracije.
Otpuštanje gumba nakon izbora DFU-a ne isključuje USB. Kasniji pritisak
BTN2 ne može prebaciti već zaključani normalni način u DFU.
SW1 OFF/OFF označava aktivni SPI (``0x0``), a ON/ON JTAG (``0xC``).

Pločica koristi referentni takt 25 MHz, nominalnu PLL domenu 48 MHz za
SERV/USB te nezavisni 25 MHz upravljač rekonfiguracije
(``rtl/ulx5m_cfg_autoboot_25.v``). Upravljač oslobađa flash pinove te
šalje GateMate konfiguracijsku naredbu i ``RECFG``. Za autonomno
pokretanje nije potreban aktivni USB ni prijenos aplikacije preko USB-a.
Na ispitanom hardveru sekundarna aplikacija pokrenuta je nakon približno
2,68 sekundi.

.. list-table:: Primarni LED pokazatelji
   :header-rows: 1
   :widths: 18 82

   * - LED
     - Značenje
   * - D7
     - Treperenje kao pokazatelj rada
   * - D6
     - PLL je zaključan
   * - D5
     - Odabir načina pokretanja je zaključan
   * - D4
     - Odabran je DFU
   * - D3
     - Odabran je normalni način
   * - D2
     - Trenutno stanje BTN2
   * - D0, D1
     - Pokazatelji firmvera

U provjerenom trajnom DFU načinu nakon otpuštanja BTN2 svijetle D0/D1,
D2/D3 su ugašene, D4/D5/D6 svijetle, a D7 treperi. Samo treperenje D7
ne dokazuje USB enumeraciju. Sekundarna aplikacija prikazuje zaseban
pomični uzorak LED-ova.

Raspored SPI flash memorije
---------------------------

U9 je AT25QL321 od 4 MiB, JEDEC ``1F 42 16``. Veličina sektora za
brisanje je 4096 bajtova, a stranice za programiranje 256 bajtova.
Pravila adresiranja za sekundarni DFU su:

.. list-table:: Flash regije
   :header-rows: 1
   :widths: 34 27 39

   * - Raspon adresa
     - Veličina
     - Namjena
   * - ``0x000000..0x07FFFF``
     - 512 KiB
     - **Zaštićeni** trajni primarni bitstream
   * - ``0x080000..0x1FFFFF``
     - 1,5 MiB
     - **Rezerviran** postojeći/nepoznati sadržaj
   * - ``0x200000..0x200FFF``
     - 4 KiB
     - **Rezerviran** sektor kandidata/metapodataka
   * - ``0x201000..0x3FFFFF``
     - 2 093 056 bajtova
     - Sekundarni prostor; opcijski pisac ``FWTF``

Ove granice provodi softver; ne radi se o zaštitnim bitovima flash čipa.
Najveća sekundarna slika ima ``0x1FF000`` bajtova. Host ne može odabrati
proizvoljnu ciljnu adresu upisa. Rezervirane regije nisu slobodan prostor.

.. warning:: Primarna i sekundarna .bit datoteka nisu iste

   ``build-ulx5m-gs/bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit``
   sadrži **primarni bootloader**, ne sekundarnu sliku za DFU.
   Sekundarna slika mora biti zasebno pakirana GateMate konfiguracija
   namijenjena adresi ``0x201000``. Lokalni referentni primjer
   ``build-ulx5m-gs/native-v41-secondary-3026.bit`` izdvojen je iz
   provjerene flash kopije; ne nastaje automatski pri novom build-u.

SERV procesor i njegov firmver smješteni su u unutarnju blokovsku RAM
memoriju FPGA-a. Wishbone sabirnica povezuje status/LED/tipke
(``0x80000000``), UART (``0x81000000``), USB (``0x82000000``),
RAM USB krajnjih točaka (``0x83000000``) i SPI upravljač
(``0x84000000``). Konfiguracijski upravljač ima vlastitu
sinkronizaciju i signal potvrde.

USB i profili firmvera
----------------------

Puni USB brzinski način koristi VID:PID ``1D50:614B`` i razred,
podrazred i protokol ``FE/01/02``. DFU DNLOAD blokovi imaju najviše
64 bajta i prolaze kroz kontrolnu krajnju točku EP0, bez zasebne
bulk krajnje točke. Naziv proizvoda u deskriptoru je
``ULX5M-GS FPGA (DFU Probe)``. Windows može zadržati staro ime ULX4M,
pa uređaj prepoznajte po VID:PID i stvarnom deskriptoru.

``FWTN``, ``FWTF`` i ``FWPM`` su četveroznakovni ASCII **identifikatori profila
firmvera**, a ne nazivi datoteka, GateMate naredbe ili USB identifikatori.
Nalaze se u bajtovima 0..3 odgovora proizvođačeve naredbe STATUS od
24 bajta (zahtjev ``0x5D``). Označavaju firmver koji odgovara preko USB-a,
a ne sadržaj sekundarne flash slike. Ovi su identifikatori specifični za projekt, a ne dio standarda DFU.
Za prihvaćene nazive vidjeti :term:`FWTN`, :term:`FWTF` i :term:`FWPM`.
Trenutni USB DFU bootloader vraća ``FWTF``, kao i stariji eksperimentalni
zapisivači. Kvalificirano izdanje prepoznaje se po izgradnji i sažetku slike,
a ne samo po ovom identifikatoru.

``FWTN``
   Zadani ograničeni profil (bez ``DFU_FULL_IMAGE=1``), instaliran kao
   trajni primarni bitstream. USB enumeracija i čitanje sekundarne slike
   provjereni su na hardveru. Testni zapisivač od 4 KiB nije alat za
   ažuriranje cijele slike; host odbija ``--execute`` s tim profilom.

``FWTF``
   Profil zapisivača cijele slike (``DFU_FULL_IMAGE=1``). Priloženi USB DFU
   bootloader koristi taj profil s vremenskim prozorom za runtime.
   Ranija eksperimentalna verzija v2d, privremeno učitana u SRAM putem JTAG
   ``-m`` i neinstalirana u primarni flash, prošla je fizički USB upis 3 026 bajtova, FINISH i
   neovisnu USB provjeru. Dva potpuna JTAG ispisa, povratak na ``FWTN``
   i autonomno pokretanje također su prošli. Oporavak nakon prekida i
   veće slike još nisu provjereni.

``FWPM``
   Program za održavanje samo u SRAM-u za zaštićeno programiranje primarnog
   flasha. Nikada ne instalirati sam program u flash.

Za ograničeni profil i profil zapisivača cijele slike, nakon ASCII oznake
STATUS vraća pet 32-bitnih little-endian vrijednosti:
fazu, očekivanu duljinu, očekivani CRC32, broj primljenih bajtova i kod
greške. Faze su ``0`` (nije naoružan), ``1`` (naoružan), ``4`` (provjera
u tijeku), ``2`` (provjereno) i ``3`` (pogreška). Potvrda zahtjeva FINISH
nije potvrda uspjeha; host mora dočekati fazu ``2`` bez pogreške.
SHA-256 uspoređuje bajtove, ali nije provjera autentičnosti potpisa.

Protokol koristi DNLOAD blokove od 64 bajta u zadanom redoslijedu, CRC32
i zahtjeve ARM (``0x5C``), STATUS (``0x5D``) i FINISH (``0x5E``).
``--probe`` prihvaća oba profila i služi samo za **čitanje**;
``--execute`` traži ``FWTF``, izričitu potvrdu i očekivani SHA-256
slike (provjera prije USB pristupa). Sam ``dfu-util -D``
nije zamjena za ovaj zaštićeni postupak ažuriranja.

Preduvjeti
----------

* Preuzmite Hazard3-Doom s pripadajućim fiksiranim podmodulima i koristite
  direktorij ``bootloader-serv/`` (ne stari PicoRV32 ``bootloader/``).
* Za Make, Python, Yosys, nextpnr i Icarus testove koristite WSL/Ubuntu
  ili Linux. Provjerena konfiguracija koristila je OSS CAD Suite
  ``2026-07-20`` i RISC-V bare-metal GCC ``12.2.0``.
* Na provjerenom Windows/WSL računalu WSL **nema** izravan USB pristup.
  Koristite Windows ``py -3`` s PyUSB i ``bin/libusb-1.0.dll``.
  Po potrebi u PowerShellu instalirajte
  ``py -3 -m pip install pyusb``.
* Za JTAG koristite izvorni Windows ``bin/openFPGALoader-v1.2.0.exe`` v1.2.0
  i Tigard s 1,8 V logičkim razinama, zajedničkom masom i odspojenim VTGT.
  Nemojte mijenjati upravljačke programe samo radi WSL ``lsusb``.
* Provjerite naponske domene i upozorenja za V005 u :doc:`index`.

Izgradnja i provjera u WSL-u
----------------------------

Naredbe se pokreću iz ``bootloader-serv/``:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   make -f Makefile.ulx5m-gs show-settings
   make -f Makefile.ulx5m-gs test
   make -f Makefile.ulx5m-gs build SEED=160
   make -f Makefile.ulx5m-gs qualify SEED=160

Zadana izgradnja odabire ograničeni profil ``FWTN``. Za eksperimentalni
``FWTF`` profil treba izričito odabrati:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   make -f Makefile.ulx5m-gs build SEED=160 DFU_FULL_IMAGE=1
   make -f Makefile.ulx5m-gs qualify SEED=160 DFU_FULL_IMAGE=1

Izlazna datoteka primarne konfiguracije je
``build-ulx5m-gs/bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit``.
Build izvodi i provjerava GateMate konfiguracijsku naredbu od 27 bajtova
za **točno taj konačni bitstream**. Uspješan P&R ne znači da USB i
pokretanje rade na fizičkom uređaju. Sjeme 160 je povijesna referenca,
ne jamstvo za izmijenjeni firmver.

Privremeno JTAG učitavanje u SRAM
---------------------------------

Isključite napajanje ULX5M-a i Tigarda. Postavite SW1 ON/ON, pritisnite
BTN2, uključite napajanje ULX5M-a te zatim Tigarda. **Držite BTN2
pritisnut tijekom cijelog JTAG učitavanja i dok se ne upali D4.** Nakon
otpuštanja D4 mora ostati upaljena, a D3 ugašena. Naknadni pritisak BTN2
ne mijenja već zaključani način.

Oba redoslijeda uključivanja (Tigard prvi ili ULX5M prvi) bila su uspješna;
nijedan nije utvrđen kao obvezan. Dovršen JTAG prijenos ne dokazuje da
firmver radi. Ako LED-ovi ostanu ugašeni ili USB nije dostupan, isključite
**oba** uređaja, pokušajte obrnuti redoslijed i držite BTN2 tijekom
konfiguracije. Prije pristupa flashu potvrdite D4 upaljenu, D3 ugašenu i
USB vezu. Uzrok osjetljivosti na redoslijed napajanja nije utvrđen.
Tigard VTGT mora ostati nepovezan, uz zajedničku masu. Ne prekidajte
napajanje tijekom brisanja ili pisanja flasha.

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   ../bin/openFPGALoader-v1.2.0.exe -c tigard --freq 1000k --detect
   ../bin/openFPGALoader-v1.2.0.exe -c tigard --freq 1000k -m \
     "$(wslpath -w "$PWD/build-ulx5m-gs/bootloader/top_ulx5m_gs_bootloader-PACK-ONLY.bit")"

Provjerite IDCODE ``0x20000001`` i ``Load SRAM via JTAG: 100%``.
Opcija ``-m`` je privremena; **nemojte koristiti ``-f``**.
Pričekajte Windows USB uređaj ``1D50:614B``.

JTAG učitavanje u SRAM sa SW1 ON/ON nije ispitivanje pokretanja iz
SPI flash memorije nakon hladnog uključenja. GateMate pri resetiranju
pamti konfiguracijski način; JTAG način ne pokreće automatski sliku
iz SPI flash memorije. Kad je BTN2 otpušten, D3 uključen, D4 isključen
i D7 treperi, primarni firmver je odabrao normalni način, ali to ne
potvrđuje predaju sekundarnoj slici. Izostanak hodajućih LED-ova
sam po sebi nije dokaz regresije. Autonomno pokretanje provjerite
odvojenim hladnim uključenjem sa SW1 OFF/OFF i otpuštenim BTN2; time
se provjerava instalirani ``FWTN``, a ne ``FWTF`` učitan u SRAM.
Ne mijenjajte SW1 dok je pločica pod napajanjem.

Spremanje instaliranog bootloadera
----------------------------------

Isključite oba uređaja. Postavite SW1 ON/ON i spojite Tigard sa zajedničkom
masom, logikom 1,8 V i odspojenim VTGT. Uključite prvo ULX5M, zatim Tigard.
U Windows PowerShellu izvedite četiri čitanja od 128 KiB bez pisanja.
Prekinite ako detekcija ne uspije ili flash nije očekivani AT25QL321
(JEDEC ``1F 42 16``).

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom
   .\bin\openFPGALoader-v1.2.0.exe -c tigard --freq 1000k --detect
   $output = "$HOME\ulx5m-bootloader.bin"
   $data = New-Object 'System.Collections.Generic.List[byte]'
   for ($offset = 0; $offset -lt 524288; $offset += 131072) {
       $chunk = "$output.$offset.chunk"
       if (Test-Path $chunk) { throw "Chunk already exists: $chunk" }
       .\bin\openFPGALoader-v1.2.0.exe -c tigard --freq 1000k --dump-flash --file-size 131072 -o $offset $chunk
       if ($LASTEXITCODE -ne 0) { throw "Read failed: $offset" }
       $bytes = [IO.File]::ReadAllBytes($chunk)
       if ($bytes.Length -ne 131072) { throw "Invalid chunk size: $offset" }
       $data.AddRange($bytes)
   }
   if (Test-Path $output) { throw "Backup already exists: $output" }
   [IO.File]::WriteAllBytes($output, $data.ToArray())
   Get-Item $output
   Get-FileHash $output -Algorithm SHA256

**Izvorni Ubuntu / Linux (Bash)**

Koristite izvornu Linux verziju openFPGALoadera s podrškom za GateMate i Tigard (testirana Windows verzija: v1.2.0), dostupnu u PATH-u, s podešenim USB dozvolama. U testiranom Windows/WSL okruženju koristite PowerShell iznad. Prekinite ako detekcija ne uspije ili bilo koje čitanje prijavi JEDEC različit od ``1F 42 16``. Izvedite ovaj blok u Bashu; stvara novi direktorij sigurnosne kopije i odbija ponovnu uporabu postojećeg direktorija.

.. code-block:: bash

   (
       set -euo pipefail
       openFPGALoader -c tigard --freq 1000k --detect
       backup_dir="$HOME/ulx5m-bootloader-backup"
       mkdir "$backup_dir"
       cd "$backup_dir"
       for offset in 0 131072 262144 393216; do
           chunk="$offset.chunk"
           openFPGALoader -c tigard --freq 1000k --dump-flash --file-size 131072 -o "$offset" "$chunk"
           test "$(wc -c < "$chunk")" -eq 131072
       done
       cat 0.chunk 131072.chunk 262144.chunk 393216.chunk > ulx5m-bootloader.bin
       test "$(wc -c < ulx5m-bootloader.bin)" -eq 524288
       wc -c ulx5m-bootloader.bin
       sha256sum ulx5m-bootloader.bin
   )

Sirova kopija od 524288 bajtova obuhvaća ``0x000000..0x07FFFF``, uključujući
popunu; duljina se može razlikovati od izvorne ``.bit`` datoteke. Zadržite
dijelove do provjere. Za drugo neovisno čitanje promijenite naziv izlazne
datoteke i usporedite SHA-256. Sam hash ne otkriva verziju. Za oporavak
sačuvajte i cijelu kopiju od 4 MiB. Isključite oba uređaja i vratite SW1 OFF/OFF.

Identifikacija bootloadera
--------------------------

Dok je Tigard odspojen ili isključen, postavite SW1 OFF/OFF bez napajanja.
Držite BTN2 pri uključivanju ULX5M-a i otpustite nakon DFU enumeracije.
Uz Windows PyUSB i libusb (vidi preduvjete), pročitajte STATUS bez sekundarne slike:

.. code-block:: powershell

   cd C:\workspace\Hazard3-Doom
   $env:PATH = "$PWD\bin;$env:PATH"
   py -3 -c "import usb.core; d=usb.core.find(idVendor=0x1d50,idProduct=0x614b); assert d is not None, 'DFU device not found'; s=bytes(d.ctrl_transfer(0xC0,0x5D,0,0,24)); assert len(s)==24, 'Unexpected STATUS length'; print('Profile:', s[:4].decode('ascii')); print('USB bcdDevice: 0x%04X' % d.bcdDevice)"

**Izvorni Ubuntu / Linux (Bash)**

Na izvornom Ubuntuu instalirajte PyUSB i libusb, zatim provjerite DFU enumeraciju. Pravila udev moraju dopuštati USB pristup. Ako pristup ne uspije, ispravite dozvole prije ponovnog pokušaja. U testiranom WSL okruženju koristite Windows PowerShell.

.. code-block:: bash

   sudo apt install python3-usb libusb-1.0-0 usbutils
   lsusb -d 1d50:614b
   python3 -c "import usb.core; d=usb.core.find(idVendor=0x1d50,idProduct=0x614b); assert d is not None, 'DFU device not found'; s=bytes(d.ctrl_transfer(0xC0,0x5D,0,0,24)); assert len(s)==24, 'Unexpected STATUS length'; print('Profile:', s[:4].decode('ascii')); print('USB bcdDevice: 0x%04X' % d.bcdDevice)"

Izvorne Linux alternative nisu testirane na pločici.

Očekuje se ``FWTN`` ili ``FWTF``. USB deskriptor ``bcdDevice`` prikazuje se
informativno; nijedno polje nije dokumentirano kao jedinstvena verzija
izgradnje. Ova naredba samo za čitanje izvedena je iz STATUS protokola i
ovdje nije testirana na hardveru. Postupak ``--probe`` u nastavku dokumentirana
je alternativa. Upit semantičke verzije, Git commita ili seeda nije potvrđen.

USB provjera samo čitanjem
--------------------------

Potreban je zasebno spremljeni i provjereni izvorni sekundarni bitstream
koji odgovara stvarnoj flash memoriji. Sljedeći naziv je **lokalan** i
ne postoji automatski nakon čiste izgradnje:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   sha256sum build-ulx5m-gs/native-v41-secondary-3026.bit
   python3 tests/ulx5m_dfu_update.py \
     --image build-ulx5m-gs/native-v41-secondary-3026.bit

Druga naredba radi samo izvanmrežnu prethodnu provjeru. Poznati SHA-256
sekundarne slike je
``68e15779871aa50d23ccb9cd52d458d072c0ca963310b2c74a96bde2861489dd``.
Za USB pristup koristite **Windows Python** pokrenut iz WSL-a:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   SCRIPT_WIN="$(wslpath -w "$PWD/tests/ulx5m_dfu_update.py")"
   IMAGE_WIN="$(wslpath -w "$PWD/build-ulx5m-gs/native-v41-secondary-3026.bit")"
   BIN_WIN="$(wslpath -w "$PWD/../bin")"
   powershell.exe -NoProfile -Command \
     "\$env:PATH='$BIN_WIN;' + \$env:PATH; py -3 '$SCRIPT_WIN' --image '$IMAGE_WIN' --probe"

Uspjeh prikazuje ``Device profile FWTN`` ili ``FWTF``, potom
``Verified 3026/3026 bytes`` i odgovarajući SHA-256. Naredba ``--probe``
**ne šalje ARM, erase, program, FINISH ni RECFG**. Ne koristite
``--execute`` u početnom postupku.

Kontrolirano sekundarno ažuriranje (eksperimentalno)
----------------------------------------------------

Referentni postupak ponovno programira poznatu sekundarnu sliku od
3 026 bajtova u sektoru ``0x201000..0x201FFF``, bez instaliranja trajnog
primarnog bootloadera. Ažuriranje je **na istome mjestu**, bez atomskog
dovršetka ili automatskog povratka. Svaki destruktivni zapis zahtijeva
izričito odobrenje korisnika.

Prije upisa sačuvajte dvije neovisne i identične kopije cijelog flasha
od 4 MiB. SHA-256 referentnog stanja je
``3aa6280fd96de3c00ef844a2f0298a919f7cea9311d5a267ee0be85bc4375c78``
(``../ulx5m-prewrite-readonly-20261030-FN1nVy/``); buduće stanje može
biti različito. Provjerite SHA-256 primarnog i sekundarnog bitstreama,
izbrisani raspon ``0x201BD2..0x3FFFFF`` za referentnu sliku i očuvanje
zaštićenih regija.

S uključenim SW1 ON/ON i neprekidno pritisnutim BTN2 učitajte ``FWTF``
v2d u SRAM isključivo JTAG opcijom ``-m``. Provjera samo čitanjem
``--probe`` mora potvrditi ``FWTF``, JEDEC ``1F 42 16`` i svih
3 026 bajtova. ``FWTF`` ne smije se instalirati u primarni flash.

Nakon zasebnog odobrenja, sljedeća je naredba **destruktivna** i koristi
postojeći Windows Python alat:

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/bootloader-serv
   SCRIPT_WIN="$(wslpath -w "$PWD/tests/ulx5m_dfu_update.py")"
   IMAGE_WIN="$(wslpath -w "$PWD/build-ulx5m-gs/native-v41-secondary-3026.bit")"
   BIN_WIN="$(wslpath -w "$PWD/../bin")"
   EXPECTED_SHA256="68e15779871aa50d23ccb9cd52d458d072c0ca963310b2c74a96bde2861489dd"
   powershell.exe -NoProfile -Command \
     "\$env:PATH='$BIN_WIN;' + \$env:PATH; py -3 '$SCRIPT_WIN' --image '$IMAGE_WIN' --execute --confirm REPLACE-SECONDARY-0x201000 --expected-sha256 '$EXPECTED_SHA256'"

Nakon odobrenog zapisa zahtijevajte uspješan FINISH i neovisno USB čitanje
koje odgovara SHA-256 vrijednosti poslane slike. SHA-256 referentne
sekundarne slike je
``68e15779871aa50d23ccb9cd52d458d072c0ca963310b2c74a96bde2861489dd``.
Host ne šalje naredbu FPGA RECFG.

Zatim neovisno pročitajte svih 4 MiB preko JTAG-a čitajućim API-jem
``detect()``/``dump()`` iz ``tests/ulx5m_flash_install.py``. Pri ponovnom
upisu iste referentne slike cijeli flash mora odgovarati početnom stanju
(SHA-256 ``3aa6280fd96de3c00ef844a2f0298a919f7cea9311d5a267ee0be85bc4375c78``).
Za različitu sliku provjerite novi zapis i očuvanje svih ostalih bajtova.
Provjerite DFU ``FWTN`` uz BTN2 pritisnut pri uključivanju, a zatim
sekundarno pokretanje uz BTN2 otpušten, oba sa SW1 OFF/OFF. Samo upis
iste referentne slike prošao je te fizičke provjere.

Ako bilo što ne uspije, sačuvajte zapisnike; nemojte automatski ponoviti
zapis ili pokušati normalno pokretanje. Koristite zlatni DFU uz BTN2.

Trajni povratak i oporavak
--------------------------

Nakon SRAM testa isključite oba uređaja, postavite SW1 OFF/OFF i ostavite
Tigard isključenim. Držite BTN2 prije uključivanja ULX5M-a i otpustite
kad se pojavi DFU LED uzorak. USB provjera mora ponovno prepoznati
``FWTN``. Pri drugom hladnom pokretanju BTN2 ostaje otpušten, a
sekundarna aplikacija treba prikazati pomične LED-ove.

Upis novog trajnog primarnog bitstreama je zaseban **destruktivan servisni
postupak**. JTAG ``-m`` ga ne instalira. Za već pripremljenu flash memoriju
postoje zaštićeni alat ``tests/ulx5m_flash_install.py``, sigurnosne kopije,
provjere primarne regije i kontrolirani povratak. Za praznu pločicu
koristiti kanonski tvornički instalacijski program opisan iznad.
Sačuvajte dvije nezavisne kopije
cijele flash memorije od 4 MiB i točne SHA-256 vrijednosti.

Ažuriranje ``FWTF`` prepisuje sekundarnu sliku **na istome mjestu**.
Prekid napajanja može je učiniti neispravnom. Ako primarna konfiguracija
ostane ispravna, BTN2 pri uključivanju omogućuje DFU oporavak; inače je
potreban vanjski JTAG/flash. U verziji v2d DNLOAD obrada odvija se izvan
USB povratnih poziva, a FINISH provjerava sliku postupno bez brisanja
preostalih sektora. Čekanje WIP stanja pri brisanju i programiranju još
je sinkrono te može odgoditi USB obradu. Najdulja trajanja USB usluge,
veće slike i oporavak nakon prekida nisu kvalificirani. Ovaj vodič ne
odobrava destruktivni zapis.

Rješavanje problema
-------------------

* **Nema JTAG detekcije:** SW1 ON/ON, isključiti oba uređaja pa isprobati
  oba redoslijeda napajanja; 1,8 V, zajednička masa, IDCODE ``0x20000001``.
* **JTAG učitavanje uspije, USB nedostaje:** provjeriti BTN2 i LED-ove;
  ako su svi ugašeni, isključiti oba uređaja i promijeniti redoslijed.
  D4 upaljena i D3 ugašena znače DFU.
* **Windows prikazuje stari naziv ULX4M:** provjeriti VID:PID i stvarni
  ``ULX5M-GS FPGA (DFU Probe)`` deskriptor.
* **WSL ne vidi USB:** koristiti Windows Python preko PowerShella.
* **Nedostaje PyUSB/libusb:** provjeriti Windows ``py -3``, ne samo WSL.
* **Prijavljen je ``FWTN`` umjesto ``FWTF``:** provjeriti učitani bitstream
  i njegovu SHA-256 vrijednost.
* **Slika ne prolazi preflight:** koristiti izvorni sekundarni bitstream,
  ne primarni ``PACK-ONLY.bit``.
* **Prekinuto ažuriranje:** bez pretpostavke automatskog povratka;
  koristiti BTN2 DFU ili vanjski oporavak.

Poruke alata USBView u Windowsu
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dok je pločica u DFU načinu rada, pokrenite isporučeni Windows alat
``bin/usbview.exe``. U WSL-u koristite taj Windows alat umjesto izvornog
Linux USB alata na postojećem ispitnom sustavu. Uspješna DFU enumeracija
prikazuje VID:PID ``1D50:614B``, naziv proizvoda
``ULX5M-GS FPGA (DFU Probe)``, punu brzinu (Full Speed), konfiguraciju
``0x01`` te razred/podrazred/protokol ``FE/01/02``.

Sljedeće poruke alata USBView mogu zavarati:

* **Stari naziv ULX4M:** Windows može zadržati naziv
  ``ULX4M-LS FPGA (DFU)`` za zajednički VID:PID. Provjerite stvarni naziv
  proizvoda u deskriptoru uređaja, a ne naziv u stablu uređaja.
* **Open Pipes: 0 / No open pipes!:** očekivano za ovo DFU sučelje.
  Svi DFU zahtjevi koriste zadanu kontrolnu krajnju točku EP0. Nema
  dodatnih krajnjih točaka (``bNumEndpoints = 0``).
* **HID Descriptor s mnogo stavki:** USBView može pogrešno protumačiti
  funkcionalni DFU deskriptor kao HID deskriptor jer oba imaju tip
  ``0x21``. Veličina DFU prijenosa od 64 bajta tada se pogrešno tumači
  kao 64 HID stavke pa alat može prikazati nepovezane bajtove izvan
  deskriptora od devet bajtova. To je problem dekodiranja u USBViewu,
  a ne dokaz oštećenog FPGA deskriptora.

Za opažene bajtove ``09 21 09 00 00 40 00 10 01`` ispravno DFU dekodiranje
daje ``bLength = 9``, ``bDescriptorType = 0x21``, ``bmAttributes = 0x09``
(podržano preuzimanje podataka na uređaj, uređaj upravlja odspajanjem),
``wDetachTimeOut = 0``, ``wTransferSize = 64`` i
``bcdDFUVersion = 0x0110`` (DFU 1.1).

Nemojte mijenjati firmver ili ponovno instalirati USB upravljački program
samo radi uklanjanja ovih poruka. Sama enumeracija ne dokazuje podršku za
flash ažuriranje ni identitet aktivnog profila; koristite prethodno opisani
STATUS zahtjev samo za čitanje. Na izvornom Ubuntu/Linux sustavu u Bashu
koristite ``lsusb -v -d 1d50:614b`` za pregled deskriptora (uz odgovarajuće
USB dozvole).

Pogledajte Microsoftov `izvorni kod USBViewa (DisplayHidDescriptor) <https://github.com/microsoft/Windows-driver-samples/blob/main/usb/usbview/display.c>`_
za implementaciju HID dekodiranja.

Referentne kontrolne vrijednosti
--------------------------------

Sljedeće vrijednosti označavaju testiranu konfiguraciju 30. listopada
2026., a ne sve buduće inačice:

* Trajni primarni ``FWTN``: 420 175 bajtova; SHA-256
  ``c41830bd09e0e924facd2425f10a8072878e59505d12b82aff533be7df8cfe27``.
* SRAM-isprobani primarni ``FWTF`` v2d: 420 175 bajtova; SHA-256
  ``c73b8d6fe1ac1150ad3e3bba72c6d64664ee495185fade339f188f628dcfe167``.
* Poznata sekundarna slika: 3026 bajtova; SHA-256
  ``68e15779871aa50d23ccb9cd52d458d072c0ca963310b2c74a96bde2861489dd``.
* Dvije neovisne kopije prije zapisa (4 MiB): SHA-256
  ``3aa6280fd96de3c00ef844a2f0298a919f7cea9311d5a267ee0be85bc4375c78``;
  ``../ulx5m-prewrite-readonly-20261030-FN1nVy/``.
* Dvije kopije nakon JTAG provjere (4 MiB): isti SHA-256;
  ``../ulx5m-postwrite-readonly-20261030-fiHyVE/``.
* Ruta sjemena 160: Fmax 67,96 MHz (domena 25 MHz) i
  49,06 MHz (domena 48 MHz).

Oba profila koriste isti izlazni naziv datoteke. Prije bilo kakvog
programiranja JTAG-om ili u flash provjerite SHA-256.

Povezana dokumentacija
----------------------

* :doc:`index` - naponska i hardverska upozorenja za V005.
* :doc:`bringup` - zapis fizičkih ispitivanja.
* :doc:`multiboot-v72` - povijesni pokus s rekonfiguracijom.
* :doc:`../../user-guide/bootloader` - raniji postupci ULX3S/ULX4M;
  ne primjenjivati njihove flash adrese na V005.
