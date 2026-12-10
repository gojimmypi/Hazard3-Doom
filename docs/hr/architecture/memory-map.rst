Memorijska mapa
===============

Adrese na ovoj stranici pripadaju **SoC integraciji** Hazard3-Dooma, a ne
RISC-V ISA-i ili fiksnoj memorijskoj mapi procesora Hazard3. Hazard3 izdaje
obične instrukcijske/podatkovne transakcije; okolni SoC dekodira ove fizičke
adresne prozore. Pogledajte :doc:`hazard3/memory-and-bus` za granicu CPU/sabirnica.


APB prostor perifernih uredjaja
-------------------------------

CPU adrese koje pocinju s ``0x40000000`` prolaze kroz SoC AHB-na-APB most.
Trenutna integracija sadrzi APB periferije za timer, UART, GPIO, SAO,
micro-SD SPI i HDMI/video. Pogledajte :doc:`../reference/apb-peripherals` za
prozore dekodera, potpunu mapu registara, definicije bitova i samostalne C
primjere.

Interni SRAM
------------

Na ULX3S 85F i ULX4M-LD, ECP5 EBR SRAM od 128 KiB podijeljen je ovako:

.. list-table::
   :header-rows: 1

   * - Raspon
     - Namjena
   * - ``0x00000000-0x0000FFFF``
     - Rezidentni monitor, trapovi i monitor/Doom stog.
   * - ``0x00010000-0x0001F9FF``
     - Doom indeksirani radni zaslon 320x200.
   * - ``0x0001FA00-0x0001FFFF``
     - Neiskorišteni interni SRAM.

Regije povezivača i ELF segmenti firmwarea
------------------------------------------

Gornja mapa internog SRAM-a vrijedi za rezidentni monitor na ULX3S 85F i
ULX4M-LD. Kompaktni ULX3S 12F umjesto toga sadrži mali bootstrap u EBR-u od
1 KiB, a puni monitor učitava se u SDRAM. Regije u nastavku predstavljaju
rezervirana područja, a ne stvarne veličine povezanih izvršnih datoteka.

.. list-table::
   :header-rows: 1

   * - Firmware / skripta povezivača
     - Regija (uključive granice)
     - Ulazna adresa
   * - Monitor ULX3S 85F / ULX4M-LD (``src/link.ld``)
     - ``0x00000000-0x0000FFFF`` (64 KiB)
     - ``0x00000040``
   * - Monitor ULX3S 12F (``src/link-12f-sdram.ld``)
     - ``0x20000000-0x2003FFFF`` (256 KiB)
     - ``0x20000040``
   * - Doom slika (``doom/doom_image_link.ld``)
     - ``0x20100000-0x203FFFFF`` (3 MiB)
     - ``0x20100000``

Bootstrap za ULX3S 12F započinje na ``0x00000040``; pogledajte
:doc:`../getting-started/build` za učitavanje monitora u SDRAM.

Skripte povezivača za monitor i Doom definiraju eksplicitna ELF programska
zaglavlja (``PHDRS``) s odvojenim segmentima :term:`PT_LOAD`:

.. list-table::
   :header-rows: 1

   * - Segment
     - ELF zastavice
     - Sadržaj
   * - ``text``
     - ``FLAGS(5)`` (RX; R E u readelfu)
     - Izvršni kod, vektori monitora i podaci samo za čitanje.
   * - ``data``
     - ``FLAGS(6)`` (RW)
     - Inicijalizirani zapisivi podaci i neinicijalizirani podaci (BSS).

BSS zauzima memoriju, ali njegova sekcija nema podatke u ELF datoteci.
Firmware bez alociranih zapisivih podataka može imati samo RX segment za
učitavanje, kao bootstrap za 12F. Granica RX/RW ovisi o veličinama povezanih
sekcija; nije fiksna adresna granica SoC-a. Ova programska zaglavlja opisuju
predviđene ELF dozvole učitavanja bez promjene rezerviranih memorijskih regija
povezivača. Ne konfiguriraju hardversku zaštitu memorije niti nameću ograničenja
pisanja ili izvršavanja u RAM-u. Pogledajte :doc:`../reference/scripts` za
provjeru ELF-a i :doc:`../reference/h3img-format` za pakiranu Doom sliku.

SDRAM profil od 64 MiB
----------------------

Koriste ga ULX3S 85F i ULX4M-LD 85F. ULX3S 12F također podržava ovaj
izborni profil ako ima odgovarajući SDRAM:

.. list-table::
   :header-rows: 1

   * - Raspon
     - Namjena
   * - ``0x20000000-0x23FFFFFF``
     - Fizička vanjska memorija od 64 MiB.
   * - ``0x24000000-0x27FFFFFF``
     - Nekeshirani dijagnostički alias.
   * - ``0x20100000-0x203FFFFF``
     - Keshirana povezana Doom slika.
   * - ``0x20400000-0x22BFFFFF``
     - Keshirani Doom heap i zone memorija.
   * - ``0x22C00000-0x23BFFFFF``
     - Keshirana IWAD rezervacija, 16 MiB.
   * - ``0x23C00000-0x23FFFFFF``
     - Nekeshirana video rezervacija.

Za ULX4M-LD ovo je **softverski vidljiv profil od 64 MiB**, a ne fizički kapacitet DDR3 čipa. Trenutačno kvalificirana Micron ``MT41K512M16HA`` populacija je x16 uređaj od 8 Gbit (1 GiB), a projekt podržava i manju Alliance ``AS4C256M16D3`` populaciju kroz zasebno generirani LiteDRAM profil. Hazard3-Doom namjerno koristi samo gore navedeni raspon od 64 MiB kako bi softverska memorijska mapa ostala stabilna između tih populacija pločica.

SDRAM profil od 32 MiB
----------------------

Koriste ga ULX4M-LS 85F i ULX3S 12F (zadani profil):

.. list-table::
   :header-rows: 1

   * - Raspon
     - Namjena
   * - ``0x20000000-0x21FFFFFF``
     - Fizički SDRAM od 32 MiB.
   * - ``0x24000000-0x25FFFFFF``
     - Nekeshirani dijagnostički alias.
   * - ``0x20100000-0x203FFFFF``
     - Keshirana povezana Doom slika.
   * - ``0x20400000-0x20FFFFFF``
     - Keshirani Doom heap, 12 MiB.
   * - ``0x21000000-0x21BFFFFF``
     - Keshirana IWAD rezervacija, 12 MiB.
   * - ``0x21C00000-0x21FFFFFF``
     - Nekeshirana video rezervacija.
