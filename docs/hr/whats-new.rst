Što je novo
============

Pratite važne dodatke i izmjene dokumentacije projekta Hazard3-Doom, od
najnovijih prema najstarijima. Svaka stavka povezuje odgovarajuću stranicu
odabrane verzije dokumentacije. Ovo je dnevnik dokumentacije, ne izdanja softvera.

2026-12-04
----------

* **Dodano:** :doc:`walkthroughs/renode` - RISC-V instrukcije, CPU i virtualni
  GPIO bez hardvera, instalacija, ponovljiva izgradnja, regresijski izvještaji i
  CI; odgovarajući pojmovi na sva tri jezika.

* **Ažurirano:** :doc:`index` - Svijetli, tamni i sustavski način prikaza,
  lokalizirane tipke za kopiranje koda i regresijski testovi prikaza.

2026-12-03
----------

* **Dodano:** :doc:`user-guide/ghidra-wolfboot-inspector` - Usidreni inspektor,
  četiri kartice, dvosmjerna navigacija, boje statusa, sigurnosna obavijest i
  85 provjera modela / 16 headless provjera snimke.
* **Dodano:** :doc:`user-guide/ghidra-wolfboot-import` - Prateća konfiguracija,
  automatski odabir algoritma, pamćenje, putovi, oznake procesora, CLI i analiza
  potpisanog Hazard3 blinky firmwarea.
* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Zajedničke postavke
  izgradnje, izvorni pristup Gradlea, provjera arhiva i regresijski testovi.
* **Ažurirano:** :doc:`walkthroughs/wolfboot-blinky` - Analiza potpisane slike.

2026-12-02
----------

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` i :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 i 12.2/JDK 25 na Windowsu; zasebne arhive,
  prilagodnici API-ja, kompatibilnost baza programa, izričit odabir JDK-a
  i GitHub Actions matrica za dvije verzije.
* **Ažurirano:** :doc:`user-guide/ghidra` - Preuzimanje Ghidre, instalacija
  u Windowsu i Linuxu/WSL-u, odabir JDK-a 21 i 25, paralelne instalacije i
  rješavanje problema; povezano iz wolfBoot vodiča.
* **Dodano:** :doc:`glossary` - Pojmovnik, automatske poveznice na prvoj
  pojavi pojma i lokalni prikaz definicija pri prelasku mišem ili fokusiranju.
* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Izravni uvoz šifriranog
  firmwarea u Ghidru, izričit odabir algoritma, Browse za datoteke ključeva,
  opcionalni izvoz provjerenog nešifriranog sadržaja, podrijetlo šifriranih
  podataka, prošireni testovi i upute za osjetljive podatke.

2026-12-01
----------

* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Pregled ChaCha20 i AES-CTR
  šifriranih slika, formati ključa/IV-a, provjereni izvoz, vježba uvoza i
  mjere zaštite osjetljivih podataka.
* **Ažurirano:** :doc:`user-guide/ghidra-wolfboot` - Provjera SHA-256 sažetaka
  i Ed25519 potpisa, upstream i neovisni potpisani testni uzorci, odabir javnog
  ključa, stanja provjere, obuhvat sažimanja, boje kriptografskih polja,
  negativni slučajevi i regresijski testovi u Windowsu i Linuxu. Dopuštenje
  pokretanja uređaja nije provjereno.
* **Dodano:** :doc:`user-guide/ghidra-wolfboot` - Izgradnja i instalacija
  neovisnog učitavača, generiranje, pregled i uvoz sintetičke slike. Snimke
  zaslona, memorijsko mapiranje manifesta i korisnih podataka te pregled i
  izdvajanje u naredbenom retku. Upute za provjeru su u gornjoj izmjeni.
* **Ažurirano:** :doc:`user-guide/ghidra` - Razlikuje postojeće H3IMG
  proširenje od neovisnog wolfBoot učitavača i povezuje novi vodič.
* **Ažurirano:** :doc:`user-guide/index` - Dodaje wolfBoot vodič odjeljku
  za otklanjanje pogrešaka uz H3IMG i JTAG.

2026-11-30
----------

* **Dodano:** :doc:`walkthroughs/index` - Vođene vježbe ugrađenih sustava s
  preduvjetima, naredbama, očekivanim opažanjima i kriterijima završetka.
* **Dodano:** :doc:`walkthroughs/wolfboot-blinky` - Vježba korak po korak:
  host izgradnja u izvornom Windowsu i WSL-u, RISC-V unakrsno prevođenje,
  izravno upravljanje LED-ovima, razvojni potpisni ključevi, autentificirano
  izvršavanje i testovi odbijanja pomoću OpenOCD-a i GDB-a na ULX3S-85F.
  Demonstracija autentificiranog izvršavanja u hlapljivoj memoriji, ne
  produkcijsko sigurno pokretanje.
