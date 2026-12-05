Contribuer à la documentation
=============================

Build local de la documentation
-------------------------------

Créez un environnement virtuel dédié :

.. code-block:: bash

   python3 -m venv .venv-docs
   source .venv-docs/bin/activate
   python -m pip install -r docs/requirements.txt
   python -m sphinx -W --keep-going -b html docs docs/_build/html

Sous PowerShell :

.. code-block:: powershell

   python.exe -m venv .venv-docs
   .\.venv-docs\Scripts\Activate.ps1
   python.exe -m pip install -r .\docs\requirements.txt
   python.exe -m sphinx -W --keep-going -b html .\docs .\docs\_build\html

Ouvrez ``docs/_build/html/index.html`` après un build réussi.

Règles de documentation
-----------------------

* Préférez les commandes copiées depuis les scripts actuels plutôt qu'une reformulation de la syntaxe shell.
* Gardez les adresses matérielles et les cartographies mémoire synchronisées avec le sous-module Hazard3 épinglé.
* Identifiez explicitement les fonctionnalités propres à une branche ou expérimentales.
* N'incluez aucun contenu d'IWAD commercial.
* Conservez le câblage spécifique à une carte dans les sections propres à cette carte.
* Signalez les ajouts et mises à jour importants dans :doc:`Nouveautés <whats-new>`, par ordre chronologique inverse, avec un lien direct et une courte description. Utilisez la date de modification de la documentation et omettez les retouches mineures. Maintenez ensemble le journal anglais et ses traductions.
* Conservez le journal cumulatif : préservez les dates, ancres des sujets, entrées, liens et commentaires de commits historiques. Ajoutez de courts titres sous les dates, avec les mêmes identifiants d’ancre stables et liens dans les trois langues. Ne remplacez pas le journal par une version abrégée.
* Ajoutez les nouveaux termes à :doc:`glossary` et synchronisez les clés et définitions françaises et croates. Utilisez explicitement ``:term:`` pour les termes ambigus.
* Ajoutez une entrée de dépannage lorsqu'un mode de panne possède un diagnostic reproductible.
* Le texte humain traduit sous ``docs/<language>/`` est en UTF-8 et doit conserver les caractères natifs de la langue. Gardez inchangés le code source, les scripts, la CI, les noms de fichiers, les commandes littérales, les identifiants, les chemins, les chaînes de protocole et les autres textes destinés aux machines, sauf si l'interface correspondante change réellement.

Publication sur Read the Docs
-----------------------------

Le fichier ``.readthedocs.yaml`` à la racine du dépôt indique à Read the Docs d'utiliser ``docs/conf.py`` et d'installer ``docs/requirements.txt``. Après validation des fichiers, importez le dépôt GitHub dans Read the Docs et sélectionnez la branche/version à publier.

Voir également les notes du `README de la documentation <https://github.com/ulx3s/Hazard3-Doom/blob/main/docs/README.md>`_.
