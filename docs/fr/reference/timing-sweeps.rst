Sweeps de timing et de seeds ECP5
=================================

Hazard3-Doom exécute plusieurs routages nextpnr-ecp5 afin de caractériser le
timing ECP5, choisir des seeds utiles, comparer les paramètres de placement et
de routage, et détecter les régressions de timing après une modification du RTL
ou d'un coeur généré. Les mêmes scripts de sweep sont utilisés localement et par
le workflow GitHub Actions ``FPGA seed sweep``.

Un sweep n'est pas seulement une recherche d'un seed chanceux. C'est aussi une
expérience reproductible : synthétiser un netlist une seule fois, router
exactement ce netlist avec plusieurs seeds, enregistrer la chaîne d'outils et la
configuration, puis comparer tous les domaines d'horloge requis.

Les résultats de décembre 2026 et les seeds retenus figurent dans
:doc:`board-profiles`. La recommandation privilégie le routage le plus court
parmi les seeds qui satisfont toutes les horloges avec au moins 10 % de marge
minimale. La marge est le minimum de (Fmax routée / fréquence requise - 1)
sur toutes les horloges requises. À défaut, choisir le seed PASS de marge
maximale. Le seuil de 10 % est une préférence, non une exigence de timing.

Pourquoi les seeds comptent
----------------------------

nextpnr utilise le seed pour influencer certaines décisions aléatoires du
placement et du routage. Des seeds différents explorent donc des
implémentations physiques différentes du même design synthétisé. Un seed peut
améliorer un domaine d'horloge tout en dégradant un autre.

Le numéro du seed n'indique pas sa qualité. Un seed qui passait avec un ancien
netlist ne doit être considéré que comme une référence historique après une
modification importante du RTL, du coeur LiteDRAM généré, des horloges, de la
géométrie mémoire, du framebuffer, des contraintes, de la synthèse ou des
outils CAD.

Pour une comparaison A/B utile, utilisez le **même ensemble de seeds** pour
chaque configuration.

Définition d'un PASS de timing
------------------------------

Un seed routé ne passe que si toutes les horloges requises de la cible passent
dans le même routage.

.. list-table:: Horloges routées requises
   :header-rows: 1
   :widths: 22 18 18 18 18 18

   * - Cible
     - ``clk_sys``
     - Utilisateur LiteDRAM
     - Pixel vidéo
     - TMDS x5
     - Init LiteDRAM
   * - ULX3S 85F
     - 25 MHz (40/50 experimental)
     - n/a
     - 25 MHz
     - 125 MHz
     - n/a
   * - ULX3S 12F / 45F
     - 40 MHz
     - n/a
     - 50 MHz
     - 250 MHz
     - n/a
   * - ULX4M-LD 85F
     - Choisie par le workflow ; 40 MHz par défaut
     - 60.01 MHz
     - 50 MHz
     - 250 MHz
     - 25 MHz
   * - ULX5M-GS
     - 12 MHz
     - s/o
     - s/o
     - s/o
     - s/o

Une ligne telle que ``1 warning, 0 errors`` ne suffit pas pour déterminer l'état du timing. Un processus de routage peut se terminer avec succès tout en donnant un statut
``FAIL`` de timing. Le sweep utilise volontairement le mode
``timing-allow-fail`` de nextpnr pour conserver les mesures des routages qui ne
ferment pas le timing.


Point de contrôle ULX4M-LD qualifié à 40/60 MHz
-----------------------------------------------

Le point de contrôle ULX4M-LD actuellement qualifié sur matériel utilise :

.. code-block:: text

   Hazard3/AHB:          40 MHz
   LiteDRAM user:        60 MHz
   LiteDRAM reference:   25 MHz
   LiteDRAM init:        25 MHz
   LiteDRAM init CPU:    SERV
   nextpnr placer:       heap
   timingweight:         30
   critexp:              3
   timing-driven rip-up: enabled
   seed:                 2

Le SHA256 de la netlist synthétisée et figée est :

.. code-block:: text

   160c536b12e46667990c887571da6f443ccc6c5a2ba644033db43fc783ea9453

Pour cette netlist exacte, le seed 2 a atteint 43,94 MHz pour ``clk_sys`` et
67,81 MHz pour l'horloge utilisateur LiteDRAM, satisfaisant les exigences 40/60
MHz. Le SHA256 exact du bitstream testé localement sur matériel est :

.. code-block:: text

   294602982dfc4a9906961f2e8b6f43de925d8c11a7e5e6bb0f5e392965a868de

La même netlist et les mêmes seeds ne fermaient **pas** de façon fiable avec les
anciens paramètres HeAP ``timingweight=10``, ``critexp=2`` et sans rip-up. C'est
pourquoi les métadonnées du sweep doivent enregistrer le réglage du
placeur/routeur en plus du seed et du hash de la netlist.

Le timing statique a été suivi d'une vraie qualification DDR sur la carte équipée
de Micron. Le routage a réussi le test séquentiel 1 Mio, le test clairsemé
complet d'alias sur 64 Mio, le test pseudo-aléatoire sur quatre régions, les
qualifications ``q`` répétées, le stress du tas 40 Mio, le test rapide
mémoire/timer de Doom et l'exécution RV32 copiée depuis la DDR. Ne qualifiez pas
un nouveau routage sur matériel uniquement à partir du timing nextpnr.

Pour reproduire l'expérience de routage connue comme bonne sur une netlist déjà
figée et correspondante :

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

N'utilisez ``SWEEP_SKIP_SYNTH=1`` qu'après avoir vérifié le hash de la netlist
figée et toutes les métadonnées du profil. Une reconstruction du préchargement du
moniteur, un profil de périphérique DDR, un cœur LiteDRAM généré, une horloge,
une modification RTL ou un changement d'outil de synthèse invalide la comparaison
avec la netlist figée et exige une nouvelle synthèse puis un nouveau sweep.

Conserver un bitstream ULX4M-LD pour test matériel
--------------------------------------------------

Pour conserver un bitstream ULX4M-LD qui respecte le timing, activez le packing
dans la même invocation de routage. Depuis Ubuntu/WSL Bash, sélectionnez la
puce installée et une netlist figée correspondante. Exemple avec les réglages
historiques du seed 2 (sans nouvelle qualification matérielle) :

.. code-block:: bash

   SWEEP_SKIP_SYNTH=1 \
   SWEEP_PACK_BITSTREAMS=1 \
   SWEEP_JOBS=1 \
   SWEEP_ROUTE_TIMEOUT_SECONDS=1200 \
   SWEEP_NEXTPNR_HEAP_TIMINGWEIGHT=30 \
   SWEEP_NEXTPNR_HEAP_CRITEXP=3 \
   SWEEP_NEXTPNR_TMG_RIPUP=1 \
       ./scripts/sweep-ecp5.sh ulx4m-ld-85f 2

Le sweep empaquette la configuration routée avec l’IDCODE du FPGA sélectionné.
Ne relancez pas le routage avec d’autres réglages uniquement pour créer un
bitstream. Vérifiez le hash de la netlist, les réglages, le seed et le SHA256
du bitstream avant les tests matériels. En CI, utilisez ``retain_bitstreams=true``.

Sweep local
-----------

Le répartiteur de cibles est ``scripts/sweep-ecp5.sh``. Les scripts spécifiques
aux cartes offrent des points d'entrée directs :

.. code-block:: bash

   ./scripts/sweep-ecp5.sh --list-targets
   ./scripts/sweep-ulx3s-85f.sh 1-32
   ./scripts/sweep-ulx3s-12f.sh 1-32
   ./scripts/sweep-ulx3s-45f.sh 1-32
   ./scripts/sweep-ulx4m-ld.sh 1-32

``SWEEP_JOBS`` contrôle le parallélisme local :

.. code-block:: bash

   SWEEP_JOBS=8 ./scripts/sweep-ulx4m-ld.sh 1-32

Chaque processus nextpnr peut consommer plusieurs centaines de Mio. Une valeur
élevée de ``SWEEP_JOBS`` n'est utile que si le CPU, la RAM, le stockage et le
système hôte peuvent suivre.

.. _fig-concurrent-nextpnr-ecp5:

.. figure:: ../images/concurrent-nextpnr-ecp5.png
   :alt: Plusieurs processus nextpnr-ecp5 concurrents pendant un sweep local
   :class: screenshot

   Plusieurs routages nextpnr-ecp5 peuvent être exécutés en parallèle en local.
   Dimensionnez ``SWEEP_JOBS`` selon la machine.

Le flux synthétise normalement une seule fois puis réutilise le même netlist
pour tous les seeds. N'utilisez ``SWEEP_SKIP_SYNTH=1`` que si le netlist existant
correspond réellement aux sources, horloges et options courantes.

Sweep GitHub Actions
--------------------

Le workflow est actuellement
``.github/workflows/ulx4m-ld-seed-sweep.yml``. Son nom affiché est
``FPGA seed sweep`` et le sélecteur de cible prend en charge ULX3S 85F,
ULX3S 12F, ULX3S 45F, ULX4M-LD 85F et ULX5M-GS sans HDMI.

Le workflow est lancé manuellement avec ``workflow_dispatch`` et sépare
volontairement la synthèse du routage afin que tous les jobs de routage utilisent
le même netlist figé.

La concurrence est groupée par cible et référence Git avec
``cancel-in-progress: false`` : un second lancement de la même cible/référence
ne doit donc pas annuler un sweep déjà en cours de collecte.

Cibles de fréquence, modèle ECP5 et sortie HDMI configurables
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le profil de carte, le FPGA et les horloges physiques sont des réglages
indépendants. Ces valeurs par défaut ne prouvent ni la compatibilité matérielle
ni la fermeture du timing. Toutes les cibles ECP5 utilisent ``CABGA381``.
Les fréquences système sont en MHz.

.. list-table::
   :header-rows: 1

   * - Cible
     - FPGA par défaut
     - Système MHz
     - Pixel MHz
     - TMDS MHz
     - Raster
   * - ``ulx3s-85f``
     - ``LFE5U-85F-6``
     - ``25 (25/40/50)``
     - ``25``
     - ``125``
     - ``640x480``
   * - ``ulx3s-12f``
     - ``LFE5U-12F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx3s-45f``
     - ``LFE5U-45F-6``
     - ``40``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx4m-ld-85f``
     - ``LFE5UM-85F-8``
     - ``40 (25/40/50)``
     - ``50``
     - ``250``
     - ``1024x600``
   * - ``ulx5m-gs``
     - ``GateMate``
     - ``12 (12/20/25)``
     - ``—``
     - ``—``
     - ``headless``

Le résolveur accepte LFE5U-85F et LFE5UM-85F aux grades 6/7/8, ainsi
que LFE5UM5G-85F au grade 8 pour les deux profils 85F. ULX3S-12F accepte
également LFE5U-45F ; ULX3S-85F permet des essais LFE5U-45F sous réserve
des ressources. Le profil compact ULX3S-45F accepte LFE5U-45F aux grades
6/7/8. C’est une cible de sweep, pas un build Doom qualifié sur matériel.
Sélectionnez la puce réellement installée ; ne programmez pas un bitstream
incompatible. Vérifiez la compatibilité physique de toute migration de
famille ou boîtier. Le modèle choisit le timing nextpnr et l’IDCODE ecppack,
pas les horloges.

Tous les profils ECP5 partagent la découverte des horloges par les paramètres
de division/rétroaction PLL, les ports de sortie et les bits connectés du
netlist, indépendamment des noms d’instances aplatis et de la famille FPGA.
Le rapport final nextpnr doit contenir chaque horloge requise avec sa contrainte
physique correcte (tolérance d’arrondi de 0,01 MHz). Deux domaines de même
fréquence ne sont pas interchangeables. Une horloge absente, ambiguë ou mal
contrainte est une erreur, non un simple échec de timing. ULX4M exige aussi
une horloge utilisateur LiteDRAM physique de 60 MHz (Fmax minimal 60,01 MHz)
et une horloge d’initialisation de 25 MHz.

Dans CI, les paramètres expérimentaux ``sweep_*_target_mhz`` sont uniquement
diagnostiques ; ``board-default`` utilise le Fmax de référence. En local,
``SWEEP_*_TARGET_MHZ`` peut relever les seuils de qualification mais pas les
abaisser sous le minimum du profil. Aucun ne modifie les PLL ni les contraintes
LPF/SDC. Les commandes d’horloge physique locales sont
``HAZARD3_ULX3S_85F_SYS_CLK_MHZ``, ``HAZARD3_ULX4M_SYS_CLK_MHZ`` et
``ULX5M_SYS_CLK_MHZ``. ``SWEEP_HDMI_OUTPUT_RESOLUTION`` valide uniquement le
raster existant ; les modes internes du framebuffer sont distincts.

En local, privilégiez ``ECP5_PNR_DEVICE``. L’ancien override
``ECP5_PNR_SPEED_GRADE`` ne change que le grade dans la même famille ; omettez
le modèle ou vérifiez leur concordance. ``ECP5_PNR_PACKAGE`` vaut ``CABGA381``
par défaut.

Exécutez ces exemples dans Bash Ubuntu/WSL, pas PowerShell ni CMD :

.. code-block:: bash

   ECP5_PNR_DEVICE=LFE5U-85F-6 SWEEP_JOBS=4 ./scripts/sweep-ulx4m-ld.sh 83-85
   ECP5_PNR_DEVICE=LFE5UM-85F-8 HAZARD3_ULX3S_85F_SYS_CLK_MHZ=40 ./scripts/sweep-ulx3s-85f.sh 1-3
   python3 scripts/sweep-ecp5-clocks.py profile ulx4m-ld-85f 40

Les 25 paramètres ci-dessous constituent l’interface manuelle actuelle.
``router1`` est fixe pour ECP5 et ``router2`` pour GateMate ; les autres
réglages avancés sont des essais locaux, pas des menus CI. Le poids HeAP
CI vaut 10 sauf ULX4M-LD (30), l’exposant 2, sans rip-up piloté par le timing
ni poids alternatifs Router2.

.. list-table::
   :header-rows: 1
   :widths: 25 15 30 30

   * - Paramètre
     - Par défaut
     - Choix (— = saisie libre)
     - Rôle
   * - ``breadcrumb``
     - —
     - —
     - Libellé facultatif du titre.
   * - ``target``
     - ``ulx3s-85f``
     - ``ulx3s-12f``, ``ulx3s-45f``, ``ulx3s-85f``, ``ulx4m-ld-85f``, ``ulx5m-gs``
     - Profil carte/SoC.
   * - ``ecp5_fpga_part``
     - ``board-default``
     - ``board-default``, ``LFE5U-12F-6``, ``LFE5U-12F-7``, ``LFE5U-12F-8``, ``LFE5U-45F-6``, ``LFE5U-45F-7``, ``LFE5U-45F-8``, ``LFE5U-85F-6``, ``LFE5U-85F-7``, ``LFE5U-85F-8``, ``LFE5UM-85F-6``, ``LFE5UM-85F-7``, ``LFE5UM-85F-8``, ``LFE5UM5G-85F-8``
     - Référence exacte du FPGA installé ; voir les règles ci-dessous.
   * - ``seed_first``
     - ``1``
     - —
     - Premier seed positif sur 32 bits signés.
   * - ``seed_last``
     - ``50``
     - —
     - Dernier seed inclus ; plage limitée par la matrice.
   * - ``max_parallel``
     - ``20``
     - ``4``, ``8``, ``12``, ``20``
     - Jobs de routage simultanés.
   * - ``seeds_per_job``
     - ``2``
     - ``1``, ``2``, ``3``, ``4``, ``5``, ``9``
     - Seeds en série par job.
   * - ``retain_bitstreams``
     - ``false``
     - ``false``, ``true``
     - Conserve les bitstreams PASS ; le précontrôle ECP5 effectue toujours le packing.
   * - ``ulx3s_85f_sys_clk_mhz``
     - ``25``
     - ``25``, ``40``, ``50``
     - Horloge système physique, ULX3S-85F uniquement.
   * - ``ulx3s_85f_50mhz_best_config``
     - ``false``
     - ``false``, ``true``
     - Profil cache/SRAM expérimental, refusé sur la branche non expérimentale actuelle.
   * - ``hdmi_output_resolution``
     - ``board-default``
     - ``board-default``, ``640x480``, ``1024x600``
     - Raster existant uniquement, sans modification PLL.
   * - ``ulx3s_85f_extended_modes``
     - ``0``
     - ``1``, ``0``
     - Modes internes du framebuffer, ULX3S-85F uniquement.
   * - ``ulx3s_12f_memory_profile``
     - ``32m``
     - ``32m``, ``64m``
     - Carte mémoire SDRAM compacte 12F/45F.
   * - ``ulx4m_sys_clk_mhz``
     - ``40``
     - ``25``, ``40``, ``50``
     - Horloge système physique, ULX4M-LD uniquement.
   * - ``ulx4m_litedram_cpu``
     - ``serv``
     - ``serv``, ``vexrisc``
     - CPU d’initialisation LiteDRAM généré.
   * - ``ulx4m_heap_timingweight``
     - ``30``
     - ``10``, ``20``, ``30``, ``40``
     - Poids de timing HeAP pour ULX4M-LD.
   * - ``ulx5m_sys_clk_mhz``
     - ``12``
     - ``12``, ``20``, ``25``
     - Horloge système physique, GateMate uniquement.
   * - ``ulx5m_heap_beta``
     - ``0.6``
     - ``0.4``, ``0.5``, ``0.6``, ``0.7``, ``0.8``
     - Bêta HeAP GateMate.
   * - ``sweep_sys_target_mhz``
     - ``board-default``
     - ``board-default``, ``12.00``, ``20.00``, ``25.00``, ``40.00``, ``50.00``, ``55.00``, ``60.00``
     - Seuil Fmax de diagnostic, pas une horloge physique.
   * - ``sweep_video_target_mhz``
     - ``board-default``
     - ``board-default``, ``25.00``, ``30.00``, ``50.00``, ``60.00``
     - Seuil Fmax pixel de diagnostic.
   * - ``sweep_tmds_target_mhz``
     - ``board-default``
     - ``board-default``, ``125.00``, ``150.00``, ``200.00``, ``250.00``, ``300.00``
     - Seuil Fmax TMDS de diagnostic.
   * - ``sweep_litedram_target_mhz``
     - ``60.01``
     - ``60.01``
     - Seuil Fmax utilisateur LiteDRAM de diagnostic.
   * - ``sweep_init_target_mhz``
     - ``25.00``
     - ``25.00``
     - Seuil Fmax initialisation LiteDRAM de diagnostic.
   * - ``placer``
     - ``heap``
     - ``heap``, ``sa``
     - Placeur ECP5 ; GateMate utilise toujours heap.
   * - ``oss_cad_suite_version``
     - ``2026-12-05``
     - —
     - Une seule version pour synthèse et routage (YYYY-MM-DD).

Pour ECP5, le premier seed s’exécute seul en ``preflight`` : routage,
rapport d’horloges valide et packing doivent réussir même si le timing échoue.
Une erreur d’outil, de rapport ou de packing bloque la matrice restante.
Le premier seed ne compte qu’une fois. Le nombre de jobs restants est
ceil((N-1)/seeds_per_job), limité à 256. GateMate saute le précontrôle et
utilise ceil(N/seeds_per_job), également limité à 256. Un sweep ECP5 d’un
seul seed saute la matrice restante. La plage 1–50 avec deux seeds par job
donne un précontrôle et 25 jobs restants.

En local ``SWEEP_PACK_BITSTREAMS`` vaut 1 par défaut (packing des PASS),
0 désactive le packing et 2 traite toutes les routes terminées pour diagnostic.
Le précontrôle CI utilise 2 mais ne conserve pas un bitstream FAIL ; les
jobs ECP5 suivants sautent le packing si ``retain_bitstreams=false``.
Le packing GateMate est inchangé.

Le workflow final exige une couverture complète, aucune erreur d’outil et
au moins un PASS de référence. Un PASS expérimental ne remplace pas ce critère.
``toolchain-performance.csv`` enregistre timing, durées et provenance ;
``toolchain-history-<board>`` fusionne jusqu’à cinq historiques récents
disponibles du même dépôt, branche et carte (plus une tentative précédente
du run actuel si disponible). Rétention demandée : 90 jours, selon la politique
du dépôt ; archivez les historiques importants ailleurs.

``monthly-fpga-seed-sweeps.yml`` s’exécute à 08:23 UTC le premier de chaque
mois (ou manuellement), sur ``develop``. Il résout la dernière OSS CAD Suite,
lance les cinq cartes avec seeds 1–260, deux seeds par job, quatre jobs de
routage parallèles par carte, sans conservation des bitstreams par seed et
avec ``breadcrumb=monthly``. Le succès du dispatcher confirme les lancements,
pas le succès des sweeps enfants. Le sweep SERV séparé n’est pas lancé.

Pourquoi deux seeds par job GitHub
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Un seed peut parfois prendre beaucoup plus de temps que ses voisins. De grands
groupes de seeds permettent à un tel retardataire de monopoliser un runner et
de retarder plusieurs seeds derrière lui. De très petits groupes augmentent le
coût du checkout, des artefacts et du démarrage des runners. La valeur par défaut
de deux seeds par job est un compromis pratique qui localise les échecs.

La matrice utilise ``fail-fast: false`` afin qu'un groupe de routage défaillant
n'annule pas tous les autres groupes. C'est important pour la caractérisation :
un mauvais seed ne doit pas masquer les résultats utiles de seeds indépendants.

Architecture des jobs
---------------------

Le workflow possède cinq rôles : ``prepare``, ``preflight`` (ECP5),
``watch``, ``route`` et ``summarize``.

.. list-table:: Timeouts des jobs GitHub
   :header-rows: 1
   :widths: 24 20 56

   * - Job
     - Timeout
     - Note
   * - ``prepare``
     - 90 min
     - Synthèse, provenance, matrice et publication des entrées figées.
   * - ``watch``
     - 360 min
     - Collecteur live des artifacts.
   * - ``preflight``
     - 350 min
     - Premier seed ECP5, contrôle du rapport et packing.
   * - ``route``
     - 350 min
     - Couvre tout le groupe de matrice et tous ses seeds traités en série.
   * - ``summarize``
     - 60 min
     - Téléchargement, agrégation, contrôle de complétude et artifact final.

Comme le timeout du job ``route`` couvre le groupe complet, une grande valeur
de ``seeds_per_job`` devient risquée si plusieurs seeds approchent leur watchdog.

``prepare`` : figer l'expérience
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le job ``prepare`` valide les paramètres, installe/restaure la chaîne d'outils,
initialise les sous-modules requis, synthétise la cible une seule fois, enregistre
le SHA256 du netlist, les révisions Git et gitlinks, les versions des outils et
les paramètres du workflow, construit la matrice de seeds puis publie une archive
de routage figée.

Chaque job de routage vérifie ensuite le SHA256 avant nextpnr. Cela empêche deux
runners de comparer accidentellement des netlists différents.

L'artifact d'entrée figé et les artifacts de groupes utilisent actuellement une
rétention de sept jours. L'artifact final résumé est conservé 14 jours ; archivez-le
ailleurs lorsqu'il devient un point de contrôle durable du projet.

``route`` : runners indépendants
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Chaque job de matrice dispose de son propre runner Ubuntu. Les runners ne
partagent pas de système de fichiers. Le job télécharge donc l'archive figée,
restaure la version de nextpnr demandée, puis route ses seeds en série avec
``SWEEP_JOBS=1`` et ``SWEEP_SKIP_SYNTH=1``.

Pour chaque seed, le job conserve la sortie console, les logs de routage, le CSV
de résultat, le temps écoulé, le code de sortie, le SHA256 du netlist et,
optionnellement, le bitstream.

``watch`` : moniteur de timing en direct
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le moniteur en direct ne peut pas lire directement les autres runners GitHub.
Les groupes terminés publient donc de petits artifacts. Le job ``watch`` observe
ces artifacts et affiche les nouveaux résultats pendant que le routage continue.

.. code-block:: bash

   ./scripts/watch-ecp5-sweep-results.sh \
       "${SWEEP_TARGET}" \
       "${SWEEP_SEED_FIRST}" \
       "${SWEEP_SEED_LAST}" \
       "${SWEEP_SEEDS_PER_JOB}"

Exemple :

.. code-block:: text

   ------------------------------------------------------------
   LIVE TIMING RESULTS
   Timing-passing seeds: 16 19 49
   Progress: 22/260 seeds | 11/130 groups | 11/130 jobs
   Status: PASS=3 FAIL=19 TIMEOUT=0 OTHER=0
   PASS route duration: avg=388s | fastest=254s (seed 19) | slowest=582s (seed 49)
   Best PASS max MHz: sys=51.27 (seed 19) | video=81.07 (seed 19) | tmds=370.78 (seed 19)
   Timeout seeds: none
   Other/problem seeds: none
   ------------------------------------------------------------

Les artifacts peuvent arriver dans le désordre. Les métriques mises en évidence
sont volontairement limitées aux seeds ``PASS``. ``PASS route duration`` exclut
FAIL, TIMEOUT et OTHER : un seed arrêté par le watchdog ne peut donc pas devenir
le « slowest » route réussi. ``Best PASS max MHz`` calcule chaque maximum
uniquement parmi les seeds qui satisfont déjà toutes les contraintes. Les lignes
de groupe conservent les résultats FAIL et timeout comme références de diagnostic.

``summarize`` : résultat final
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le job final télécharge tous les groupes et les références figées.
``scripts/summarize-ecp5-sweep.py`` génère les résumés Markdown/CSV, l'inventaire
et les sommes SHA256, puis vérifie que chaque seed demandé possède un résultat ou
une classification explicite d'échec/timeout.

Timeouts
--------

Le workflow courant protège les routages longs avec les limites suivantes :

.. list-table:: Watchdogs de routage
   :header-rows: 1
   :widths: 32 22 46

   * - Limite
     - Valeur
     - Rôle
   * - Timeout de routage
     - ECP5: 7200 s; GateMate: 540 s
     - Limite le routage nextpnr interne.
   * - Kill-after de routage
     - 30 s
     - Escalade si le processus ne se termine pas.
   * - Timeout du seed complet
     - ECP5: 7600 s; GateMate: 600 s
     - Encadre l'invocation complète du sweep pour un seed.
   * - Kill-after du seed
     - 30 s
     - Escalade l'arrêt d'un seed bloqué.
   * - Timeout du job GitHub de routage
     - 350 min
     - Limite le job de matrice complet.

Les codes 124 et 137 du watchdog sont enregistrés comme timeout et le job passe
au seed suivant. Une autre erreur inattendue reste un problème d'outil ou
d'intégration et doit rester visible.

Stratégie de sélection des paramètres
-------------------------------------

Pour un nouveau netlist :

#. Établissez une base avec les seeds 1-32 et HeAP/Router1.
#. Répétez exactement les mêmes seeds pour chaque comparaison contrôlée.
#. Étendez la ou les meilleures configurations à 1-128.
#. Ne lancez 1-260 que lorsque la configuration mérite le coût de calcul ou
   lorsqu'une distribution large est nécessaire.

Testez les poids/exposants HeAP, ``tmg_ripup`` et Router2 comme des expériences,
pas comme des améliorations garanties. Pour SA, utilisez un petit sous-ensemble
avec les timeouts actifs.

Pour comparer les chaînes CI, répétez la même configuration et les mêmes
seeds avec une autre ``oss_cad_suite_version``. Les deux étapes utilisent cette
version ; une nouvelle synthèse peut changer le hash du netlist.

Interprétation et reproductibilité
----------------------------------

``PASS`` signifie que toutes les horloges requises passent. ``FAIL`` signifie
que le routage s'est terminé mais qu'au moins une horloge a raté sa contrainte.
Un timeout n'est pas une mesure de timing. ``NO_RESULT`` ou ``ERROR`` signale un
problème à diagnostiquer dans les logs.

Avant de comparer deux sweeps, vérifiez le SHA256 du netlist, la cible, les
horloges, le profil de fonctionnalités, le coeur LiteDRAM, les contraintes, la
version de nextpnr, les paramètres du placer/router et l'ensemble de seeds.

Après une modification d'un coeur généré, par exemple une nouvelle géométrie de
mémoire LiteDRAM, resynthétisez et établissez une nouvelle base de seeds.


Liste de contrôle de reproductibilité
-------------------------------------

Avant de comparer deux sweeps, vérifiez tous les éléments suivants :

* même SHA256 de la netlist synthétisée, sauf si la synthèse est la variable testée ;
* même cible et même profil de fonctions propre à la cible ;
* mêmes exigences d'horloge ;
* même CPU/cœur LiteDRAM généré pour ULX4M-LD ;
* même LPF/contraintes ;
* même version de nextpnr utilisée pour le routage ;
* mêmes réglages du placeur/routeur et mêmes arguments supplémentaires ; et
* même sous-ensemble de seeds pour les comparaisons A/B contrôlées.

Après un changement de cœur généré, tel qu'une modification de
périphérique/géométrie LiteDRAM, resynthétisez et établissez une nouvelle
référence de seeds. Le classement des anciens seeds n'est pas transférable à la
nouvelle netlist.

Conseils développeur et pièges courants
---------------------------------------

* N'interprétez pas ``--timing-allow-fail`` comme une dérogation ou un PASS de
  timing. Cette option permet seulement au routage de se terminer afin que le
  sweep collecte les valeurs de timing en échec.
* Ne choisissez pas un seed à partir du maximum d'une seule horloge sauf si ce
  même seed satisfait tous les domaines requis.
* N'utilisez pas ``SWEEP_SKIP_SYNTH=1`` après un changement de RTL, de cœur
  généré, d'horloge ou de contraintes sauf si la netlist correspondante a été
  volontairement régénérée.
* Gardez ``seeds_per_job`` faible lorsque certains seeds présentent de longues
  durées extrêmes. Un grand groupe série peut transformer un seed pathologique
  en retard de plusieurs heures.
* ``max_parallel`` est une limite de concurrence des runners GitHub, pas le
  nombre de processus nextpnr à l'intérieur d'un job de routage. Chaque job
  route intentionnellement un seed à la fois.
* Des valeurs locales élevées de ``SWEEP_JOBS`` peuvent épuiser la mémoire avant
  que l'utilisation CPU paraisse saturée.
* Ne conservez les bitstreams que lorsque cela est utile. Les journaux de timing
  et CSV sont bien plus petits et suffisent pour la plupart des explorations.
* Testez sur matériel le candidat de production choisi. La fermeture du timing
  statique est une preuve nécessaire, mais la qualification au niveau de la
  carte reste indispensable.
* Conservez les artefacts finaux du sweep lorsqu'un résultat devient un point de
  contrôle du projet ; ils contiennent les hashes, la configuration, les
  versions d'outils et les preuves par seed nécessaires pour reproduire ou
  auditer le résultat plus tard.

Fichiers associés
-----------------

.. code-block:: text

   .github/workflows/ulx4m-ld-seed-sweep.yml
   scripts/sweep-ecp5.sh
   scripts/sweep-ecp5-common.sh
   scripts/sweep-ulx3s-85f.sh
   scripts/sweep-ulx3s-12f.sh
   scripts/sweep-ulx4m-ld.sh
   scripts/watch-ecp5-sweep-results.sh
   scripts/summarize-ecp5-sweep.py

Voir aussi :doc:`scripts` et :doc:`board-profiles`.

``WHOLE_SEED_TIMEOUT`` ou un autre état de timeout
   Le watchdog a arrêté un routage qui a dépassé le temps autorisé. Ce n'est pas une mesure de timing et ce résultat ne doit pas être classé avec les routages terminés.

Références externes
-------------------

* `RISC-V GCC XPACK <https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases>`_

* `nextpnr-ecp5 <https://github.com/YosysHQ/nextpnr>`_
