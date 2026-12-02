Statička analiza u Ghidri
=========================

Projekt sadrži Ghidra proširenje za pregled izvršnih H3IMG datoteka projekta
Hazard3-Doom. Uključuje H3IMG učitavač i analizator memorijski mapiranih
ulazno-izlaznih registara (MMIO) specifičnih za projekt. Ghidra izvodi
statičku analizu; ne pokreće FPGA, monitor ili Doom aplikaciju.

Zaseban, arhitekturno neovisan učitavač wolfBoot firmwarea opisan je u
:doc:`ghidra-wolfboot`. Ne zahtijeva H3IMG proširenje.

Izvorni kod i preduvjeti
------------------------

Izvorni kod i upute za izgradnju nalaze se u
`ghidra/Hazard3H3IMG <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/Hazard3H3IMG>`_.
U datoteci ``README.md`` provjerite podržane verzije Ghidre i Jave,
Gradle naredbe, postupak instalacije i posebne opcije proširenja. Koristite
proširenje izgrađeno za instaliranu verziju Ghidre.

Ulazne datoteke
---------------

Koristite zapakiranu sliku aplikacije ``.h3img`` iz odgovarajuće izgradnje.
H3IMG datoteka sadrži zaglavlje od 64 bajta i korisne podatke za učitavanje.
Zaglavlje daje adresu učitavanja, ulaznu adresu, duljinu korisnih podataka i
BSS raspon. Vidi :doc:`../reference/h3img-format`.

H3IMG nije ELF i ne sadrži ELF simbole ni DWARF podatke za debug. Za analizu
sa simbolima sačuvajte odgovarajući ELF iz iste izgradnje. Adrese i binarne
datoteke iz različitih profila izgradnje nisu nužno zamjenjive.

Uvoz H3IMG slike
----------------

1. Instalirajte Hazard3H3IMG prema ``README.md`` i ponovno pokrenite Ghidru
   ako je potrebno.
2. Izradite ili otvorite Ghidra projekt.
3. Odaberite **File > Import File** i datoteku ``.h3img``.
4. Odaberite H3IMG učitavač ako nije automatski odabran. Prije završetka
   uvoza provjerite prepoznati RISC-V jezik i raspored memorije.
5. Otvorite uvezeni program u CodeBrowseru i pokrenite analizu.
6. Usporedite ulaznu adresu, učitano područje i BSS memorijski blok s H3IMG
   zaglavljem.

Učitavač koristi zaglavlje za smještanje korisnih podataka na adresu
izvršavanja. Prikazuje BSS kao neinicijaliziranu memoriju za analizu; ne
izvršava monitor niti nulira BSS tijekom izvršavanja.

Analiza MMIO registara
----------------------

MMIO analizator dodaje raspone adresa i nazive registara periferija projekta.
Provjerite je li uključen u opcijama analize uvezenog programa. Njegovi
simboli pomažu prepoznati pristupe UART-u, videu i ostalim periferijama.

Oznaka registra nije dokaz da je Ghidra razriješila svaki pristup toj adresi.
RISC-V kod može izgraditi adresu iz više instrukcija (primjerice ``lui`` pa
zbrajanje ili pohrana). Izračunati i posredni pristupi mogu zahtijevati ručni
pregled i reference.

Adrese registara i definicije bitova navedene su u
:doc:`../reference/apb-peripherals` i :doc:`../architecture/memory-map`.

Ograničenja
-----------

* Statička analiza ne prikazuje sadržaj registara tijekom izvršavanja ni
  ažuriranja framebuffera. Za rad s aktivnim hardverom vidi :doc:`jtag-debugging`.
* Proširenje ne pretvara H3IMG u ELF niti obnavlja simbole koji nedostaju.
* MMIO nazivi i adrese moraju odgovarati analiziranom FPGA dizajnu.
  Provjerite odabranu pločicu i reviziju firmwarea.
* H3IMG korisni podaci sadrže izvršnu sliku, a ne zasebni Doom IWAD.
