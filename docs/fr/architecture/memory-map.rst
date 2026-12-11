Cartographie mémoire
====================

Les adresses de cette page appartiennent à l'**intégration SoC** de Hazard3-Doom,
et non à l'ISA RISC-V ni à une cartographie mémoire fixe du processeur Hazard3.
Hazard3 émet des transactions normales d'instructions et de données ; le SoC
environnant décode ces fenêtres d'adresses physiques. Voir
:doc:`hazard3/memory-and-bus` pour la frontière CPU/bus.


Espace des peripheriques APB
----------------------------

Les adresses CPU commencant a ``0x40000000`` passent par le pont SoC
AHB-vers-APB. L'integration actuelle fournit les esclaves APB timer, UART, GPIO,
SAO, SPI micro-SD et HDMI/video. Voir :doc:`../reference/apb-peripherals` pour
les fenetres du decodeur, la carte complete des registres, les definitions de
bits et les exemples C autonomes.

SRAM interne
------------

Sur ULX3S 85F et ULX4M-LD, les 128 Kio de SRAM EBR de l'ECP5 sont répartis ainsi :

.. list-table::
   :header-rows: 1

   * - Plage
     - Utilisation
   * - ``0x00000000-0x0000FFFF``
     - Moniteur résident, traps et pile moniteur/Doom.
   * - ``0x00010000-0x0001F9FF``
     - Écran de travail indexé Doom 320x200.
   * - ``0x0001FA00-0x0001FFFF``
     - SRAM interne inutilisée.

Régions de l'éditeur de liens et segments ELF du firmware
---------------------------------------------------------

La carte SRAM interne ci-dessus s'applique au moniteur résident des ULX3S 85F
et ULX4M-LD. L'ULX3S 12F compacte intègre à la place un petit programme
d'amorçage dans son EBR de 1 Kio et charge le moniteur complet en SDRAM. Les
régions ci-dessous sont des réservations, non les tailles réelles des
exécutables liés.

.. list-table::
   :header-rows: 1

   * - Firmware / script de l'éditeur de liens
     - Région (bornes incluses)
     - Adresse d'entrée
   * - Moniteur ULX3S 85F / ULX4M-LD (``src/link.ld``)
     - ``0x00000000-0x0000FFFF`` (64 Kio)
     - ``0x00000040``
   * - Moniteur ULX3S 12F (``src/link-12f-sdram.ld``)
     - ``0x20000000-0x2003FFFF`` (256 Kio)
     - ``0x20000040``
   * - Image Doom (``doom/doom_image_link.ld``)
     - ``0x20100000-0x203FFFFF`` (3 Mio)
     - ``0x20100000``

Le programme d'amorçage de l'ULX3S 12F démarre à ``0x00000040`` ; voir
:doc:`../getting-started/build` pour charger le moniteur résident en SDRAM.

Les scripts de l'éditeur de liens du moniteur et de Doom définissent des
en-têtes de programme ELF explicites (``PHDRS``) avec des segments
:term:`PT_LOAD` distincts :

.. list-table::
   :header-rows: 1

   * - Segment
     - Indicateurs ELF
     - Contenu
   * - ``text``
     - ``FLAGS(5)`` (RX ; R E dans readelf)
     - Code exécutable, vecteurs du moniteur et données en lecture seule.
   * - ``data``
     - ``FLAGS(6)`` (RW)
     - Données modifiables initialisées et données non initialisées (BSS).

La BSS occupe de la mémoire, mais sa section ne contient pas de données dans
le fichier ELF. Un firmware sans données modifiables allouées peut n'avoir
qu'un segment de chargement RX, comme le programme d'amorçage 12F. La limite
RX/RW dépend de la taille des sections liées ; ce n'est pas une frontière
d'adresses fixe du SoC. Ces en-têtes décrivent les permissions de chargement
ELF prévues sans modifier les réservations mémoire de l'éditeur de liens.
Ils ne configurent pas la protection mémoire matérielle et n'imposent pas de
restrictions d'écriture ou d'exécution à la RAM sous-jacente. Voir
:doc:`../reference/scripts` pour la validation ELF et
:doc:`../reference/h3img-format` pour l'image Doom empaquetée.

Profil SDRAM 64 Mio
-------------------

Utilisé par ULX3S 85F et ULX4M-LD 85F. L'ULX3S 12F prend également en charge
ce profil facultatif si elle dispose de la SDRAM adaptée :

.. list-table::
   :header-rows: 1

   * - Plage
     - Utilisation
   * - ``0x20000000-0x23FFFFFF``
     - 64 Mio de mémoire externe physique.
   * - ``0x24000000-0x27FFFFFF``
     - Alias de diagnostic non mis en cache.
   * - ``0x20100000-0x203FFFFF``
     - Image Doom liée et mise en cache.
   * - ``0x20400000-0x22BFFFFF``
     - Tas et mémoire de zone Doom mis en cache.
   * - ``0x22C00000-0x23BFFFFF``
     - Réservation IWAD mise en cache, 16 Mio.
   * - ``0x23C00000-0x23FFFFFF``
     - Réservation vidéo non mise en cache.

Pour l'ULX4M-LD, il s'agit d'un **profil de 64 Mio visible par le logiciel**, et non de la capacité physique de la puce DDR3. La population Micron ``MT41K512M16HA`` actuellement qualifiée est un composant x16 de 8 Gbit (1 Gio), et le projet prend aussi en charge la population Alliance ``AS4C256M16D3`` plus petite au moyen d'un profil LiteDRAM généré séparément. Hazard3-Doom n'utilise volontairement que la plage de 64 Mio ci-dessus afin de conserver une carte mémoire logicielle stable entre ces populations de cartes.

Profil SDRAM 32 Mio
-------------------

Utilisé par ULX4M-LS 85F et ULX3S 12F (profil par défaut) :

.. list-table::
   :header-rows: 1

   * - Plage
     - Utilisation
   * - ``0x20000000-0x21FFFFFF``
     - 32 Mio de SDRAM physique.
   * - ``0x24000000-0x25FFFFFF``
     - Alias de diagnostic non mis en cache.
   * - ``0x20100000-0x203FFFFF``
     - Image Doom liée et mise en cache.
   * - ``0x20400000-0x20FFFFFF``
     - Tas Doom mis en cache, 12 Mio.
   * - ``0x21000000-0x21BFFFFF``
     - Réservation IWAD mise en cache, 12 Mio.
   * - ``0x21C00000-0x21FFFFFF``
     - Réservation vidéo non mise en cache.
