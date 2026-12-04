wolfBoot Security Inspector
===========================

wolfBoot Security Inspector je prozor CodeBrowsera samo za čitanje koji se može
usidriti. Prikazuje izvorni uvezeni manifest i zabilježene rezultate provjere.
Ne zahtijeva dodatnu datoteku firmwarea ili ključa. Ne ovisi o arhitekturi i
podržava nešifrirane i šifrirane uvoze putem wolfBoot učitavača.

Omogućavanje i otvaranje prozora
--------------------------------

#. Izgradite i instalirajte proširenje za instaliranu verziju Ghidre prema
   :doc:`ghidra-wolfboot` te ponovno pokrenite Ghidru.
#. Otvorite program u CodeBrowseru. Ako se pojavi **New Plugins Found!**,
   odaberite Yes, označite ``WolfBootSecurityInspectorPlugin`` i odaberite OK.
   Inače odaberite **File > Configure > Extensions > Configure** i omogućite
   dodatak. Crveni trokut označava razvojni status.
#. Prozor se otvara pri prvom prepoznatom wolfBoot programu u sesiji CodeBrowsera.
   Ako je skriven, odaberite **Window > wolfBoot Security Inspector** u
   CodeBrowseru, ne u upravitelju projekata. Spremite konfiguraciju alata za
   zadržavanje dodatka i rasporeda. Nakon zatvaranja ponovno otvorite prozor iz
   izbornika Window; ne otvara se ponovno automatski u istoj sesiji alata.

Postojeći wolfBoot uvozi ne zahtijevaju ponovni uvoz ako su izvorni blokovi
manifesta i sadržaja sačuvani. Raw Binary i nepovezani ELF uvozi nisu prepoznati.
Prozor se može usidriti, premjestiti ili zatvoriti.

Četiri kartice
--------------

Kartice se nalaze neposredno ispod naziva firmwarea, iznad tablice.

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Kartica
     - Sadržaj
   * - Overview
     - Verzija, veličine zaglavlja i sadržaja, particija, deklarirani algoritmi,
       podrijetlo šifriranja, zabilježeni integritet i autentičnost, upozorenja.
   * - Header
     - Magic, duljina sadržaja, TLV tipovi, duljine, vrijednosti, dopuna i oznaka
       kraja ako postoji. Duge ili nepoznate TLV vrijednosti pregledajte u Listingu.
   * - Security
     - Zabilježeni statusi, ugrađeni i zabilježeni izračunati sažetak, sažetak
       ključa, položaj potpisa, rasponi ulaza sažetka i granice povjerenja.
   * - Memory
     - Rasponi datoteke, adrese u Ghidri i R/W/X dozvole manifesta i sadržaja.
       Manifest je overlay, ne izvršna adresa cilja.

Kliknite mapirani redak ili pritisnite Enter za odlazak na njegov prvi bajt.
Pomak kursora ili odabir bajtova u Listingu označava presječene retke, i na drugim
karticama. Više redaka može upućivati na iste bajtove. Informativni retci nemaju
adresu. Vodoravno pomaknite tablicu ili prilagodite širinu stupaca za punu
vrijednost i adresu. Refresh ponovno učitava izvornu snimku i zapisane metapodatke;
ne ponavlja kriptografsku provjeru.

Značenje boja
-------------

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Boja retka
     - Značenje
   * - Svijetlozelena
     - Zabilježeni MATCH ili VERIFIED, ne odobrenje pokretanja uređaja.
   * - Svijetložuta
     - NOT CHECKED, UNAVAILABLE ili odobrenje pokretanja uređaja.
   * - Svijetlocrvena
     - MISMATCH, KEY_MISMATCH, INVALID_SIGNATURE, INTEGRITY_FAILED, ERROR ili
       UNSUPPORTED (tekst razlikuje neuspjelu i nepodržanu provjeru).
   * - Svijetloplava
     - Retci mapiranja manifesta i sadržaja na kartici Memory.

Odabrani retci imaju uobičajenu boju odabira u Ghidri. Ove boje nisu boje bajtova
u Listingu: plava/žuta za ulaz sažetka, ljubičasta za podudarni pohranjeni sažetak
te zelena/crvena za rezultat potpisa. Čitajte tekst statusa; sama boja nije dokaz.

.. warning::

   Zabilježena provjera je promjenjivi zapis uvoza, ne provjera trenutne memorije.
   MATCH nije autentičnost; VERIFIED se odnosi na dostavljeni javni ključ i ne
   potvrđuje povjerenje u ključ. Odobrenje pokretanja uvijek je NOT CHECKED.
   Nešifrirani uvoz ne dokazuje prethodno šifriranje. Šifrirani uvozi pohranjuju
   dešifrirane bajtove u projekt i bez izvoza. Zaštitite projekte, sigurnosne
   kopije, izvoze i ključeve. Nikad ne dostavljajte privatni ključ provjeri javnim
   ključem. **Security notice** otvara prelomljenu obavijest koja se može zatvoriti;
   pri prvom vidljivom pregledu šifriranog uvoza u sesiji pojavljuje se obavijest,
   a upozorenje na nešifrirane podatke ostaje vidljivo.

Vježba Blinky
-------------

Koristite potpisani primjer iz :doc:`ghidra-wolfboot-import`. Za dokumentirani
sadržaj verzije 1 od 158 bajtova očekujte zaglavlje od 256 bajtova i mapiranje
``0x20400000`` do ``0x2040009D``. S ispravnim javnim ključem Overview i Security
prikazuju MATCH i VERIFIED; odobrenje ostaje NOT CHECKED. U ovoj slici kliknite
Firmware version (pomak ``0x0C``), Recorded integrity (``0x58``) i Recorded
authenticity (``0x80``). U Header odaberite TLV vrijednost, zatim pomaknite
kursor u pohranjeni sažetak u Listingu i provjerite označavanje redaka. U Memory
odaberite Payload za odlazak na početak sadržaja. Pomaci vrijede za ovu sliku,
ne za sve TLV strukture.

Validacija i razvojni status
----------------------------

Izgradnja 3. prosinca 2026. u Windows Ghidri 12.2/JDK 25 prošla je 377 samostalnih
provjera (85 provjera modela inspektora) i 16 headless provjera snimke. Sve četiri
kartice, navigacija u oba smjera i obavijest demonstrirane su u GUI-ju.
Dodatak ostaje UNSTABLE do šire GUI validacije te testiranja novog inspektora
u Ghidri 12.1.3 i Linuxu. Headless testovi provjeravaju prilagodnik snimke, ne
Swing prozor. Potpuni postupak nalazi se u
``ghidra/wolfBoot/docs/security-inspector.md``.
