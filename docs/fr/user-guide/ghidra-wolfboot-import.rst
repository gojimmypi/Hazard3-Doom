Configuration des imports wolfBoot et analyse de blinky
=======================================================

Utilisez ce guide avec Ghidra 12.2 après installation de l'extension selon
:doc:`ghidra-wolfboot`. Le fichier compagnon est facultatif ; Ghidra 12.1.x
conserve l'importation manuelle. L'extension est indépendante du matériel
Hazard3-Doom et ses tests ne nécessitent pas de construire blinky.

Configuration par fichier compagnon
-----------------------------------

Pour un firmware local ``firmware.bin``, créez
``firmware.bin.ghidra-wolfboot.properties`` dans le même répertoire. Utilisez
des entrées littérales clé=valeur, une par ligne, et des commentaires
commençant par ``#``. Voici la configuration de la fixture AES-256, avec les
valeurs par défaut des étiquettes explicites, versionnée dans
``ghidra/wolfBoot/src/test/fixtures``. Les trois premières propriétés
configurent la fenêtre Import ; les autres configurent Options. Toutes restent
modifiables.

.. code-block:: ini

   format=encrypted
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x10000
   entryAddress=0x10000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   encryptionAlgorithm=aes256
   trustedPublicKeyFile=riscv32-signed-public.bin
   symmetricKeyFile=aes256-test-key.bin
   # exportDecryptedImage=riscv32-aes256-decrypted.bin

Un profil chiffré valide sélectionne **wolfBoot Encrypted Firmware Image
(configured)** et le langage/compilateur indiqué. Sans profil applicable, Raw
Binary reste le choix normal pour le texte chiffré ; sélectionnez manuellement
**wolfBoot Encrypted Firmware Image**. Le texte clair avec la signature magique
WOLF utilise **wolfBoot Firmware Image**. Les propriétés inconnues ou
invalides, adresses contradictoires et sélections non prises en charge sont
signalées ; ne déduisez jamais l'architecture du texte chiffré. Revoyez les
options si vous changez de langage ou de chargeur.

L'en-tête mesure 256 octets pour ces fixtures, pas pour toutes les images. Pour
un firmware XIP ordinaire, ``bootPartitionAddress`` plus une taille d'en-tête
explicite permet de calculer l'adresse de charge utile. Pour un firmware chargé
en RAM, utilisez ``payloadAddress``. Le point d'entrée peut différer de la
base. Obtenez les adresses effectives dans l'ELF original, le script d'édition
de liens et la configuration de compilation ; l'extraction automatique
ELF/en-têtes C n'est pas implémentée.

Les chemins du compagnon sont relatifs à son répertoire, avec des barres
obliques, sans chemin absolu ni préfixe de lecteur Windows. Browse affiche les
chemins natifs résolus et une infobulle complète. Vérifiez la provenance
indépendante de la clé publique et le fichier clé symétrique/IV. Ghidra utilise
les chemins configurés sans case d'approbation séparée. L'export est
facultatif, sans écrasement ; laissez-le vide pour l'analyse normale. Un
compagnon non fiable n'est pas une ancre de confiance et peut demander un
export en clair. N'utilisez pas de compagnon non examiné en import automatique.
Protégez les clés, le firmware déchiffré et les projets.

Les choix explicites dans le GUI ou les arguments CLI priment sur le compagnon,
puis les réglages mémorisés, puis les valeurs génériques. **Remember non-secret
settings for this image** enregistre le format, le langage/compilateur, le
mappage, l'en-tête, le chiffrement et les étiquettes après un import réussi,
pour cette image et sélection. Décochez et terminez un import réussi pour
supprimer le profil mémorisé. Ni les clés, ni leurs chemins, ni la destination
d'export ne sont mémorisés. Le compagnon reste prioritaire jusqu'à modification
ou suppression.

Pour l'import chiffré, l'en-tête par défaut est 256 (à vérifier) et ``auto``
filtre le registre des algorithmes par longueur brute clé/IV : AES-128-CTR 32
octets, ChaCha20 44 octets, AES-256-CTR 48 octets. Un seul candidat permet une
tentative ; zéro ou plusieurs exigent une correction ou un choix explicite.
Déchiffrement, longueur/bourrage, empreinte et signature demandée restent
vérifiés. La taille ne prouve pas l'identité de l'algorithme.

Étiquettes du processeur et mémoire
-----------------------------------

**Apply Processor Defined Labels** crée les noms facultatifs de la spécification du processeur sélectionné. **Anchor Processor Defined Labels** maintient les étiquettes à leurs adresses absolues lors d'une relocalisation. Les valeurs génériques sont false et true ; les étiquettes obligatoires peuvent subsister. En RISC-V, le bloc ``csr`` représente les registres de contrôle et d'état, généralement 16 384 octets, non le firmware. Les valeurs inconnues ``??`` ne sont pas une erreur de déchiffrement. Options reste sur une colonne. Le résumé indique les choix effectifs. Un programme neuf peut afficher zéro instruction et fonction avant analyse ; ouvrez-le dans CodeBrowser et acceptez l'analyse.

Imports headless et outil autonome
----------------------------------

Depuis ``ghidra/wolfBoot``, sélectionnez Ghidra 12.2 natif et JDK 25
(définissez ``GHIDRA_INSTALL_DIR`` pour ces commandes directes). Un compagnon
complet et fiable fournit toutes les options, clés incluses. Ghidra ne demande
aucun argument d'approbation supplémentaire.

**Windows PowerShell**

.. code-block:: powershell

   New-Item -ItemType Directory -Force build/headless | Out-Null
   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-profile `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   mkdir -p build/headless
   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-profile \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -noanalysis -deleteProject

Pour un import hybride, ajoutez ``-loader-publicKey`` et ``-loader-decryptKey``
avec des chemins explicites, ou remplacez le chiffrement par
``-loader-decryptMode auto``.

**Windows PowerShell**

.. code-block:: powershell

   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-hybrid `
       -import src/test/fixtures/riscv32-aes256-encrypted.bin `
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-hybrid \
       -import src/test/fixtures/riscv32-aes256-encrypted.bin \
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
       -noanalysis -deleteProject

Pour un import entièrement explicite, copiez l'image dans un nouvel emplacement
sans compagnon. Les commandes suivantes spécifient le mappage, le format, le
chiffrement et les clés ; utilisez un nouveau nom de projet et une nouvelle
destination en cas de répétition.

**Windows PowerShell**

.. code-block:: powershell

   New-Item -ItemType Directory -Force build/headless | Out-Null
   Copy-Item src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
   & "$env:GHIDRA_INSTALL_DIR/support/analyzeHeadless.bat" build/headless wolfboot-explicit `
       -import build/headless/manual-aes256.bin `
       -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc `
       -loader-headerSize 256 -loader-payloadAddress 0x10000 `
       -loader-entryAddress 0x10000 -loader-executable true `
       -loader-decryptMode aes256 `
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin `
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin `
       -noanalysis -deleteProject

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   mkdir -p build/headless
   cp src/test/fixtures/riscv32-aes256-encrypted.bin build/headless/manual-aes256.bin
   "$GHIDRA_INSTALL_DIR/support/analyzeHeadless" build/headless wolfboot-explicit \
       -import build/headless/manual-aes256.bin \
       -loader WolfBootEncryptedLoader -processor RISCV:LE:32:default -cspec gcc \
       -loader-headerSize 256 -loader-payloadAddress 0x10000 \
       -loader-entryAddress 0x10000 -loader-executable true \
       -loader-decryptMode aes256 \
       -loader-decryptKey src/test/fixtures/aes256-test-key.bin \
       -loader-publicKey src/test/fixtures/riscv32-signed-public.bin \
       -noanalysis -deleteProject

L'inspecteur autonome ne lit pas automatiquement les profils adjacents.
Utilisez ``--ghidra-config FILE`` et, pour utiliser ses chemins,
``--use-profile-paths``. Les arguments explicites priment. Il valide les
métadonnées de mappage sans mapper la mémoire Ghidra. Pour déchiffrer il exige
une destination en clair inexistante. Cet accord CLI distinct n'est pas une
option de l'importeur Ghidra.

Utilisez un nouveau nom de sortie à chaque exécution :

**Windows PowerShell**

.. code-block:: powershell

   .\tools\test-parser.ps1
   New-Item -ItemType Directory -Force build/fixtures | Out-Null
   .\tools\inspect-wolfboot.ps1 src/test/fixtures/riscv32-aes256-encrypted.bin `
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties `
       --use-profile-paths `
       --decrypted-image build/fixtures/profile-decrypted.bin

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   bash tools/test-parser.sh
   mkdir -p build/fixtures
   bash tools/inspect-wolfboot.sh src/test/fixtures/riscv32-aes256-encrypted.bin \
       --ghidra-config src/test/fixtures/riscv32-aes256-encrypted.bin.ghidra-wolfboot.properties \
       --use-profile-paths \
       --decrypted-image build/fixtures/profile-decrypted.bin

Régression indépendante avec firmware compilé
---------------------------------------------

Les fichiers de ``ghidra/wolfBoot/src/test/fixtures/compiled-riscv`` sont des
entrées fixes de régression, pas une seconde application pédagogique. Conservez
ensemble dans le dépôt le source, le générateur, les binaires de référence, la
clé publique et la clé symétrique de test et le compagnon. Le préfixe telemetry
désigne la génération d'échantillons et le calcul de contrôle, sans
transmission réelle. La charge RV32IM de 408 octets a été signée et chiffrée
indépendamment avec OpenSSL (image signée 664 octets ; chiffrée 672 octets).
Aucun compilateur n'est requis pour les tests. L'extension reste compilable
sans l'exemple Hazard3. Importez ``telemetry-aes256-encrypted.bin`` et acceptez
l'analyse ; plages attendues [0x0, 0x54) et [0x100, 0x298). La signature doit
être VERIFIED avec la clé de référence. Le compagnon sélectionne apply=true et
anchor=false. Les fixtures de huit octets restent utiles pour les tests
négatifs précis.

Exercice : analyser blinky Hazard3 signé
----------------------------------------

Suivez :doc:`../walkthroughs/wolfboot-blinky` jusqu'à la signature pour créer
``examples/wolfboot/keys/trusted/blinky_v1_signed.bin`` et le ``keystore.der``
correspondant. Utilisez l'application blinky existante, sans copie du source.
L'exemple utilise une charge de 158 octets avec un en-tête de 256 octets. Le
script ``examples/wolfboot/blinky/link.ld`` place l'entrée et la charge utile à
0x20400000, avec sommet de pile 0x20410000. Vérifiez les adresses effectives
pour un autre build. N'importez pas le tampon de staging complet ni la clé
privée.

L'extension fournit déjà ``tools/extract-keystore-public-key.py``. Il valide le
format usuel du keystore public Ed25519 little-endian à un emplacement, vérifie
une empreinte SHA-256 attendue et crée une nouvelle clé publique brute de 32
octets. Exécutez depuis la racine du dépôt. Les commandes calculent l'empreinte
attendue depuis le keystore public fiable généré localement, non depuis le
manifeste. N'utilisez cette procédure que si le keystore est fiable
indépendamment. Les nouvelles clés ont des empreintes différentes. N'utilisez
pas un fichier de sortie existant ; si la clé a déjà été extraite, vérifiez
plutôt son empreinte.
**Windows PowerShell**

.. code-block:: powershell

   $store = 'examples/wolfboot/keys/trusted/keystore.der'
   $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path $store).Path)
   if ($bytes.Length -ne 48) { throw 'Unexpected keystore size' }
   $sha = [System.Security.Cryptography.SHA256]::Create()
   try {
       $expected = [BitConverter]::ToString($sha.ComputeHash([byte[]]($bytes[16..47]))).Replace('-', '').ToLowerInvariant()
   } finally { $sha.Dispose() }
   python .\ghidra\wolfBoot\tools\extract-keystore-public-key.py `
       $store examples/wolfboot/keys/trusted/blinky-public.bin `
       --expected-sha256 $expected

**Ubuntu / Linux / WSL Bash**

.. code-block:: bash

   store=examples/wolfboot/keys/trusted/keystore.der
   expected=$(python3 -c 'import hashlib,sys; from pathlib import Path; b=Path(sys.argv[1]).read_bytes(); assert len(b)==48; print(hashlib.sha256(b[16:48]).hexdigest())' "$store")
   python3 ghidra/wolfBoot/tools/extract-keystore-public-key.py \
       "$store" examples/wolfboot/keys/trusted/blinky-public.bin \
       --expected-sha256 "$expected"

Dans ``examples/wolfboot/keys/trusted``, enregistrez le texte suivant sous le
nom exact ``blinky_v1_signed.bin.ghidra-wolfboot.properties`` (sans .txt
final). La clé publique générée doit être à côté. Ne versionnez ni ce
répertoire local de clés, ni les clés privées ou images générées.

.. code-block:: ini

   format=plaintext
   language=RISCV:LE:32:default
   compiler=gcc
   headerSize=256
   payloadAddress=0x20400000
   entryAddress=0x20400000
   executable=true
   applyProcessorLabels=false
   anchorProcessorLabels=true
   trustedPublicKeyFile=blinky-public.bin

Importez l'image signée dans Ghidra 12.2. Vérifiez le format **wolfBoot
Firmware Image**, le langage ``RISCV:LE:32:default:gcc``, puis les adresses et
la clé dans Options. Choisissez un nouveau nom de programme, importez et
consultez Additional Information. Résultat attendu :

.. code-block:: text

   wolfBoot: header 256 bytes; payload 158 bytes.
   Integrity: MATCH (SHA-256)
   Authenticity: VERIFIED (Ed25519/SHA-256)
   Boot authorization: NOT CHECKED

Pour cette charge de 158 octets, la plage d'exécution est 0x20400000-0x2040009D.
Le manifeste a son propre espace ; la mémoire totale inclut le bloc CSR.
Sans clé publique, ``Authenticity: NOT CHECKED`` et ``Signature detail: No public
key selected`` indiquent une vérification non effectuée, et non un échec.
Si la charge est mappée à 0x10000 au lieu de son adresse liée, corrigez les
options et réimportez le fichier original. Dans CodeBrowser acceptez l'analyse,
ouvrez ``wolfboot_payload`` et examinez le démarrage à 0x20400000, l'application à 0x20400048, le GPIO à
0x40008000 et le timer à 0x40000008. Comparez avec ``blinky/start.S`` et
``blinky/hazard3.c``. Un avertissement de pile au démarrage et une boucle
infinie de secours sont attendus ; ils ne prouvent pas l'exécution sur carte.

Contrôle négatif facultatif : importez l'image signée de ``keys/wrong`` avec la
clé publique fiable ; attendez KEY_MISMATCH pour l'import forensique en clair.
Utilisez le bon mappage ; ne confondez pas l'image à mauvaise clé et l'image
fiable.

Après analyse, ouvrir :doc:`ghidra-wolfboot-inspector` pour examiner le
manifeste Blinky, la vérification enregistrée et le mappage sans nouvel import.
