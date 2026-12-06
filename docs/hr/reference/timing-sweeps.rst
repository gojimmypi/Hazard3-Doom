ECP5 timing i seed sweepovi
===========================

Hazard3-Doom pokreće više nextpnr-ecp5 place-and-route prolaza radi
karakterizacije ECP5 timinga, odabira korisnih seedova, usporedbe placement i
routing postavki te otkrivanja timing regresija nakon promjena RTL-a ili
generiranog jezgrenog modula. Iste sweep skripte koriste se lokalno i u GitHub
Actions workflowu ``FPGA seed sweep``.

Sweep nije samo traženje sretnog seeda. To je i reproducibilan eksperiment:
sintetizirati jedan netlist, routati upravo taj netlist mnogo puta, zabilježiti
alatni lanac i konfiguraciju te usporediti sve obavezne domene takta.

Rezultati iz prosinca 2026. i odabrani seedovi navedeni su u
:doc:`board-profiles`. Preporučuje se najkraće routanje među seedovima
koji zadovoljavaju sve obavezne taktove uz najmanje 10 % margine. Margina
je minimum izraza (routani Fmax / obavezna frekvencija - 1) za sve
obavezne taktove. Ako nijedan PASS ne dosegne 10 %, odaberite PASS seed
s najvećom marginom. Prag od 10 % je preporuka, ne timing zahtjev.

Zašto su seedovi važni
----------------------

nextpnr koristi seed za dio nasumičnih odluka pri placementu i routingu. Različiti
seedovi zato istražuju različite fizičke implementacije istog sintetiziranog
dizajna. Jedan seed može poboljšati jednu domenu takta, a pogoršati drugu.

Broj seeda ne određuje njegovu kvalitetu. Seed koji je prolazio na starijem
netlistu treba nakon značajne promjene RTL-a, generiranog LiteDRAM jezgrenog
modula, taktova, geometrije memorije, framebuffera, ograničenja, sinteze ili CAD
alata smatrati samo povijesnom referencom.

Za korisne A/B usporedbe koristite **isti skup seedova** za svaku konfiguraciju.

Što znači timing PASS
---------------------

Routani seed prolazi samo ako sve obavezne domene takta za cilj zadovolje
ograničenja u istom routeu.

.. list-table:: Obavezni routani taktovi
   :header-rows: 1
   :widths: 22 18 18 18 18 18

   * - Cilj
     - ``clk_sys``
     - LiteDRAM user
     - Video pixel
     - TMDS x5
     - LiteDRAM init
   * - ULX3S 85F
     - 25 MHz (40/50 experimental)
     - n/a
     - 25 MHz
     - 125 MHz
     - n/a
   * - ULX3S 12F / 45F
     - 40 MHz
     - n/a
     - 50 MHz
     - 250 MHz
     - n/a
   * - ULX4M-LD 85F
     - Odabire workflow; zadano 40 MHz
     - 60.01 MHz
     - 50 MHz
     - 250 MHz
     - 25 MHz
   * - ULX5M-GS
     - 12 MHz
     - n/a
     - n/a
     - n/a
     - n/a

Route proces može završiti uspješno, a timing status ipak biti ``FAIL``. Sweep
namjerno koristi nextpnr način ``timing-allow-fail`` kako bi sačuvao mjerenja i
za routove koji ne zatvaraju timing.


Kvalificirana ULX4M-LD kontrolna točka 40/60 MHz
------------------------------------------------

Trenutačna hardverski kvalificirana ULX4M-LD kontrolna točka koristi:

.. code-block:: text

   Hazard3/AHB:          40 MHz
   LiteDRAM user:        60 MHz
   LiteDRAM reference:   25 MHz
   LiteDRAM init:        25 MHz
   LiteDRAM init CPU:    SERV
   nextpnr placer:       heap
   timingweight:         30
   critexp:              3
   timing-driven rip-up: enabled
   seed:                 2

SHA256 zamrznute sintetizirane netliste je:

.. code-block:: text

   160c536b12e46667990c887571da6f443ccc6c5a2ba644033db43fc783ea9453

Za tu točnu netlistu seed 2 dosegnuo je 43,94 MHz za ``clk_sys`` i 67,81 MHz za
LiteDRAM korisnički takt, čime je zadovoljio zahtjeve 40/60 MHz. Točan SHA256
lokalno hardverski testiranog bitstreama je:

.. code-block:: text

   294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de

Ista netlista i seedovi **nisu** pouzdano zatvarali timing s ranijim HeAP
postavkama ``timingweight=10``, ``critexp=2`` bez rip-upa. Zato metapodaci sweepa
moraju bilježiti podešavanje place/route alata uz seed i hash netliste.

Nakon statičkog timinga provedena je stvarna DDR kvalifikacija na pločici s
Micron memorijom. Routing je prošao sekvencijalni test 1 MiB, puni rijetki test
aliasiranja 64 MiB, pseudoslučajni test u četiri regije, ponovljeni ``q``, stres
hrpe 40 MiB, Doom test memorije/timera i izvršavanje kopiranog RV32 koda iz DDR-a.
Nemojte novi routing označiti hardverski kvalificiranim samo na temelju nextpnr
timinga.

Za ponavljanje poznatog dobrog eksperimenta routinga nad već zamrznutom
odgovarajućom netlistom:

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

``SWEEP_SKIP_SYNTH=1`` koristite tek nakon provjere hasha zamrznute netliste i
svih metapodataka profila. Ponovna izgradnja preload monitora, profil DDR uređaja,
generirana LiteDRAM jezgra, takt, RTL promjena ili promjena alata za sintezu
poništava usporedbu sa zamrznutom netlistom i zahtijeva novu sintezu pa novi sweep.

Čuvanje ULX4M-LD bitstreama za hardverski test
----------------------------------------------

Za čuvanje ULX4M-LD bitstreama koji zadovoljava timing uključite pakiranje
u istom pozivu routinga. U Ubuntu/WSL Bashu odaberite ugrađeni FPGA i
odgovarajuću zamrznutu netlistu. Primjer s povijesnim postavkama seeda 2
(ne predstavlja novu hardversku kvalifikaciju):

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_PACK_BITSTREAMS=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

Sweep pakira istu routanu konfiguraciju uz IDCODE odabranog FPGA-a.
Nemojte ponovno routati s drugačijim postavkama samo radi izrade bitstreama.
Prije hardverskog testa provjerite hash netliste, postavke routinga, seed i
SHA256 bitstreama. U CI-u postavite ``retain_bitstreams=true``.

Lokalni sweep
-------------

Razdjelnik ciljeva je ``scripts/sweep-ecp5.sh``. Skripte za pojedine pločice
nude izravne ulazne točke:

.. code-block:: bash

   ./scripts/sweep-ecp5.sh --list-targets
   ./scripts/sweep-ulx3s-85f.sh 1-32
   ./scripts/sweep-ulx3s-12f.sh 1-32
   ./scripts/sweep-ulx3s-45f.sh 1-32
   ./scripts/sweep-ulx4m-ld.sh 1-32

``SWEEP_JOBS`` određuje lokalni paralelizam:

.. code-block:: bash

   SWEEP_JOBS=8 ./scripts/sweep-ulx4m-ld.sh 1-32

Jedan nextpnr proces može trošiti nekoliko stotina MiB memorije. Veći
``SWEEP_JOBS`` skraćuje vrijeme samo dok CPU, RAM, disk i host sustav mogu
podnijeti dodatno opterećenje.

.. _fig-concurrent-nextpnr-ecp5:

.. figure:: ../images/concurrent-nextpnr-ecp5.png
   :alt: Više paralelnih nextpnr-ecp5 procesa tijekom lokalnog sweepa
   :class: screenshot

   Lokalno je moguće paralelno routati više seedova. ``SWEEP_JOBS`` prilagodite
   stvarnim resursima računala.

Tijek normalno sintetizira jednom i isti netlist koristi za sve seedove.
``SWEEP_SKIP_SYNTH=1`` koristite samo ako postojeći netlist sigurno odgovara
trenutačnim izvorima, taktovima i opcijama.

GitHub Actions sweep
--------------------

Trenutačni workflow je
``.github/workflows/ulx4m-ld-seed-sweep.yml``. U sučelju se prikazuje kao
``FPGA seed sweep``, a birač cilja podržava ULX3S 85F, ULX3S 12F, ULX3S 45F,
ULX4M-LD 85F i ULX5M-GS bez HDMI-ja.

Workflow se ručno pokreće preko ``workflow_dispatch`` i namjerno odvaja sintezu
od routinga kako bi svi route jobovi koristili isti zamrznuti netlist.

Concurrency je grupiran po cilju i Git refu uz ``cancel-in-progress: false`` pa
novi run za isti cilj/ref ne služi za prekid već pokrenutog sweepa.

Podesive ciljne frekvencije, ECP5 model i HDMI izlaz
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Profil pločice, FPGA i fizički taktovi neovisne su postavke. Zadane
vrijednosti nisu dokaz hardverske kompatibilnosti ili zatvaranja timinga.
Svi ECP5 ciljevi workflowa koriste ``CABGA381``. Sistemske frekvencije su u MHz.

.. list-table::
   :header-rows: 1

   * - Cilj
     - Zadani FPGA
     - Sistem MHz
     - Pixel MHz
     - TMDS MHz
     - Raster
   * - ``ulx3s-85f``
     - ``LFE5U-85F-6``
     - ``25 (25/40/50)``
     - ``25``
     - ``125``
     - ``640x480``
   * - ``ulx3s-12f``
     - ``LFE5U-12F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx3s-45f``
     - ``LFE5U-45F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx4m-ld-85f``
     - ``LFE5UM-85F-8``
     - ``40 (25/40/50)``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx5m-gs``
     - ``GateMate``
     - ``12 (12/20/25)``
     - ``—``
     - ``—``
     - ``headless``

Resolver prihvaća LFE5U-85F i LFE5UM-85F brzinskih razreda 6/7/8 te
LFE5UM5G-85F razreda 8 za oba 85F profila. ULX3S-12F prihvaća i LFE5U-45F;
ULX3S-85F dopušta LFE5U-45F pokuse uz provjeru resursa. Kompaktni profil
ULX3S-45F prihvaća LFE5U-45F razreda 6/7/8. To je sweep cilj, ne hardverski
kvalificiran produkcijski Doom build. Odaberite stvarno ugrađeni čip;
ne programirajte neodgovarajući bitstream. Migraciju obitelji ili kućišta
provjerite fizički. Odabir čipa određuje nextpnr timing model i ecppack
IDCODE, ne taktove.

Svi ECP5 profili dijele otkrivanje taktova po parametrima PLL djelitelja i
povratne veze, izlaznim portovima i spojenim bitovima netlista, neovisno o
spljoštenim imenima instanci i FPGA obitelji. Završni nextpnr izvještaj mora
sadržavati svaki obavezni takt s odgovarajućim fizičkim ograničenjem
(tolerancija zaokruživanja 0,01 MHz). Domene jednake frekvencije nisu
zamjenjive. Nedostajući, nejasan ili pogrešno ograničen takt je greška,
ne običan timing FAIL. ULX4M dodatno zahtijeva fizički LiteDRAM korisnički
takt 60 MHz (minimalni Fmax 60,01 MHz) i inicijalizacijski takt 25 MHz.

CI eksperimentalni parametri ``sweep_*_target_mhz`` samo su dijagnostički;
``board-default`` koristi osnovni Fmax. Lokalno ``SWEEP_*_TARGET_MHZ`` može
povisiti kvalifikacijski prag, ali ne ispod minimuma profila. Ni jedno ne
mijenja PLL ni LPF/SDC ograničenja. Lokalni fizički sistemski takt određuju
``HAZARD3_ULX3S_85F_SYS_CLK_MHZ``, ``HAZARD3_ULX4M_SYS_CLK_MHZ`` i
``ULX5M_SYS_CLK_MHZ``. ``SWEEP_HDMI_OUTPUT_RESOLUTION`` samo provjerava
postojeći raster; interni framebuffer načini su zasebni.

Lokalno koristite ``ECP5_PNR_DEVICE``. Stariji override
``ECP5_PNR_SPEED_GRADE`` mijenja samo razred u istoj obitelji; izostavite
model ili provjerite podudaranje. Zadani ``ECP5_PNR_PACKAGE`` je ``CABGA381``.

Primjere pokrenite u Ubuntu/WSL Bashu, ne u PowerShellu ili CMD-u:

.. code-block:: bash

   ECP5_PNR_DEVICE=LFE5U-85F-6 SWEEP_JOBS=4 ./scripts/sweep-ulx4m-ld.sh 83-85
   ECP5_PNR_DEVICE=LFE5UM-85F-8 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 ./scripts/sweep-ulx3s-85f.sh 1-3
   python3 scripts/sweep-ecp5-clocks.py profile ulx4m-ld-85f 40

Sljedećih 25 parametara čini cijelo trenutačno sučelje ručnog pokretanja.
``router1`` je fiksan za ECP5, ``router2`` za GateMate; ostale napredne
postavke lokalni su pokusi, ne CI izbornici. CI HeAP težina je 10 osim
ULX4M-LD (30), eksponent 2, bez timing-driven rip-upa i alternativnih
Router2 težina.

.. list-table::
   :header-rows: 1
   :widths: 25 15 30 30

   * - Parametar
     - Zadano
     - Odabiri (— = slobodan unos)
     - Namjena
   * - ``breadcrumb``
     - —
     - —
     - Neobavezna oznaka naslova runa.
   * - ``target``
     - ``ulx3s-85f``
     - ``ulx3s-12f``, ``ulx3s-45f``, ``ulx3s-85f``, ``ulx4m-ld-85f``, ``ulx5m-gs``
     - Profil pločice/SoC-a.
   * - ``ecp5_fpga_part``
     - ``board-default``
     - ``board-default``, ``LFE5U-12F-6``, ``LFE5U-12F-7``, ``LFE5U-12F-8``, ``LFE5U-45F-6``, ``LFE5U-45F-7``, ``LFE5U-45F-8``, ``LFE5U-85F-6``, ``LFE5U-85F-7``, ``LFE5U-85F-8``, ``LFE5UM-85F-6``, ``LFE5UM-85F-7``, ``LFE5UM-85F-8``, ``LFE5UM5G-85F-8``
     - Točna oznaka ugrađenog FPGA-a; pravila su niže.
   * - ``seed_first``
     - ``1``
     - —
     - Prvi pozitivan 32-bitni predznačeni seed.
   * - ``seed_last``
     - ``50``
     - —
     - Zadnji uključeni seed; raspon ograničava matrica.
   * - ``max_parallel``
     - ``20``
     - ``4``, ``8``, ``12``, ``20``
     - Istodobni route jobovi.
   * - ``seeds_per_job``
     - ``2``
     - ``1``, ``2``, ``3``, ``4``, ``5``, ``9``
     - Serijski seedovi po jobu.
   * - ``retain_bitstreams``
     - ``false``
     - ``false``, ``true``
     - Čuva timing PASS bitstreamove; ECP5 predprovjera uvijek pakira.
   * - ``ulx3s_85f_sys_clk_mhz``
     - ``25``
     - ``25``, ``40``, ``50``
     - Fizički sistemski takt, samo ULX3S-85F.
   * - ``ulx3s_85f_50mhz_best_config``
     - ``false``
     - ``false``, ``true``
     - Eksperimentalni cache/SRAM profil, odbijen na trenutačnoj neeksperimentalnoj grani.
   * - ``hdmi_output_resolution``
     - ``board-default``
     - ``board-default``, ``640x480``, ``1024x600``
     - Samo postojeći raster, ne mijenja PLL.
   * - ``ulx3s_85f_extended_modes``
     - ``0``
     - ``1``, ``0``
     - Interni načini framebuffer-a, samo ULX3S-85F.
   * - ``ulx3s_12f_memory_profile``
     - ``32m``
     - ``32m``, ``64m``
     - Kompaktna SDRAM mapa 12F/45F.
   * - ``ulx4m_sys_clk_mhz``
     - ``40``
     - ``25``, ``40``, ``50``
     - Fizički sistemski takt, samo ULX4M-LD.
   * - ``ulx4m_litedram_cpu``
     - ``serv``
     - ``serv``, ``vexrisc``
     - CPU generirane LiteDRAM inicijalizacije.
   * - ``ulx4m_heap_timingweight``
     - ``30``
     - ``10``, ``20``, ``30``, ``40``
     - HeAP timing težina za ULX4M-LD.
   * - ``ulx5m_sys_clk_mhz``
     - ``12``
     - ``12``, ``20``, ``25``
     - Fizički sistemski takt, samo GateMate.
   * - ``ulx5m_heap_beta``
     - ``0.6``
     - ``0.4``, ``0.5``, ``0.6``, ``0.7``, ``0.8``
     - GateMate HeAP beta.
   * - ``sweep_sys_target_mhz``
     - ``board-default``
     - ``board-default``, ``12.00``, ``20.00``, ``25.00``, ``40.00``, ``50.00``, ``55.00``, ``60.00``
     - Dijagnostički Fmax prag, ne fizički takt.
   * - ``sweep_video_target_mhz``
     - ``board-default``
     - ``board-default``, ``25.00``, ``30.00``, ``50.00``, ``60.00``
     - Dijagnostički pixel Fmax prag.
   * - ``sweep_tmds_target_mhz``
     - ``board-default``
     - ``board-default``, ``125.00``, ``150.00``, ``200.00``, ``250.00``, ``300.00``
     - Dijagnostički TMDS Fmax prag.
   * - ``sweep_litedram_target_mhz``
     - ``60.01``
     - ``60.01``
     - Dijagnostički LiteDRAM korisnički Fmax.
   * - ``sweep_init_target_mhz``
     - ``25.00``
     - ``25.00``
     - Dijagnostički LiteDRAM inicijalizacijski Fmax.
   * - ``placer``
     - ``heap``
     - ``heap``, ``sa``
     - ECP5 placer; GateMate uvijek koristi heap.
   * - ``oss_cad_suite_version``
     - ``2026-12-05``
     - —
     - Jedna verzija za sintezu i routing (YYYY-MM-DD).

Za ECP5 prvi seed izvodi se sam u ``preflight``: routing, valjan izvještaj
taktova i packing moraju uspjeti čak i ako timing ne prolazi. Greška alata,
izvještaja ili packinga blokira preostalu matricu. Prvi seed računa se samo
jednom. Broj preostalih jobova je ceil((N-1)/seeds_per_job), najviše 256.
GateMate preskače predprovjeru i koristi ceil(N/seeds_per_job), također
najviše 256. ECP5 sweep jednog seeda preskače ostatak matrice. Zadani raspon
1–50 s dva seeda po jobu daje predprovjeru i 25 preostalih jobova.

Lokalni ``SWEEP_PACK_BITSTREAMS`` je zadano 1 (pakiranje PASS seedova),
0 preskače packing, a 2 pakira sve završene routeove za dijagnostiku.
CI predprovjera koristi 2, ali ne čuva timing FAIL bitstream; sljedeći ECP5
jobovi preskaču packing ako je ``retain_bitstreams=false``. GateMate packing
ostaje nepromijenjen.

Završni workflow zahtijeva potpun obuhvat, bez grešaka alata i barem jedan
osnovni timing PASS. Eksperimentalni PASS ne zamjenjuje taj uvjet.
``toolchain-performance.csv`` bilježi timing, trajanje i podrijetlo;
``toolchain-history-<board>`` spaja do pet nedavnih dostupnih povijesti
istog repozitorija, grane i pločice (te raniji pokušaj tekućeg runa ako
postoji). Traženo čuvanje je 90 dana, ovisno o pravilima repozitorija;
važne povijesti arhivirajte drugdje.

``monthly-fpga-seed-sweeps.yml`` pokreće se u 08:23 UTC prvog dana svakog
mjeseca (ili ručno), s ciljem ``develop``. Određuje najnoviji OSS CAD Suite,
pokreće svih pet pločica sa seedovima 1–260, dva seeda po jobu, četiri
paralelna route joba po pločici, bez čuvanja bitstreamova po seedu i uz
``breadcrumb=monthly``. Uspjeh dispatchera znači da su pokretanja uspjela,
ne da su child sweepovi prošli. Zasebni SERV bootloader sweep nije uključen.

Zašto dva seeda po GitHub jobu
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pojedini seed ponekad traje dramatično dulje od susjednih. Velike grupe seedova
omogućuju takvom sporom seedu da zadrži runner i odgodi više seedova iza sebe.
Vrlo male grupe povećavaju trošak checkouta, artefakata i pokretanja runnera.
Zadana vrijednost od dva seeda po jobu praktičan je kompromis koji ograničava
posljedice kvara.

Matrica koristi ``fail-fast: false`` pa jedna routing grupa ne otkazuje sve
ostale. To je važno za karakterizaciju: loš seed ne smije sakriti korisne
rezultate nepovezanih seedova.

Arhitektura jobova
------------------

Workflow ima pet logičkih cjelina: ``prepare``, ``preflight`` (ECP5),
``watch``, ``route`` i ``summarize``.

.. list-table:: Timeouti GitHub jobova
   :header-rows: 1
   :widths: 24 20 56

   * - Job
     - Timeout
     - Napomena
   * - ``prepare``
     - 90 min
     - Sinteza, provenance, matrica i objava zamrznutih ulaza.
   * - ``watch``
     - 360 min
     - Live collector artifacts rezultata.
   * - ``preflight``
     - 350 min
     - Prvi ECP5 seed, provjera izvještaja i packinga.
   * - ``route``
     - 350 min
     - Obuhvaća cijelu matrix grupu i sve serijske seedove u njoj.
   * - ``summarize``
     - 60 min
     - Preuzimanje, agregacija, provjera potpunosti i završni artifact.

Budući da timeout ``route`` joba pokriva cijelu grupu, velika vrijednost
``seeds_per_job`` postaje rizična ako više seedova dođe blizu svog watchdog
limita.

``prepare``: zamrzavanje eksperimenta
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``prepare`` provjerava parametre, postavlja alatni lanac, inicijalizira potrebne
podmodule, sintetizira cilj samo jednom, bilježi SHA256 netlista, Git revizije i
gitlinkove, verzije alata i parametre workflowa, generira matricu seed grupa te
objavljuje zamrznutu arhivu ulaza za routing.

Svaki route job ponovno provjerava SHA256 prije pokretanja nextpnr-a. Time se
sprječava usporedba različitih netlista unutar istog sweepa.

Zamrznuti ulazni artifact i artifacts pojedinih grupa trenutačno se čuvaju sedam
dana. Završni sažeti sweep artifact čuva se 14 dana; spremite ga drugdje kada
postane dugoročna projektna kontrolna točka.

``route``: neovisni runneri
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Svaki matrix job dobiva vlastiti Ubuntu runner; runneri ne dijele datotečni
sustav. Job preuzima zamrznutu arhivu, provjerava hash, vraća traženu verziju
nextpnr-a i serijski routa dodijeljene seedove uz ``SWEEP_JOBS=1`` i
``SWEEP_SKIP_SYNTH=1``.

Za svaki seed čuvaju se konzolni izlaz, route logovi, CSV rezultat, trajanje,
izlazni status, SHA256 netlista i po želji bitstream.

``watch``: live timing monitor
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Live monitor ne može izravno čitati druge GitHub runnere. Završene grupe zato
objavljuju male artifacts datoteke, a ``watch`` job prati nove artifacts i
ispisuje rezultate dok routing još traje.

.. code-block:: bash

   ./scripts/watch-ecp5-sweep-results.sh \
       "${SWEEP_TARGET}" \
       "${SWEEP_SEED_FIRST}" \
       "${SWEEP_SEED_LAST}" \
       "${SWEEP_SEEDS_PER_JOB}"

Primjer:

.. code-block:: text

   ------------------------------------------------------------
   LIVE TIMING RESULTS
   Timing-passing seeds: 16 19 49
   Progress: 22/260 seeds | 11/130 groups | 11/130 jobs
   Status: PASS=3 FAIL=19 TIMEOUT=0 OTHER=0
   PASS route duration: avg=388s | fastest=254s (seed 19) | slowest=582s (seed 49)
   Best PASS max MHz: sys=51.27 (seed 19) | video=81.07 (seed 19) | tmds=370.78 (seed 19)
   Timeout seeds: none
   Other/problem seeds: none
   ------------------------------------------------------------

Grupe mogu stići izvan numeričkog redoslijeda jer se brži jobovi završe prvi.
Istaknute metrike namjerno koriste samo ``PASS`` seedove. ``PASS route duration``
isključuje FAIL, TIMEOUT i OTHER rezultate, pa seed koji završi na watchdog
limitu ne može postati najsporiji uspješni route. ``Best PASS max MHz`` računa
maksimum svake domene samo među seedovima koji već prolaze sve obavezne timing
ciljeve. Pojedinačni retci grupa i dalje prikazuju FAIL i timeout rezultate kao
korisne dijagnostičke reference.

``summarize``: konačni rezultat
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Završni job preuzima sve grupe i zamrznute reference.
``scripts/summarize-ecp5-sweep.py`` generira Markdown/CSV sažetke, inventar i
SHA256 kontrolne sume te provjerava da svaki traženi seed ima rezultat ili
izričitu klasifikaciju timeouta/pogreške.

Timeouti i dugi seedovi
-----------------------

.. list-table:: Trenutačni watchdog limiti
   :header-rows: 1
   :widths: 32 22 46

   * - Limit
     - Vrijednost
     - Namjena
   * - Route timeout
     - ECP5: 7200 s; GateMate: 540 s
     - Ograničava interni nextpnr route.
   * - Route kill-after
     - 30 s
     - Eskalira prekid ako se proces ne zaustavi.
   * - Whole-seed timeout
     - ECP5: 7600 s; GateMate: 600 s
     - Ograničava cijelu sweep obradu jednog seeda.
   * - Whole-seed kill-after
     - 30 s
     - Eskalira prekid zaglavljenog seeda.
   * - GitHub route-job timeout
     - 350 min
     - Ograničava cijeli matrix job.

Watchdog statusi 124 i 137 bilježe se kao timeout i obrada se nastavlja sa
sljedećim seedom. Ostali neočekivani nenulti statusi ostaju stvarne pogreške
alata ili integracije.

Strategija odabira parametara
-----------------------------

Za novi netlist preporučeni redoslijed je:

#. Uspostaviti baseline seedovima 1-32 uz HeAP/Router1.
#. Iste seedove ponoviti za svaku kontroliranu usporedbu.
#. Najbolju jednu ili dvije konfiguracije proširiti na 1-128.
#. Puni 1-260 sweep pokrenuti tek kada konfiguracija opravdava trošak ili je
   potrebna šira statistika.

HeAP težine/eksponente, ``tmg_ripup`` i Router2 tretirajte kao eksperimente, a
ne zajamčena poboljšanja. SA prvo testirajte na malom skupu uz uključene
timeoute.

Za usporedbu CI alatnih lanaca ponovite istu konfiguraciju i seedove s drugom
``oss_cad_suite_version``. Obje faze koriste tu verziju; nova sinteza može
promijeniti hash netlista.

Tumačenje i reproducibilnost
----------------------------

``PASS`` znači da prolaze sve obavezne domene. ``FAIL`` znači da je routing
završen, ali najmanje jedna domena promašuje cilj. Timeout nije timing mjerenje.
``NO_RESULT`` i ``ERROR`` zahtijevaju pregled logova.

Prije usporedbe sweepova provjerite SHA256 netlista, cilj, taktove, profil
značajki, LiteDRAM jezgru, LPF ograničenja, nextpnr verziju, placer/router
postavke i isti skup seedova.

Nakon promjene generirane jezgre, primjerice promjene LiteDRAM geometrije
memorije, ponovno sintetizirajte i uspostavite novi seed baseline.


Kontrolni popis reproducibilnosti
---------------------------------

Prije usporedbe dva sweepa provjerite sve sljedeće:

* isti SHA256 sintetizirane netliste, osim ako je sinteza varijabla koja se ispituje;
* isti cilj i profil značajki specifičan za cilj;
* iste zahtjeve za taktovima;
* isti LiteDRAM CPU/generiranu jezgru kada se koristi ULX4M-LD;
* isti LPF/ograničenja;
* istu nextpnr verziju za routing;
* iste postavke place/route alata i dodatne argumente; i
* isti podskup seedova za kontrolirane A/B usporedbe.

Nakon promjene generirane jezgre, primjerice promjene LiteDRAM memorijskog
uređaja/geometrije, ponovno sintetizirajte i uspostavite novu referentnu liniju
seedova. Stari poredak seedova nije prenosiv na novu netlistu.

Savjeti za razvoj i česte zamke
-------------------------------

* Nemojte tumačiti ``--timing-allow-fail`` kao dopuštenje ili PASS timinga. Ono
  samo dopušta da routing završi kako bi sweep mogao prikupiti neuspjele timing
  vrijednosti.
* Nemojte birati seed prema maksimumu jedne taktne domene osim ako isti seed
  zadovoljava sve potrebne domene.
* Nemojte koristiti ``SWEEP_SKIP_SYNTH=1`` nakon promjene RTL-a, generirane
  jezgre, takta ili ograničenja osim ako je odgovarajuća netlista namjerno
  regenerirana.
* Držite ``seeds_per_job`` malim kada seedovi pokazuju dugačke repove trajanja.
  Velika serijska grupa može jedan patološki seed pretvoriti u višesatno
  kašnjenje.
* ``max_parallel`` je GitHub ograničenje konkurentnosti runnera, a ne broj
  nextpnr procesa unutar routing joba. Svaki routing job namjerno obrađuje jedan
  seed odjednom.
* Visoke lokalne vrijednosti ``SWEEP_JOBS`` mogu iscrpiti memoriju prije nego što
  iskorištenost CPU-a izgleda zasićeno.
* Bitstreamove čuvajte samo kada su potrebni. Timing dnevnici i CSV datoteke puno
  su manji i dovoljni za većinu istraživanja.
* Odabrani proizvodni kandidat testirajte na hardveru. Statičko zatvaranje
  timinga nužan je dokaz, ali kvalifikacija na razini pločice i dalje je važna.
* Sačuvajte završne artefakte sweepa kada rezultat postane projektna kontrolna
  točka; sadrže hashove, konfiguraciju, verzije alata i dokaze po seedu potrebne
  za kasniju reprodukciju ili reviziju rezultata.

Povezane datoteke
-----------------

.. code-block:: text

   .github/workflows/ulx4m-ld-seed-sweep.yml
   scripts/sweep-ecp5.sh
   scripts/sweep-ecp5-common.sh
   scripts/sweep-ulx3s-85f.sh
   scripts/sweep-ulx3s-12f.sh
   scripts/sweep-ulx4m-ld.sh
   scripts/watch-ecp5-sweep-results.sh
   scripts/summarize-ecp5-sweep.py

Vidi i :doc:`scripts` te :doc:`board-profiles`.

``WHOLE_SEED_TIMEOUT`` ili drugi timeout status
   Watchdog je zaustavio routing koji je prekoračio dopušteno vrijeme. To nije timing mjerenje i ne treba ga rangirati zajedno s dovršenim routinzima.

Vanjske reference
-----------------

* `RISC-V GCC XPACK <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_

* `nextpnr-ecp5 <https://github.com/YosysHQ/nextpnr>`_
