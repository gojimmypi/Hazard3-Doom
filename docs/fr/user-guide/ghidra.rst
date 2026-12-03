Analyse statique avec Ghidra
============================

Le projet fournit une extension Ghidra pour inspecter les exécutables H3IMG
Hazard3-Doom. Elle comprend un chargeur H3IMG et un analyseur des registres
d'entrée/sortie mappés en mémoire (MMIO) propres au projet. Ghidra réalise une
analyse statique ; il n'exécute ni le FPGA, ni le moniteur, ni Doom.

Le chargeur de firmware wolfBoot, indépendant de l'architecture, est décrit
dans :doc:`ghidra-wolfboot`. Il ne nécessite pas l'extension H3IMG.

Installation de Ghidra
----------------------

Installez et démarrez Ghidra avant de compiler ou d'installer l'une des
extensions.

* `Dépôt officiel de Ghidra <https://github.com/NationalSecurityAgency/ghidra>`_
* `Téléchargement des versions de Ghidra <https://github.com/NationalSecurityAgency/ghidra/releases>`_
* `Guide d'installation et de dépannage <https://github.com/NationalSecurityAgency/ghidra/blob/master/GhidraDocs/GettingStarted.md>`_
* `Téléchargement du JDK Eclipse Temurin <https://adoptium.net/temurin/releases/>`_

Choisissez la version de Ghidra prise en charge par l'extension, puis
installez le Java Development Kit (JDK) 64 bits correspondant, et non
uniquement un Java Runtime Environment (JRE) :

* Ghidra 12.1.3 : JDK 21 ; validé pour l'extension wolfBoot.
* Ghidra 12.2 : JDK 25 ; validé pour l'extension wolfBoot.

La compilation de wolfBoot sélectionne un adaptateur d'API des options du
chargeur propre à la version. Le ZIP d'installation doit correspondre à la
version de Ghidra. Cette validation ne concerne pas l'extension indépendante
Hazard3H3IMG ; consultez son README pour les versions prises en charge.

.. warning::

   Les bases de données de programmes Ghidra ne sont pas les fichiers de
   firmware originaux. Un programme importé ou mis à niveau dans 12.2 peut
   ne pas s'ouvrir dans 12.1.3 (``File was created with a newer version of
   Ghidra``). Utilisez des projets séparés pour chaque version, sauvegardez
   les projets avant une mise à niveau et réimportez le firmware original
   dans l'ancienne version. La réimportation ne conserve ni les analyses
   précédentes ni les annotations.

Les deux versions du JDK et de Ghidra peuvent coexister. N'écrasez pas
une installation Ghidra existante. Téléchargez le ZIP précompilé dans la
section **Assets** de la version (``ghidra_<version>_<release>_<date>.zip``),
non les archives **Source code**.

Installation sous Windows
~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Téléchargez l'installateur Windows 64 bits du JDK choisi (par exemple
   le MSI Temurin). Installez-le et notez le répertoire racine réel du JDK.
   Le `guide Temurin pour Windows <https://adoptium.net/installation/windows>`_
   décrit les options PATH et JAVA_HOME de l'installateur.
2. Extrayez le ZIP Ghidra, par exemple dans ``C:\tools\ghidra_12.2_PUBLIC``.
   Le répertoire doit contenir ``ghidraRun.bat`` et ``support/launch.properties``.
3. Ouvrez une nouvelle invite de commandes Windows (CMD) et vérifiez Java :

   .. code-block:: bat

      where java
      where javac
      java -version
      javac -version
      echo %JAVA_HOME%

   Les deux commandes de version doivent indiquer le JDK choisi. Un ancien
   JDK dans PATH ou JAVA_HOME peut rester sélectionné après l'installation.
   Ghidra examine JAVA_HOME avant PATH.
4. Si nécessaire, localisez le JDK et sélectionnez-le explicitement dans CMD :

   .. code-block:: bat

      dir /ad /b "C:\Program Files\Eclipse Adoptium"
      dir /ad /b "C:\Program Files\Java"
      set "JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-25"
      set "PATH=%JAVA_HOME%\bin;%PATH%"
      "%JAVA_HOME%\bin\java.exe" -version
      "%JAVA_HOME%\bin\javac.exe" -version

   Remplacez le chemin d'exemple par le répertoire réel (dont le nom inclut
   généralement la version et le numéro de build). Pour 12.1.3, choisissez
   JDK 21. Ces paramètres ne concernent que cette session CMD.
5. Démarrez Ghidra dans la même session CMD :

   .. code-block:: bat

      cd /d C:\tools\ghidra_12.2_PUBLIC
      ghidraRun.bat

   Pour 12.1.3, utilisez ``C:\tools\ghidra_12.1.3_PUBLIC``. La fenêtre de
   projet Ghidra doit s'ouvrir avant l'installation d'une extension.

Installation sous Linux et WSL
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Téléchargez un JDK Linux 64 bits de la version choisie auprès du fournisseur,
installez-le ou extrayez son archive, puis extrayez le ZIP précompilé Ghidra
vers un répertoire distinct. Cet exemple Bash suppose les archives déjà
extraites dans ``$HOME/tools/jdk-25`` et ``$HOME/tools/ghidra_12.2_PUBLIC``.
Adaptez les deux chemins aux répertoires réels.

.. code-block:: bash

   export JAVA_HOME="$HOME/tools/jdk-25"
   export PATH="$JAVA_HOME/bin:$PATH"
   "$JAVA_HOME/bin/java" -version
   "$JAVA_HOME/bin/javac" -version
   cd "$HOME/tools/ghidra_12.2_PUBLIC"
   ./ghidraRun

Pour 12.1.3, utilisez JDK 21 et le répertoire Ghidra correspondant. L'interface
Linux exige une session graphique (pour WSL, par exemple WSLg sous WSL 2
ou un serveur X configuré). Si seule la version Windows native est installée,
lancez Ghidra sous Windows, non via un lanceur Linux. Un build ou une analyse
headless Linux sous WSL exige un JDK Linux et une installation Ghidra Linux,
mais pas de session graphique.

Sélection de Java et dépannage
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Si le lanceur indique ``JDK 25+ (64-bit) could not be found`` ou demande
le répertoire racine du JDK, installer un autre JDK ne change pas forcément
le Java sélectionné. À l'invite, saisissez le chemin complet du répertoire
racine du JDK (parent de ``bin``), sans guillemets, au lieu d'appuyer sur
Entrée pour ouvrir le dialogue. Si ``Opening selection dialog...`` semble
bloqué, appuyez sur Ctrl+C, confirmez l'arrêt si nécessaire, puis relancez
avec les paramètres JAVA_HOME et PATH ci-dessus. Ce message seul ne permet
pas de déterminer pourquoi le dialogue n'apparaît pas.

Pour sélectionner un JDK propre à chaque installation Ghidra, modifiez
``support/launch.properties`` de cette installation et définissez la
propriété existante ``JAVA_HOME_OVERRIDE``, par exemple sous Windows :

.. code-block:: properties

   JAVA_HOME_OVERRIDE=C:/Program Files/Eclipse Adoptium/jdk-25

Utilisez le chemin réel du JDK, sans guillemets ni ``/bin`` final. Sous Linux,
utilisez le chemin Linux absolu. Un JDK compatible doit exister à cet
emplacement ; sinon Ghidra revient à la détection automatique. Java doit
rester accessible via JAVA_HOME ou PATH pour démarrer le lanceur. Cette
option concerne Ghidra, non Gradle ni les outils autonomes. Sélectionnez
également le JDK requis dans le terminal de compilation des extensions.

Si Ghidra quitte toujours sans afficher d'erreur, lancez-le au premier plan :
dans ``ghidraRun.bat`` (Windows) ou ``ghidraRun`` (Linux), changez le mode
``bg`` en ``fg`` au niveau de l'appel du script de lancement, relancez dans
le terminal et examinez l'erreur signalée.

Sources et prérequis
--------------------

Le code et les instructions de compilation se trouvent dans
`ghidra/Hazard3H3IMG <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/Hazard3H3IMG>`_.
Consultez son ``README.md`` pour les versions de Ghidra et Java prises en
charge, les commandes Gradle, l'installation et les options propres à
l'extension. Utilisez une extension compilée pour la version installée de Ghidra.

Fichiers d'entrée
-----------------

Utilisez l'image d'application ``.h3img`` produite par le build correspondant.
Un fichier H3IMG comporte un en-tête de 64 octets suivi de la charge utile.
L'en-tête indique l'adresse de chargement, l'adresse d'entrée, la longueur de
la charge utile et la plage BSS. Voir :doc:`../reference/h3img-format`.

Un fichier H3IMG n'est pas ELF et ne contient pas les symboles ELF ni les
informations de débogage DWARF. Conservez l'ELF du même build pour l'analyse
avec symboles. Les adresses et binaires de différents profils de build ne
sont pas nécessairement interchangeables.

Importer une image H3IMG
------------------------

1. Installez l'extension Hazard3H3IMG selon son ``README.md`` et redémarrez
   Ghidra si nécessaire.
2. Créez ou ouvrez un projet Ghidra.
3. Choisissez **File > Import File** et sélectionnez le fichier ``.h3img``.
4. Sélectionnez le chargeur H3IMG si nécessaire et vérifiez le langage RISC-V
   détecté ainsi que la carte mémoire avant de terminer l'importation.
5. Ouvrez le programme dans CodeBrowser et exécutez l'analyse.
6. Vérifiez l'adresse d'entrée, la région chargée et le bloc mémoire BSS
   par rapport à l'en-tête H3IMG.

Le chargeur utilise l'en-tête pour placer la charge utile à son adresse
d'exécution. Il représente la zone BSS comme mémoire non initialisée pour
l'analyse ; il n'exécute pas le moniteur et ne met pas BSS à zéro à l'exécution.

Analyse des registres MMIO
--------------------------

L'analyseur MMIO ajoute des plages d'adresses et des noms de registres des
périphériques du projet. Vérifiez qu'il est activé dans les options d'analyse
du programme importé. Ses symboles aident à identifier les accès UART, vidéo
et aux autres périphériques.

Un nom de registre ne prouve pas que Ghidra a résolu tous les accès à cette
adresse. Le code RISC-V peut construire une adresse avec plusieurs instructions
(par exemple ``lui`` suivi d'une addition ou d'une écriture). Les accès calculés
et indirects peuvent nécessiter un examen manuel et des références.

Pour les adresses des registres et les définitions de bits, voir
:doc:`../reference/apb-peripherals` et :doc:`../architecture/memory-map`.

Limitations
-----------

* L'analyse statique n'affiche pas les valeurs des registres à l'exécution ni
  les mises à jour du framebuffer. Voir :doc:`jtag-debugging` pour le débogage
  de la cible active.
* L'extension ne convertit pas H3IMG en ELF et ne récupère pas les symboles
  absents de l'image.
* Les noms et adresses MMIO doivent correspondre au design FPGA analysé.
  Vérifiez la carte et la révision du firmware.
* La charge utile H3IMG contient l'exécutable, non l'IWAD de Doom séparé.
