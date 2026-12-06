Profils de cartes
=================

.. list-table::
   :header-rows: 1
   :widths: 18 16 28 14 24

   * - Carte
     - Profil mémoire
     - Mémoire externe/contrôleur
     - Horloge système
     - Note vidéo/build
   * - ULX3S 85F
     - ``64m``
     - SDR SDRAM 16 bits ; chemin du contrôleur natif ``ahb_sdram``
     - 25 MHz par défaut ; 40/50 MHz expérimentaux
     - 320x200 par défaut ; modes étendus disponibles
   * - ULX3S 12F
     - ``32m`` par défaut ; ``64m`` en option
     - SDR SDRAM 16 bits ; chemin du contrôleur natif ``ahb_sdram``
     - 40 MHz
     - Scanout SDRAM compact 320x200
   * - ULX4M-LD 85F
     - ``64m``
     - Profil DDR3/DDR3L Micron ``MT41K512M16HA`` ou Alliance ``AS4C256M16D3`` ; ``ahb_litedram`` + LiteDRAM généré/``ECP5DDRPHY``
     - CPU/AHB 40 MHz ; port utilisateur LiteDRAM 60 MHz ; référence/init 25 MHz
     - Micron qualifié sur le matériel ; profils générés propres au composant
   * - ULX4M-LS 85F
     - ``32m``
     - SDR SDRAM 16 bits de 32 Mio ; chemin du contrôleur natif ``ahb_sdram``
     - 50 MHz
     - Chemin mémoire SDR natif

Le moniteur, l'image Doom liée et la cartographie mémoire SDRAM doivent utiliser
le même profil mémoire. Les wrappers de build complets pour chaque carte règlent
automatiquement le profil et l'horloge propres à leur cible.

Paramètres de routage nextpnr par défaut
----------------------------------------

Les wrappers des cartes prennent leurs paramètres de routage par défaut dans
une seule implémentation commune, ``scripts/ecp5-board-defaults.sh``.
Les affectations actuelles sont incluses directement depuis ce fichier afin que
la documentation n'en conserve pas une seconde copie :

.. literalinclude:: ../../scripts/ecp5-board-defaults.sh
   :language: bash
   :start-at: ULX3S_12F_DEFAULT_NEXTPNR_SEED=
   :end-at: ULX4M_LD_85F_DEFAULT_NEXTPNR_HEAP_TIMINGWEIGHT=

``NEXTPNR_SEED`` peut toujours remplacer la valeur par défaut de la carte pour
un routage explicite. Ces valeurs sont des références de release, pas des
optima permanents.

.. warning::

   Dans ``v0.2.0``, la cible nextpnr par défaut de l'ULX3S 85F est
   ``--um5g-85k`` ; le ``LFE5U-85F-6`` prévu exige ``--85k --speed 6``
   (boîtier ``CABGA381``). Les résultats de timing obtenus avec le réglage
   incorrect ne prouvent pas la fermeture temporelle pour le FPGA prévu.
   Le helper ECP5 actuel utilise ``--85k --speed 6``. Voir
   `Hazard3-Doom #21 <https://github.com/ulx3s/Hazard3-Doom/issues/21>`_ et
   `Hazard3 #10 <https://github.com/ulx3s/Hazard3/issues/10>`_.

Les FPGA ECP5 par défaut sont ``LFE5U-85F-6`` (ULX3S-85F), ``LFE5U-12F-6``
(ULX3S-12F), ``LFE5U-45F-6`` (sweep compact ULX3S-45F) et
``LFE5UM-85F-8`` (ULX4M-LD). Les deux profils 85F acceptent les variantes
85F LFE5U, LFE5UM et LFE5UM5G aux grades pris en charge. Sélectionnez la
puce installée via ``ECP5_PNR_DEVICE`` en local ou ``ecp5_fpga_part`` dans CI,
indépendamment de la carte et des horloges. Boîtier par défaut : ``CABGA381``.
Compatibilité physique et qualification matérielle restent distinctes.
HDMI : 640x480 pour ULX3S-85F, 1024x600 pour 12F/45F/ULX4M-LD.
Voir :doc:`timing-sweeps` pour les options et la découverte d’horloges commune.

Validation FPGA actuelle
------------------------

Les résultats routés suivants utilisent OSS CAD Suite ``2026-12-05`` (Yosys
``0.71+207`` / ``1813f7b2b``, nextpnr ``0.11.1-146-gff473630``).
Chaque carte utilise un netlist figé et les seeds 1 à 260. Les 1 300
routages ont abouti ; 1 042 satisfont toutes les horloges requises. Les
seeds sont sélectionnés selon :doc:`timing-sweeps`. Les rapports détaillés,
avec les hash des netlists et la configuration du workflow, sont liés ci-dessous.

.. list-table::
   :header-rows: 1
   :widths: 20 8 18 25 13 16

   * - Carte
     - Seed
     - Sys cible / routée (MHz)
     - Autres horloges routées (MHz)
     - PASS / total
     - Marge / durée
   * - `ULX3S 12F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555000792>`_
     - 43
     - 40 / 42.54
     - pixel 88.17; TMDS 284.50
     - 149/260 (57.3%)
     - 6.3% / 0:54
   * - `ULX3S 45F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555003575>`_
     - 23
     - 40 / 42.44
     - pixel 92.61; TMDS 283.37
     - 134/260 (51.5%)
     - 6.1% / 1:09
   * - `ULX3S 85F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47554998615>`_
     - 111
     - 25 / 29.18
     - pixel 52.94; TMDS 264.48
     - 260/260 (100.0%)
     - 16.7% / 1:20
   * - `ULX4M-LD 85F <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555006125>`_
     - 80
     - 40 / 44.02
     - utilisateur LiteDRAM 72.31; pixel 66.81; TMDS 350.88; init 269.25
     - 239/260 (91.9%)
     - 10.1% / 1:53
   * - `ULX5M-GS <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47555008189>`_
     - 5
     - 12 / 16.52
     - n/a
     - 260/260 (100.0%)
     - 37.7% / 1:17

Ces résultats de timing statique ne constituent pas une nouvelle qualification
matérielle. Les seeds 12F et 45F sont des choix de repli à marge maximale :
aucun PASS n’atteint la marge préférée de 10 %. Le résultat 85F concerne
uniquement 25 MHz, le 45F reste un profil de sweep et le résultat GateMate
concerne le moniteur sans vidéo à 12 MHz, non le chargeur SERV.

Points de contrôle historiques
------------------------------

Les valeurs routées ci-dessous sont des points de contrôle de régression issus
des builds du projet. Les révisions exactes, le SHA256 du netlist, les versions
des outils CAD et les paramètres du sweep doivent être lus dans l'artifact
correspondant ; ces valeurs ne sont pas des garanties de timing portables :

.. list-table::
   :header-rows: 1
   :widths: 24 12 40 24

   * - Carte
     - Seed
     - Résultat routé
     - État
   * - ULX3S 85F
     - 11
     - Profil 25 MHz avec ``--85k --speed 6`` correct
     - Ancien PASS 50 MHz obtenu avec un modèle incorrect ; non qualifié
   * - ULX3S 12F
     - 82
     - ``clk_sys`` 42.70 MHz
     - PASS à 40 MHz
   * - ULX4M-LD 85F
     - 83
     - ``clk_sys`` 43.63 MHz ; port utilisateur LiteDRAM 67.51 MHz
     - PASS à 40 MHz / 60 MHz ; route sélectionnée pour la release

Ces résultats correspondent à des routes précises. Le seed 8 de l’ULX4M-LD
a passé les contraintes de timing sur une netlist figée, mais sa qualification
matérielle reste à effectuer. La qualification antérieure du seed 2 est
conservée séparément.

Le point de contrôle ULX4M-LD qualifié sur le matériel utilise un netlist
figé, le seed 2 et
HeAP ``timingweight=30``. Le bitstream testé sur le matériel a pour SHA256
``294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de``.
La carte équipée de mémoire Micron a réussi la suite complète de qualification
DDR, le stress du heap, le test Doom et l'exécution RV32 depuis la DDR. Un
nouveau netlist doit être routé puis qualifié à nouveau ; un PASS de timing seul
ne suffit pas. Voir :doc:`timing-sweeps` pour la provenance et les règles de
comparaison.

Le point de contrôle ULX4M-LD qualifié sur matériel est nettement plus robuste
que l'ancien état de développement ``ALLOW_TIMING_FAILURE``. La netlist figée
exacte était :

.. code-block:: text

   160c536b12e46667990c887571da6f443ccc6c5a2ba644033db43fc783ea9453

Le routage qualifié sur matériel et conforme au timing utilisait le seed 2 de
nextpnr avec HeAP ``timingweight=30``. Le bitstream exact testé localement avait
pour SHA256 :

.. code-block:: text

   294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de

La même netlist figée échouait avec l'ancien réglage HeAP ``timingweight=10``, ce
qui montre que les paramètres de placement/routage font partie du dossier de
qualification et ne sont pas un détail accessoire.

La validation matérielle sur la carte Micron a ensuite réussi la suite complète
``q`` de qualification SDRAM, le stress du tas de 40 Mio, le test rapide de la
plate-forme Doom et l'exécution RV32 copiée depuis la DDR. Un PASS de timing seul
ne suffit pas pour revendiquer une qualification DDR.

Une nouvelle précharge du moniteur résident ou toute autre modification visible
par la synthèse crée une nouvelle netlist. Conservez l'artefact seed 2 qualifié
comme référence, puis relancez le routage et la qualification.

Bases principales des périphériques ULX3S
-----------------------------------------

.. list-table::
   :header-rows: 1

   * - Périphérique
     - Base
   * - Pont SAO
     - ``0x40009000``
   * - SD SPI
     - ``0x4000A000``
   * - HDMI/vidéo
     - ``0x4000C000``
