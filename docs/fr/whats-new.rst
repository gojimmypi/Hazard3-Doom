Nouveautés
==========

Suivez les ajouts et mises à jour importants de la documentation de
Hazard3-Doom, des plus récents aux plus anciens. Chaque entrée renvoie à la
page de la version sélectionnée. Ce journal concerne la documentation,
non les versions du logiciel.

Les entrées historiques reposent sur les dates de commit et les modifications
de fichiers de l’`historique Git de la documentation
<https://github.com/gojimmypi/Hazard3-Doom/commits/develop/docs>`_. Les dates
correspondent aux commits, pas nécessairement à la publication. Les descriptions
résument les changements importants ; les retouches et traductions seules sont
généralement omises. Les liens mènent aux pages actuelles de la version choisie,
non à des instantanés historiques.

.. _whats-new-2026-12-22:

2026-12-22
----------

.. _whats-new-2026-12-22-01:

ULX5M-GS JP1 and POR_EN probe
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Added:** :doc:`hardware/ulx5m/por-probe` - SRAM-only diagnostic walkthrough,
  verified JP1 open and closed LED observations, and a separate cold-start
  screening procedure.

.. _whats-new-2026-12-10:

2026-12-10
----------

.. _whats-new-2026-12-10-01:

Démonstrations vidéo
~~~~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`video-demos` - Liens vers les deux démonstrations vidéo de Hazard3-Doom.

.. _whats-new-2026-12-04:

2026-12-04
----------

.. _whats-new-2026-12-04-01:

Simulation Renode
~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`walkthroughs/renode` - Instructions RISC-V, CPU et GPIO
  virtuel sans matériel, installation, builds reproductibles, rapports et CI ;
  glossaire correspondant dans les trois langues.

.. _whats-new-2026-12-04-02:

Apparence et copie du code
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`index` - Modes clair, sombre et système, boutons
  de copie du code localisés et tests de régression de la présentation.

.. _whats-new-2026-12-03:

2026-12-03
----------

.. _whats-new-2026-12-03-01:

Inspecteur de sécurité wolfBoot
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajouté :** :doc:`user-guide/ghidra-wolfboot-inspector` - Inspecteur
  ancrable, quatre onglets, navigation bidirectionnelle, couleurs d’état, avis
  de sécurité et 85 contrôles de modèle / 16 cas headless.

.. _whats-new-2026-12-03-02:

Options d’importation wolfBoot
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`user-guide/ghidra-wolfboot-import` - Configuration des
  compagnons, choix automatique du chiffrement, mémorisation, chemins,
  étiquettes, alternatives CLI et analyse de blinky signé.

.. _whats-new-2026-12-03-03:

Build et tests wolfBoot
~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Valeurs communes de
  build, accès natif Gradle, comparaison des archives et tests de régression.

.. _whats-new-2026-12-03-04:

Analyse de Blinky signé
~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`walkthroughs/wolfboot-blinky` - Analyse de l'image signée.

.. _whats-new-2026-12-02:

2026-12-02
----------

.. _whats-new-2026-12-02-01:

Prise en charge de Ghidra 12.2
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` et :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 et 12.2/JDK 25 sous Windows ; archives
  séparées, adaptateurs API, compatibilité des bases de programmes, choix
  explicite du JDK et matrice GitHub Actions à deux versions.

.. _whats-new-2026-12-02-02:

Installation de Ghidra
~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra` - Téléchargement, installation
  Windows et Linux/WSL, choix du JDK 21 ou 25, installations parallèles
  et dépannage ; lien depuis le guide wolfBoot.

.. _whats-new-2026-12-02-03:

Glossaire interactif
~~~~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`glossary` - Référence terminologique, liens automatiques
  vers la première occurrence et aperçus locaux au survol et au clavier.

.. _whats-new-2026-12-02-04:

Importation de firmware chiffré
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Importation directe
  du firmware chiffré dans Ghidra, sélection explicite du chiffrement,
  boutons Browse pour les clés, export facultatif du texte clair vérifié,
  provenance du fichier chiffré, tests et précautions pour données sensibles.

.. _whats-new-2026-12-01:

2026-12-01
----------

.. _whats-new-2026-12-01-01:

Inspection du firmware chiffré
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Inspection des images
  chiffrées ChaCha20 et AES-CTR, formats de clé/IV, export vérifié,
  exercice d'importation et précautions de confidentialité.

.. _whats-new-2026-12-01-02:

Vérification des empreintes et signatures
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Vérification des
  empreintes SHA-256 et signatures Ed25519, exercices avec fixtures amont
  et indépendantes, sélection de clé publique, états de vérification,
  couverture du hachage, couleurs des champs, cas négatifs et tests Windows
  et Linux. L'autorisation de démarrage n'est pas vérifiée.

* **Mise à jour:** :doc:`user-guide/ghidra-wolfboot` - Décrit la mise en
  évidence des champs cryptographiques du chargeur wolfBoot. La mise en
  évidence seule ne prouve ni la validité de la signature ni l’autorisation de
  démarrage.

.. _whats-new-2026-12-01-03:

Extension Ghidra wolfBoot
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`user-guide/ghidra-wolfboot` - Construction et installation
  du chargeur indépendant pour Ghidra 12.1.3, génération, inspection et importation d'une image
  synthétique. Captures d'écran, carte mémoire du manifeste et de la charge
  utile, inspection et extraction en ligne de commande. Les instructions
  de vérification figurent dans la mise à jour précédente.

.. _whats-new-2026-12-01-04:

Liens Ghidra et guide utilisateur
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour :** :doc:`user-guide/ghidra` - Distingue l'extension H3IMG
  du chargeur wolfBoot indépendant et renvoie au nouveau guide.

* **Mise à jour :** :doc:`user-guide/index` - Ajoute le guide wolfBoot à la
  section de débogage avec H3IMG et JTAG.

.. _whats-new-2026-12-01-05:

Journal de documentation
~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`whats-new` - Introduit ce journal de documentation par
  ordre chronologique inverse.

.. _whats-new-2026-12-01-06:

Consignes de contribution
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`contributing` - Ajoute les consignes de maintenance
  du journal de documentation.

.. Historical source commits: ca0cf9f7, 57ac8584, fe75b7b9

.. _whats-new-2026-11-30:

2026-11-30
----------

.. _whats-new-2026-11-30-01:

Exercices guidés
~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`walkthroughs/index` - Exercices guidés sur les systèmes
  embarqués avec prérequis, commandes, observations et critères de réussite.

.. _whats-new-2026-11-30-02:

Blinky authentifié
~~~~~~~~~~~~~~~~~~

* **Ajout :** :doc:`walkthroughs/wolfboot-blinky` - Exercice pas à pas : builds
  hôtes Windows natif et WSL, compilation croisée RISC-V, commande directe des
  LED, clés de développement, exécution authentifiée et tests de rejet avec
  OpenOCD et GDB sur ULX3S-85F. Démonstration d'exécution authentifiée en
  mémoire volatile, non un démarrage sécurisé de production.


.. Historical source commits: d435d9fe

.. _whats-new-2026-11-28:

2026-11-28
----------

.. _whats-new-2026-11-28-01:

Détection des horloges ECP5
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/board-profiles` et
  :doc:`reference/timing-sweeps` - Généralise la détection des noms d'horloge
  ECP5 pour l'analyse temporelle ULX3S et ULX4M.

.. Historical source commits: 35a13c5d

.. _whats-new-2026-11-25:

2026-11-25
----------

.. _whats-new-2026-11-25-01:

Chargeur ULX5M
~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx5m/serv-bootloader` - Consigne le premier
  chargeur ULX5M fonctionnel et actualise ses instructions d'utilisation.

.. Historical source commits: 74db4037

.. _whats-new-2026-11-19:

2026-11-19
----------

.. _whats-new-2026-11-19-01:

Paramètres FPGA et HDMI
~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/board-profiles`, :doc:`reference/scripts`,
  :doc:`reference/timing-sweeps`, :doc:`getting-started/build` et
  :doc:`architecture/video` - Décrit les réglages configurables du composant
  FPGA, du boîtier, de la classe de vitesse et du HDMI, ainsi que les
  procédures de build et de balayage temporel.

.. Historical source commits: 1a4b257b

.. _whats-new-2026-11-04:

2026-11-04
----------

.. _whats-new-2026-11-04-01:

Brochage SAO
~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/sao` - Corrige le brochage SAO et ajoute
  des illustrations de la broche 1 des connecteurs J1/J2 ULX3S.

.. Historical source commits: 1d2e5c5a

.. _whats-new-2026-11-03:

2026-11-03
----------

.. _whats-new-2026-11-03-01:

Horloge ULX3S par défaut
~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/board-profiles` et
  :doc:`getting-started/no-install` - Documente la réduction de l'horloge
  ULX3S par défaut et la classe de vitesse ECP5 6 du LFE5U-85F-6BG381C.

.. Historical source commits: 32b3fd7d

.. _whats-new-2026-10-31:

2026-10-31
----------

.. _whats-new-2026-10-31-01:

Chargeur seed 160
~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx5m/serv-bootloader` et
  :doc:`user-guide/bootloader` - Consigne le chargeur ULX5M-GS fonctionnel
  avec seed 160 et les tests de régression associés.

.. Historical source commits: 757c233e

.. _whats-new-2026-10-30:

2026-10-30
----------

.. _whats-new-2026-10-30-01:

Guide du chargeur SERV
~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/ulx5m/serv-bootloader` - Introduit le guide du
  chargeur SERV pendant les essais de mise à jour d'images complètes.

.. _whats-new-2026-10-30-02:

Écriture DFU protégée
~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx5m/serv-bootloader`,
  :doc:`hardware/ulx5m/bringup` et :doc:`user-guide/bootloader` - Décrit la
  qualification du FWTF DFU seed 160 pour la première écriture flash protégée,
  alors en cours, et ajoute des illustrations de la configuration SW1.

.. Historical source commits: 48de8198, d15db9c0

.. _whats-new-2026-10-29:

2026-10-29
----------

.. _whats-new-2026-10-29-01:

Multiboot GateMate v72
~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/ulx5m/multiboot-v72` - Consigne le travail
  multiboot GateMate v72 avant les essais v73 et un nouveau balayage temporel.

.. Historical source commits: b14c2251

.. _whats-new-2026-10-28:

2026-10-28
----------

.. _whats-new-2026-10-28-01:

Configuration ULX5M
~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx5m/bringup`, :doc:`hardware/ulx5m/index`
  et :doc:`user-guide/bootloader` - Développe les modes du chargeur et la
  configuration de la carte ULX5M. Le schéma ULX5M-GS v005 est ajouté au dépôt
  le même jour.

.. _whats-new-2026-10-28-02:

I2CDriver HDMI
~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/i2cdriver` - Actualise I2CDriver avec la
  documentation ULX5M ; une illustration d'exemple I2CDriver HDMI est ajoutée
  le même jour.

.. Historical source commits: 5780438e

.. _whats-new-2026-10-23:

2026-10-23
----------

.. _whats-new-2026-10-23-01:

Mise en service matérielle
~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/ulx3s/schematic-highlights` et
  :doc:`hardware/ulx5m/bringup` - Ajoute les points clés du schéma ULX3S et
  les notes de mise en service ULX5M. Les références matérielles associées
  sont développées.

.. Historical source commits: 3c73267d

.. _whats-new-2026-10-21:

2026-10-21
----------

.. _whats-new-2026-10-21-01:

Alimentation et dépannage ULX5M
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx5m/index`, :doc:`hardware/index` et
  :doc:`troubleshooting` - Développe les notes matérielles ULX5M, les
  illustrations d'alimentation USB de la carte porteuse et le dépannage avec
  le balayage des seeds du chargeur.

.. Historical source commits: 1ecf6d78

.. _whats-new-2026-10-20:

2026-10-20
----------

.. _whats-new-2026-10-20-01:

Guide matériel ULX5M
~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/ulx5m/index` - Introduit la documentation
  matérielle ULX5M.

.. Historical source commits: f10cc3d5

.. _whats-new-2026-10-18:

2026-10-18
----------

.. _whats-new-2026-10-18-01:

Récupération et sauvegardes flash
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/bootloader`, :doc:`troubleshooting` et
  :doc:`reference/scripts` - Consigne les diagnostics JEDEC vérifiés, la
  vérification de lecture flash, les procédures de récupération et les
  sauvegardes flash ULX5M validées de 4 Mio.

.. Historical source commits: ce91f794, 335aac58

.. _whats-new-2026-10-17:

2026-10-17
----------

.. _whats-new-2026-10-17-01:

Timing du chargeur à 48 MHz
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/bootloader` et :doc:`troubleshooting` -
  Consigne le premier résultat temporel satisfaisant du chargeur ULX5M à 48
  MHz.

.. Historical source commits: 6c4bd02a

.. _whats-new-2026-10-12:

2026-10-12
----------

.. _whats-new-2026-10-12-01:

CoreMark
~~~~~~~~

* **Ajout:** :doc:`user-guide/coremark` - Introduit la documentation du
  benchmark CoreMark.

.. _whats-new-2026-10-12-02:

Débogage et scripts
~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/jtag-debugging` et
  :doc:`reference/scripts` - Actualise les références de débogage et de
  scripts avec la documentation CoreMark.

.. _whats-new-2026-10-12-03:

Extension Ghidra H3IMG
~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/ghidra` et :doc:`reference/h3img-format` -
  Introduit l'extension Ghidra H3IMG et la référence du format de conteneur
  exécutable.

.. _whats-new-2026-10-12-04:

Device Tool du navigateur
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/web-tool` - Actualise la documentation du
  Device Tool dans le navigateur avec l'extension H3IMG.

.. Historical source commits: 2ad8f5aa, ac9c6713

.. _whats-new-2026-10-11:

2026-10-11
----------

.. _whats-new-2026-10-11-01:

Routage ECP5 et seeds
~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/board-profiles`,
  :doc:`reference/timing-sweeps`, :doc:`reference/scripts`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`getting-started/build` et
  :doc:`user-guide/build` - Décrit les améliorations des réglages de routage
  ECP5 par défaut et la cohérence des seeds dans les procédures de build
  propres aux cartes.

.. Historical source commits: 9b646ec6

.. _whats-new-2026-10-05:

2026-10-05
----------

.. _whats-new-2026-10-05-01:

Débogage JTAG ULX4M
~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/jtag-debugging` et :doc:`troubleshooting`
  - Documente les premiers essais de débogage JTAG ULX4M-LD avec VisualGDB.

.. Historical source commits: 611c548f

.. _whats-new-2026-10-01:

2026-10-01
----------

.. _whats-new-2026-10-01-01:

Chaînes d'outils multiplateformes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/prerequisites`,
  :doc:`getting-started/quick-start`, :doc:`troubleshooting` et
  :doc:`reference/apb-peripherals` - Améliore les instructions de détection et
  d'installation des chaînes d'outils sur plusieurs plateformes.

.. Historical source commits: 5db06b8f

.. _whats-new-2026-09-29:

2026-09-29
----------

.. _whats-new-2026-09-29-01:

Linux et OSS CAD Suite
~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/index`, :doc:`getting-started/build`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/programming` et
  :doc:`troubleshooting` - Clarifie l'installation Linux et OSS CAD Suite et
  synchronise les documentations française et croate.

.. Historical source commits: 3cecc3ee

.. _whats-new-2026-09-21:

2026-09-21
----------

.. _whats-new-2026-09-21-01:

Périphériques APB
~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`reference/apb-peripherals` - Introduit la référence des
  périphériques APB mappés en mémoire.

.. _whats-new-2026-09-21-02:

Migration H3IMG
~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/memory-map`,
  :doc:`getting-started/no-install`, :doc:`user-guide/doom`,
  :doc:`user-guide/sd-card`, :doc:`user-guide/monitor`,
  :doc:`user-guide/web-tool` et :doc:`user-guide/bootloader` - Décrit la
  migration de .h3d vers .h3img pour le chargement du firmware, le stockage,
  les outils du navigateur et le démarrage.

.. Historical source commits: 4aa74893

.. _whats-new-2026-09-17:

2026-09-17
----------

.. _whats-new-2026-09-17-01:

Brochage JTAG et UART
~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/pinouts`,
  :doc:`user-guide/jtag-debugging`, :doc:`getting-started/no-install` et
  :doc:`user-guide/web-flasher` - Ajoute les illustrations des brochages JTAG
  et UART ULX3S et clarifie le câblage et la programmation.

.. _whats-new-2026-09-17-02:

Démarrage sans installation
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`getting-started/no-install` - Introduit le démarrage dans
  le navigateur avec des fichiers précompilés, la programmation FPGA et le
  chargement du firmware et de l'IWAD.

.. Historical source commits: 3268b225, 4a9888b5

.. _whats-new-2026-09-16:

2026-09-16
----------

.. _whats-new-2026-09-16-01:

Version OSS CAD Suite
~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/build` et :doc:`user-guide/bootloader` -
  Fixe la version documentée d'OSS CAD Suite au 2026-09-14 ; il s'agit d'un
  choix historique, pas d'une recommandation actuelle.

.. _whats-new-2026-09-16-02:

Liste des figures
~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`reference/figures` - Ajoute la liste des figures et les
  références associées.

.. Historical source commits: f12d091b, b1ffe4a6

.. _whats-new-2026-09-15:

2026-09-15
----------

.. _whats-new-2026-09-15-01:

Guide des brochages
~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/pinouts` - Introduit le guide dédié aux
  brochages des cartes.

.. _whats-new-2026-09-15-02:

Illustrations matérielles
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx4m/pinout-and-revisions`, :doc:`hardware/ulx4m/memory` et
  :doc:`user-guide/jtag-debugging` - Développe les illustrations et liens sur
  le matériel, la mémoire et le débogage, dont la comparaison ECP5 et le
  brochage ULX4M-LD.

.. Historical source commits: 79c72de5

.. _whats-new-2026-09-14:

2026-09-14
----------

.. _whats-new-2026-09-14-01:

Contrôle des prérequis
~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/quick-start` - Ajoute le script de
  vérification des prérequis au guide de démarrage rapide.

.. _whats-new-2026-09-14-02:

Détection du système
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/web-flasher` - Documente la détection du
  système d'exploitation dans le programmateur Web.

.. _whats-new-2026-09-14-03:

Manuel Hazard3 amont
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/hazard3/index` et
  :doc:`architecture/hazard3/isa-and-configuration` - Intègre la documentation
  amont du processeur Hazard3 dans le manuel du projet.

.. Historical source commits: 8374220e, 4b1ba1b2, 69ec9aee

.. _whats-new-2026-09-13:

2026-09-13
----------

.. _whats-new-2026-09-13-01:

Outils Web et dépannage
~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/web-tool`, :doc:`user-guide/web-flasher`,
  :doc:`user-guide/web-serial`, :doc:`getting-started/quick-start` et
  :doc:`troubleshooting` - Actualise les instructions du Device Tool, les
  procédures de programmation et de liaison série et le dépannage.

.. _whats-new-2026-09-13-02:

Protocole H3SNIP1
~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/web-serial` - Clarifie le protocole
  H3SNIP1.

.. Historical source commits: 1656151a, fa0a249e

.. _whats-new-2026-09-12:

2026-09-12
----------

.. _whats-new-2026-09-12-01:

Révision des sources Hazard3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/source-tour` et :doc:`architecture/repositories`
  - Paramètre les références au commit du sous-module Hazard3 pour que le
  guide architectural suive la révision sélectionnée.

.. Historical source commits: 97c1c426

.. _whats-new-2026-09-11:

2026-09-11
----------

.. _whats-new-2026-09-11-01:

Dépannage USB et VM
~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`troubleshooting`, :doc:`getting-started/vm-tips`,
  :doc:`getting-started/prerequisites`, :doc:`user-guide/jtag-debugging` et
  :doc:`user-guide/web-tool` - Développe le dépannage USB et les instructions
  de configuration de l'hôte et des machines virtuelles.

.. _whats-new-2026-09-11-02:

Guide de compilation
~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/build` - Introduit le guide de build dédié aux
  utilisateurs.

.. _whats-new-2026-09-11-03:

I2C SAO
~~~~~~~

* **Mise à jour:** :doc:`user-guide/sao` et :doc:`getting-started/quick-start`
  - Améliore la documentation I2C SAO et les instructions de démarrage rapide
  associées.

.. Historical source commits: cee189cc, 0904edd0, a036d67c

.. _whats-new-2026-09-10:

2026-09-10
----------

.. _whats-new-2026-09-10-01:

Guide matériel ULX3S
~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/ulx3s/index`,
  :doc:`hardware/ulx3s/overview-and-variants`,
  :doc:`hardware/ulx3s/fpga-and-clocking`, :doc:`hardware/ulx3s/memory`,
  :doc:`hardware/ulx3s/boot-and-flash`, :doc:`hardware/ulx3s/interfaces`,
  :doc:`hardware/ulx3s/pinout-and-revisions`,
  :doc:`hardware/ulx3s/video-and-storage` et :doc:`hardware/ulx3s/sources` -
  Introduit le guide matériel complet ULX3S.

.. _whats-new-2026-09-10-02:

Machines virtuelles
~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`getting-started/vm-tips` - Ajoute des instructions de
  configuration de machines virtuelles.

.. _whats-new-2026-09-10-03:

Prérequis et schémas
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/prerequisites`,
  :doc:`hardware/ulx4m/sources` et :doc:`troubleshooting` - Développe les
  prérequis et les références matérielles, notamment les schémas ULX4M.

.. Historical source commits: 8590e3a5, ff85eda0

.. _whats-new-2026-09-06:

2026-09-06
----------

.. _whats-new-2026-09-06-01:

Guide Device Tool
~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/web-tool` - Introduit le guide Device Tool dans
  le navigateur et ses procédures intégrées de programmation et de liaison
  série.

.. _whats-new-2026-09-06-02:

Seeds de compilation
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/build`,
  :doc:`reference/board-profiles` et :doc:`reference/scripts` - Actualise les
  instructions de build et les seeds propres aux cartes pour la version
  publiée.

.. Historical source commits: da2371a1, b0b51d47

.. _whats-new-2026-09-05:

2026-09-05
----------

.. _whats-new-2026-09-05-01:

Tiny Tapeout
~~~~~~~~~~~~

* **Ajout:** :doc:`getting-started/tiny-tapeout-ulx3s` - Introduit la
  procédure FPGA Tiny Tapeout pour ULX3S.

.. _whats-new-2026-09-05-02:

Guide matériel ULX4M
~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`hardware/index`, :doc:`hardware/ulx4m/index`,
  :doc:`hardware/ulx4m/overview-and-variants`,
  :doc:`hardware/ulx4m/fpga-and-clocking`, :doc:`hardware/ulx4m/memory`,
  :doc:`hardware/ulx4m/boot-and-flash`, :doc:`hardware/ulx4m/interfaces`,
  :doc:`hardware/ulx4m/pinout-and-revisions`,
  :doc:`hardware/ulx4m/video-and-storage` et :doc:`hardware/ulx4m/sources` -
  Introduit la section de documentation matérielle et le guide matériel
  complet ULX4M.

.. Historical source commits: 2989baf0, 2358e2ae

.. _whats-new-2026-09-03:

2026-09-03
----------

.. _whats-new-2026-09-03-01:

Chargeur DFU
~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/bootloader` - Introduit la documentation du
  chargeur DFU, avec les références de programmation et de débogage.

.. _whats-new-2026-09-03-02:

DDR3 ULX4M
~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration`,
  :doc:`architecture/memory-map`, :doc:`reference/board-profiles` et
  :doc:`reference/timing-sweeps` - Développe l'intégration DDR3 ULX4M, la
  carte mémoire et les références propres aux cartes.

.. Historical source commits: 3292ae0c, cfa207e3

.. _whats-new-2026-09-02:

2026-09-02
----------

.. _whats-new-2026-09-02-01:

Mesures de timing
~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/timing-sweeps` - Affine les métriques des
  balayages temporels et l'utilisation des seeds satisfaisants.

.. Historical source commits: f87f01a4

.. _whats-new-2026-08-31:

2026-08-31
----------

.. _whats-new-2026-08-31-01:

Balayages temporels et seeds
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`reference/timing-sweeps` - Introduit la documentation des
  balayages temporels pour les expériences reproductibles de placement-routage
  FPGA.

.. Historical source commits: 55f3bb61

.. _whats-new-2026-08-30:

2026-08-30
----------

.. _whats-new-2026-08-30-01:

Présentation du projet
~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`about/index` - Introduit la présentation dédiée du projet.

.. _whats-new-2026-08-30-02:

Intégration ULX4M
~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/project-integration` et
  :doc:`reference/board-profiles` - Actualise l'intégration du processeur et
  les profils de cartes ULX4M.

.. Historical source commits: bb47a4e5

.. _whats-new-2026-08-28:

2026-08-28
----------

.. _whats-new-2026-08-28-01:

Build et programmation
~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`getting-started/build`,
  :doc:`getting-started/quick-start`, :doc:`reference/board-profiles`,
  :doc:`reference/scripts` et :doc:`user-guide/web-flasher` - Synchronise les
  instructions de build, de configuration des cartes et de programmation avec
  les évolutions récentes du projet.

.. _whats-new-2026-08-28-02:

Localisation française et croate
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Documentation:** Le travail de localisation française et croate est
  consigné dans l'historique Git à cette date.

.. Historical source commits: 0e6cf996

.. _whats-new-2026-08-26:

2026-08-26
----------

.. _whats-new-2026-08-26-01:

Utilisation des scripts
~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`reference/scripts`, :doc:`reference/board-profiles`,
  :doc:`getting-started/build` et :doc:`user-guide/web-flasher` - Actualise
  l'utilisation des scripts et les documents de build et de programmation
  associés.

.. _whats-new-2026-08-26-02:

Dépannage écran vide
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`faq` - Ajoute des conseils de dépannage pour les
  écrans vides et l'exécution sur la cible.

.. Historical source commits: fef116ed, e96e0a11

.. _whats-new-2026-08-22:

2026-08-22
----------

.. _whats-new-2026-08-22-01:

Pilotes USB et série
~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/web-flasher`,
  :doc:`user-guide/web-serial`, :doc:`troubleshooting` et
  :doc:`user-guide/jtag-debugging` - Développe les instructions WebUSB, Web
  Serial, WinUSB et pilotes USB.

.. Historical source commits: 2e88d9fc

.. _whats-new-2026-08-21:

2026-08-21
----------

.. _whats-new-2026-08-21-01:

Programmation FPGA Web
~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/web-flasher` et :doc:`faq` - Introduit la
  documentation de programmation FPGA USB dans le navigateur et la FAQ.

.. Historical source commits: 8327d060

.. _whats-new-2026-08-20:

2026-08-20
----------

.. _whats-new-2026-08-20-01:

Console Web Serial
~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/web-serial` - Introduit la documentation de la
  console UART dans le navigateur.

.. _whats-new-2026-08-20-02:

Vidéo et commandes du moniteur
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`architecture/video`, :doc:`user-guide/monitor`,
  :doc:`user-guide/doom`, :doc:`user-guide/i2cdriver` et
  :doc:`reference/commands` - Actualise la documentation vidéo, du moniteur et
  des applications avec la prise en charge Web Serial.

.. Historical source commits: 04a2f615

.. _whats-new-2026-08-19:

2026-08-19
----------

.. _whats-new-2026-08-19-01:

Architecture Hazard3
~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`architecture/hazard3/index`,
  :doc:`architecture/hazard3/overview`,
  :doc:`architecture/hazard3/isa-and-configuration`,
  :doc:`architecture/hazard3/pipeline`,
  :doc:`architecture/hazard3/memory-and-bus`,
  :doc:`architecture/hazard3/traps-and-interrupts`,
  :doc:`architecture/hazard3/debug`,
  :doc:`architecture/hazard3/project-integration` et
  :doc:`architecture/hazard3/source-tour` - Introduit la référence détaillée
  de l'architecture du processeur Hazard3 : ISA, pipeline, bus, exceptions,
  débogage, intégration et parcours des sources.

.. Historical source commits: 8a18749e

.. _whats-new-2026-08-17:

2026-08-17
----------

.. _whats-new-2026-08-17-01:

I2CDriver
~~~~~~~~~

* **Ajout:** :doc:`user-guide/i2cdriver` - Introduit la documentation
  I2CDriver et les fonctions de diagnostic I2C interactives.

.. _whats-new-2026-08-17-02:

Commandes I2C du moniteur
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Mise à jour:** :doc:`user-guide/sao`, :doc:`user-guide/monitor`,
  :doc:`architecture/video` et :doc:`reference/commands` - Actualise les
  commandes du moniteur liées à I2C et la documentation SAO et vidéo.

.. _whats-new-2026-08-17-03:

Premier manuel Read the Docs
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`index`, :doc:`getting-started/index`,
  :doc:`getting-started/prerequisites`, :doc:`getting-started/quick-start`,
  :doc:`getting-started/build` et :doc:`getting-started/programming` - Premier
  manuel Read the Docs, avec prérequis, démarrage, build et programmation.

.. _whats-new-2026-08-17-04:

Architecture du système
~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`architecture/index`, :doc:`architecture/system`,
  :doc:`architecture/memory-map`, :doc:`architecture/repositories` et
  :doc:`architecture/video` - Première documentation de l'architecture
  système, de la carte mémoire, des dépôts et de la vidéo.

.. _whats-new-2026-08-17-05:

Premier guide utilisateur
~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`user-guide/index`, :doc:`user-guide/doom`,
  :doc:`user-guide/monitor`, :doc:`user-guide/jtag-debugging`,
  :doc:`user-guide/sao` et :doc:`user-guide/sd-card` - Premier guide
  utilisateur pour Doom, le moniteur, le débogage JTAG, SAO et la carte SD.

.. _whats-new-2026-08-17-06:

Premier manuel de référence
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Ajout:** :doc:`reference/index`, :doc:`reference/board-profiles`,
  :doc:`reference/commands`, :doc:`reference/scripts`, :doc:`troubleshooting`
  et :doc:`contributing` - Premiers profils de cartes, commandes du moniteur,
  scripts et instructions de dépannage et de contribution.

.. Historical source commits: 776cac75, 8f265a41
