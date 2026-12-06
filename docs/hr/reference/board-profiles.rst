Profili pločica
===============

.. list-table::
   :header-rows: 1
   :widths: 18 16 28 14 24

   * - Pločica
     - Memorijski profil
     - Vanjska memorija/kontroler
     - Sistemski takt
     - Napomena o videu/buildu
   * - ULX3S 85F
     - ``64m``
     - 16-bitni SDR SDRAM; izvorni ``ahb_sdram`` put kontrolera
     - 25 MHz zadano; 40/50 MHz eksperimentalno
     - 320x200 zadano; dostupni su prošireni načini
   * - ULX3S 12F
     - ``32m`` zadano; ``64m`` opcionalno
     - 16-bitni SDR SDRAM; izvorni ``ahb_sdram`` put kontrolera
     - 40 MHz
     - Kompaktni 320x200 SDRAM scanout
   * - ULX4M-LD 85F
     - ``64m``
     - Micron ``MT41K512M16HA`` ili Alliance ``AS4C256M16D3`` DDR3/DDR3L profil; ``ahb_litedram`` + generirani LiteDRAM/``ECP5DDRPHY``
     - 40 MHz CPU/AHB; 60 MHz LiteDRAM korisnički port; 25 MHz referenca/init
     - Micron hardverski kvalificiran; generirani profili specifični za komponentu
   * - ULX4M-LS 85F
     - ``32m``
     - 32 MiB 16-bitni SDR SDRAM; izvorni ``ahb_sdram`` put kontrolera
     - 50 MHz
     - Izvorni SDR memorijski put

Monitor, povezana Doom slika i SDRAM memorijska mapa moraju se slagati oko
memorijskog profila. Potpuni omotači za build pločica automatski postavljaju
profil i takt specifičan za cilj.

Zadane nextpnr postavke routanja
--------------------------------

Build i sweep skripte koriste zadane vrijednosti za pojedine pločice iz
``scripts/ecp5-board-defaults.sh``. Vrijednosti su izravno uključene iz te
datoteke:

.. literalinclude:: ../../scripts/ecp5-board-defaults.sh
   :language: bash
   :start-at: ULX3S_12F_DEFAULT_NEXTPNR_SEED=
   :end-at: ULX4M_LD_85F_DEFAULT_NEXTPNR_HEAP_TIMINGWEIGHT=

``NEXTPNR_SEED`` i dalje može nadjačati zadani seed odabrane pločice za izričiti
route. Ove su vrijednosti release baseline, a ne trajni optimum.

.. warning::

   Zadani nextpnr FPGA tip za ULX3S 85F u izdanju ``v0.2.0`` jest
   ``--um5g-85k``; za predviđeni ``LFE5U-85F-6`` potreban je
   ``--85k --speed 6`` (kućište ``CABGA381``). Rezultati timinga dobiveni
   pogrešnom postavkom ne potvrđuju zadovoljavanje vremenskih zahtjeva
   za predviđeni FPGA. Trenutačni ECP5 helper koristi ``--85k --speed 6``. Vidi `Hazard3-Doom #21 <https://github.com/ulx3s/Hazard3-Doom/issues/21>`_ i
   `Hazard3 #10 <https://github.com/ulx3s/Hazard3/issues/10>`_.

Zadani ECP5 čipovi su ``LFE5U-85F-6`` (ULX3S-85F), ``LFE5U-12F-6``
(ULX3S-12F), ``LFE5U-45F-6`` (kompaktni ULX3S-45F sweep) i
``LFE5UM-85F-8`` (ULX4M-LD). Oba 85F profila prihvaćaju 85F varijante
LFE5U, LFE5UM i LFE5UM5G podržanih brzinskih razreda. Ugrađeni čip odaberite
lokalno kroz ``ECP5_PNR_DEVICE`` ili u CI-u kroz ``ecp5_fpga_part``,
neovisno o pločici i taktovima. Zadano kućište je ``CABGA381``. Fizička
kompatibilnost i hardverska kvalifikacija zasebne su provjere. HDMI je 640x480
za ULX3S-85F, 1024x600 za 12F/45F/ULX4M-LD. Vidi :doc:`timing-sweeps`
za sve opcije i zajedničko otkrivanje taktova.

Trenutačna FPGA provjera
------------------------

Sljedeći rezultati routanja koriste OSS CAD Suite ``2026-12-05`` (Yosys
``0.71+207`` / ``1813f7b2b``, nextpnr ``0.11.1-146-gff473630``).
Za svaku pločicu korišten je jedan zamrznuti netlist i seedovi 1 do 260.
Svih 1300 routanja završilo je, a 1042 zadovoljavaju sve obavezne taktove.
Seedovi su odabrani prema pravilima u :doc:`timing-sweeps`. Poveznice na
detaljne izvještaje, s hash vrijednostima netlista i konfiguracijom
workflowa, nalaze se ispod.

.. list-table::
   :header-rows: 1
   :widths: 20 8 18 25 13 16

   * - Pločica
     - Seed
     - Ciljni / routani sys (MHz)
     - Ostali routani taktovi (MHz)
     - PASS / ukupno
     - Margina / trajanje
   * - `ULX3S 12F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555000792>`_
     - 43
     - 40 / 42.54
     - piksel 88.17; TMDS 284.50
     - 149/260 (57.3%)
     - 6.3% / 0:54
   * - `ULX3S 45F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555003575>`_
     - 23
     - 40 / 42.44
     - piksel 92.61; TMDS 283.37
     - 134/260 (51.5%)
     - 6.1% / 1:09
   * - `ULX3S 85F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47554998615>`_
     - 111
     - 25 / 29.18
     - piksel 52.94; TMDS 264.48
     - 260/260 (100.0%)
     - 16.7% / 1:20
   * - `ULX4M-LD 85F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555006125>`_
     - 80
     - 40 / 44.02
     - LiteDRAM korisnički 72.31; piksel 66.81; TMDS 350.88; init 269.25
     - 239/260 (91.9%)
     - 10.1% / 1:53
   * - `ULX5M-GS <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555008189>`_
     - 5
     - 12 / 16.52
     - n/a
     - 260/260 (100.0%)
     - 37.7% / 1:17

Ovi rezultati statičke timing analize nisu nova hardverska kvalifikacija.
Seedovi 12F i 45F imaju najveću dostupnu marginu jer nijedan PASS nije
dosegnuo poželjnih 10 %. Rezultat 85F vrijedi samo za 25 MHz, 45F ostaje
samo sweep profil, a rezultat GateMate vrijedi za monitor bez videa na
12 MHz, ne za SERV bootloader.

Povijesne kontrolne točke
-------------------------

Routed vrijednosti ispod regresijske su kontrolne točke iz projektnih buildova.
Točne revizije izvora, SHA256 netlista, verzije CAD alata i sweep parametre treba
uzeti iz odgovarajućeg build/sweep artifacta; ove vrijednosti nisu prijenosna
jamstva timinga:

.. list-table::
   :header-rows: 1
   :widths: 24 12 40 24

   * - Pločica
     - Seed
     - Routed rezultat
     - Stanje
   * - ULX3S 85F
     - 11
     - Ispravni ``--85k --speed 6`` profil na 25 MHz
     - Stari 50 MHz PASS koristio je pogrešan model; nije kvalificiran
   * - ULX3S 12F
     - 82
     - ``clk_sys`` 42.70 MHz
     - PASS pri 40 MHz
   * - ULX4M-LD 85F
     - 83
     - ``clk_sys`` 43.63 MHz; LiteDRAM korisnički port 67.51 MHz
     - PASS pri 40 MHz / 60 MHz; odabrani release route

Prikazani rezultati odnose se na pojedine route postupke. ULX4M-LD seed 8
prošao je timing provjeru na zamrznutom netlistu, ali još nije hardverski
kvalificiran. Ranija hardverska kvalifikacija za seed 2 ostaje zaseban zapis.

Hardverski kvalificirana ULX4M-LD kontrolna točka koristi zamrznuti netlist,
seed 2 i HeAP
``timingweight=30``. Hardverski testirani bitstream ima SHA256
``294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de``.
Pločica s Micron memorijom prošla je potpunu DDR kvalifikaciju, heap stress,
Doom test i RV32 izvođenje iz DDR-a. Novi netlist mora se ponovno routati i
hardverski kvalificirati; sam timing PASS nije dovoljan. Pogledajte
:doc:`timing-sweeps` za provenance sweepa i pravila usporedbe.

Hardverski kvalificirana ULX4M-LD kontrolna točka znatno je jača od starog
razvojnog stanja ``ALLOW_TIMING_FAILURE``. Točna zamrznuta netlista bila je:

.. code-block:: text

   160c536b12e46667990c887571da6f443ccc6c5a2ba644033db43fc783ea9453

Timing-prolazan hardverski kvalificiran routing koristio je nextpnr seed 2 s HeAP
``timingweight=30``. Točno lokalno testirani bitstream imao je SHA256:

.. code-block:: text

   294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de

Ista zamrznuta netlista nije prolazila s ranijom HeAP postavkom
``timingweight=10``, što pokazuje da su place-and-route postavke dio zapisa
kvalifikacije, a ne usputni detalj.

Hardverska provjera na Micron pločici zatim je prošla cijeli ``q`` SDRAM skup,
stres hrpe 40 MiB, Doom brzi test platforme i izvršavanje kopiranog RV32 koda iz
DDR-a. Sam timing PASS nije dovoljan za tvrdnju o DDR kvalifikaciji.

Nova predučitana slika rezidentnog monitora ili bilo koja druga promjena vidljiva
sintezi stvara novu netlistu. Sačuvajte kvalificirani seed-2 artefakt kao
referencu, zatim ponovno provedite routing i kvalifikaciju.

Glavne baze ULX3S periferije
----------------------------

.. list-table::
   :header-rows: 1

   * - Periferija
     - Baza
   * - SAO bridge
     - ``0x40009000``
   * - SD SPI
     - ``0x4000A000``
   * - HDMI/video
     - ``0x4000C000``
