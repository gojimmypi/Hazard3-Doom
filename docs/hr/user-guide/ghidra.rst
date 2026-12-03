Statička analiza u Ghidri
=========================

Projekt sadrži Ghidra proširenje za pregled izvršnih H3IMG datoteka projekta
Hazard3-Doom. Uključuje H3IMG učitavač i analizator memorijski mapiranih
ulazno-izlaznih registara (MMIO) specifičnih za projekt. Ghidra izvodi
statičku analizu; ne pokreće FPGA, monitor ili Doom aplikaciju.

Zaseban, arhitekturno neovisan učitavač wolfBoot firmwarea opisan je u
:doc:`ghidra-wolfboot`. Ne zahtijeva H3IMG proširenje.

Instalacija Ghidre
------------------

Instalirajte i pokrenite Ghidru prije izgradnje ili instalacije bilo kojeg
proširenja.

* `Službeni Ghidra repozitorij <https://github.com/NationalSecurityAgency/ghidra>`_
* `Preuzimanje izdanja Ghidre <https://github.com/NationalSecurityAgency/ghidra/releases>`_
* `Vodič za instalaciju i rješavanje problema <https://github.com/NationalSecurityAgency/ghidra/blob/master/GhidraDocs/GettingStarted.md>`_
* `Preuzimanje Eclipse Temurin JDK-a <https://adoptium.net/temurin/releases/>`_

Odaberite verziju Ghidre koju podržava proširenje, zatim instalirajte
odgovarajući 64-bitni Java Development Kit (JDK), a ne samo Java Runtime
Environment (JRE):

* Ghidra 12.1.3: JDK 21; potvrđeno za wolfBoot proširenje.
* Ghidra 12.2: JDK 25; potvrđeno za wolfBoot proširenje.

Pri izgradnji wolfBoot proširenja odabire se prilagodnik API-ja opcija
učitavača za odgovarajuću verziju. Instalacijski ZIP mora odgovarati verziji
Ghidre. Ova potvrda ne odnosi se na neovisno proširenje Hazard3H3IMG;
provjerite podržane verzije u njegovu README-u.

.. warning::

   Ghidrine baze podataka programa nisu izvorne datoteke firmwarea. Program
   uvezen ili nadograđen u 12.2 možda se neće otvoriti u 12.1.3 (``File was
   created with a newer version of Ghidra``). Koristite zasebne projekte za
   svaku verziju, izradite sigurnosne kopije prije nadogradnje i ponovno
   uvezite izvorni firmware u starijoj verziji. Ponovni uvoz ne zadržava
   prethodnu analizu ni bilješke.

Obje verzije JDK-a i Ghidre mogu biti instalirane istodobno. Nemojte
prepisati postojeću instalaciju Ghidre. Preuzmite unaprijed izgrađeni ZIP
izdanja iz odjeljka **Assets** (``ghidra_<version>_<release>_<date>.zip``),
a ne arhive **Source code**.

Instalacija u Windowsu
~~~~~~~~~~~~~~~~~~~~~~

1. Preuzmite 64-bitni Windows instalacijski paket JDK-a (npr. Temurin MSI)
   odabrane verzije Jave. Instalirajte ga i zabilježite stvarni korijenski
   direktorij JDK-a. `Temurin vodič za Windows <https://adoptium.net/installation/windows>`_
   opisuje opcionalne postavke PATH i JAVA_HOME.
2. Raspakirajte ZIP Ghidre, primjerice u ``C:\tools\ghidra_12.2_PUBLIC``.
   Direktorij mora sadržavati ``ghidraRun.bat`` i ``support/launch.properties``.
3. Otvorite novi Windows Command Prompt (CMD) i provjerite pronalaženje Jave:

   .. code-block:: bat

      where java
      where javac
      java -version
      javac -version
      echo %JAVA_HOME%

   Obje naredbe za verziju trebaju prikazati odabranu verziju JDK-a. Stariji
   JDK u PATH ili JAVA_HOME može ostati odabran nakon nove instalacije.
   Ghidra provjerava JAVA_HOME prije PATH.
4. Po potrebi pronađite JDK i izričito ga odaberite u CMD-u:

   .. code-block:: bat

      dir /ad /b "C:\Program Files\Eclipse Adoptium"
      dir /ad /b "C:\Program Files\Java"
      set "JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-25"
      set "PATH=%JAVA_HOME%\bin;%PATH%"
      "%JAVA_HOME%\bin\java.exe" -version
      "%JAVA_HOME%\bin\javac.exe" -version

   Zamijenite primjer stvarnim direktorijem (naziv obično uključuje verziju
   i broj izgradnje). Za 12.1.3 odaberite JDK 21. Postavke vrijede samo za
   ovu CMD sesiju.
5. Pokrenite Ghidru iz iste CMD sesije:

   .. code-block:: bat

      cd /d C:\tools\ghidra_12.2_PUBLIC
      ghidraRun.bat

   Za 12.1.3 koristite ``C:\tools\ghidra_12.1.3_PUBLIC``. Prozor projekta
   Ghidre treba se otvoriti prije instalacije proširenja.

Instalacija u Linuxu i WSL-u
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Preuzmite odgovarajući 64-bitni Linux JDK od dobavljača, instalirajte ga ili
raspakirajte njegovu arhivu te raspakirajte unaprijed izgrađeni ZIP Ghidre u
zaseban direktorij. Bash primjer pretpostavlja da su arhive raspakirane u
``$HOME/tools/jdk-25`` i ``$HOME/tools/ghidra_12.2_PUBLIC``. Prilagodite putanje.

.. code-block:: bash

   export JAVA_HOME="$HOME/tools/jdk-25"
   export PATH="$JAVA_HOME/bin:$PATH"
   "$JAVA_HOME/bin/java" -version
   "$JAVA_HOME/bin/javac" -version
   cd "$HOME/tools/ghidra_12.2_PUBLIC"
   ./ghidraRun

Za 12.1.3 koristite JDK 21 i odgovarajući direktorij Ghidre. Linux GUI
zahtijeva grafičku sesiju (za WSL, primjerice WSLg u WSL 2 ili konfigurirani
X poslužitelj). Ako je instalirana samo izvorna Windows Ghidra, pokrenite je
u Windowsu, ne Linux pokretačem. Linux headless izgradnja ili analiza u WSL-u
zahtijeva Linux JDK i Linux instalaciju Ghidre, ali ne grafičku sesiju.

Odabir Jave i rješavanje problema
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Ako pokretač javlja ``JDK 25+ (64-bit) could not be found`` ili traži
korijenski direktorij JDK-a, instaliranje drugog JDK-a možda neće promijeniti
odabranu Javu. Na upit unesite punu putanju korijenskog direktorija JDK-a
(nadređeni direktorij ``bin``), bez navodnika, umjesto otvaranja dijaloga
pritiskom na Enter. Ako ``Opening selection dialog...`` izgleda blokirano,
pritisnite Ctrl+C, po potrebi potvrdite prekid i ponovno pokrenite s gore
navedenim postavkama JAVA_HOME i PATH. Sama poruka ne objašnjava zašto
se dijalog ne prikazuje.

Za zaseban odabir JDK-a za svaku instalaciju Ghidre uredite
``support/launch.properties`` u toj instalaciji i postavite postojeće
svojstvo ``JAVA_HOME_OVERRIDE``, primjerice u Windowsu:

.. code-block:: properties

   JAVA_HOME_OVERRIDE=C:/Program Files/Eclipse Adoptium/jdk-25

Koristite stvarnu putanju JDK-a, bez navodnika ili završnog ``/bin``. U
Linuxu koristite apsolutnu Linux putanju. Na tom mjestu mora postojati
kompatibilni JDK; inače se Ghidra vraća automatskom pronalaženju. Java mora
biti dostupna putem JAVA_HOME ili PATH radi pokretanja. Ova postavka vrijedi
za Ghidru, ne za Gradle ili samostalne alate. Za izgradnju proširenja
odaberite potreban JDK i u ljusci za izgradnju.

Ako Ghidra i dalje izlazi bez prikaza pogreške, pokrenite je u prvom planu:
u ``ghidraRun.bat`` (Windows) ili ``ghidraRun`` (Linux) promijenite način
pokretanja iz ``bg`` u ``fg`` na mjestu poziva pokretačke skripte, ponovno
pokrenite iz terminala i pregledajte prijavljenu pogrešku.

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
