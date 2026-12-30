Votre premier design FPGA : LED clignotante
==============================================

Comment transformer un fichier Verilog en fichier .bit pour mon FPGA ?

Cet exemple autonome fait clignoter la LED 0 de la carte ULX3S. Vous n'avez
besoin ni de Doom, ni de Hazard3, ni de Makefile, ni des sous-modules du dépôt.

1. Installer les outils
-----------------------

Téléchargez l'archive adaptée à votre système depuis
`OSS CAD Suite <https://github.com/YosysHQ/oss-cad-suite-build/releases/latest>`_
et extrayez-la. Sous Linux ou WSL, si elle se trouve dans votre dossier
personnel, activez les outils :

.. code-block:: bash

   source ~/oss-cad-suite/environment
   mkdir -p ~/ulx3s-blinky
   cd ~/ulx3s-blinky

2. Écrire le Verilog
--------------------

Créez un fichier texte nommé ``blinky.v`` :

.. code-block:: verilog

   module blinky (
       input clk_25mhz,
       output led
   );
       reg [23:0] counter = 0;
       always @(posedge clk_25mhz)
           counter <= counter + 1;
       assign led = counter[23];
   endmodule

L'horloge de 25 MHz fait avancer un compteur binaire. Le bit 23 produit
environ 1,49 cycles complets d'allumage et d'extinction par seconde.

3. Définir les broches du FPGA
------------------------------

Créez un deuxième fichier texte nommé ``blinky.lpf`` dans le même dossier :

.. code-block:: text

   LOCATE COMP "clk_25mhz" SITE "G2";
   IOBUF PORT "clk_25mhz" IO_TYPE=LVCMOS33;
   FREQUENCY PORT "clk_25mhz" 25 MHZ;
   LOCATE COMP "led" SITE "B2";
   IOBUF PORT "led" IO_TYPE=LVCMOS33;

Le fichier LPF associe les ports Verilog aux broches physiques du FPGA.
G2 correspond à l'horloge de la carte et B2 à la LED 0. Vérifiez ces
affectations pour votre révision de PCB (voir :doc:`pinout-and-revisions`).

4. Générer le bitstream
-----------------------

Exécutez les commandes suivantes dans le dossier des deux fichiers.

Yosys synthétise d'abord le circuit à partir du Verilog :

.. code-block:: bash

   yosys -p "synth_ecp5 -top blinky -json blinky.json" blinky.v

Ensuite, nextpnr place et route le circuit sur le FPGA. Choisissez la
densité correspondant à votre carte :

* 12F : ``--12k``
* 25F : ``--25k``
* 45F : ``--45k``
* 85F : ``--85k``

Par exemple, pour une carte 85F :

.. code-block:: bash

   nextpnr-ecp5 --85k --package CABGA381 --json blinky.json --lpf blinky.lpf --textcfg blinky.config

Enfin, ecppack génère le bitstream de configuration :

.. code-block:: bash

   ecppack blinky.config blinky.bit

Le résultat est ``blinky.bit``. Voici les étapes du processus :

.. code-block:: text

   blinky.v -> Yosys -> blinky.json
   blinky.json + blinky.lpf -> nextpnr-ecp5 -> blinky.config
   blinky.config -> ecppack -> blinky.bit

5. Charger le FPGA
------------------

Reliez le port USB US1 de la carte ULX3S à l'ordinateur avec un câble
permettant le transfert de données.

.. code-block:: bash

   openFPGALoader -b ulx3s blinky.bit

La LED 0 doit clignoter. Cette opération charge la mémoire de configuration
volatile du FPGA, sans écrire dans la flash SPI. Après une coupure
d'alimentation, la carte redémarre selon sa configuration en flash.
N'ajoutez pas d'option d'écriture en flash pour cet exercice.

Sous WSL, le périphérique USB doit être attaché à WSL (par exemple avec
usbipd-win). Vous pouvez aussi programmer le fichier depuis Windows
avec une installation native d'openFPGALoader.

En cas de problème
------------------

* Commande introuvable : vérifiez que l'environnement OSS CAD Suite est actif.
* Échec du placement : vérifiez la densité, le boîtier et les noms de ports LPF.
* Carte introuvable : vérifiez US1, le câble USB, les permissions Linux
  et l'attachement USB sous WSL.
* LED immobile : vérifiez le succès de la programmation et l'affectation
  des broches pour votre révision de carte.

Essayez de remplacer ``counter[23]`` par ``counter[22]``, puis de
recompiler et reprogrammer. La LED doit clignoter deux fois plus vite.
