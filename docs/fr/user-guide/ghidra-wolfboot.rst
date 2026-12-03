Analyse du firmware wolfBoot avec Ghidra
========================================

L'extension wolfBoot pour Ghidra importe des images autonomes de firmware
wolfBoot en clair, décode leur manifeste et sépare la charge utile originale
de l'en-tête. Elle est maintenue dans ``ghidra/wolfBoot`` et ne dépend ni de
Hazard3H3IMG, ni du matériel cible, ni de Doom. Aucun FPGA, chaîne RISC-V,
dépôt wolfBoot ou clé de signature n'est nécessaire pour l'exercice synthétique.

Pour les fichiers H3IMG, voir :doc:`ghidra`. Pour la signature et l'exécution
authentifiée sur matériel, voir :doc:`../walkthroughs/wolfboot-blinky`.

.. important::

   Le chargeur vérifie automatiquement les empreintes SHA-256 prises en charge.
   La vérification Ed25519 exige également une clé publique explicitement
   fournie par l'utilisateur. Une empreinte concordante ne prouve pas seule
   l'authenticité. Même une signature valide ne garantit ni la provenance de
   la clé ni l'autorisation de démarrage. Il s'agit d'analyse statique,
   non d'une implémentation du démarrage sécurisé.

Périmètre et prérequis
----------------------

L'extension prend en charge les images wolfBoot autonomes ordinaires en clair,
la vérification SHA-256 et, facultativement, la signature Ed25519/SHA-256.
SHA-384, SHA3-384 et les autres algorithmes de signature ne sont pas encore
vérifiés. Les paquets de mise à jour ChaCha20 et AES-CTR peuvent être déchiffrés
et vérifiés directement dans Ghidra en sélectionnant manuellement le chargeur
chiffré, ou avec l'outil autonome avant l'importation en clair. Une empreinte
non prise en charge ou non concordante n'empêche pas à elle seule l'inspection
forensique du texte clair. L'importation chiffrée exige MATCH pour l'intégrité
et la réussite de toute vérification de signature demandée. Les permissions
de mappage restent explicitement choisies.

Utilisez JDK 21 ou ultérieur pour les outils autonomes. L'extension prend
en charge Ghidra 12.1.x et 12.2.x ; les versions 12.1.3 et 12.2 ont été testées.
Aucune cible physique, clé privée ou bibliothèque cryptographique native
n'est nécessaire. Le dépôt contient deux fixtures signées avec uniquement
leurs clés publiques : l'une produite par l'outil de signature wolfBoot
v2.10.0 amont épinglé, l'autre signée indépendamment avec OpenSSL. Elles
contiennent la même petite charge utile RISC-V.

Compilation et installation
---------------------------

Pour le téléchargement de Ghidra, l'installation du JDK, le premier
démarrage et le dépannage, voir :doc:`ghidra`. Terminez cette procédure
avant de continuer.

Choisissez l'une des combinaisons testées :

.. list-table::
   :header-rows: 1
   :widths: 40 20 20 20

   * - Version de Ghidra
     - JDK (64 bits)
     - Gradle minimal
     - Wrapper
   * - `12.1.3 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.1.3_build>`_
     - 21
     - 8.5
     - 9.1.0
   * - `12.2 <https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.2_build>`_
     - 25
     - 9.1
     - 9.1.0

Le même code source se compile pour les deux versions. Gradle sélectionne
exactement un adaptateur d'options du chargeur (``src/ghidra12_1/java`` ou
``src/ghidra12_2/java``) selon la version de Ghidra ciblée. Ghidra 12.2 a
modifié les API d'édition et d'arguments en ligne de commande ; les
adaptateurs isolent ces différences du parseur et du code cryptographique
communs. Construisez un ZIP d'installation distinct pour chaque version.
Le Gradle Wrapper fourni télécharge Gradle 9.1.0 au besoin ; aucune
installation séparée de Gradle n'est nécessaire.

Sélectionnez le JDK correspondant dans le terminal de compilation, pas
seulement dans l'interface Ghidra. Les exemples utilisent 12.1.3 par défaut ;
pour compiler pour 12.2, remplacez les deux lignes de sélection par les
alternatives commentées. Adaptez les chemins du JDK et de Ghidra aux
répertoires réels. Les modifications d'environnement ne concernent que la
session courante.

Le code et les instructions détaillées se trouvent dans
`ghidra/wolfBoot <https://github.com/ulx3s/Hazard3-Doom/tree/main/ghidra/wolfBoot>`_.
Son ``README.md`` renvoie à l'architecture, au format, aux tests et à la
feuille de route. Le build normal de Hazard3-Doom ne nécessite pas ces outils.

**Windows PowerShell**, depuis la racine du dépôt Hazard3-Doom :

.. code-block:: powershell

   Set-Location .\ghidra\wolfBoot
   $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.1.3_PUBLIC'
   $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-21.0.12.101-hotspot'
   # Ghidra 12.2:
   # $env:GHIDRA_INSTALL_DIR = 'C:\tools\ghidra_12.2_PUBLIC'
   # $env:JAVA_HOME = 'C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot'
   $env:Path = "$env:JAVA_HOME\bin;$env:Path"
   Test-Path "$env:GHIDRA_INSTALL_DIR\support\buildExtension.gradle"
   java -version
   javac -version
   .\gradlew.bat --version
   .\gradlew.bat --no-daemon clean check buildExtension

**Bash Linux natif**, depuis la racine du dépôt Hazard3-Doom :

.. code-block:: bash

   cd ghidra/wolfBoot
   export GHIDRA_INSTALL_DIR=/opt/ghidra_12.1.3_PUBLIC
   export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
   # Ghidra 12.2:
   # export GHIDRA_INSTALL_DIR=/opt/ghidra_12.2_PUBLIC
   # export JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64
   export PATH="$JAVA_HOME/bin:$PATH"
   test -f "$GHIDRA_INSTALL_DIR/support/buildExtension.gradle"
   java -version
   javac -version
   ./gradlew --version
   ./gradlew --no-daemon clean check buildExtension

Adaptez le chemin d'installation de Ghidra. Le contrôle PowerShell doit
renvoyer ``True`` ; le contrôle Bash doit réussir. Le build exécute les tests
de régression du parseur et génère un ZIP dans ``dist/`` dans le répertoire
de l'extension. Sous WSL avec uniquement Ghidra Windows natif, utilisez le
build PowerShell ci-dessus, et non un lanceur headless Linux pointant vers
Windows. Les tests Bash autonomes fonctionnent sous WSL sans Ghidra. Pour le
build Linux complet sous WSL, installez une distribution Ghidra Linux native.

Les répertoires de Ghidra et du JDK doivent exister ; les chemins des
exemples ne sont pas des commandes d'installation. Vérifiez ``java -version``,
``javac -version`` et les JVM du lanceur et du daemon dans la sortie de
version du Wrapper. Si le script de compilation manque, recherchez le
répertoire Ghidra extrait plutôt que de modifier le code source. Les
avertissements d'accès natif de Gradle sous JDK 25 ne constituent pas en
eux-mêmes des échecs de compilation.

Exemples d'archives générées (la date dépend de la compilation) :

* ``dist/ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip``
* ``dist/ghidra_12.2_PUBLIC_20261202_ghidra-wolfboot.zip``

N'installez pas l'archive d'une version dans l'autre. Utilisez un projet
Ghidra distinct pour chaque version. Voir :doc:`ghidra` pour la limite de
compatibilité des bases de données de programmes.

Démarrez Ghidra (``ghidraRun.bat`` sous Windows, ``ghidraRun`` sous Linux).
Dans la fenêtre de projet, choisissez **File > Install Extensions**, cliquez
sur le bouton d'ajout (+), sélectionnez le ZIP généré, activez l'extension
et redémarrez. Ne décompressez pas le ZIP d'installation dans les sources.

Désinstallation, reconstruction et réinstallation
-------------------------------------------------

Pour retirer l'extension wolfBoot installée sans perturber les autres
extensions ni les projets Ghidra existants :

1. Enregistrez les programmes ouverts et fermez CodeBrowser. Dans la fenêtre
   de projet, choisissez **Help > Runtime Information > Application Layout**
   et notez le **Settings Directory** de la version en cours.
2. Choisissez **File > Install Extensions**, décochez uniquement
   ``ghidra-wolfboot``, validez, quittez complètement Ghidra et redémarrez.
3. Vérifiez que l'extension n'est plus installée. Une entrée ZIP disponible
   non cochée ne signifie pas qu'elle est installée. Tentez un nouvel import
   d'une image wolfBoot connue, vérifiez que **wolfBoot Firmware Image**
   n'est plus proposé dans les formats et annulez l'importation.
4. Pour une suppression complète, fermez à nouveau tous les processus Ghidra.
   Vérifiez ``Extensions/ghidra-wolfboot`` sous le répertoire des paramètres
   noté et ``Ghidra/Extensions/ghidra-wolfboot`` sous l'installation Ghidra.
   Si l'un subsiste, inspectez et retirez uniquement ce dossier confirmé.
   Ne supprimez ni les autres extensions, ni tout le dossier Extensions,
   ni les sources ou projets enregistrés. Redémarrez et vérifiez de nouveau.

Voir les `instructions amont pour les extensions Ghidra 12.1.3
<https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.1.3_build/GhidraDocs/GettingStarted.md#ghidra-extension-notes>`_.

Pour les mises à jour Windows ultérieures, exécutez le script de reconstruction
depuis la racine du dépôt Hazard3-Doom :

Avant le script de reconstruction ou les tests headless, sélectionnez la
version et le JDK comme dans les instructions de compilation ci-dessus.

.. code-block:: powershell

   .\ghidra\wolfBoot\tools\rebuild.ps1

Le script utilise son propre répertoire source, réalise un build Gradle
propre et les tests, génère la fixture synthétique, l'inspecte, extrait et
compare la charge utile, puis affiche le chemin du ZIP et son SHA-256. Il ne
modifie pas les extensions installées et ne redémarre pas Ghidra. Si Windows
bloque un script préalablement examiné et que la politique locale le permet,
débloquez uniquement ce script (et le test du parseur si nécessaire). Sous
Linux/WSL, utilisez les commandes manuelles de ce guide.

Installez le nouveau ZIP indiqué dans le gestionnaire d'extensions et
redémarrez Ghidra. Si le script a réussi, la fixture existe déjà. Continuez
avec l'exercice d'importation dans un nouveau projet ou programme. Ne rouvrez
pas un ancien programme pour tester le nouveau chargeur. Le script valide le
build et le parseur autonome ; seul un nouvel exercice confirme l'import.

Pour comparer le JAR et les scripts installés à un build précis, utilisez le
nom réel de l'archive affiché. Depuis ``ghidra/wolfBoot`` sous PowerShell
Windows natif :

.. code-block:: powershell

   $archive = 'dist\ghidra_12.1.3_PUBLIC_20261202_ghidra-wolfboot.zip'
   .\tools\extension-status.ps1 -RequireInstalled -Archive $archive
   .\tools\test-headless.ps1 -ExtensionArchive $archive

Pour 12.2, choisissez l'archive 12.2 correspondante.

Remplacez le nom d'archive d'exemple par celui du build actuel. En présence
de plusieurs archives, l'outil de statut ne peut pas choisir sans ambiguïté ;
un nom explicite évite cet avertissement. L'identité des fichiers complète
les tests headless, sans les remplacer. Si le chargeur n'est pas proposé pour
une fixture connue, vérifiez l'installation et redémarrez Ghidra.

Générer une image synthétique
-----------------------------

Exécutez ces commandes depuis ``ghidra/wolfBoot``. Seul Java 21 est nécessaire
pour le parseur autonome et le générateur de fixtures.

**Windows PowerShell**:

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures

Si Windows bloque le script téléchargé, examinez son contenu et la politique
d'exécution avant usage. Si la politique le permet, retirez le marqueur de
zone Internet de ce seul script de confiance avec
``Unblock-File .\tools\test-parser.ps1``. Ne désactivez pas la politique globale.

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures

Les deux scripts compilent les outils autonomes et exécutent tous les tests
de régression. Résultat attendu :

.. code-block:: text

   PASS: 36 regression checks (including 1000 mutations)
   PASS: 11 upstream-signed fixture checks
   PASS: 35 digest verification checks
   PASS: 43 signature verification checks
   PASS: 9 upstream signature interoperability checks
   PASS: 71 encrypted firmware checks

La fixture contient un manifeste de 256 octets et une charge utile RISC-V de
8 octets. La charge brute correspondante est
``build/fixtures/synthetic-payload.bin``. Le manifeste contient des valeurs
fictives d'empreinte et de signature, pas une signature valide.

Importer l'image synthétique
----------------------------

1. Créez ou ouvrez un projet Ghidra et choisissez **File > Import File**.
2. Sélectionnez ``build/fixtures/synthetic-wolfboot.bin`` dans l'extension.
   Confirmez le format **wolfBoot Firmware Image**.
3. Ouvrez le sélecteur de langage. Filtrez sur ``RISCV``, non sur l'identifiant
   complet séparé par des deux-points. Si nécessaire, décochez
   **Show Only Recommended Language/Compiler Specs**.
4. Sélectionnez ``RISCV``, variante ``default``, taille ``32``, endian
   ``little`` et compilateur ``gcc``. L'identifiant interne est
   ``RISCV:LE:32:default``.
5. Ouvrez **Options** et saisissez les valeurs ci-dessous, propres à la fixture.
6. Terminez l'importation, ouvrez le programme dans CodeBrowser et inspectez
   la carte mémoire. Vous pouvez refuser initialement l'analyse automatique
   pour observer la disposition avant le désassemblage.

.. list-table:: Paramètres d’importation de la fixture synthétique
   :header-rows: 1
   :widths: 65 35

   * - Option
     - Valeur
   * - Header size (bytes; auto for inspection)
     - ``256``
   * - Payload address (hex)
     - ``0x10000``
   * - Entry address (hex; optional)
     - ``0x10000``
   * - Map raw payload as executable
     - Coché
   * - Trusted Ed25519 public key file (optional)
     - Laisser vide

Le résumé d'importation doit indiquer un en-tête de 256 octets et une charge
utile de 8 octets. Dans **Additional Information**, attendez ces états :

.. code-block:: text

   Integrity: MISMATCH (SHA-256)
   Authenticity: NOT CHECKED
   Boot authorization: NOT CHECKED

La divergence est volontaire : la fixture contient une empreinte stockée
remplie de zéros. L'importation doit réussir. Le préfixe d'en-tête et la charge
utile ont un fond ambre ; les valeurs d'empreinte et de signature stockées
ne sont pas colorées. Cet exercice teste le chargeur, non la signature ni le
boot sécurisé.

Inspecter la carte mémoire et la charge utile
---------------------------------------------

Choisissez **Window > Memory Map** dans CodeBrowser. Blocs attendus pour
cette fixture RISC-V :

.. list-table:: Carte mémoire de la fixture synthétique
   :header-rows: 1
   :widths: 28 18 14 14 14 32

   * - Bloc
     - Longueur
     - Lecture
     - Écriture
     - Exécution
     - Rôle
   * - ``wolfboot_payload``
     - ``0x8``
     - Oui
     - Non
     - Oui
     - Firmware à ``0x10000``
   * - ``wolfboot_manifest``
     - ``0x100``
     - Oui
     - Non
     - Non
     - Superposition de l’en-tête dans OTHER
   * - ``csr``
     - ``0x4000``
     - Oui
     - Oui
     - Non
     - Espace des registres du processeur RISC-V

Le bloc supplémentaire non initialisé ``csr`` est créé par la définition du
langage RISC-V de Ghidra. Il ne fait pas partie du fichier original de 264 octets.

.. figure:: ../images/Ghidra-wolfBoot-memory-map.png
   :alt: Carte mémoire Ghidra : charge utile, CSR et manifeste

   Le manifeste n'est pas exécutable ; la charge utile l'est.

Dans **Program Trees**, double-cliquez sur ``wolfboot_manifest`` pour voir
les annotations. Le manifeste est décodé en little-endian indépendamment du
langage de la charge utile. Allez à ``0x10000`` et désassemblez si nécessaire.
La fixture contient ``13 00 00 00`` (``nop``), puis ``6f 00 00 00`` (saut vers
lui-même à ``0x10004``). Le décompilateur doit reconnaître la boucle infinie
après l'analyse.

L'extension comprend ``ghidra_scripts/CheckWolfBootImport.java`` et
``ghidra_scripts/CheckWolfBootArchitecture.java``. Les scripts headless les
exécutent sur de nouveaux imports et contrôlent disposition mémoire, octets,
annotations, états, plages de couleurs exactes et désassemblage propre à
l'architecture. Voir les tests automatisés ci-dessous.

Vérifier une véritable signature wolfBoot
-----------------------------------------

Utilisez ``src/test/fixtures/riscv32-signed.bin`` dans ``ghidra/wolfBoot``.
Cette fixture a été produite par l'outil de signature amont wolfBoot v2.10.0
au commit ``eb710fe1656f20addb736b5c205f18bf53fa2998``. Le fichier associé
``riscv32-signed-public.bin`` contient uniquement la clé publique Ed25519
brute de 32 octets, récupérée dans le keystore public et dont l'empreinte a
été confirmée dans le manifeste. Aucune clé privée n'est nécessaire. Cette
clé de test n'est pas une ancre de confiance de production.

Exécutez d'abord l'inspecteur autonome. L'option ``--verify-signature``
demande à la fois la vérification de l'empreinte et de la signature.

**Windows PowerShell**, depuis ``ghidra/wolfBoot`` :

.. code-block:: powershell

   .\tools\test-parser.ps1
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-signed.bin --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

**Ubuntu / Linux / WSL Bash**, depuis ``ghidra/wolfBoot`` :

.. code-block:: bash

   bash tools/test-parser.sh
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-signed.bin \
       --header-size 256 --verify-signature src/test/fixtures/riscv32-signed-public.bin

Résultat de vérification attendu :

.. code-block:: text

   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Signature detail: Valid signature against explicitly supplied public key
   Boot authorization: NOT CHECKED

L'empreinte du firmware stockée et celle calculée doivent être égales à :

.. code-block:: text

   7f3c2815ea798425e90261d97a2a6761618271a8998e2f4239922728cc5ea3ae

Le SHA-256 de la clé publique brute fournie doit correspondre à ``HDR_PUBKEY`` :

.. code-block:: text

   9748f05c6f67c79460fc4f7fce64b1a68d4bae33234dc5f7826d985c2fa09c1e

Le SHA-256 du fichier complet affiché dans les informations Ghidra est une
autre empreinte ; il comprend tout l'en-tête et la charge utile, y compris
l'empreinte et la signature stockées. Ne le comparez pas à l'empreinte wolfBoot.

Importer l'image signée avec sa clé publique
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Dans la fenêtre de projet, choisissez **File > Import File**. Sélectionnez
   ``src/test/fixtures/riscv32-signed.bin`` (le firmware, non la clé publique).
   Le format doit être **wolfBoot Firmware Image**.
2. Sélectionnez le même langage RISC-V et compilateur que précédemment.
3. Dans **Options**, utilisez un en-tête de ``256``, une adresse de charge
   utile et d'entrée ``0x10000`` et cochez **Map raw payload as executable**.
4. Dans **Trusted Ed25519 public key file (optional)**, utilisez **Browse...**
   pour sélectionner le chemin absolu de
   ``src/test/fixtures/riscv32-signed-public.bin``. Sous PowerShell Windows,
   depuis ``ghidra/wolfBoot``, obtenez par exemple le chemin avec :

   .. code-block:: powershell

      (Resolve-Path .\src\test\fixtures\riscv32-signed-public.bin).Path

   Sous Bash Linux natif :

   .. code-block:: bash

      realpath src/test/fixtures/riscv32-signed-public.bin

   Utilisez un chemin valide pour le système exécutant Ghidra. Ne collez pas
   un chemin WSL ``/mnt/c/...`` dans Ghidra Windows natif.
5. Terminez l'importation sous un nouveau nom. Dans le résumé, lisez
   **Additional Information** (faites défiler si nécessaire). Attendez
   ``Integrity: MATCH``, ``Authenticity: VERIFIED`` et
   ``Boot authorization: NOT CHECKED``.
6. Ouvrez CodeBrowser. Dans **Program Trees**, double-cliquez sur
   ``wolfboot_manifest``. Le commentaire de plaque au début du bloc indique
   les résultats, empreintes, plages et légende. Les longues empreintes
   peuvent être tronquées dans Listing ; le résumé ou l'inspecteur les
   affiche intégralement.
7. Double-cliquez sur ``wolfboot_payload``. Les deux instructions doivent
   avoir un fond bleu. Enregistrez, fermez et rouvrez pour vérifier la
   persistance des résultats et des couleurs.

La clé publique n'est pas une image de firmware. Ghidra la reconnaît à juste
titre comme Raw Binary si elle est importée séparément ; il est inutile de
l'importer dans le projet. Installer une extension mise à jour ne rafraîchit
pas les résultats d'un ancien programme ; réimportez le firmware original
avec la clé souhaitée.

Intégrité, authenticité et autorisation de démarrage
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le manifeste comporte des champs type-longueur-valeur (TLV). Pour les images
SHA-256 ordinaires, wolfBoot hache les octets originaux d'en-tête jusqu'au TLV
d'empreinte exclu, puis toute la charge utile déclarée. L'empreinte SHA-256
stockée est comparée au calcul. Avec Ed25519, ``HDR_PUBKEY`` contient une
empreinte SHA-256 de la clé publique brute, pas la clé. Le vérificateur
contrôle cette empreinte et la signature Ed25519 sur l'empreinte binaire du
firmware.

.. list-table:: Résultats de vérification
   :header-rows: 1
   :widths: 35 65

   * - Résultat
     - Signification
   * - Integrity: MATCH
     - L’empreinte calculée correspond à la valeur stockée. Quiconque modifie l’image peut aussi remplacer son empreinte.
   * - Integrity: MISMATCH
     - L’empreinte calculée diffère de la valeur stockée.
   * - Authenticity: VERIFIED
     - Les contrôles de l’empreinte, de l’indice de clé et de la signature Ed25519 ont réussi avec la clé fournie.
   * - Authenticity: KEY_MISMATCH
     - La clé fournie ne correspond pas à l’empreinte intégrée ; la signature n’a pas été vérifiée.
   * - Authenticity: INVALID_SIGNATURE
     - La signature ne se vérifie pas avec la clé correspondante fournie.
   * - Authenticity: INTEGRITY_FAILED
     - La comparaison des empreintes a échoué ; la signature n’a pas été vérifiée.
   * - NOT CHECKED, UNSUPPORTED or ERROR
     - Contrôle non demandé, hors périmètre ou impossible à terminer. Lisez le diagnostic associé.
   * - Boot authorization: NOT CHECKED
     - Ancres de confiance, permissions de partition, politique de retour arrière et état de sécurité matériel hors périmètre.

Obtenez toujours les clés publiques de production auprès d'une source de
confiance indépendante. L'empreinte intégrée ne suffit pas à établir la
confiance. L'extension vérifie les octets originaux importés, non les
modifications ultérieures de la mémoire Ghidra.

Interpréter les couleurs de Listing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Listing utilise des couleurs de fond persistantes pour distinguer les plages
hachées des valeurs cryptographiques vérifiées. La légende suivante décrit
le surlignage des champs. Les tests d'acceptation Ghidra ont réussi comme
indiqué dans la section des tests automatisés.

.. list-table:: Couleurs cryptographiques à l’importation
   :header-rows: 1
   :widths: 25 75

   * - Couleur
     - Signification
   * - Bleu (``#C9D8F5``)
     - Octets originaux inclus dans une empreinte concordante.
   * - Ambre (``#F5D7A3``)
     - Octets originaux inclus dans une empreinte divergente.
   * - Lavande (``#DCCEF3``)
     - L’empreinte SHA-256 stockée correspond au calcul.
   * - Vert (``#C4E5CF``)
     - Signature Ed25519 vérifiée avec la clé publique fournie.
   * - Rouge (``#F4C4C4``)
     - Échec de vérification Ed25519 après contrôle de l’empreinte et de l’indice de clé.
   * - Fond normal
     - Aucun résultat cryptographique affiché pour ces octets.

Pour la fixture véritable avec clé publique correspondante, attendez les
plages inclusives de positions dans le fichier et les couleurs suivantes :

.. list-table:: Plages d’octets de la fixture véritable
   :header-rows: 1
   :widths: 28 47 25

   * - Positions dans le fichier
     - Contenu
     - Couleur
   * - ``0x0000 - 0x0053``
     - Préfixe de l’en-tête, indice de clé et bourrage couvert
     - Bleu (84 octets)
   * - ``0x0054 - 0x0057``
     - Type et longueur de l’empreinte
     - Aucun
   * - ``0x0058 - 0x0077``
     - Valeur d’empreinte stockée
     - Lavande (32 octets)
   * - ``0x0078 - 0x007F``
     - Bourrage exclu et type/longueur de signature
     - Aucun
   * - ``0x0080 - 0x00BF``
     - Valeur de signature
     - Vert (64 octets)
   * - ``0x00C0 - 0x00FF``
     - Bourrage restant de l’en-tête
     - Aucun
   * - ``0x0100 - 0x0107``
     - Charge utile (mappée à ``0x10000 - 0x10007``)
     - Bleu (8 octets)

Les TLV d'empreinte et de signature sont hors de l'entrée du hachage. Colorer
leurs valeurs séparément n'étend pas la couverture. Le fond de sélection ou
de position courante peut masquer ces couleurs ; déplacez le curseur hors du
champ. La mémoire CSR définie par le processeur ne doit recevoir aucune
couleur cryptographique. La légende et les couleurs sont des résultats de
l'importation, non une vérification en direct.

Exercices de vérification négative
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Générez les fixtures avec la commande autonome et ``build/fixtures`` comme
ci-dessus. Les exemples utilisent le même en-tête, processeur et adresses
que la fixture véritable. Importez un nouveau programme pour chaque cas.
La fixture OpenSSL indépendante et sa clé sont dans ``src/test/fixtures`` ;
les cas négatifs et la mauvaise clé sont dans ``build/fixtures``.

.. list-table:: Résultats attendus des cas négatifs
   :header-rows: 1
   :widths: 32 30 38

   * - Firmware
     - Clé publique
     - Résultat et couleurs attendus
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-test-public.bin``
     - VERIFIED; bleu, lavande, vert
   * - ``ed25519-openssl-signed.bin``
     - ``ed25519-wrong-public.bin``
     - KEY_MISMATCH; bleu et lavande seulement
   * - ``ed25519-corrupt-signature.bin``
     - ``ed25519-test-public.bin``
     - INVALID_SIGNATURE; bleu, lavande, rouge
   * - ``ed25519-tampered-payload.bin``
     - ``ed25519-test-public.bin``
     - INTEGRITY_FAILED; ambre seulement
   * - ``riscv32-signed.bin``
     - Laisser vide
     - Authenticité NOT CHECKED; bleu et lavande seulement
   * - ``unsupported-sha384.bin``
     - Laisser vide
     - Intégrité UNSUPPORTED ; aucune couleur

Le chargeur autorise ces imports pour l'analyse forensique. Aucun état de
vérification ne modifie les permissions mémoire. À l'inverse, une vérification
CLI explicitement demandée avec ``--verify-digest`` ou ``--verify-signature``
renvoie un code de sortie non nul en cas d'échec et ne produit pas de fichier
d'extraction.

Tests de régression automatisés
-------------------------------

La suite autonome comprend 205 contrôles : vecteurs OpenSSL indépendants et
signatures wolfBoot amont, vecteurs chiffrés des trois algorithmes, cas négatifs
de signature, d'empreinte et de déchiffrement, et 1 000 mutations déterministes
du parseur. Les tests Ghidra headless couvrent aussi un test de base, quatre
architectures (dont une adresse 64 bits au-dessus de 4 Gio et une charge utile
big-endian), cinq imports de signature avec clé, un SHA-384 non pris en charge
et un import AES-256 déchiffré. Ils vérifient exactement les ensembles de
couleurs de fond, et pas seulement les messages d'état.

Après installation du ZIP actuel et redémarrage de Ghidra, exécutez depuis
``ghidra/wolfBoot`` dans PowerShell Windows natif :

Avant le script de reconstruction ou les tests headless, sélectionnez la
version et le JDK comme dans les instructions de compilation ci-dessus.

.. code-block:: powershell

   .\tools\test-headless.ps1

Ou depuis le même répertoire dans Bash Linux natif avec Ghidra Linux installé :

.. code-block:: bash

   bash tools/test-headless.sh

Tous les tests doivent réussir, dont l'import amont avec clé
(``riscv32-upstream-verified``), le digest non pris en charge, l'import déchiffré
(``riscv32-decrypted``), quatre imports chiffrés directs et quatre rejets
attendus. Les scripts affichent un journal par import.

Le test de base exerce le véritable panneau d'options des deux chargeurs,
notamment les champs de texte, les cases à cocher, les boutons Browse,
le choix du chiffrement, la copie des options et la conversion des arguments
en ligne de commande. Exigez ce message dans le journal ``headless.log``
du test de base synthétique :

.. code-block:: text

   PASS: wolfBoot plaintext and encrypted import option editors and arguments

Le workflow ``.github/workflows/ghidra-wolfboot.yml`` est configuré pour
exécuter les tests autonomes du parseur sous Windows et Linux avec JDK 21,
et deux tâches Linux indépendantes : Ghidra 12.1.3/JDK 21 et Ghidra 12.2/JDK
25, toutes deux avec Gradle 9.1.0. Chaque tâche vérifie la somme de contrôle
du téléchargement Ghidra, construit et installe sa propre archive, exécute
la suite headless et exige explicitement le marqueur du test des options.
Un échec ne provoque pas l'annulation de l'autre tâche. Les archives et
journaux headless propres à chaque version sont publiés comme artefacts
(journaux de diagnostic également en cas d'échec). La nouvelle matrice
reste à confirmer par une exécution GitHub Actions. La CI habituelle ne
requiert aucune clé privée ni environnement de signature amont.

Le 2026-12-02, les deux versions ont réussi les compilations propres sous
Windows natif (37 secondes pour 12.1.3 et 43 secondes pour 12.2), la
comparaison du JAR installé avec son archive, les 205 contrôles autonomes
incluant 1 000 mutations du parseur et toute la suite headless. De nouveaux
imports GUI AES-256 ont vérifié l'empreinte et la signature Ed25519,
récupéré les 8 octets RISC-V et décompilé la boucle infinie dans les deux
versions. Le marqueur du test des options a été explicitement observé dans
12.2 ; le test de base de 12.1.3 a réussi. Ghidra 12.1.3 a refusé d'ouvrir
un programme créé dans 12.2, mais la réimportation du firmware original a
réussi. Ce n'est pas un défaut du chargeur wolfBoot. Ces tests établissent
les deux versions précises testées, non chaque correctif ni l'exécution
sur le matériel réel.

Les tests de digest, couverture et signature ont réussi sous Windows et Linux
au commit ``b05be1b3d9d6354090acbe83908dbe4fdc228c10``. Le surlignage des champs
a réussi avec l'interface Windows, les tests headless et la CI Linux au commit
``ca0cf9f723abbc5291fc8479e1f8f33413d4942a``. Le chiffrement a passé les tests
Windows et WSL, l'import GUI du texte clair déchiffré et douze imports headless
Windows. L'import chiffré natif (jalon 7.1) ajoute quatre imports réussis et
quatre rejets. L'acceptation Ghidra et CI Linux a réussi au commit
``a597f1196bb3de028149c36adf91ba109eb7679b`` (2026-12-02) : 205 contrôles
autonomes, 20 cas headless Windows natifs, trois tâches CI, quatre rebuilds
et trois builds de documentation. L'import/export natif, la vérification,
les couleurs et le désassemblage ont été confirmés. Les fixtures chiffrées
ont été créées indépendamment avec OpenSSL ; l'interopérabilité directe avec
le chiffrement produit par l'outil wolfBoot amont épinglé reste à confirmer.
Ces tests n'établissent pas l'exécution de firmware chiffré sur Hazard3.
Voir ``docs/testing.md`` et ``docs/digest-coverage.md`` de l'extension.

Inspecter d'autres images wolfBoot
----------------------------------

Contrairement à H3IMG, un manifeste wolfBoot n'indique généralement pas le
processeur, les adresses de chargement et d'entrée ni la taille d'en-tête.
Obtenez-les de la configuration cible, de la sortie de l'outil de signature
et de l'ELF ou de la carte du linker d'origine. Ne réutilisez pas les réglages
synthétiques pour d'autres images.

Une image autonome en clair commence par ASCII ``WOLF`` et une longueur de
charge utile 32 bits little-endian, suivis des métadonnées TLV et du bourrage.
La charge utile commence à la taille d'en-tête configurée. Le chargeur
préserve les champs inconnus et signale les champs dupliqués ou ambigus.

L'inspection en données seules est le réglage par défaut. La déduction
automatique de taille suppose exactement un en-tête suivi d'une charge utile,
sans suffixe. Confirmez la taille et l'adresse avant de permettre le mappage
exécutable. N'utilisez pas cette déduction pour un dump de flash entier ou
une partition avec bourrage.

Depuis ``ghidra/wolfBoot``, après compilation du parseur autonome, les deux
shells peuvent inspecter un firmware :

.. code-block:: text

   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin
   java -cp build/parser-classes wolfboot.cli.WolfBootInspect firmware.bin --header-size 256 --extract payload.bin

Remplacez ``firmware.bin`` et ``256`` par le chemin et la taille réels.
L'extraction refuse d'écraser un fichier existant. Comparez les octets extraits
au binaire original du même build.

Pour les images ordinaires prises en charge, ajoutez ``--verify-digest`` pour
SHA-256 ou ``--verify-signature PUBLIC_KEY`` pour Ed25519/SHA-256. Les clés
publiques acceptées sont Ed25519 brute de 32 octets ou DER X.509
SubjectPublicKeyInfo de 44 octets. PEM et les conteneurs keystore wolfBoot
complets ne sont pas acceptés directement. Un utilitaire d'extraction publique
est décrit dans ``docs/signature-verification.md`` de l'extension. Ne fournissez
jamais de clé privée ni de graine. Pour le keystore public Ed25519 ordinaire
à un emplacement de 48 octets, il valide le format et l'empreinte SHA-256
attendue fournie par l'appelant, puis écrit uniquement la clé brute de
32 octets dans un nouveau fichier. Obtenez l'empreinte d'une référence de
confiance indépendante. Il refuse d'écraser des fichiers. Depuis
``ghidra/wolfBoot``, utilisez l'aide pour les arguments.

**Windows PowerShell** (Python 3 installé) :

.. code-block:: powershell

   python .\tools\extract-keystore-public-key.py --help

**Ubuntu / Linux / WSL Bash**:

.. code-block:: bash

   python3 tools/extract-keystore-public-key.py --help

Les fixtures versionnées comprennent déjà leurs clés publiques associées ;
aucune extraction de keystore ni signature n'est nécessaire pour ces exercices.

Inspection de firmware chiffré
------------------------------

wolfBoot peut chiffrer un paquet de mise à jour signé complet, manifeste et
magic ``WOLF`` compris. Le texte chiffré n'a pas d'en-tête fiable pour
l'identifier. Ne l'importez pas comme code exécutable. Sélectionnez explicitement
le chargeur chiffré ou déchiffrez et vérifiez avec l'inspecteur autonome avant
d'importer le fichier en clair. La clé de chiffrement et la clé publique de
vérification de signature sont différentes. Aucune clé privée de signature
n'est nécessaire.

L'algorithme et la taille de manifeste configurée doivent être connus depuis
la création du paquet. Modes et formats binaires de clés pris en charge :

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20 20

   * - Mode
     - Octets de clé
     - Octets IV/nonce
     - Total d’octets
     - Bourrage
   * - ``chacha20``
     - 32
     - 12
     - 44
     - Aucun
   * - ``aes128``
     - 16
     - 16
     - 32
     - FF jusqu’à une limite de 16 octets
   * - ``aes256``
     - 32
     - 16
     - 48
     - FF jusqu’à une limite de 16 octets

Le fichier contient la clé symétrique brute suivie immédiatement du nonce ou
IV. Ce n'est ni une clé publique, ni un keystore, ni un mot de passe, ni un
fichier texte hexadécimal. L'inspecteur exige la longueur et le bourrage
exacts, la réussite de SHA-256 et, si demandée, de la vérification de
signature avant d'exporter une nouvelle image signée en clair.

Exercice : importer directement un firmware chiffré dans Ghidra
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Installez l'extension mise à jour et redémarrez Ghidra. Cet exercice utilise
la fixture AES-256 publique de test du dépôt, sans prétraitement en ligne de
commande.

#. Dans la fenêtre de projet, choisissez **File > Import File**. Sélectionnez
   ``ghidra/wolfBoot/src/test/fixtures/riscv32-aes256-encrypted.bin`` dans le
   dépôt. N'importez pas la clé symétrique ni publique.
#. Dans **Format**, sélectionnez manuellement **wolfBoot Encrypted Firmware
   Image**. Raw Binary est normalement proposé par défaut car le texte chiffré
   n'a pas d'en-tête reconnaissable. Le chargeur chiffré est un choix de repli
   de priorité inférieure, non un détecteur automatique.
#. Sélectionnez ``RISCV:LE:32:default:gcc``. Ouvrez **Options...** et entrez
   les paramètres suivants. Les chemins relatifs du tableau partent de
   ``ghidra/wolfBoot`` ; utilisez **Browse...** pour les fichiers locaux.
   Sous Windows natif, sélectionnez les fichiers du système Windows.

   .. list-table::
      :header-rows: 1
      :widths: 45 55

      * - Option
        - Valeur pour la fixture de référence
      * - Header size
        - ``256`` (explicite ; pas ``auto``)
      * - Payload address
        - ``0x10000``
      * - Entry address
        - ``0x10000``
      * - Map raw payload as executable
        - Coché
      * - Encryption algorithm
        - ``aes256``
      * - Symmetric key and nonce/IV file
        - ``src/test/fixtures/aes256-test-key.bin``
      * - Trusted Ed25519 public key file (optional)
        - ``src/test/fixtures/riscv32-signed-public.bin``
      * - Export decrypted image (optional new file)
        - Laisser vide pour analyser sans fichier de sortie séparé

#. Cliquez **OK** pour valider les options, puis **OK** pour importer. Le
   résumé doit indiquer dans **Additional Information** :

   .. code-block:: text

      Integrity: MATCH (SHA-256)
      Authenticity: VERIFIED (Ed25519/SHA-256)
      Boot authorization: NOT CHECKED
      Decryption: COMPLETED (aes256)
      Ciphertext: 272 bytes; plaintext: 264 bytes

#. Ouvrez le programme importé et acceptez l'analyse si souhaité. Double-cliquez
   sur ``wolfboot_manifest`` dans Program Trees pour les résultats persistants,
   puis sur ``wolfboot_payload`` pour le désassemblage. Les mêmes couleurs
   bleue, lavande et verte s'appliquent au texte clair récupéré. Le fichier
   chiffré original n'est pas modifié.

Si la clé publique de signature est omise, l'authenticité reste NOT CHECKED.
Une mauvaise clé symétrique, mauvaise clé de signature spécifiée, empreinte
divergente ou signature demandée invalide entraîne l'échec de l'import.
Le chargeur ne se replie pas vers du texte chiffré ou du texte clair non vérifié.

Pour exporter une image signée en clair distincte, sélectionnez un nom de
fichier inutilisé dans **Export decrypted image (optional new file)**.
Utilisez un répertoire privé existant. L'export est facultatif et n'exige pas
un deuxième import ; le fichier est créé après le mappage vérifié,
indépendamment d'un enregistrement ultérieur du projet. L'original signé
mesure 264 octets.

Pour les imports chiffrés natifs, le chemin exécutable et les empreintes
intégrales Ghidra identifient le texte chiffré original ; les octets mappés,
plages et couleurs concernent le texte clair. Le manifeste note cette distinction.

.. warning::

   Les projets Ghidra contiennent le texte clair même sans export distinct.
   L'import natif utilise un répertoire temporaire de texte clair dans le
   répertoire temporaire Java. Réussite, échec ou annulation normaux le
   nettoient, mais un crash peut laisser ``wolfboot-import-*``. Une suppression
   ordinaire n'est pas un effacement sécurisé. Utilisez des répertoires
   temporaires, de projet et de sortie privés avec permissions ou ACL
   restrictives. Ne fournissez pas de clés de production à la CI et ne
   partagez pas de clés ni de projets confidentiels. L'extension ne conserve
   pas volontairement les octets ou chemins des clés dans les métadonnées
   ni les options sauvegardées ; les chemins peuvent apparaître dans les
   dialogues et diagnostics.

Exercice : déchiffrer et inspecter la référence AES-256 en CLI
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le dépôt contient un texte chiffré AES-256 de 272 octets produit indépendamment
avec OpenSSL à partir de la véritable fixture wolfBoot signée de 264 octets.
Sa clé symétrique est publique et réservée au test. Ne la réutilisez jamais
pour la production. Les 8 octets de bourrage de transport sont supprimés au
déchiffrement ; le manifeste signé et la charge utile sont conservés octet
pour octet.

Depuis ``ghidra/wolfBoot``, **Ubuntu / Linux / WSL Bash** :

.. code-block:: bash

   bash tools/test-parser.sh build/fixtures
   bash tools/inspect-wolfboot.sh \
       src/test/fixtures/riscv32-aes256-encrypted.bin \
       --header-size 256 --decrypt aes256 \
       --decrypt-key src/test/fixtures/aes256-test-key.bin \
       --decrypted-image build/fixtures/riscv32-decrypted.bin \
       --verify-signature src/test/fixtures/riscv32-signed-public.bin
   cmp build/fixtures/riscv32-decrypted.bin src/test/fixtures/riscv32-signed.bin

**Windows PowerShell natif**, depuis le même répertoire :

.. code-block:: powershell

   .\tools\test-parser.ps1 -FixtureDir build/fixtures
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin --header-size 256 --decrypt aes256 --decrypt-key src/test/fixtures/aes256-test-key.bin --decrypted-image build/fixtures/riscv32-decrypted.bin --verify-signature src/test/fixtures/riscv32-signed-public.bin
   Get-FileHash -Algorithm SHA256 build/fixtures/riscv32-decrypted.bin,src/test/fixtures/riscv32-signed.bin

Utilisez un nom de sortie inutilisé si vous répétez cet exercice. Exigez les
résultats suivants (des détails supplémentaires sont aussi affichés) :

.. code-block:: text

   Decryption: COMPLETED (aes256)
   Ciphertext: 272 bytes; plaintext: 264 bytes
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

Dans la fenêtre de projet, choisissez **File > Import File**, puis
``build/fixtures/riscv32-decrypted.bin``. Utilisez les réglages et le chemin
vers ``riscv32-signed-public.bin`` de l'exercice signé. Le chargeur en clair
n'a besoin que de la clé publique, non de la clé symétrique. Manifeste, charge
utile, résultats et couleurs doivent correspondre à la fixture signée.
Pour ChaCha20 ou AES-128, choisissez ``riscv32-chacha20-encrypted.bin`` ou
``riscv32-aes128-encrypted.bin``, le mode correspondant et
``chacha20-test-key.bin`` ou ``aes128-test-key.bin``. Utilisez un nouveau
chemin de sortie à chaque fois.

.. warning::

   Le déchiffrement seul n'établit pas l'authenticité. Les algorithmes
   symétriques n'authentifient pas le texte chiffré. Une empreinte concordante
   sans vérification de signature indique seulement la cohérence avec une
   empreinte intégrée non fiable. Sélectionnez une clé publique d'une source
   de confiance indépendante.

   Le firmware déchiffré, les fichiers temporaires et projets Ghidra contiennent
   le texte clair. Utilisez un répertoire privé aux permissions/ACL restrictives,
   y compris pour les fichiers temporaires. Une interruption peut laisser
   ``.wolfboot-decrypt-*.tmp`` ; la suppression ordinaire n'efface pas de façon
   sécurisée. Ne téléversez ni ne committez de secrets de chiffrement réels
   ou de firmware confidentiel.

L'outil autonome refuse les fichiers de sortie existants, exige une taille
d'en-tête explicite et ne combine pas déchiffrement et extraction. Extrayez
si nécessaire la charge utile dans une seconde opération sur l'image signée
déchiffrée. Mauvaises clés, tailles incorrectes, bourrage mal formé et échecs
de vérification obligatoire produisent un code non nul. Le document
``docs/encrypted-firmware.md`` de l'extension contient la revue des sources
amont épinglées, d'autres exemples, la provenance des fixtures et la procédure
d'acceptation distincte du chiffrement amont.

La détection automatique de texte chiffré, les dumps de partitions complets,
la reconstruction delta/compression, les chargeurs exécutables intégrés,
les autres algorithmes de hachage/signature et l'autorisation de démarrage
propre à l'appareil restent hors périmètre.