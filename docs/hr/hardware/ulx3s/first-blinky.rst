Vaš prvi FPGA projekt: treptajuća LED-ica
==========================================

Kako pretvoriti Verilog datoteku u .bit datoteku za svoj FPGA?

Ovaj samostalni primjer omogućuje treptanje LED-a 0 na pločici ULX3S.
Ne trebaju vam Doom, Hazard3, Makefile ni podmoduli repozitorija.

1. Instalirajte alate
---------------------

Preuzmite arhivu za svoj sustav s
`OSS CAD Suite <https://github.com/YosysHQ/oss-cad-suite-build/releases/latest>`_
i raspakirajte je. Na Linuxu ili u WSL-u, ako je raspakirana u vaš
matični direktorij, aktivirajte alate:

.. code-block:: bash

   source ~/oss-cad-suite/environment
   mkdir -p ~/ulx3s-blinky
   cd ~/ulx3s-blinky

2. Napišite Verilog
-------------------

Izradite običnu tekstnu datoteku ``blinky.v``:

.. code-block:: verilog

   module blinky (
       input clk_25mhz,
       output led
   );
       reg [23:0] counter = 0;
       always @(posedge clk_25mhz)
           counter <= counter + 1;
       assign led = counter[23];
   endmodule

Ugrađeni takt od 25 MHz povećava binarno brojilo. Bit 23 mijenja stanje
dovoljno sporo da se vidi, otprilike 1,49 punih ciklusa treptanja u sekundi.

3. Dodijelite FPGA pinove
-------------------------

U istom direktoriju izradite drugu tekstnu datoteku ``blinky.lpf``:

.. code-block:: text

   LOCATE COMP "clk_25mhz" SITE "G2";
   IOBUF PORT "clk_25mhz" IO_TYPE=LVCMOS33;
   FREQUENCY PORT "clk_25mhz" 25 MHZ;
   LOCATE COMP "led" SITE "B2";
   IOBUF PORT "led" IO_TYPE=LVCMOS33;

LPF datoteka povezuje nazive Verilog portova s fizičkim pinovima FPGA-a.
G2 je takt pločice, a B2 LED 0. Provjerite dodjele za svoju PCB
reviziju (pogledajte :doc:`pinout-and-revisions`).

4. Izradite bitstream
---------------------

Pokrenite sljedeće naredbe u direktoriju s obje datoteke.

Najprije Yosys sintetizira sklop iz Veriloga:

.. code-block:: bash

   yosys -p "synth_ecp5 -top blinky -json blinky.json" blinky.v

Zatim nextpnr smješta i povezuje sklop na FPGA-u. Odaberite opciju
koja odgovara gustoći FPGA-a na vašoj pločici:

* 12F: ``--12k``
* 25F: ``--25k``
* 45F: ``--45k``
* 85F: ``--85k``

Na primjer, za pločicu 85F:

.. code-block:: bash

   nextpnr-ecp5 --85k --package CABGA381 --json blinky.json --lpf blinky.lpf --textcfg blinky.config

Na kraju ecppack stvara konfiguracijsku bitstream datoteku:

.. code-block:: bash

   ecppack blinky.config blinky.bit

Rezultat je ``blinky.bit``. Cijeli postupak izgleda ovako:

.. code-block:: text

   blinky.v -> Yosys -> blinky.json
   blinky.json + blinky.lpf -> nextpnr-ecp5 -> blinky.config
   blinky.config -> ecppack -> blinky.bit

5. Učitajte konfiguraciju u FPGA
--------------------------------

Spojite USB priključak US1 na ULX3S-u s računalom podatkovnim USB kabelom.

.. code-block:: bash

   openFPGALoader -b ulx3s blinky.bit

LED 0 trebala bi treptati. Konfiguracija se učitava u hlapljivu memoriju
FPGA-a, a ne zapisuje u SPI flash. Nakon isključivanja napajanja
ponovno se koristi prethodna konfiguracija iz flash memorije.
Za ovu vježbu nemojte dodavati opciju zapisivanja u flash.

U WSL-u USB uređaj mora biti pridružen WSL-u (primjerice s usbipd-win).
Bitstream možete programirati i iz Windowsa s izvornom instalacijom
openFPGALoader-a.

Ako nešto ne radi
-----------------

* Naredba nije pronađena: provjerite je li OSS CAD Suite okruženje aktivno.
* Postavljanje ne uspijeva: provjerite gustoću FPGA-a, kućište i LPF portove.
* Programator ne nalazi pločicu: provjerite US1, podatkovni USB kabel,
  Linux dozvole i povezivanje USB-a s WSL-om.
* LED ne trepće: provjerite uspjeh programiranja i pinove za PCB reviziju.

Pokušajte zamijeniti ``counter[23]`` s ``counter[22]``, ponovno
izgraditi projekt i programirati FPGA. LED će treptati dvostruko brže.
