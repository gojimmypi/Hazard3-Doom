wolfBoot Security Inspector
===========================

Le wolfBoot Security Inspector est une fenêtre ancrable en lecture seule du
CodeBrowser. Il affiche le manifeste importé d'origine et les résultats de
vérification enregistrés. Aucun fichier de firmware ou de clé supplémentaire
n'est nécessaire. Il est indépendant de l'architecture et prend en charge les
imports wolfBoot en clair et chiffrés.

Activer et ouvrir la fenêtre
----------------------------

#. Construire et installer l'extension correspondant à la version de Ghidra
   selon :doc:`ghidra-wolfboot`, puis redémarrer Ghidra.
#. Ouvrir un programme dans CodeBrowser. Si **New Plugins Found!** apparaît,
   choisir Yes, cocher ``WolfBootSecurityInspectorPlugin`` puis choisir OK.
   Sinon choisir **File > Configure > Extensions > Configure** et activer le
   plugin. Le triangle rouge indique son état de développement.
#. La fenêtre s'ouvre lors de la première activation d'un programme wolfBoot
   reconnu dans une session CodeBrowser. Si elle est masquée, choisir
   **Window > wolfBoot Security Inspector** dans CodeBrowser, non dans le
   gestionnaire de projet. Enregistrer la configuration de l'outil pour conserver
   le plugin et la disposition. Après fermeture, rouvrir via Window ; la fenêtre
   ne se rouvre pas automatiquement dans la même session de l'outil.

Les anciens imports wolfBoot ne nécessitent pas de nouvel import si les blocs
originaux du manifeste et de la charge utile sont conservés. Les imports Raw
Binary et ELF sans rapport ne sont pas reconnus. La fenêtre peut être ancrée,
déplacée ou fermée.

Examiner les quatre onglets
---------------------------

Les onglets se trouvent sous le nom du firmware, au-dessus du tableau.

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Onglet
     - Contenu
   * - Overview
     - Version, tailles de l'en-tête et de la charge utile, partition,
       algorithmes déclarés, provenance du chiffrement, intégrité et
       authenticité enregistrées, avertissements.
   * - Header
     - Magic, longueur de la charge utile, types, longueurs et valeurs TLV,
       remplissage et marqueur de fin s'il existe. Examiner les valeurs TLV
       longues ou inconnues dans le Listing.
   * - Security
     - États enregistrés, empreinte intégrée et empreinte calculée enregistrée,
       empreinte de clé, emplacement de la signature, plages hachées et limites
       de confiance.
   * - Memory
     - Plages du fichier, adresses Ghidra et permissions R/W/X du manifeste et
       de la charge utile. Le manifeste est un overlay, pas une adresse cible.

Cliquer sur une ligne mappée ou appuyer sur Entrée pour accéder à son premier
octet. Déplacer le curseur ou sélectionner des octets dans le Listing met en
surbrillance les lignes qui se recoupent, y compris dans les autres onglets.
Plusieurs lignes peuvent désigner les mêmes octets. Les lignes informatives
n'ont pas d'adresse. Faire défiler horizontalement ou redimensionner les
colonnes pour lire la valeur et l'adresse complètes. Refresh recharge la
capture originale et les métadonnées enregistrées ; il ne refait pas la
vérification cryptographique.

Interpréter les couleurs
------------------------

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Teinte de ligne
     - Signification
   * - Vert clair
     - MATCH ou VERIFIED enregistré, pas une autorisation de démarrage.
   * - Ambre clair
     - NOT CHECKED, UNAVAILABLE ou autorisation de démarrage.
   * - Rouge clair
     - MISMATCH, KEY_MISMATCH, INVALID_SIGNATURE, INTEGRITY_FAILED, ERROR ou
       UNSUPPORTED (le texte distingue un échec d'une vérification non prise
       en charge).
   * - Bleu clair
     - Lignes de mappage du manifeste et de la charge utile dans Memory.

Les lignes sélectionnées utilisent la couleur de sélection normale de Ghidra.
Ces teintes diffèrent des couleurs des octets du Listing : bleu/ambre pour les
entrées du hachage, lavande pour l'empreinte stockée correspondante et vert/rouge
pour le résultat de signature. Lire le texte de l'état ; la couleur seule ne
constitue pas une preuve.

.. warning::

   La vérification enregistrée est une métadonnée d'import modifiable, pas une
   vérification de la mémoire actuelle. MATCH n'est pas l'authenticité ; VERIFIED
   concerne la clé publique fournie et n'établit pas sa fiabilité. L'autorisation
   de démarrage reste NOT CHECKED. Un import en clair n'établit pas un chiffrement
   antérieur. Les imports chiffrés stockent les octets déchiffrés dans le projet
   même sans export. Protéger projets, sauvegardes, exports et clés. Ne jamais
   fournir une clé privée à un vérificateur de signature à clé publique.
   **Security notice** ouvre un avis avec retour à la ligne et refermable ; lors
   du premier examen visible d'un import chiffré dans la session, un avis apparaît
   et l'avertissement sur le texte clair reste visible.

Exercice Blinky
---------------

Utiliser l'exemple signé de :doc:`ghidra-wolfboot-import`. Pour la charge utile
version 1 documentée de 158 octets, attendre un en-tête de 256 octets et un
mappage de ``0x20400000`` à ``0x2040009D``. Avec la bonne clé publique, Overview
et Security indiquent MATCH et VERIFIED ; l'autorisation reste NOT CHECKED.
Dans cette image cliquer sur Firmware version (offset ``0x0C``), Recorded integrity
(``0x58``) et Recorded authenticity (``0x80``). Dans Header, sélectionner une
valeur TLV, puis déplacer le curseur dans l'empreinte stockée dans le Listing
pour voir les lignes correspondantes. Dans Memory, sélectionner Payload pour
accéder au début de la charge utile. Ces offsets sont propres à cette image.

Validation et état de développement
-----------------------------------

La construction du 3 décembre 2026 sous Windows Ghidra 12.2/JDK 25 a réussi
377 contrôles autonomes (85 contrôles du modèle de l'inspecteur) et 16 cas de
capture headless. Les quatre onglets, la navigation dans les deux sens et l'avis
ont été démontrés dans l'interface. Le plugin reste UNSTABLE en attendant une
validation GUI plus complète et les tests du nouvel inspecteur sous Ghidra
12.1.3 et Linux. Les tests headless vérifient l'adaptateur de capture, pas la
fenêtre Swing. Voir ``ghidra/wolfBoot/docs/security-inspector.md`` pour la
procédure complète.
