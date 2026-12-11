Référence des scripts
=====================

Le répertoire ``scripts/`` contient les outils côté hôte utilisés par
Hazard3-Doom pour le build, la configuration, la programmation, le débogage, la
validation, les benchmarks, l'audit des sources et le nettoyage. Cette page
décrit les scripts versionnés par objectif et indique quels outils font autorité
pour les tâches de maintenance courantes.

La plupart des scripts Bash déterminent la racine du dépôt à partir de leur
propre emplacement. Sauf indication contraire d'un script, les exemples
ci-dessous supposent que le répertoire courant est la racine du dépôt
Hazard3-Doom.

Pour un résumé plus court organisé par répertoire, voir ``scripts/README.md``
dans le dépôt.

Builds complets des cartes
--------------------------

Les wrappers complets de cartes maintiennent le moniteur, le design FPGA,
l'image Doom et la cartographie mémoire SDRAM cohérents.

``scripts/build-ulx3s-85f-doom.sh``
   Build complet ULX3S 85F. Il construit par défaut le moniteur 25 MHz/64 Mio, prépare
   l'image de boot résidente du FPGA, construit ou réutilise le bitstream 85F,
   construit l'image Doom et prépare les fichiers utilisés par le workflow de
   carte SD. Le wrapper 85F utilise ``HAZARD3_HDMI_EXTENDED_MODES=0`` par défaut
   (framebuffer 320x200). Réglez-le sur ``1`` pour les modes internes étendus.

``scripts/build-ulx3s-12f-doom.sh``
   Build compact complet ULX3S 12F. Le profil par défaut utilise 32 Mio de
   mémoire à 40 MHz pour l'horloge système Hazard3. La cartographie 64 Mio est
   optionnelle via ``HAZARD3_MEMORY_PROFILE=64m``. La cible compacte accepte
   volontairement uniquement ``HAZARD3_DOOM_HDMI_RESOLUTION=320x200``. Elle
   construit un petit bootstrap UART pour la fenêtre EBR résidente de 1 Kio et
   le moniteur complet pour la SDRAM externe.

``scripts/build-ulx4m-ld-doom.sh``
   Build complet ULX4M-LD 85F. Il utilise la cartographie logicielle 64 Mio à 40 MHz et
   vérifie les sources LiteDRAM générées requises avant de construire le
   moniteur, l'image de boot embarquée, le bitstream FPGA et l'image Doom. Le
   build de release utilise les paramètres ULX4M-LD de
   ``build-ecp5-bitstream-common.sh`` et doit respecter toutes les contraintes
   d'horloge. Un nouveau netlist doit être
   routé et qualifié sur le matériel. Réservez ``ALLOW_TIMING_FAILURE=1`` aux
   expériences explicites de sweep ULX4M-LD.

Exemples :

.. code-block:: bash

   ./scripts/build-ulx3s-85f-doom.sh
   ./scripts/build-ulx3s-12f-doom.sh
   ./scripts/build-ulx4m-ld-doom.sh

Pour tester un autre checkout Hazard3 sans modifier le gitlink Hazard3-Doom :

.. code-block:: bash

   HAZARD3_ROOT=/mnt/c/workspace/Hazard3 \
       ./scripts/build-ulx3s-85f-doom.sh

Outils de build du moniteur et du bitstream
-------------------------------------------

``scripts/build.sh``
   Construit le firmware du moniteur résident. Le profil par défaut est la
   cartographie 64 Mio à 50 MHz. Les principales substitutions comprennent
   ``HAZARD3_MEMORY_PROFILE``, ``HAZARD3_SYS_CLK_HZ``, ``HAZARD3_BUILD_DIR``,
   ``TOOLCHAIN_PREFIX`` et ``HAZARD3_MONITOR_LINKER_SCRIPT``. Les sorties
   comprennent ``hazard3-boot-monitor.elf``, ``.map`` et ``.bin`` dans le
   répertoire de build sélectionné.

``scripts/build-ulx3s-85f-bitstream.sh``
   Point d'entrée spécifique à l'ULX3S 85F pour le flux ECP5 partagé.

``scripts/build-ulx3s-12f-bitstream.sh``
   Point d'entrée spécifique à l'ULX3S 12F pour le flux ECP5 partagé. Utilise
   par défaut ``HAZARD3_MEMORY_PROFILE=32m``.

``scripts/build-ulx4m-ld-bitstream.sh``
   Point d'entrée spécifique à l'ULX4M-LD 85F pour le flux ECP5 partagé.

``scripts/build-ecp5-bitstream-common.sh``
   Implémentation interne partagée de synthèse/place-and-route utilisée par les
   trois wrappers de bitstream spécifiques aux cartes. Elle n'est normalement
   pas appelée directement. ``ALLOW_TIMING_FAILURE=1`` permet de conserver les
   échecs de timing visibles lors d'un sweep exploratoire ULX4M-LD ; ne
   l'utilisez pas pour un build de release.

   Les JSON synthétisés, logs de synthèse, marqueurs de profil, sorties routées
   et résultats de sweep restent sous ``build/`` dans le dépôt principal. Le
   sous-module Hazard3 fournit uniquement les sources et les contraintes.

``scripts/make-boot-hex.py``
   Convertit un binaire firmware en fichier d'initialisation hexadécimal consommé
   par la mémoire de boot FPGA. Il est utilisé à la fois pour le preload complet
   du moniteur résident et pour le bootstrap compact ULX3S 12F.

``scripts/build-xpack.cmd``
   Build natif Windows du moniteur avec ``bin/riscv-gcc``. Ses arguments sont
   ``[build|clean|rebuild] [64m|32m] [50000000|40000000|25000000]``. Sans
   argument, il construit le moniteur 64 Mio/50 MHz.

Outils de build Doom et Supercon
--------------------------------

``doom/build-doom-image.sh``
   Construit et empaquette l'application Doom liée. Le moniteur et l'image Doom
   doivent utiliser le même profil mémoire.

``scripts/build-doom-noncombat.sh``
   Construit l'image Supercon noncombat dédiée sous
   ``build/doom-image-noncombat/``. Le script applique la transformation
   uniquement à une copie préparée de DoomGeneric et vérifie les symboles
   marqueurs dans les fichiers objets résultants.

``scripts/apply-doom-noncombat.py``
   Transformation interne des sources utilisée par le build noncombat dédié.
   Elle ne modifie pas le sous-module DoomGeneric checkouté.

``scripts/build-supercon10-wad.py``
   Valide et fusionne le PWAD Supercon du projet avec un ``DOOM1.WAD`` local.
   Par défaut, l'image combinée résultante est ``wads/SUPERCON10.WAD``.

``scripts/cleanup-supercon-dev.py.bak``
   Sauvegarde conservée d'un ancien outil de nettoyage de développement
   Supercon. Il ne fait pas partie du workflow normalement pris en charge.

Paramètres ECP5 et rapports vidéo configurables
-----------------------------------------------

``scripts/ecp5-board-defaults.sh`` fournit les tableaux d'arguments nextpnr :
ULX3S 85F (``--85k --speed 6``), ULX3S 12F (``--12k --speed 6``) et
ULX4M-LD (``--um-85k --speed 8``), tous en ``CABGA381``.
``ECP5_PNR_SPEED_GRADE`` et ``ECP5_PNR_PACKAGE`` permettent des overrides
locaux. Le tableau ``PNR_DEVICE_ARGS`` est consommé par le script appelant
qui source ce helper ; il n'est pas exporté dans l'environnement.

``SWEEP_SYS_TARGET_MHZ``, ``SWEEP_VIDEO_TARGET_MHZ``,
``SWEEP_TMDS_TARGET_MHZ``, ``SWEEP_LITEDRAM_TARGET_MHZ`` et
``SWEEP_INIT_TARGET_MHZ`` ne modifient que les **valeurs affichées**.
``SWEEP_HDMI_OUTPUT_RESOLUTION`` valide la sortie réelle 640x480 ou
1024x600 : il ne crée pas un autre raster. Voir :doc:`timing-sweeps`.

Sweeps de placement et de seeds routés
--------------------------------------

Les sweeps de placement seul classent rapidement les candidats. Ils ne
constituent pas une preuve finale de timing. Utilisez le sweep routé avant de
sélectionner un seed de production.

Pour l'architecture détaillée du sweep, les paramètres GitHub Actions, le modèle
de netlist figé, le moniteur de timing en direct, les watchdogs, les artifacts
et la stratégie d'expériences A/B, voir :doc:`timing-sweeps`.

``scripts/sweep-peek.sh``
   Sweep nextpnr de placement seul pour ULX3S 85F. Il s'arrête avant le routage.
   Sans argument de seed, il analyse la plage configurée ; un seed explicite
   limite l'exécution. ``SWEEP_JOBS`` contrôle le nombre de placements
   concurrents et ``HAZARD3_HDMI_EXTENDED_MODES`` sélectionne le profil vidéo
   85F.

``scripts/sweep.sh``
   Sweep complet place-and-route ULX3S 85F. Accepte des seeds explicites, des
   seeds séparés par des virgules ou ``--all``. ``SWEEP_JOBS`` contrôle les jobs
   de routage concurrents. Les logs routés et bitstreams sont conservés sous
   ``build/ulx3s-seed-sweep/``.

``scripts/sweep-peek-ulx3s-12f.sh``
   Sweep de placement seul ULX3S 12F. Accepte des seeds explicites ou ``--all``.
   Utilise par défaut quatre jobs concurrents et le profil 32 Mio. Les résultats
   sont écrits sous ``build/ulx3s-12f-placement-sweep/<profile>/``.

``scripts/sweep-ulx3s-12f.sh``
   Sweep routé complet ULX3S 12F. Accepte des seeds explicites ou ``--all``.
   Utilise par défaut quatre routages concurrents et le profil 32 Mio. Les logs
   routés, la configuration, les SVF, bitstreams, métadonnées et résultats CSV
   sont conservés sous ``build/ulx3s-12f-seed-sweep/<profile>/``.

``scripts/sweep-peek-ulx3s-12f-best-peek.sh``
   Outil de suivi qui lance un sweep routé pour les meilleurs candidats de
   placement 12F.

``scripts/sweep-ulx4m-ld.sh``
   Sweep de seeds routés ULX4M-LD. Accepte un seed unique ou une plage de seeds
   et utilise deux jobs concurrents par défaut. Les résultats sont conservés
   sous ``build/ulx4m-ld-seed-sweep/<clock>-<cpu><tuning>/``.

``scripts/sweep-ecp5.sh``
   Répartiteur partagé des cibles, utilisé en local et dans GitHub Actions. Il
   énumère les cibles, prépare/résout les chemins et appelle le sweep routé
   spécifique à la cible.

``scripts/sweep-ecp5-common.sh``
   Implémentation nextpnr partagée. Elle valide les paramètres du placer/router,
   construit les arguments nextpnr, applique les watchdogs, analyse les
   fréquences maximales et écrit les CSV/métadonnées par seed.

``scripts/watch-ecp5-sweep-results.sh``
   Collecteur GitHub en direct. Il observe les artifacts de groupes terminés et
   affiche les métriques, les comptes PASS/FAIL/TIMEOUT/OTHER, les durées et les
   meilleures fréquences maximales observées par domaine.

``scripts/summarize-ecp5-sweep.py``
   Agrégateur CI final. Il combine tous les groupes avec les métadonnées et la
   configuration figées, génère les résumés CSV/Markdown et vérifie que le sweep
   est complet.
``scripts/generate-ecp5-seed-matrix.py``
   Génère la matrice groupée de seeds utilisée par GitHub Actions. Garder cette logique dans un script autonome rend la même validation disponible localement et évite d'intégrer du Python dans le YAML du workflow.


Exemples :

.. code-block:: bash

   SWEEP_JOBS=8 ./scripts/sweep-peek.sh
   SWEEP_JOBS=8 ./scripts/sweep.sh --all
   SWEEP_JOBS=30 ./scripts/sweep-peek-ulx3s-12f.sh --all
   SWEEP_JOBS=30 ./scripts/sweep-ulx3s-12f.sh --all
   ./scripts/sweep-ulx4m-ld.sh 1-32

Un seed auparavant bon n'est pas garanti de rester bon après une modification
importante du RTL, de l'horloge, du cache, de l'EBR ou du framebuffer.

Initialisation des sous-modules et contrôles d'état local
---------------------------------------------------------

``scripts/setup-submodules.sh``
   Initialise l'ensemble de sous-modules requis pour le build. Le mode normal
   initialise DoomGeneric et Hazard3 au niveau supérieur, puis les sous-modules
   imbriqués ``scripts`` et ``example_soc/libfpga`` de Hazard3. Réglez
   ``HAZARD3_INIT_ALL_SUBMODULES=1`` pour initialiser tous les sous-modules
   récursifs.

``scripts/doomgeneric-version.sh``
   Définit le dépôt/commit DoomGeneric attendu par les outils de build Doom.

``scripts/setup-doomgeneric.sh``
   Valide le checkout DoomGeneric et les fichiers source requis. Les builds de
   développement volontairement sales exigent
   ``HAZARD3_DOOM_ALLOW_DIRTY_DOOMGENERIC=1``.

``scripts/hazard3-submodule.sh``
   Inspecte ou restaure le sous-module Hazard3. ``status`` indique Hazard3 et
   DoomGeneric. ``diff`` et ``restore`` agissent sur Hazard3 ; restore le ramène
   au gitlink enregistré par le HEAD Hazard3-Doom et met à jour ses sous-modules
   imbriqués.

``scripts/update-hazard3-submodule.sh``
   Met explicitement à jour, affiche ou restaure le gitlink Hazard3. Il ne
   modifie volontairement pas ``.gitmodules``. Les commandes sont ``update``,
   ``status`` et ``restore``.

``scripts/check_submodules.bat``
   Contrôle de sécurité de l'état local sous Windows. Pour chaque sous-module
   vérifié, il compare le checkout, l'index parent, le gitlink du HEAD parent,
   l'état dirty et la branche distante configurée. Le remote est sélectionné en
   faisant correspondre l'URL du fichier ``.gitmodules`` approprié au lieu de
   supposer que le bon remote s'appelle ``origin``. En plus des sous-modules de
   premier niveau Hazard3-Doom, il vérifie le gitlink imbriqué
   ``third_party/Hazard3/example_soc/libfpga`` par rapport à l'index et au HEAD
   propres à Hazard3.

Le vérificateur local de sous-modules est volontairement conservateur. Un
pointeur stagé, une mise à jour non enregistrée, une branche en retard,
divergente ou un checkout incohérent est un problème à comprendre avant le
commit.

Audit des forks et branches
---------------------------

``scripts/hazard3-doom-source-status.sh``
   Rapport complet de l'historique des sources à l'échelle du réseau de forks.
   Le script ne dépend pas des remotes configurés dans le working tree. Il crée
   des dépôts Git bare temporaires, récupère toutes les branches de chaque fork
   configuré, découvre la branche par défaut réelle de chaque dépôt depuis le
   HEAD distant et compare les historiques.

   Les familles de sources actuelles sont :

   * Hazard3-Doom : le fork de l'utilisateur actuel et ``ulx3s/Hazard3-Doom``.
   * DoomGeneric : le fork de l'utilisateur actuel, ``ulx3s/doomgeneric`` et ``ozkl/doomgeneric``.
   * Hazard3 : le fork de l'utilisateur actuel, ``ulx3s/Hazard3`` et ``Wren6991/Hazard3``.
   * Hazard3-libfpga/libfpga : le fork ``Hazard3-libfpga`` de l'utilisateur actuel, ``ulx3s/Hazard3-libfpga`` et le canonique ``Wren6991/libfpga``.

   Pour chaque branche, le rapport affiche les nombres ahead/behind par rapport
   à la branche par défaut de son propre dépôt et à la branche par défaut amont
   canonique, ainsi que la date du commit, le SHA et le sujet. Il effectue aussi
   des comparaisons branche-par-défaut à branche-par-défaut et entre branches de
   même nom à travers les forks. ``UNRELATED`` signifie que Git n'a trouvé aucun
   merge base commun.

   La sortie est affichée en direct et écrite simultanément dans
   ``build/source_status.log``. Le premier argument optionnel sélectionne le nom
   d'utilisateur GitHub ; sa valeur par défaut est ``gojimmypi``.

.. code-block:: bash

   ./scripts/hazard3-doom-source-status.sh
   ./scripts/hazard3-doom-source-status.sh gojimmypi

La distinction est importante : ``check_submodules.bat`` valide la sécurité de
l'état local enregistré des sous-modules, tandis que
``hazard3-doom-source-status.sh`` compare la famille plus large de branches et
de forks sur GitHub.

Programmation et OpenOCD
------------------------

``scripts/start-openocd.sh``
   Démarre OpenOCD depuis Linux natif ou WSL avec la configuration ULX3S du
   dépôt. Linux natif utilise ``openocd`` depuis ``PATH``. WSL peut utiliser le
   ``openocd.exe`` Windows fourni pour un checkout situé sur un disque Windows
   lorsque l'interopérabilité est disponible ; sinon il utilise OpenOCD Linux
   natif. Lorsqu'un exécutable Windows est sélectionné, le script convertit le
   chemin de configuration en syntaxe Windows. La configuration ULX3S actuelle
   prend en charge OpenOCD 0.12.0 d'Ubuntu ainsi que les builds plus récents
   actuellement utilisés par le projet.

``scripts/start-openocd.bat``
   Lanceur OpenOCD natif Windows. Un exécutable OpenOCD explicite peut être
   fourni comme premier argument ; sinon le binaire du dépôt est utilisé.

``scripts/load-firmware.sh``
   Charge un ELF de moniteur via un serveur GDB OpenOCD en cours d'exécution,
   arrête la cible, charge et compare les sections, règle ``$pc`` sur ``_start``,
   reprend l'exécution puis se déconnecte. Sans argument, il utilise la sortie
   autonome ``build/hazard3-boot-monitor.elf``. Les builds complets de carte
   doivent passer explicitement l'ELF propre à la carte ou utiliser le helper
   ``scripts/gdb/load-*-monitor.gdb`` correspondant. Le script vérifie ``localhost:3333`` avant de lancer GDB afin qu'un serveur OpenOCD manquant ne puisse pas retomber sur la cible locale ``exec`` de GDB et produire des comparaisons de sections trompeuses.

``scripts/load-firmware-12f.sh``
   Charge le moniteur ULX3S 12F résident en SDRAM après programmation du
   bitstream compact et démarrage d'OpenOCD.

``scripts/load-firmware.bat``
   Chargeur natif Windows du moniteur utilisant GDB et OpenOCD.

``scripts/load-fpga-bitstream.bat``
   Outil natif Windows pour charger un bitstream FPGA généré ou préconstruit.

``scripts/flash-ulx3s-persistent.sh``
   Programme ``build/fpga_ulx3s_85f.bit`` dans la flash SPI ULX3S pour un démarrage
   à froid persistant. Ceci est distinct de la programmation SRAM volatile.

Contrôle UART
-------------

``scripts/return-to-monitor.py``
   Envoie Ctrl-X sur l'UART afin qu'une instance Doom en cours quitte vers le
   moniteur résident, puis libère le port série. Les valeurs par défaut sont
   ``/dev/ttyS7`` et 115200 bauds.

``scripts/restart-from-monitor.py``
   Envoie la commande ``j`` du moniteur pour lancer une image Doom/IWAD déjà
   validée, puis libère le port série. Les valeurs par défaut sont
   ``/dev/ttyS7`` et 115200 bauds.

Outils GDB
----------

``scripts/hazard3-debug.gdb``
   Définitions communes de commandes GDB Hazard3 utilisées par la configuration
   de débogage du projet.

``scripts/gdb/load-ulx3s-85f-monitor.gdb``
   Charge, vérifie et exécute le moniteur produit par le build complet ULX3S 85F
   dans ``build/ulx3s-85f/monitor/hazard3-boot-monitor.elf``.

``scripts/gdb/load-ulx3s-12f-monitor.gdb``
   Charge, vérifie et exécute le moniteur résident en SDRAM produit par le build
   complet ULX3S 12F dans
   ``build/ulx3s-12f/monitor/hazard3-boot-monitor.elf``.

``scripts/gdb/load-ulx4m-ld-85f-monitor.gdb``
   Charge, vérifie et exécute le moniteur produit par le build complet ULX4M-LD
   85F dans ``build/ulx4m-ld/monitor/hazard3-boot-monitor.elf``. Utilisez le
   moniteur issu du même build de carte que l'image FPGA afin que l'horloge, la
   carte mémoire, l'édition de liens et le protocole du chargeur restent alignés.

``scripts/gdb/sao-probe.gdb``
   Sonde l'état du pont SAO depuis GDB.

``scripts/gdb/sao-scan.gdb``
   Exerce le chemin d'analyse I2C SAO depuis GDB.

``scripts/gdb/sao-touchwheel-test.gdb``
   Séquence de test/débogage du touchwheel SAO.

``scripts/gdb/sao-touchwheel-led-off.gdb``
   Éteint la LED du touchwheel via le chemin de débogage GDB.

CoreMark et analyse ELF
-----------------------

``scripts/build-coremark.sh``
   Construit le port Hazard3 CoreMark. ``COREMARK_BUILD_PROFILE`` sélectionne
   ``baseline`` ou ``tuned`` ; le nombre d'itérations, l'horloge système, le
   répertoire de build, le checkout Hazard3 et le préfixe de chaîne d'outils
   peuvent également être remplacés.

``scripts/run-coremark.sh``
   Exécute les images CoreMark ``performance`` ou ``validation``, ou utilisez
   ``qualify`` pour exécuter les deux et résumer le résultat. Un port série peut
   être fourni pour la capture UART automatisée.

``scripts/peek-elf.sh``
   Inspecte une map/un ELF RISC-V, le multilib GCC sélectionné, les membres
   libgcc liés et les attributs ISA finaux. Sans argument, il examine le build
   CoreMark baseline sous ``build/coremark/baseline/``.

``scripts/check-elf-segments.py``
   Valide un ou plusieurs exécutables RISC-V ELF32 petit-boutistes avec
   Python 3, sans dépendance tierce. Le script rejette les segments de
   chargement à la fois modifiables et exécutables (RWE), vérifie que le point
   d'entrée appartient à un segment exécutable contenant des données du
   fichier, et contrôle la couverture et les permissions des sections
   allouées. Un ELF de référence facultatif (``--baseline``) peut contenir des
   segments RWE ; la comparaison exige les mêmes point d'entrée, noms de
   sections allouées, adresses virtuelles et physiques, tailles, indicateurs,
   alignements et octets des sections présentes dans le fichier. Les décalages
   dans le fichier et les octets de remplissage entre sections ne sont pas
   comparés. Un échec renvoie un code de sortie non nul. Voir
   :doc:`../architecture/memory-map` pour les régions et permissions prévues.

Exécuter depuis la racine du dépôt après l'édition de liens du firmware. Par
exemple, sous Linux ou WSL :

.. code-block:: bash

   python3 scripts/check-elf-segments.py build/ulx3s-85f/doom-image/hazard3-doom.elf

Sous Windows PowerShell avec Python 3 dans PATH :

.. code-block:: powershell

   python scripts/check-elf-segments.py build/ulx3s-85f/doom-image/hazard3-doom.elf

Pour comparer deux ELF avant/après construits avec les mêmes sources et
paramètres du firmware, fournir leurs chemins réels. Par exemple, si les
fichiers ``before.elf`` et ``after.elf`` sont conservés à la racine du dépôt,
utiliser sous Linux ou WSL :

.. code-block:: bash

   python3 scripts/check-elf-segments.py --baseline before.elf after.elf

Sous Windows PowerShell :

.. code-block:: powershell

   python scripts/check-elf-segments.py --baseline before.elf after.elf

La comparaison est un test de régression au niveau des sections ELF, non
un test d'exécution sur le matériel ni une comparaison des fichiers H3IMG
complets.

Hygiène du dépôt et inventaire généré
-------------------------------------

``scripts/check-executable.sh``
   Vérifie que les scripts shell suivis modifiés dans les commits récents ont le
   bit exécutable Git. La fenêtre par défaut couvre les cinq commits les plus
   récents.

``scripts/git-exe.sh``
   Marque un fichier suivi comme exécutable dans l'index Git et affiche l'entrée
   d'index résultante.

``scripts/check-nettype.sh``
   Valide ``default_nettype`` dans le RTL du projet suivi par Git sous ``src/``
   et ``tests/``. Les sources du bootloader tiers et des sous-modules sont
   exclues.

``scripts/inventory.sh``
   Inventorie les fichiers suivis par Git pour le chemin demandé et écrit des
   rapports Markdown, TSV et SHA-256 déterministes. Le script demande à Git les
   fichiers suivis plutôt que de parcourir des toolchains ignorées/non suivies.

``scripts/INVENTORY.md``
   Inventaire généré lisible par l'humain du répertoire scripts.

``scripts/INVENTORY.tsv``
   Inventaire généré lisible par machine du répertoire scripts.

``scripts/INVENTORY.sha256``
   Sortie générée de l'inventaire SHA-256.

``scripts/full-clean.sh``
   Nettoie les cibles de synthèse FPGA prises en charge et supprime l'arbre
   ``build/`` Hazard3-Doom. ``--dry-run`` affiche un aperçu du nettoyage. Les
   sous-modules, fichiers WAD et sources LiteDRAM versionnées sont
   volontairement conservés.


``scripts/test-scripts.sh``
   Exécute la validation syntaxique Bash et ShellCheck, la compilation Python,
   l'analyse PowerShell facultative, les contrôles de matrices de seeds générées,
   de distribution des sweeps et des politiques du dépôt. Sans option, il évite
   les builds et le matériel. ``--integration`` exécute en plus les builds
   complets et des sweeps routés d'échantillonnage pour les trois cibles ECP5.

.. code-block:: bash

   ./scripts/test-scripts.sh
   ./scripts/test-scripts.sh --integration --dry-run
   ./scripts/test-scripts.sh --integration

Validation VisualGDB et chaîne d'outils Windows
-----------------------------------------------

``scripts/check-windows-visualgdb.ps1``
   Valide les réglages du projet VisualGDB/NMake Windows natif et les commandes
   attendues de build/nettoyage du moniteur xPack.

``scripts/check-wsl-visualgdb.ps1``
   Valide le pont VisualGDB WSL, les chemins de build/debug WSL attendus et les
   fins de ligne des scripts shell suivis nécessaires à Bash.

``scripts/setup-xpack-riscv-gcc.cmd``
   Installe/configure xPack GNU RISC-V Embedded GCC sous ``bin/riscv-gcc`` pour
   le flux de build natif Windows.

.. note::

   Le comportement des scripts évolue plus vite que la documentation de
   l'architecture. Lorsqu'une option n'est pas documentée ici, utilisez le texte
   usage/help du script checkouté et sa validation des variables d'environnement
   comme source faisant autorité.

Liens associés
--------------

* `RISC-V GCC XPACK <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_
