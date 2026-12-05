Renode : des instructions aux LED virtuelles
============================================

Cet exercice présente :term:`Renode`, un :term:`simulateur fonctionnel <Functional simulation>` qui exécute
un firmware sur un modèle logiciel d'ordinateur. Aucun FPGA, adaptateur JTAG,
fichier WAD ni clé de signature n'est nécessaire. Exécutez trois instructions
machine, puis un firmware RISC-V compilé, commandez un périphérique GPIO
personnalisé et automatisez les contrôles avec :term:`Robot Framework`.

Contrairement à la simulation RTL (par exemple Verilator), Renode exécute les
instructions et modélise les périphériques visibles par le logiciel sans
simuler chaque front d'horloge. Cela permet de tester le firmware avant
l'utilisation d'une carte, mais ne garantit ni la précision au cycle près,
ni le respect des contraintes temporelles FPGA, ni la conformité ISA complète.
Cet exercice utilise le modèle générique RiscV32, pas le RTL de Hazard3.

Prérequis et installation
-------------------------

Utilisez une copie du dépôt Hazard3-Doom contenant ``renode/``. Seuls Renode,
.NET, Python, OpenSSL et une chaîne RISC-V bare-metal compatible sont nécessaires.
Yosys, nextpnr, Project Trellis, OpenOCD, un WAD Doom et une carte FPGA ne sont
pas requis. Sous Windows, utilisez WSL Bash pour compiler et tester ; sous
Ubuntu natif, utilisez les mêmes commandes avec le chemin réel du dépôt.
Adaptez les chemins de cet exercice. Aucun périphérique USB ni bureau graphique
n'est nécessaire.

Utilisez GCC 12 ou plus récent avec des binutils compatibles avec RV32IMC,
Zicsr, Zifencei, :term:`Zba`, :term:`Zbb` et :term:`Zbs`. GCC 12.2 avec binutils 2.40 a été validé
localement ; GCC 13.2 avec binutils 2.42 sous Ubuntu 24.04 a réussi en CI.
Le paquet standard Ubuntu 22.04 ``gcc-riscv64-unknown-elf`` (10.2) est trop
ancien pour les options ISA actuelles. Sous Ubuntu 22.04, utilisez une chaîne
bare-metal Linux x64 compatible, par exemple une version appropriée de `xPack RISC-V GCC <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_,
plutôt que le compilateur standard. Consultez :doc:`../getting-started/prerequisites`
pour les indications générales. Sous Ubuntu 24.04, installez les paquets
de la distribution comme suit.

**WSL Ubuntu 24.04 / Ubuntu 24.04 natif, Bash :**

.. code-block:: bash

   sudo apt update
   sudo apt install gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf

Renode (site officiel `renode.io <https://renode.io/>`_) est écrit en :term:`C#`
et utilise le runtime :term:`.NET` sur l':term:`hôte <Host>`. Ni .NET ni Python
ne font partie du firmware RISC-V :term:`invité <Guest>`. Le :term:`SDK` est
facultatif pour le développement .NET : le CI Linux a réussi, y compris le
périphérique C# personnalisé, avec le seul runtime .NET 10. Un SDK .NET 10
déjà installé convient également ; ne le désinstallez pas pour cet exercice.
Le paquet Debian exige un runtime .NET compatible ;
les versions portables de Renode l'incluent. Les autres versions d'Ubuntu
peuvent nécessiter des étapes différentes. Consultez
`l'installation de Renode <https://renode.readthedocs.io/en/latest/introduction/installing.html>`_
et `Microsoft .NET sur Ubuntu <https://learn.microsoft.com/en-us/dotnet/core/install/linux-ubuntu>`_.

**WSL Ubuntu 22.04 / Ubuntu 22.04 natif, Bash (x64) :** installation unique.
Le contrôle SHA-256 doit réussir avant l'installation. Arrêtez-vous en cas
d'échec d'une commande. L'empreinte correspond à ce paquet précis.

.. code-block:: bash

   sudo apt update
   sudo apt install software-properties-common python3-venv python3-pip wget openssl
   sudo add-apt-repository ppa:dotnet/backports
   sudo apt update
   sudo apt install dotnet-runtime-10.0

   cd /tmp
   wget https://github.com/renode/renode/releases/download/v1.17.1/renode_1.17.1_amd64.deb
   printf '%s  %s\n' 56617b19c42e1ed9d674e201cf243c05593f20f221b6377db8251adbcd69cfa0 renode_1.17.1_amd64.deb | sha256sum --check && \
       sudo apt install ./renode_1.17.1_amd64.deb

Installez les dépendances Python de la version de Renode installée dans un
:term:`environnement virtuel Python <Python virtual environment>` séparé. Réactivez-le dans chaque nouveau shell.

**WSL / Ubuntu Bash :**

.. code-block:: bash

   mkdir -p ~/.venvs
   python3 -m venv ~/.venvs/renode-1.17.1
   source ~/.venvs/renode-1.17.1/bin/activate
   python -m pip install -r /opt/renode/tests/requirements.txt
   python -m pip check
   python -c 'import robot; print("Robot Framework", robot.__version__)'
   renode --version
   dotnet --info

Versions validées : Renode 1.17.1, .NET 10.0.15, Robot Framework 6.1 et aucune
dépendance Python cassée. La commande Robot ``--version`` peut renvoyer 251
même si l'installation fonctionne ; l'import du module constitue le bon
contrôle. N'installez pas de paquet sans rapport pour la fonction interne
``check`` du script.

1. Compiler et inspecter le firmware
------------------------------------

**WSL / Ubuntu Bash :**

Le script détecte automatiquement le compilateur. Si nécessaire, affectez à
``RISCV_CC`` le chemin complet du GCC Linux installé (pas un EXE Windows).
Par exemple, le compilateur WSL validé est situé dans
``/opt/riscv/bin/riscv32-unknown-elf-gcc``. Vérifiez la chaîne sélectionnée avant
la compilation ; ``-print-prog-name`` de GCC sélectionne les binutils associés.

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   cc=$(bash tools/build-probes.sh --print-compiler)
   "$cc" --version
   bash tools/build-probes.sh
   objdump=$("$cc" -print-prog-name=objdump)
   readelf=$("$cc" -print-prog-name=readelf)
   "$objdump" -d build/cpu-probe.elf
   "$readelf" -h -l -A build/cpu-probe.elf

Le script détecte GCC (ou accepte ``RISCV_CC``), assemble chaque source ``.S``
en un objet ``.o`` nommé et effectue l'édition de liens avec
``examples/probe.ld``. Le script de liens place le point d'entrée à
``0x20400000``. Les ELF conservent les symboles et informations de débogage ;
le validateur vérifie l'architecture, l'entrée, les indicateurs ABI, les
limites, l'alignement et le non-chevauchement des segments :term:`PT_LOAD`.
Objdump affiche les instructions ; readelf affiche les en-têtes et segments.
Adaptez les chemins de binutils si nécessaire.

Le :term:`Moniteur Renode <Renode Monitor>` est une console sur l’hôte,
pas le moniteur de démarrage résident Hazard3. Un fichier :term:`.resc`
contient des commandes du Moniteur ; un fichier :term:`.repl` déclare la
machine simulée et ses connexions.

2. Exécuter trois instructions sans compilateur
-----------------------------------------------

**WSL / Ubuntu Bash :** lancez une nouvelle session console :

.. code-block:: bash

   renode --console --disable-xwt

**Moniteur Renode (pas Bash) :** saisissez les commandes suivantes. La
plateforme de référence :term:`Mi-V` est un exemple intégré, pas une plateforme
Hazard3-Doom.

.. code-block:: text

   mach create "riscv-reference"
   machine LoadPlatformDescription @platforms/cpus/miv.repl
   sysbus WriteDoubleWord 0x80000000 0x02A00293
   sysbus WriteDoubleWord 0x80000004 0x00128313
   sysbus WriteDoubleWord 0x80000008 0x0000006F
   sysbus.cpu PC 0x80000000
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T0"
   sysbus.cpu Step
   sysbus.cpu PC
   sysbus.cpu GetRegister "T1"
   sysbus.cpu Step 3
   sysbus.cpu PC
   quit

Le premier mot code ``addi x5,x0,42`` (T0 = 42, PC = ``0x80000004``).
Le deuxième code ``addi x6,x5,1`` (T1 = 43, PC = ``0x80000008``).
Le troisième est ``jal x0,0`` : l'exécution reste à ``0x80000008`` même après
trois pas supplémentaires. Les valeurs peuvent être affichées en hexadécimal
(0x2a et 0x2b). On observe ainsi le :term:`cycle lecture/décodage/exécution <Instruction cycle>`. Le
Moniteur écrit les instructions via :term:`sysbus` directement en RAM invitée, sans compilateur
ni chargeur ELF.

3. Exécuter la sonde CPU Hazard3-Doom
-------------------------------------

Lancez une nouvelle session avec la même commande Bash. Dans le **Moniteur
Renode**, chargez le script du projet et avancez le CPU pas à pas :

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc
   peripherals
   sysbus.cpu PC
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc4
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x0001ffd0
   quit

``cpu-probe.resc`` crée la machine, charge ``hazard3-minimal.repl`` et l'ELF,
puis initialise le PC. La :term:`description de plateforme <Platform description>` configure RV32IMC avec Zicsr, Zifencei,
Zba, Zbb et Zbs, en mode machine uniquement. La carte mémoire visible par le
logiciel est un sous-ensemble du profil 64 MiB :

* SRAM : ``0x00000000`` à ``0x0001ffff`` (128 KiB).
* RAM externe : ``0x20000000`` à ``0x23ffffff`` (64 MiB).
* Entrée du firmware : ``0x20400000`` en RAM externe.
* GPIO facultatif : ``0x40008000`` à ``0x40008fff`` (exercice suivant).

Voir :doc:`../architecture/memory-map` et
:doc:`../architecture/hazard3/isa-and-configuration` pour le système physique.
Le modèle utilise de la mémoire mappée, pas un contrôleur SDRAM/DDR3 simulé.

Le code assembleur écrit le résultat et les mots de diagnostic en SRAM :

.. list-table:: Mots de résultat de la sonde CPU
   :header-rows: 1
   :widths: 25 35 40

   * - Adresse
     - Signification
     - Valeur attendue à la fin
   * - ``0x0001ffc0``
     - Résultat
     - ``0x600d600d``
   * - ``0x0001ffc4``
     - misa (CSR de l'ISA)
     - Noter la valeur du modèle
   * - ``0x0001ffc8``
     - mcause (cause du trap)
     - ``0x00000000``
   * - ``0x0001ffcc``
     - Dernière étape
     - ``0x00000007``
   * - ``0x0001ffd0``
     - Relecture RAM externe
     - ``0x12345678``

Les sept étapes sont : lecture/écriture RAM, multiplication/division (M),
instruction compressée (C), arithmétique d'adresse Zba, comptage de bits Zbb,
mise à un d'un bit Zbs et barrière d'instructions Zifencei. Une comparaison
incorrecte déclenche un branchement d'échec ; le gestionnaire de trap sauve
mcause. Résultat zéro avant exécution, ``0xbad00000`` en cas d'échec ou de
trap, et ``0x600d600d`` seulement après toutes les étapes. La boucle finale
permet un nombre de pas borné. Ces adresses de travail autonomes ne sont ni
une nouvelle ABI ni des adresses sûres dans un système Doom en cours.

Le modèle local a renvoyé ``misa=0x40001104`` ; un Hazard3 physique avait
renvoyé ``0x40801106``. Le masque automatique ``0xc0001105`` exige RV32, I,
M, C et l'absence de A, pas une identité de CPU identique. Les instructions
des sous-ensembles B sont testées directement. Les deux MISA peuvent différer.

4. Commander le GPIO et les LED virtuels
----------------------------------------

Lancez une nouvelle session. **Moniteur Renode :**

.. code-block:: text

   include @/mnt/c/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc
   peripherals
   sysbus.cpu Step 128
   sysbus ReadDoubleWord 0x0001ffc0
   sysbus ReadDoubleWord 0x0001ffc8
   sysbus ReadDoubleWord 0x0001ffcc
   sysbus ReadDoubleWord 0x40008000
   sysbus WriteDoubleWord 0x40008000 0xffffffff
   sysbus ReadDoubleWord 0x40008000
   sysbus.gpio Reset
   sysbus ReadDoubleWord 0x40008000
   quit

La sonde GPIO charge une seconde description ``hazard3-gpio.repl`` et le
modèle C# ``peripherals/Hazard3DoomGpio.cs`` via ``gpio-platform.resc``.
Le CPU écrit ``0x00``, ``0x55`` et ``0x123456a5`` dans le registre :term:`GPIO_OUT` mappé en
mémoire puis relit les valeurs. Le modèle applique ``value & 0xff`` et ne
conserve que les bits 7:0. Le résultat doit être ``0x600d600d``, mcause zéro,
étape 3 et GPIO ``0xa5``.

.. code-block:: text

   Bit / LED:  D7 D6 D5 D4 D3 D2 D1 D0
   0xA5:        1  0  1  0  0  1  0  1

Les huit LED logiques sont actives à l'état haut et pilotées par les bits
correspondants ; il ne s'agit pas d'une représentation graphique de la carte.
Les dernières commandes du Moniteur écrivent directement tous les bits à un
(relecture ``0xff``), puis réinitialisent le périphérique (relecture ``0x00``).
Ces écritures contournent les instructions invitées ; le test piloté par le
CPU et les assertions sur chaque LED sont donc distincts. Seuls les accès
32 bits alignés au décalage zéro sont modélisés ; les autres décalages mot
produisent un avertissement et renvoient zéro ou ignorent l'écriture. Les
accès octet et demi-mot sont hors périmètre. Voir
:doc:`../reference/apb-peripherals` pour les registres matériels.

.. important::

   C'est un motif statique de LED, pas un blinky temporisé ni une
   authentification wolfBoot. La valeur ``0xa5`` seule ne prouve pas un rejet
   de démarrage sécurisé.

5. Vérifier la reproductibilité et les régressions
--------------------------------------------------

**WSL / Ubuntu Bash** (après avoir quitté Renode) :

.. code-block:: bash

   bash tools/test-reproducibility.sh

Le :term:`test de reproductibilité <Reproducible build>` réalise deux builds indépendants et compare octet par octet les ELF
et les binaires bruts extraits, puis affiche les SHA-256. Avant la correction,
les noms temporaires aléatoires des objets GCC apparaissaient dans la table
des symboles ELF bien que les octets bruts soient identiques. Les noms
explicites conservent le débogage et suppriment cette variation. La
reproductibilité concerne le même dépôt, la même chaîne et les mêmes options ;
les chemins et compilateurs différents peuvent changer l'ELF. Les anciennes
empreintes ne sont pas des attentes codées en dur.

**WSL / Ubuntu Bash :** suite complète (pas de builds concurrents) :

.. code-block:: bash

   cd /mnt/c/workspace/Hazard3-Doom/renode
   source ~/.venvs/renode-1.17.1/bin/activate
   bash tools/test-renode.sh
   echo "Regression exit status: $?"

Le script vérifie l'environnement, le résultat SHA-256 connu et les cas
Ed25519 positifs/négatifs sur l'hôte, les tests unitaires Python, la
reproductibilité, un build frais, quatre cas Robot et les rapports. Les tests
cryptographiques hôtes utilisent des clés jetables : ils ne testent ni la
cryptographie invitée ni l'autorisation de démarrage. Les échecs de signature
attendus sur les données modifiées valident les tests négatifs. Un échec
obligatoire donne un code de sortie non nul ; les contrôles indépendants
continuent si possible. Un build échoué bloque la simulation.

La suite est définie dans ``renode/tests/smoke.robot`` (fichier :term:`.robot`).
Les contrôles hôtes peuvent aussi être lancés séparément avec
``tools/test-environment.sh`` et ``tools/test-crypto.sh`` depuis ``renode/``.

Les quatre cas Robot couvrent les instructions de référence, la sonde CPU,
le masque et la réinitialisation GPIO, et les huit LED pilotées par le
firmware. Robot compare les valeurs par assertions, sans délais hôtes.
Le script vérifie les quatre entrées XML attendues et les rapports HTML non
vides. Une exécution réussie se termine par :

.. code-block:: text

   PASS: 4 Robot test cases verified in XML
   PASS: Renode regression suite
   Regression exit status: 0

6. Lire les rapports et les résultats CI
----------------------------------------

Le runner crée ``report.html`` (résumé), ``log.html`` (détail des mots-clés
et assertions) et ``robot_output.xml`` (résultats machine) dans ``renode/``.
Sous WSL, ouvrez les rapports dans le navigateur Windows :

.. code-block:: bash

   explorer.exe "$(wslpath -w report.html)"
   explorer.exe "$(wslpath -w log.html)"

Sous Ubuntu natif, utilisez Ouvrir un fichier dans le navigateur. Copiez les
rapports ailleurs pour les conserver ; le prochain test les remplace.
Vérifiez les exclusions Git (**WSL / Ubuntu Bash**) :

.. code-block:: bash

   git check-ignore -v robot_output.xml log.html report.html
   git status --short -- .

Le workflow ``.github/workflows/renode.yml`` se lance pour les modifications
de ``renode/`` ou du workflow, les :term:`pull requests <Pull request (PR)>` et le lancement manuel.
Le job de contrôle des sources vérifie la syntaxe, les diagnostics ShellCheck
(indicatifs), les modes exécutables Git, les exclusions et les tests Python.
Le job de simulation utilise Ubuntu 24.04 x64, Renode 1.17.1 épinglé avec
vérification SHA-256, GCC/binutils RISC-V de la distribution et Python 3.10,
puis le même script local. Aucun sous-module ni outil FPGA n'est nécessaire.
Dans l'onglet Actions du dépôt, ouvrez **Renode regression tests**, inspectez
les deux jobs et téléchargez l'artefact. Il contient les rapports,
regression.log et ELF des sondes si disponibles, même en cas d'échec, avec
une conservation de 14 jours. Un succès local ne prouve pas le succès CI.

Le 4 décembre 2026, WSL a validé dix tests unitaires Python, quatre cas Robot,
deux comparaisons ELF et deux binaires, la cryptographie et les rapports,
avec code de sortie 0. Voir ``renode/VALIDATION.md`` pour les résultats ;
les deux jobs Renode hébergés ont réussi le même jour (`CI 47424362161 <https://github.com/gojimmypi/Hazard3-Doom/actions/runs/47424362161>`_),
y compris ShellCheck, les dix tests Python et les quatre tests Robot. Les
binaires bruts CPU et GPIO étaient identiques octet par octet à ceux de GCC
12.2 local ; les ELF complets étaient reproductibles dans chaque environnement,
pas entre chaînes. Ce constat historique n'impose pas d'empreinte fixe et
ne garantit pas les futures compilations. La nouvelle installation Ubuntu
22.04 avec le seul runtime et l'exécution Windows native n'ont pas été
exercées lors du nouvel essai local.

Moniteur Windows natif facultatif
---------------------------------

La référence pour les régressions est Linux/WSL. Pour les essais manuels,
Renode propose un installateur Windows et un ZIP portable dans les
`versions Renode <https://github.com/renode/renode/releases>`_. Extrayez la
version portable, par exemple dans ``C:\tools\renode-1.17.1``. Elle inclut le
runtime. Compilez d'abord les ELF sous WSL. Adaptez le chemin de l'exécutable
à la structure réelle de l'archive.

**Windows PowerShell :**

.. code-block:: powershell

   Get-ChildItem C:\tools\renode-1.17.1 -Recurse -Filter Renode.exe
   & 'C:\tools\renode-1.17.1\Renode.exe' --version
   & 'C:\tools\renode-1.17.1\Renode.exe'

**Moniteur Renode :** chemins Windows absolus avec barres obliques :

.. code-block:: text

   include @C:/workspace/Hazard3-Doom/renode/scripts/cpu-probe.resc

Utilisez les autres commandes du Moniteur pour les exercices CPU et GPIO,
avec ``C:/workspace/Hazard3-Doom/renode/scripts/gpio-probe.resc`` pour le
GPIO. Windows natif est une alternative, pas la référence automatisée
validée. Ne mélangez pas exécutables Windows et WSL ni dépendances Python
Linux et Windows.

Dépannage et critères de réussite
---------------------------------

* ``No module named 'robot'`` : activez l'environnement virtuel et installez
  les dépendances de la version de Renode installée.
* Compilateur absent : définissez ``RISCV_CC`` ; si nécessaire,
  ``RISCV_OBJCOPY`` pour le test de reproductibilité.
* Fichier absent : compilez d'abord les sondes, utilisez le chemin absolu
  réel et lancez une nouvelle session pour chaque exercice.
* Résultat zéro : vérifiez PC et nombre de pas. ``0xbad00000`` : inspectez
  l'étape et mcause avant d'augmenter les pas ; un échec de comparaison
  n'est pas un problème de temporisation.
* Échec CI : inspectez le journal et les résultats des jobs ; ne désactivez
  pas les contrôles pour obtenir un résultat vert.

La réussite exige les observations attendues des trois exercices manuels,
un code 0 pour la régression complète et les quatre entrées Robot. UART,
interruptions, temporisateur, SD, vidéo, traps précis, CSR spécifiques, cache
et pipeline, ROM de démarrage/réinitialisation, temps du contrôleur mémoire
et comportement électrique ne sont pas validés ici. Le profil 32 MiB n'est
pas modélisé. Poursuivez avec :doc:`wolfboot-blinky` sur carte ou
:doc:`../user-guide/jtag-debugging` pour comparer au matériel réel.

Pour aller plus loin
--------------------

* ``renode/README.md`` et ``renode/VALIDATION.md`` dans le dépôt.
* `Descriptions de plateforme Renode <https://renode.readthedocs.io/en/latest/basic/describing_platforms.html>`_.
* `Modèles de périphériques Renode <https://renode.readthedocs.io/en/latest/advanced/writing-peripherals.html>`_.
* `API de test Renode <https://renode.readthedocs.io/en/latest/basic/renode-testing-api.html>`_.
* :doc:`../glossary`.
