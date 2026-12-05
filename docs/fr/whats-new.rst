Nouveautés
==========

Suivez les ajouts et mises à jour importants de la documentation de
Hazard3-Doom, des plus récents aux plus anciens. Chaque entrée renvoie à la
page de la version sélectionnée. Ce journal concerne la documentation,
non les versions du logiciel.

2026-12-04
----------

* **Ajout :** :doc:`walkthroughs/renode` - Instructions RISC-V, CPU et GPIO
  virtuel sans matériel, installation, builds reproductibles, rapports et CI ;
  glossaire correspondant dans les trois langues.

* **Mise à jour :** :doc:`index` - Modes clair, sombre et système, boutons
  de copie du code localisés et tests de régression de la présentation.

2026-12-03
----------

* **Ajouté :** :doc:`user-guide/ghidra-wolfboot-inspector` - Inspecteur
  ancrable, quatre onglets, navigation bidirectionnelle, couleurs d’état, avis
  de sécurité et 85 contrôles de modèle / 16 cas headless.
* **Ajout :** :doc:`user-guide/ghidra-wolfboot-import` - Configuration des
  compagnons, choix automatique du chiffrement, mémorisation, chemins,
  étiquettes, alternatives CLI et analyse de blinky signé.
* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Valeurs communes de
  build, accès natif Gradle, comparaison des archives et tests de régression.
* **Mise à jour :** :doc:`walkthroughs/wolfboot-blinky` - Analyse de l'image signée.

2026-12-02
----------

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` et :doc:`user-guide/ghidra` -
  Ghidra 12.1.3/JDK 21 et 12.2/JDK 25 sous Windows ; archives
  séparées, adaptateurs API, compatibilité des bases de programmes, choix
  explicite du JDK et matrice GitHub Actions à deux versions.
* **Mise à jour :** :doc:`user-guide/ghidra` - Téléchargement, installation
  Windows et Linux/WSL, choix du JDK 21 ou 25, installations parallèles
  et dépannage ; lien depuis le guide wolfBoot.
* **Ajout :** :doc:`glossary` - Référence terminologique, liens automatiques
  vers la première occurrence et aperçus locaux au survol et au clavier.
* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Importation directe
  du firmware chiffré dans Ghidra, sélection explicite du chiffrement,
  boutons Browse pour les clés, export facultatif du texte clair vérifié,
  provenance du fichier chiffré, tests et précautions pour données sensibles.

2026-12-01
----------

* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Inspection des images
  chiffrées ChaCha20 et AES-CTR, formats de clé/IV, export vérifié,
  exercice d'importation et précautions de confidentialité.
* **Mise à jour :** :doc:`user-guide/ghidra-wolfboot` - Vérification des
  empreintes SHA-256 et signatures Ed25519, exercices avec fixtures amont
  et indépendantes, sélection de clé publique, états de vérification,
  couverture du hachage, couleurs des champs, cas négatifs et tests Windows
  et Linux. L'autorisation de démarrage n'est pas vérifiée.
* **Ajout :** :doc:`user-guide/ghidra-wolfboot` - Construction et installation
  du chargeur indépendant, génération, inspection et importation d'une image
  synthétique. Captures d'écran, carte mémoire du manifeste et de la charge
  utile, inspection et extraction en ligne de commande. Les instructions
  de vérification figurent dans la mise à jour précédente.
* **Mise à jour :** :doc:`user-guide/ghidra` - Distingue l'extension H3IMG
  du chargeur wolfBoot indépendant et renvoie au nouveau guide.
* **Mise à jour :** :doc:`user-guide/index` - Ajoute le guide wolfBoot à la
  section de débogage avec H3IMG et JTAG.

2026-11-30
----------

* **Ajout :** :doc:`walkthroughs/index` - Exercices guidés sur les systèmes
  embarqués avec prérequis, commandes, observations et critères de réussite.
* **Ajout :** :doc:`walkthroughs/wolfboot-blinky` - Exercice pas à pas : builds
  hôtes Windows natif et WSL, compilation croisée RISC-V, commande directe des
  LED, clés de développement, exécution authentifiée et tests de rejet avec
  OpenOCD et GDB sur ULX3S-85F. Démonstration d'exécution authentifiée en
  mémoire volatile, non un démarrage sécurisé de production.
