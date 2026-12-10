Hazard3-Doom
============

**Doom sur le processeur RISC-V Hazard3 dans un FPGA ECP5 - et un terrain d'expérimentation pratique pour comprendre comment processeur, logique FPGA, mémoire, vidéo, firmware et logiciel s'assemblent.**

Hazard3-Doom est bien plus que Doom porté sur une carte FPGA supplémentaire.
C'est un écosystème matériel et logiciel pédagogique construit autour du
processeur RISC-V open source Hazard3 et des familles FPGA ECP5 ULX3S et ULX4M.


:doc:`Nouveautés <whats-new>` - Derniers ajouts et mises à jour de la documentation.

:doc:`glossary` - Définitions et aperçus terminologiques dans la documentation.

**Lecture et copie :** Choisissez Clair, Sombre ou Système dans l’en-tête
de navigation (ouvrez le menu sur petit écran). Sélectionnez l’icône de copie
au-dessus d’un exemple de code. Vérifiez les commandes copiées avant de les exécuter.

.. admonition:: Le même CPU Hazard3 que dans le Raspberry Pi RP2350
   :class: important

   Hazard3 n'est pas un processeur créé uniquement pour ce projet. Le
   microcontrôleur RP2350 de Raspberry Pi contient une paire de cœurs RISC-V
   Hazard3 open hardware, sélectionnables à la place de sa paire de Cortex-M33,
   et le RP2350 équipe la famille Raspberry Pi Pico 2. Hazard3-Doom synthétise
   cette même architecture de processeur Hazard3 open source dans le FPGA ECP5.

   La configuration du processeur n'est pas identique : RP2350 et Hazard3-Doom
   activent des fonctionnalités et extensions ISA Hazard3 optionnelles
   différentes pour leurs SoC respectifs. Cette origine CPU et ce RTL communs
   font de Hazard3-Doom un moyen pratique d'étudier cette architecture dans un
   système que vous pouvez reconstruire et modifier.

   * `Raspberry Pi RP2350 <https://www.raspberrypi.com/products/rp2350/>`_
   * `Datasheet RP2350 - processeur Hazard3 <https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf>`_
   * `Raspberry Pi Pico 2 <https://www.raspberrypi.com/products/raspberry-pi-pico-2/>`_
   * `RTL Hazard3 amont <https://github.com/Wren6991/Hazard3>`_

.. warning::

   Dans la version ``v0.2.0``, la cible FPGA sélectionnée par défaut pour
   l'ULX3S 85F est incorrecte : nextpnr utilise ``--um5g-85k`` au lieu de
   ``--85k --speed 6`` pour le ``LFE5U-85F-6``. Les résultats de timing et
   les bitstreams produits avec ce réglage ne doivent pas être considérés
   comme qualifiés pour le composant prévu. Le réglage sera corrigé à partir
   de ``v0.2.1``. Voir `Hazard3-Doom #21 <https://github.com/ulx3s/Hazard3-Doom/issues/21>`_ et
   `Hazard3 #10 <https://github.com/ulx3s/Hazard3/issues/10>`_.

Le projet réunit des exemples C et Verilog, des conceptions FPGA, la vidéo HDMI
et les framebuffers, des contrôleurs de mémoire externe, l'accès à la carte SD,
le débogage UART et JTAG, un moniteur de démarrage résident, des outils de
téléversement côté hôte et une application DoomGeneric chargeable.

Un outil de diagnostic I2C basé sur l'`I2CDriver <https://i2cdriver.com/>`_
d'Excamera Labs est également inclus. Le même code fournit en bonus la
:doc:`fonction SAO Hackaday Supercon <user-guide/sao>`.

Vous pouvez simplement jouer à Doom sur un CPU RISC-V soft, ou descendre plus
profondément dans le système pour voir comment un ordinateur complet basé sur
FPGA est construit : intégration du processeur, mémoire, horloges et timing,
vidéo, périphériques, démarrage, chargement et outils de débogage.

Que vous expérimentiez avec RISC-V, appreniez le Verilog ou vouliez comprendre
ce qu'il faut pour faire fonctionner Doom sur un matériel que vous pouvez
inspecter et modifier de bout en bout, Hazard3-Doom est conçu pour être exploré.

.. note::

   Ces pages décrivent la version de documentation sélectionnée. Les
   fonctionnalités encore en évolution sont signalées explicitement. Les pages
   détaillées sur l'architecture du processeur sont également rattachées à
   l'instantané exact du code source Hazard3 indiqué dans
   :doc:`architecture/hazard3/index`.

.. important:: Sous Windows, les builds depuis les sources utilisent WSL

   Sous Windows, les instructions de build et de développement depuis les
   sources exigent **WSL avec Ubuntu et Bash**. PowerShell et ``cmd.exe`` ne
   sont pas des shells de build pris en charge pour les scripts du dépôt.
   Windows natif n'est utilisé que lorsqu'une page demande explicitement le
   Device Tool du navigateur, la gestion des pilotes USB, un téléversement via
   port COM ou un ``.exe`` Windows fourni. Le chemin
   :doc:`getting-started/no-install` dans le navigateur ne nécessite pas WSL.

   Les builds hôtes CMake sous Windows natif explicitement indiqués dans
   :doc:`walkthroughs/index` constituent une autre exception. Les builds
   FPGA et firmware RISC-V depuis les sources continuent à utiliser WSL.

Commencer ici
-------------

* :doc:`video-demos` - Regarder les démonstrations vidéo du projet.
* :doc:`about/index` - comprendre le projet et ce que vous pouvez y apprendre.
* :doc:`getting-started/no-install` - exécuter une ULX3S avec des images précompilées et le Device Tool, sans chaîne de build FPGA.
* :doc:`getting-started/quick-start` - installer les outils de développement et construire le FPGA, le moniteur résident et l'image Doom depuis les sources.
* :doc:`user-guide/web-tool` - utiliser l'outil Device Tool du navigateur pour les tâches courantes de mise en route et d'interaction.

Pour aller plus loin
--------------------

* :doc:`walkthroughs/renode` - Exécuter le firmware RISC-V et tester des LED virtuelles sans FPGA.
* :doc:`hardware/index` - explorer le matériel ULX3S et ULX4M et les notes de mise au point ULX5M-GS V005.
* :doc:`hardware/ulx5m/index` - consulter les tensions GPIO, le JTAG, l'USB et les essais de bootloader ULX5M-GS V005.
* :doc:`user-guide/pinouts` - consulter les brochages et le câblage pratique UART/JTAG.
* :doc:`user-guide/jtag-debugging` - déboguer Hazard3 avec OpenOCD/GDB ou VisualGDB.
* :doc:`user-guide/i2cdriver` - scanner et utiliser le bus I2C SAO de manière interactive.
* :doc:`user-guide/web-flasher` - programmer directement le FPGA ULX3S avec WebUSB.
* :doc:`architecture/hazard3/index` - découvrir le processeur RISC-V Hazard3, son pipeline, sa configuration ISA, ses bus et son architecture de débogage.
* :doc:`architecture/system` - comprendre comment s'assemblent le FPGA, le moniteur, la mémoire, HDMI, la SD, le SAO et l'ESP32.
* :doc:`reference/apb-peripherals` - consulter les adresses, registres, bits et exemples C autonomes des peripheriques APB.
* :doc:`reference/timing-sweeps` - exécuter les sweeps ECP5 et interpréter les résultats de timing.
* :doc:`user-guide/sd-card` - configurer un démarrage autonome à froid depuis une carte micro-SD.
* :doc:`getting-started/tiny-tapeout-ulx3s` - construire des projets Tiny Tapeout pour le FPGA ECP5 ULX3S.

.. toctree::
   :maxdepth: 3
   :caption: Vue d'ensemble du projet

   Nouveautés <whats-new>
   about/index
   video-demos

.. toctree::
   :maxdepth: 2
   :caption: Prise en main

   getting-started/index

.. toctree::
   :maxdepth: 2
   :caption: Educational Walkthroughs (English)

   walkthroughs/index

.. toctree::
   :maxdepth: 2
   :caption: Matériel

   hardware/index

.. toctree::
   :maxdepth: 2
   :caption: Guide utilisateur

   user-guide/index

.. toctree::
   :maxdepth: 2
   :caption: Architecture

   architecture/index

.. toctree::
   :maxdepth: 2
   :caption: Référence

   reference/index
   glossary
   faq
   troubleshooting
   contributing

Liens du projet
---------------

* `Dépôt Hazard3-Doom <https://github.com/ulx3s/Hazard3-Doom>`_
* `Projet Hazard3 amont <https://github.com/Wren6991/Hazard3>`_
* `Guide de conception et manuel de référence Hazard3 <https://wren.wtf/hazard3/doc/>`_
* `Source de la documentation Hazard3 <https://github.com/Wren6991/Hazard3/tree/stable/doc>`_
* `Projet DoomGeneric amont <https://github.com/ozkl/doomgeneric>`_
* `Sources matérielles ULX4M <https://github.com/intergalaktik/ulx4m>`_
* `Documentation matérielle ULX4M <https://github.com/intergalaktik/ulx4m-documentation>`_
* `Page ULX4M Crowd Supply <https://www.crowdsupply.com/intergalaktik/ulx4m>`_

* `Fork matériel Hazard3 pour ULX3S, branche ulx-doom <https://github.com/ulx3s/Hazard3/tree/ulx-doom>`_
* `Fork Hazard3-libfpga, branche ulx-doom <https://github.com/ulx3s/Hazard3-libfpga/tree/ulx-doom>`_
* `Hazard3-libfpga amont <https://github.com/Wren6991/libfpga>`_
* `Outil de brochage ULX3S <https://github.com/ulx3s/ulx3s-pinout>`_
* `ULX3S ulx3s.github.io <https://github.com/ulx3s/ulx3s.github.io>`_
* `Template Tiny Tapeout ULX3S <https://github.com/ulx3s/ttsky-verilog-template/tree/ulx3s>`_
* `Action GitHub Tiny Tapeout ULX3S <https://github.com/ulx3s/tt-gds-action/tree/experimental>`_
* `Outils de support Tiny Tapeout ULX3S <https://github.com/ulx3s/tt-support-tools/tree/experimental>`_
* `Extension du langage Verilog pour Visual Studio <https://github.com/gojimmypi/VerilogLanguageExtension>`_
* `I2CDriver <https://i2cdriver.com/>`_
