Što je novo
============

Pratite važne dodatke i izmjene dokumentacije projekta Hazard3-Doom, od
najnovijih prema najstarijima. Svaka stavka povezuje odgovarajuću stranicu
odabrane verzije dokumentacije. Ovo je dnevnik dokumentacije, ne izdanja softvera.

Povijesne stavke temelje se na datumima commitova i izmjenama datoteka iz
`Git povijesti dokumentacije
<https://github.com/gojimmypi/Hazard3-Doom/commits/develop/docs>`_. Datumi
označavaju commitove, a ne nužno objavu. Opisi sažimaju važne promjene; sitne
izmjene i promjene samo prijevoda uglavnom su izostavljene. Poveznice vode na
aktualne stranice odabrane verzije, a ne na povijesne snimke.

.. _whats-new-2026-12-22:

2026-12-22
----------

.. _whats-new-2026-12-22-01:

ULX5M-GS JP1 and POR_EN probe
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/por-probe` - SRAM-only diagnostic walkthrough,
  verified JP1 open and closed LED observations, and a separate cold-start
  screening procedure.

.. _whats-new-2026-12-10:

2026-12-10
----------

.. _whats-new-2026-12-10-01:

Videodemonstracije
~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`video-demos` - Poveznice na dvije videodemonstracije projekta Hazard3-Doom.

.. _whats-new-2026-12-04:

2026-12-04
----------

.. _whats-new-2026-12-04-01:

Renode simulacija
~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`walkthroughs/renode` - RISC-V instrukcije, CPU i virtualni
  GPIO bez hardvera, instalacija, ponovljiva izgradnja, regresijski izvještaji i
  CI; odgovarajući pojmovi na sva tri jezika.

.. _whats-new-2026-12-04-02:

Izgled i kopiranje koda
~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`index` - Svijetli, tamni i sustavski način prikaza,
  lokalizirane tipke za kopiranje koda i regresijski testovi prikaza.

.. _whats-new-2026-12-03:

2026-12-03
----------

.. _whats-new-2026-12-03-01:

wolfBoot sigurnosni inspektor
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/ghidra-wolfboot-inspector` - Usidreni inspektor,
  četiri kartice, dvosmjerna navigacija, boje statusa, sigurnosna obavijest i
  85 provjera modela / 16 headless provjera snimke.

.. _whats-new-2026-12-03-02:

wolfBoot mogućnosti uvoza
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/ghidra-wolfboot-import` - Prateća konfiguracija,
  automatski odabir algoritma, pamćenje, putovi, oznake procesora, CLI i analiza
  potpisanog Hazard3 blinky firmwarea.

.. _whats-new-2026-12-03-03:

wolfBoot izgradnja i testovi
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Zajedničke postavke
  izgradnje, izvorni pristup Gradlea, provjera arhiva i regresijski testovi.

.. _whats-new-2026-12-03-04:

Analiza potpisanog Blinkyja
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`walkthroughs/wolfboot-blinky` - Analiza potpisane slike.

.. _whats-new-2026-12-02:

2026-12-02
----------

.. _whats-new-2026-12-02-01:

Podrška za Ghidra 12.2
~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` i :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 i 12.2/JDK 25 na Windowsu; zasebne arhive,
  prilagodnici API-ja, kompatibilnost baza programa, izričit odabir JDK-a
  i GitHub Actions matrica za dvije verzije.

.. _whats-new-2026-12-02-02:

Instalacija Ghidre
~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra` - Preuzimanje Ghidre, instalacija
  u Windowsu i Linuxu/WSL-u, odabir JDK-a 21 i 25, paralelne instalacije i
  rješavanje problema; povezano iz wolfBoot vodiča.

.. _whats-new-2026-12-02-03:

Interaktivni pojmovnik
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`glossary` - Pojmovnik, automatske poveznice na prvoj
  pojavi pojma i lokalni prikaz definicija pri prelasku mišem ili fokusiranju.

.. _whats-new-2026-12-02-04:

Uvoz šifriranog firmwarea
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Izravni uvoz šifriranog
  firmwarea u Ghidru, izričit odabir algoritma, Browse za datoteke ključeva,
  opcionalni izvoz provjerenog nešifriranog sadržaja, podrijetlo šifriranih
  podataka, prošireni testovi i upute za osjetljive podatke.

.. _whats-new-2026-12-01:

2026-12-01
----------

.. _whats-new-2026-12-01-01:

Pregled šifriranog firmwarea
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Pregled ChaCha20 i AES-CTR
  šifriranih slika, formati ključa/IV-a, provjereni izvoz, vježba uvoza i
  mjere zaštite osjetljivih podataka.

.. _whats-new-2026-12-01-02:

Provjera sažetaka i potpisa
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Provjera SHA-256 sažetaka
  i Ed25519 potpisa, upstream i neovisni potpisani testni uzorci, odabir javnog
  ključa, stanja provjere, obuhvat sažimanja, boje kriptografskih polja,
  negativni slučajevi i regresijski testovi u Windowsu i Linuxu. Dopuštenje
  pokretanja uređaja nije provjereno.

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Opisuje isticanje
  kriptografskih polja u wolfBoot učitavaču. Samo isticanje ne dokazuje
  valjanost potpisa ni dopuštenje pokretanja.

.. _whats-new-2026-12-01-03:

Ghidra wolfBoot proširenje
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/ghidra-wolfboot` - Izgradnja i instalacija
  neovisnog učitavača za Ghidra 12.1.3, generiranje, pregled i uvoz sintetičke slike. Snimke
  zaslona, memorijsko mapiranje manifesta i korisnih podataka te pregled i
  izdvajanje u naredbenom retku. Upute za provjeru su u gornjoj izmjeni.

.. _whats-new-2026-12-01-04:

Poveznice za Ghidru i korisnički vodič
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/ghidra` - Razlikuje postojeće H3IMG
  proširenje od neovisnog wolfBoot učitavača i povezuje novi vodič.

* **Ažurirano:** :doc:`user-guide/index` - Dodaje wolfBoot vodič odjeljku
  za otklanjanje pogrešaka uz H3IMG i JTAG.

.. _whats-new-2026-12-01-05:

Dnevnik dokumentacije
~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`whats-new` - Uvodi ovaj dnevnik dokumentacije obrnutim
  kronološkim redoslijedom.

.. _whats-new-2026-12-01-06:

Upute za doprinos
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`contributing` - Dodaje upute za održavanje dnevnika
  dokumentacije.

.. Historical source commits: ca0cf9f7, 57ac8584, fe75b7b9

.. _whats-new-2026-11-30:

2026-11-30
----------

.. _whats-new-2026-11-30-01:

Vođene vježbe
~~~~~~~~~~~~~

* **Dodano:** :doc:`walkthroughs/index` - Vođene vježbe ugrađenih sustava s
  preduvjetima, naredbama, očekivanim opažanjima i kriterijima završetka.

.. _whats-new-2026-11-30-02:

Autentificirani Blinky
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`walkthroughs/wolfboot-blinky` - Vježba korak po korak:
  host izgradnja u izvornom Windowsu i WSL-u, RISC-V unakrsno prevođenje,
  izravno upravljanje LED-ovima, razvojni potpisni ključevi, autentificirano
  izvršavanje i testovi odbijanja pomoću OpenOCD-a i GDB-a na ULX3S-85F.
  Demonstracija autentificiranog izvršavanja u hlapljivoj memoriji, ne
  produkcijsko sigurno pokretanje.


.. Historical source commits: d435d9fe

.. _whats-new-2026-11-28:

2026-11-28
----------

.. _whats-new-2026-11-28-01:

Otkrivanje ECP5 taktova
~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/board-profiles` i
  :doc:`reference/timing-sweeps` - Generalizira otkrivanje naziva ECP5 taktova
  za vremensku analizu ULX3S i ULX4M.

.. Historical source commits: 35a13c5d

.. _whats-new-2026-11-25:

2026-11-25
----------

.. _whats-new-2026-11-25-01:

ULX5M učitavač
~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx5m/serv-bootloader` - Bilježi prvi
  funkcionalni ULX5M učitavač i ažurira upute za uporabu.

.. Historical source commits: 74db4037

.. _whats-new-2026-11-19:

2026-11-19
----------

.. _whats-new-2026-11-19-01:

Postavke FPGA i HDMI
~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/board-profiles`, :doc:`reference/scripts`,
  :doc:`reference/timing-sweeps`, :doc:`getting-started/build` i
  :doc:`architecture/video` - Opisuje podesive postavke FPGA komponente,
  kućišta, brzinskog razreda i HDMI-ja te postupke izgradnje i vremenskih
  pretraga.

.. Historical source commits: 1a4b257b

.. _whats-new-2026-11-04:

2026-11-04
----------

.. _whats-new-2026-11-04-01:

SAO raspored pinova
~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/sao` - Ispravlja raspored SAO pinova i
  dodaje ilustracije pina 1 konektora J1/J2 na ULX3S.

.. Historical source commits: 1d2e5c5a

.. _whats-new-2026-11-03:

2026-11-03
----------

.. _whats-new-2026-11-03-01:

Zadani ULX3S takt
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/board-profiles` i
  :doc:`getting-started/no-install` - Opisuje smanjeni zadani ULX3S takt i
  ECP5 brzinski razred 6 za LFE5U-85F-6BG381C.

.. Historical source commits: 32b3fd7d

.. _whats-new-2026-10-31:

2026-10-31
----------

.. _whats-new-2026-10-31-01:

Učitavač seed 160
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx5m/serv-bootloader` i
  :doc:`user-guide/bootloader` - Bilježi funkcionalni ULX5M-GS učitavač sa
  seed 160 i pripadajuće regresijske testove.

.. Historical source commits: 757c233e

.. _whats-new-2026-10-30:

2026-10-30
----------

.. _whats-new-2026-10-30-01:

Vodič za SERV učitavač
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/ulx5m/serv-bootloader` - Uvodi vodič za SERV
  učitavač tijekom testiranja ažuriranja cijelih slika.

.. _whats-new-2026-10-30-02:

Zaštićeni DFU upis
~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx5m/serv-bootloader`,
  :doc:`hardware/ulx5m/bringup` i :doc:`user-guide/bootloader` - Opisuje
  kvalifikaciju FWTF DFU seed 160 za prvi zaštićeni upis u flash, tada još u
  tijeku, i dodaje ilustracije konfiguracije SW1.

.. Historical source commits: 48de8198, d15db9c0

.. _whats-new-2026-10-29:

2026-10-29
----------

.. _whats-new-2026-10-29-01:

GateMate multiboot v72
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/ulx5m/multiboot-v72` - Bilježi rad na GateMate
  v72 multibootu prije testiranja v73 i nove vremenske pretrage.

.. Historical source commits: b14c2251

.. _whats-new-2026-10-28:

2026-10-28
----------

.. _whats-new-2026-10-28-01:

Konfiguracija ULX5M
~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx5m/bringup`, :doc:`hardware/ulx5m/index` i
  :doc:`user-guide/bootloader` - Proširuje opis načina rada učitavača i
  konfiguracije ULX5M pločice. Istoga je dana u repozitorij dodana shema
  ULX5M-GS v005.

.. _whats-new-2026-10-28-02:

HDMI I2CDriver
~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/i2cdriver` - Ažurira I2CDriver uz
  dokumentaciju ULX5M; istoga je dana dodana slika HDMI I2CDriver primjera.

.. Historical source commits: 5780438e

.. _whats-new-2026-10-23:

2026-10-23
----------

.. _whats-new-2026-10-23-01:

Pokretanje hardvera
~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/ulx3s/schematic-highlights` i
  :doc:`hardware/ulx5m/bringup` - Dodaje istaknute dijelove sheme ULX3S i
  bilješke o pokretanju ULX5M. Proširuje povezane hardverske reference.

.. Historical source commits: 3c73267d

.. _whats-new-2026-10-21:

2026-10-21
----------

.. _whats-new-2026-10-21-01:

ULX5M napajanje i otklanjanje problema
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx5m/index`, :doc:`hardware/index` i
  :doc:`troubleshooting` - Proširuje hardverske bilješke ULX5M, ilustracije
  USB napajanja nosive pločice i otklanjanje problema uz pretragu seedova
  učitavača.

.. Historical source commits: 1ecf6d78

.. _whats-new-2026-10-20:

2026-10-20
----------

.. _whats-new-2026-10-20-01:

Hardverski vodič ULX5M
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/ulx5m/index` - Uvodi hardversku dokumentaciju
  ULX5M.

.. Historical source commits: f10cc3d5

.. _whats-new-2026-10-18:

2026-10-18
----------

.. _whats-new-2026-10-18-01:

Oporavak i sigurnosne kopije flasha
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/bootloader`, :doc:`troubleshooting` i
  :doc:`reference/scripts` - Bilježi provjerenu JEDEC dijagnostiku, provjeru
  čitanja flasha, postupke oporavka i validirane ULX5M sigurnosne kopije
  flasha od 4 MiB.

.. Historical source commits: ce91f794, 335aac58

.. _whats-new-2026-10-17:

2026-10-17
----------

.. _whats-new-2026-10-17-01:

Vremenska analiza učitavača na 48 MHz
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/bootloader` i :doc:`troubleshooting` -
  Bilježi prvi uspješan vremenski rezultat ULX5M učitavača na 48 MHz.

.. Historical source commits: 6c4bd02a

.. _whats-new-2026-10-12:

2026-10-12
----------

.. _whats-new-2026-10-12-01:

CoreMark
~~~~~~~~

* **Dodano:** :doc:`user-guide/coremark` - Uvodi dokumentaciju CoreMark
  mjerenja performansi.

.. _whats-new-2026-10-12-02:

Otklanjanje pogrešaka i skripte
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/jtag-debugging` i :doc:`reference/scripts` -
  Ažurira reference za otklanjanje pogrešaka i skripte uz CoreMark
  dokumentaciju.

.. _whats-new-2026-10-12-03:

Ghidra H3IMG proširenje
~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/ghidra` i :doc:`reference/h3img-format` - Uvodi
  Ghidra H3IMG proširenje i referencu formata spremnika izvršnog sadržaja.

.. _whats-new-2026-10-12-04:

Device Tool u pregledniku
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/web-tool` - Ažurira dokumentaciju Device
  Toola u pregledniku uz H3IMG proširenje.

.. Historical source commits: 2ad8f5aa, ac9c6713

.. _whats-new-2026-10-11:

2026-10-11
----------

.. _whats-new-2026-10-11-01:

ECP5 usmjeravanje i seedovi
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/board-profiles`,
  :doc:`reference/timing-sweeps`, :doc:`reference/scripts`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`getting-started/build` i
  :doc:`user-guide/build` - Opisuje poboljšane zadane postavke ECP5
  usmjeravanja i dosljedne seedove u postupcima izgradnje za pojedine pločice.

.. Historical source commits: 9b646ec6

.. _whats-new-2026-10-05:

2026-10-05
----------

.. _whats-new-2026-10-05-01:

ULX4M JTAG otklanjanje pogrešaka
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/jtag-debugging` i :doc:`troubleshooting` -
  Opisuje početno ULX4M-LD JTAG otklanjanje pogrešaka pomoću VisualGDB-a.

.. Historical source commits: 611c548f

.. _whats-new-2026-10-01:

2026-10-01
----------

.. _whats-new-2026-10-01-01:

Višeplatformski alati
~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/prerequisites`,
  :doc:`getting-started/quick-start`, :doc:`troubleshooting` i
  :doc:`reference/apb-peripherals` - Poboljšava upute za otkrivanje i
  instalaciju alata na različitim platformama.

.. Historical source commits: 5db06b8f

.. _whats-new-2026-09-29:

2026-09-29
----------

.. _whats-new-2026-09-29-01:

Linux i OSS CAD Suite
~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/index`, :doc:`getting-started/build`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/programming` i
  :doc:`troubleshooting` - Pojašnjava postavljanje Linuxa i OSS CAD Suitea te
  usklađuje francusku i hrvatsku dokumentaciju.

.. Historical source commits: 3cecc3ee

.. _whats-new-2026-09-21:

2026-09-21
----------

.. _whats-new-2026-09-21-01:

APB periferije
~~~~~~~~~~~~~~

* **Dodano:** :doc:`reference/apb-peripherals` - Uvodi referencu memorijski
  mapiranih APB periferija.

.. _whats-new-2026-09-21-02:

Prelazak na H3IMG
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/memory-map`,
  :doc:`getting-started/no-install`, :doc:`user-guide/doom`,
  :doc:`user-guide/sd-card`, :doc:`user-guide/monitor`,
  :doc:`user-guide/web-tool` i :doc:`user-guide/bootloader` - Opisuje prelazak
  s .h3d na .h3img pri učitavanju firmwarea, pohrani, uporabi alata u
  pregledniku i pokretanju.

.. Historical source commits: 4aa74893

.. _whats-new-2026-09-17:

2026-09-17
----------

.. _whats-new-2026-09-17-01:

JTAG i UART pinovi
~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/pinouts`, :doc:`user-guide/jtag-debugging`,
  :doc:`getting-started/no-install` i :doc:`user-guide/web-flasher` - Dodaje
  ilustracije ULX3S JTAG i UART pinova te pojašnjava ožičenje i programiranje.

.. _whats-new-2026-09-17-02:

Početak bez instalacije
~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`getting-started/no-install` - Uvodi početak rada samo u
  pregledniku s unaprijed izgrađenim datotekama, FPGA programiranjem i
  učitavanjem firmwarea i IWAD-a.

.. Historical source commits: 3268b225, 4a9888b5

.. _whats-new-2026-09-16:

2026-09-16
----------

.. _whats-new-2026-09-16-01:

Verzija OSS CAD Suitea
~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/build` i :doc:`user-guide/bootloader` -
  Utvrđuje dokumentiranu verziju OSS CAD Suitea na 2026-09-14; riječ je o
  povijesnom odabiru, ne aktualnoj preporuci.

.. _whats-new-2026-09-16-02:

Popis slika
~~~~~~~~~~~

* **Dodano:** :doc:`reference/figures` - Dodaje popis slika i pripadajuće
  reference.

.. Historical source commits: f12d091b, b1ffe4a6

.. _whats-new-2026-09-15:

2026-09-15
----------

.. _whats-new-2026-09-15-01:

Vodič za raspored pinova
~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/pinouts` - Uvodi poseban vodič za raspored
  pinova pločica.

.. _whats-new-2026-09-15-02:

Hardverske ilustracije
~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx4m/pinout-and-revisions`, :doc:`hardware/ulx4m/memory` i
  :doc:`user-guide/jtag-debugging` - Proširuje ilustracije i poveznice za
  hardver, memoriju i otklanjanje pogrešaka, uključujući usporedbu ECP5 i
  raspored pinova ULX4M-LD.

.. Historical source commits: 79c72de5

.. _whats-new-2026-09-14:

2026-09-14
----------

.. _whats-new-2026-09-14-01:

Provjera sistemskih zahtjeva
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/quick-start` - Dodaje skriptu za
  provjeru sistemskih zahtjeva u upute za brzi početak.

.. _whats-new-2026-09-14-02:

Otkrivanje operacijskog sustava
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/web-flasher` - Opisuje otkrivanje
  operacijskog sustava u web programatoru.

.. _whats-new-2026-09-14-03:

Izvorni Hazard3 priručnik
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/hazard3/index` i
  :doc:`architecture/hazard3/isa-and-configuration` - Uključuje izvornu
  dokumentaciju procesora Hazard3 u priručnik projekta.

.. Historical source commits: 8374220e, 4b1ba1b2, 69ec9aee

.. _whats-new-2026-09-13:

2026-09-13
----------

.. _whats-new-2026-09-13-01:

Web alati i otklanjanje problema
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/web-tool`, :doc:`user-guide/web-flasher`,
  :doc:`user-guide/web-serial`, :doc:`getting-started/quick-start` i
  :doc:`troubleshooting` - Ažurira upute za Device Tool, postupke
  programiranja i serijske komunikacije te otklanjanje problema.

.. _whats-new-2026-09-13-02:

H3SNIP1 protokol
~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/web-serial` - Pojašnjava H3SNIP1 protokol.

.. Historical source commits: 1656151a, fa0a249e

.. _whats-new-2026-09-12:

2026-09-12
----------

.. _whats-new-2026-09-12-01:

Revizija izvornog koda Hazard3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/source-tour` i :doc:`architecture/repositories` -
  Parametrizira reference na commit Hazard3 podmodula kako bi arhitekturni
  vodič pratio odabranu reviziju.

.. Historical source commits: 97c1c426

.. _whats-new-2026-09-11:

2026-09-11
----------

.. _whats-new-2026-09-11-01:

USB i VM otklanjanje problema
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`troubleshooting`, :doc:`getting-started/vm-tips`,
  :doc:`getting-started/prerequisites`, :doc:`user-guide/jtag-debugging` i
  :doc:`user-guide/web-tool` - Proširuje otklanjanje USB problema i upute za
  postavljanje domaćina i virtualnih strojeva.

.. _whats-new-2026-09-11-02:

Vodič za izgradnju
~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/build` - Uvodi poseban korisnički vodič za
  izgradnju.

.. _whats-new-2026-09-11-03:

I2C SAO
~~~~~~~

* **Ažurirano:** :doc:`user-guide/sao` i :doc:`getting-started/quick-start` -
  Poboljšava dokumentaciju I2C SAO i povezane upute za brzi početak.

.. Historical source commits: cee189cc, 0904edd0, a036d67c

.. _whats-new-2026-09-10:

2026-09-10
----------

.. _whats-new-2026-09-10-01:

Hardverski vodič ULX3S
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/ulx3s/index`,
  :doc:`hardware/ulx3s/overview-and-variants`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`hardware/ulx3s/memory`,
  :doc:`hardware/ulx3s/boot-and-flash`, :doc:`hardware/ulx3s/interfaces`,
  :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx3s/video-and-storage` i :doc:`hardware/ulx3s/sources` -
  Uvodi cjelovit hardverski vodič ULX3S.

.. _whats-new-2026-09-10-02:

Virtualni strojevi
~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`getting-started/vm-tips` - Dodaje upute za postavljanje
  virtualnih strojeva.

.. _whats-new-2026-09-10-03:

Zahtjevi i sheme
~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/prerequisites`,
  :doc:`hardware/ulx4m/sources` i :doc:`troubleshooting` - Proširuje sistemske
  zahtjeve i hardverske reference, uključujući sheme ULX4M.

.. Historical source commits: 8590e3a5, ff85eda0

.. _whats-new-2026-09-06:

2026-09-06
----------

.. _whats-new-2026-09-06-01:

Vodič za Device Tool
~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/web-tool` - Uvodi vodič za Device Tool u
  pregledniku i integrirane postupke programiranja i serijske komunikacije.

.. _whats-new-2026-09-06-02:

Seedovi izgradnje
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/build`, :doc:`reference/board-profiles`
  i :doc:`reference/scripts` - Ažurira upute za izgradnju i seedove pojedinih
  pločica za izdanje.

.. Historical source commits: da2371a1, b0b51d47

.. _whats-new-2026-09-05:

2026-09-05
----------

.. _whats-new-2026-09-05-01:

Tiny Tapeout
~~~~~~~~~~~~

* **Dodano:** :doc:`getting-started/tiny-tapeout-ulx3s` - Uvodi Tiny Tapeout
  FPGA postupak za ULX3S.

.. _whats-new-2026-09-05-02:

Hardverski vodič ULX4M
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`hardware/index`, :doc:`hardware/ulx4m/index`,
  :doc:`hardware/ulx4m/overview-and-variants`,
  :doc:`hardware/ulx4m/fpga-and-clocking`, :doc:`hardware/ulx4m/memory`,
  :doc:`hardware/ulx4m/boot-and-flash`, :doc:`hardware/ulx4m/interfaces`,
  :doc:`hardware/ulx4m/pinout-and-revisions`,
  :doc:`hardware/ulx4m/video-and-storage` i :doc:`hardware/ulx4m/sources` -
  Uvodi odjeljak hardverske dokumentacije i cjelovit hardverski vodič ULX4M.

.. Historical source commits: 2989baf0, 2358e2ae

.. _whats-new-2026-09-03:

2026-09-03
----------

.. _whats-new-2026-09-03-01:

DFU učitavač
~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/bootloader` - Uvodi dokumentaciju DFU učitavača
  s referencama za programiranje i otklanjanje pogrešaka.

.. _whats-new-2026-09-03-02:

ULX4M DDR3
~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration`,
  :doc:`architecture/memory-map`, :doc:`reference/board-profiles` i
  :doc:`reference/timing-sweeps` - Proširuje integraciju DDR3 na ULX4M,
  memorijsku mapu i reference za pojedine pločice.

.. Historical source commits: 3292ae0c, cfa207e3

.. _whats-new-2026-09-02:

2026-09-02
----------

.. _whats-new-2026-09-02-01:

Metrike vremenske analize
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/timing-sweeps` - Precizira metrike vremenskih
  pretraga i uporabu uspješnih seedova.

.. Historical source commits: f87f01a4

.. _whats-new-2026-08-31:

2026-08-31
----------

.. _whats-new-2026-08-31-01:

Vremenske pretrage i seedovi
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`reference/timing-sweeps` - Uvodi dokumentaciju vremenskih
  pretraga za ponovljive FPGA pokuse smještanja i usmjeravanja.

.. Historical source commits: 55f3bb61

.. _whats-new-2026-08-30:

2026-08-30
----------

.. _whats-new-2026-08-30-01:

Pregled projekta
~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`about/index` - Uvodi poseban pregled projekta.

.. _whats-new-2026-08-30-02:

Integracija ULX4M
~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration` i
  :doc:`reference/board-profiles` - Ažurira integraciju procesora i profile
  ULX4M pločica.

.. Historical source commits: bb47a4e5

.. _whats-new-2026-08-28:

2026-08-28
----------

.. _whats-new-2026-08-28-01:

Izgradnja i programiranje
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`getting-started/build`,
  :doc:`getting-started/quick-start`, :doc:`reference/board-profiles`,
  :doc:`reference/scripts` i :doc:`user-guide/web-flasher` - Usklađuje upute
  za izgradnju, pločice i programiranje s nedavnim promjenama projekta.

.. _whats-new-2026-08-28-02:

Francuska i hrvatska lokalizacija
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dokumentacija:** Rad na francuskoj i hrvatskoj lokalizaciji zabilježen je
  u Git povijesti toga datuma.

.. Historical source commits: 0e6cf996

.. _whats-new-2026-08-26:

2026-08-26
----------

.. _whats-new-2026-08-26-01:

Uporaba skripti
~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`reference/scripts`, :doc:`reference/board-profiles`,
  :doc:`getting-started/build` i :doc:`user-guide/web-flasher` - Ažurira
  uporabu skripti i povezanu dokumentaciju izgradnje i programiranja.

.. _whats-new-2026-08-26-02:

Otklanjanje problema praznog zaslona
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`faq` - Dodaje savjete za otklanjanje problema praznog
  zaslona i izvršavanja na ciljnom uređaju.

.. Historical source commits: fef116ed, e96e0a11

.. _whats-new-2026-08-22:

2026-08-22
----------

.. _whats-new-2026-08-22-01:

USB upravljački programi i serijska veza
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/web-flasher`, :doc:`user-guide/web-serial`,
  :doc:`troubleshooting` i :doc:`user-guide/jtag-debugging` - Proširuje upute
  za WebUSB, Web Serial, WinUSB i USB upravljačke programe.

.. Historical source commits: 2e88d9fc

.. _whats-new-2026-08-21:

2026-08-21
----------

.. _whats-new-2026-08-21-01:

Web FPGA programiranje
~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/web-flasher` i :doc:`faq` - Uvodi dokumentaciju
  USB FPGA programiranja u pregledniku i česta pitanja.

.. Historical source commits: 8327d060

.. _whats-new-2026-08-20:

2026-08-20
----------

.. _whats-new-2026-08-20-01:

Web Serial konzola
~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/web-serial` - Uvodi dokumentaciju UART konzole
  u pregledniku.

.. _whats-new-2026-08-20-02:

Video i naredbe monitora
~~~~~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`architecture/video`, :doc:`user-guide/monitor`,
  :doc:`user-guide/doom`, :doc:`user-guide/i2cdriver` i
  :doc:`reference/commands` - Ažurira dokumentaciju videa, monitora i
  aplikacija uz podršku za Web Serial.

.. Historical source commits: 04a2f615

.. _whats-new-2026-08-19:

2026-08-19
----------

.. _whats-new-2026-08-19-01:

Arhitektura Hazard3
~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/overview`,
  :doc:`architecture/hazard3/isa-and-configuration`,
  :doc:`architecture/hazard3/pipeline`,
  :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/traps-and-interrupts`,
  :doc:`architecture/hazard3/debug`,
  :doc:`architecture/hazard3/project-integration` i
  :doc:`architecture/hazard3/source-tour` - Uvodi detaljnu referencu
  arhitekture procesora Hazard3: ISA, cjevovod, sabirnica, iznimke,
  otklanjanje pogrešaka, integracija i pregled izvornog koda.

.. Historical source commits: 8a18749e

.. _whats-new-2026-08-17:

2026-08-17
----------

.. _whats-new-2026-08-17-01:

I2CDriver
~~~~~~~~~

* **Dodano:** :doc:`user-guide/i2cdriver` - Uvodi I2CDriver dokumentaciju i
  interaktivne funkcije I2C dijagnostike.

.. _whats-new-2026-08-17-02:

I2C naredbe monitora
~~~~~~~~~~~~~~~~~~~~

* **Ažurirano:** :doc:`user-guide/sao`, :doc:`user-guide/monitor`,
  :doc:`architecture/video` i :doc:`reference/commands` - Ažurira naredbe
  monitora povezane s I2C te SAO i video dokumentaciju.

.. _whats-new-2026-08-17-03:

Prvi Read the Docs priručnik
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`index`, :doc:`getting-started/index`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/quick-start`,
  :doc:`getting-started/build` i :doc:`getting-started/programming` - Prvi
  Read the Docs priručnik s preduvjetima, početkom rada, izgradnjom i
  programiranjem.

.. _whats-new-2026-08-17-04:

Arhitektura sustava
~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`architecture/index`, :doc:`architecture/system`,
  :doc:`architecture/memory-map`, :doc:`architecture/repositories` i
  :doc:`architecture/video` - Početna dokumentacija arhitekture sustava,
  memorijske mape, repozitorija i videa.

.. _whats-new-2026-08-17-05:

Prvi korisnički vodič
~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`user-guide/index`, :doc:`user-guide/doom`,
  :doc:`user-guide/monitor`, :doc:`user-guide/jtag-debugging`,
  :doc:`user-guide/sao` i :doc:`user-guide/sd-card` - Prvi korisnički vodič za
  Doom, rad monitora, JTAG otklanjanje pogrešaka, SAO i SD kartice.

.. _whats-new-2026-08-17-06:

Prvi referentni priručnik
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Dodano:** :doc:`reference/index`, :doc:`reference/board-profiles`,
  :doc:`reference/commands`, :doc:`reference/scripts`, :doc:`troubleshooting`
  i :doc:`contributing` - Početni profili pločica, naredbe monitora, skripte i
  upute za otklanjanje problema i doprinos projektu.

.. Historical source commits: 776cac75, 8f265a41
