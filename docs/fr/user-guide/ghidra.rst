Analyse statique avec Ghidra
============================

Le projet fournit une extension Ghidra pour inspecter les exécutables H3IMG
Hazard3-Doom. Elle comprend un chargeur H3IMG et un analyseur des registres
d'entrée/sortie mappés en mémoire (MMIO) propres au projet. Ghidra réalise une
analyse statique ; il n'exécute ni le FPGA, ni le moniteur, ni Doom.

Le chargeur de firmware wolfBoot, indépendant de l'architecture, est décrit
dans :doc:`ghidra-wolfboot`. Il ne nécessite pas l'extension H3IMG.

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
