.. _hazard3-doom-glossary:

Glossaire
=========

Ce glossaire explique les termes utilisés dans Hazard3-Doom et ses exercices.
Les noms techniques et les identifiants restent identiques à la version anglaise
pour permettre des références stables. Les définitions traduites sont disponibles
pour les principaux termes; les autres définitions sont signalées en anglais.
Toutes les entrées de la version anglaise sont présentes. Utilisez la recherche
ou la fonction de recherche de votre navigateur. Les fonctionnalités facultatives
ou expérimentales ne sont pas nécessairement activées dans chaque configuration.
Consultez le profil de carte, la révision du code et le guide correspondant.

Documentation associée :

* :doc:`architecture/hazard3/index`
* :doc:`architecture/system`
* :doc:`architecture/memory-map`
* :doc:`reference/index`
* :doc:`user-guide/index`
* :doc:`getting-started/index`
* :doc:`walkthroughs/renode` - Simulation fonctionnelle et tests de régression.

Termes
------

.. glossary::

   .bat / .cmd
      Définition en anglais : Windows command-script extensions. These scripts normally run under
      cmd.exe; PowerShell and Bash scripts use different syntax.

   .bin
      Définition en anglais : Binary file. Contains bytes rather than human-readable source code. Its
      meaning depends on the producer: it may be raw firmware, a flash dump, or
      a signed image. The extension alone does not identify its format or load
      address.

   .bit
      Définition en anglais : FPGA bitstream file. Contains configuration information for the FPGA, not
      ordinary RISC-V machine instructions. Use an image built for the exact
      FPGA and board profile.

   .bss
      Définition en anglais : A program section containing zero-initialized or initially uninitialized
      static storage. Startup code normally clears it; a raw firmware file need
      not contain every zero byte.

   .c
      Définition en anglais : C source file. Contains functions, data, and other C language
      declarations that a compiler translates into target machine code.

   .cfg
      Définition en anglais : Configuration file. For example, an OpenOCD configuration identifies a
      debug adapter and target and sets up the JTAG connection.

   .data
      Définition en anglais : An executable section containing initialized writable data. Startup code
      may copy its initial contents from the load location into working RAM.

   .elf
      Définition en anglais : Executable and Linkable Format file. May contain executable sections,
      addresses, symbols, and debugging information. See :term:`ELF`.

   .exe
      Définition en anglais : A Windows executable filename extension. A native Windows executable is
      intended for the host rather than the Hazard3 RV32 target.

   .gitmodules
      Définition en anglais : A Git configuration file recording submodule paths and repository URLs,
      and sometimes optional branch settings. The actual pinned commit is
      stored separately as a gitlink.

   .h
      Définition en anglais : C or C++ header file, usually containing declarations, constants, type
      definitions, and macros shared by source files.

   .h3img
      Définition en anglais : Filename extension for a Hazard3-Doom loadable application image. See
      :term:`H3IMG`.

   .hex
      Définition en anglais : A file often containing hexadecimal data, such as Intel HEX records.
      Check the expected format before loading it; an ASCII hex dump is not
      necessarily an Intel HEX file.

   .json
      Définition en anglais : JSON data file. Used for structured information such as tool reports or
      metadata. See :term:`JSON`.

   .ld
      Définition en anglais : Common extension for a linker script, which describes the placement of
      program sections in memory.

   .lpf
      Définition en anglais : Lattice Preference File. Describes physical pin assignments and other
      constraints for a Lattice FPGA design. See :term:`LPF`.

   .map
      Définition en anglais : Linker map file. Lists output sections, symbol addresses, and memory
      usage; useful for locating code and checking that firmware fits.

   .md
      Définition en anglais : Markdown documentation file. See :term:`Markdown`.

   .NET
      Plateforme Microsoft de développement en code managé. Renode utilise
      son runtime sur l’hôte ; le code RISC-V invité ne s’exécute pas sous
      .NET.

   .o
      Définition en anglais : Object file. Contains compiled or assembled code and data before the
      final link step.

   .ps1
      Définition en anglais : PowerShell script file. Run it with PowerShell, not Bash.

   .py
      Définition en anglais : Python source or script file. Run it with an appropriate Python
      interpreter.

   .repl
      Fichier de description de plateforme Renode : CPU, plages mémoire,
      périphériques et connexions.

   .resc
      Script Renode contenant des commandes du Moniteur, par exemple pour
      créer une machine et charger sa description et son firmware.

   .robot
      Source de suite Robot Framework. Renode utilise des assertions à mots-
      clés pour vérifier registres, mémoire et périphériques virtuels.

   .rodata
      Définition en anglais : Read-only data section of a compiled program, commonly holding constants
      and string literals.

   .rst
      Définition en anglais : reStructuredText documentation file, used by Sphinx to generate the
      project documentation.

   .S / .s
      Définition en anglais : Assembly source file. With GCC, uppercase .S normally receives C
      preprocessing before assembly; lowercase .s normally does not.

   .sh
      Définition en anglais : Shell script file. Project Bash scripts normally run under Linux or
      Ubuntu in WSL, not directly in PowerShell.

   .svf
      Définition en anglais : Serial Vector Format file. Describes JTAG operations that a compatible
      programming tool can execute.

   .text
      Définition en anglais : An executable's conventional code section, typically containing machine
      instructions.

   .v
      Définition en anglais : Verilog source file describing digital hardware.

   .vcd
      Définition en anglais : Value Change Dump file. Records simulated signal changes over time for
      inspection in a waveform viewer.

   .vh
      Définition en anglais : Verilog header or include file, often defining shared constants and
      macros.

   .vhd / .vhdl
      Définition en anglais : VHDL hardware description source file.

   .wad
      Définition en anglais : Doom resource archive. See :term:`WAD`, :term:`IWAD` and :term:`PWAD`.

   .yml / .yaml
      Définition en anglais : YAML configuration file. GitHub Actions workflow definitions use this
      format.

   0b
      Définition en anglais : Prefix commonly used for binary numbers in languages and tools that
      support it. For example, 0b1010 represents decimal 10.

   0x
      Définition en anglais : Prefix for hexadecimal numbers. For example, 0x100 equals decimal 256.
      Memory addresses and register values are frequently written in this
      notation.

   8-bit / 16-bit / 32-bit / 64-bit
      Définition en anglais : The number of bits in a quantity, register, address, data transfer, or
      other object. These widths are independent; a 32-bit CPU can access an
      8-bit peripheral or memory over a wider physical bus.

   8N1
      Définition en anglais : A UART frame setting of eight data bits, no parity, and one stop bit. It
      is not a baud rate.

   A extension
      Définition en anglais : The RISC-V standard atomic instruction extension. The full A extension
      and its component subsets should not be assumed to be enabled on every
      Hazard3 build.

   ABI
      Définition en anglais : Application Binary Interface. Rules governing how compiled code works
      together, including register use, argument passing, data layout, and
      stack alignment. Hazard3 firmware must use an ABI compatible with its
      RV32 target.

   ACK
      Définition en anglais : Acknowledgement. A protocol response indicating receipt or acceptance.
      For I2C, the receiver signals acknowledgement by pulling SDA low during
      the ninth clock pulse.

   Active high / active low
      Définition en anglais : A signal whose asserted state is high or low, respectively. A signal
      named reset_n is commonly active low, but the schematic or RTL defines
      its actual behavior.

   Address
      Définition en anglais : A number identifying a location in a processor's memory or peripheral
      address space. A hexadecimal address is not necessarily a physical chip
      pin or file offset.

   Address bus
      Définition en anglais : Signals that identify the memory location or peripheral register being
      accessed.

   Address decoding
      Définition en anglais : Hardware logic that selects a memory or peripheral according to the CPU
      address.

   Address space
      Définition en anglais : The range of addresses a processor or bus interface can represent. Only
      some addresses may correspond to implemented memory or devices.

   AES
      Advanced Encryption Standard, chiffrement symétrique par blocs de 128 bits. Les exercices wolfBoot utilisent notamment AES-128 ou AES-256 en mode compteur (CTR).

      **Définition originale (anglais) :**

      Advanced Encryption Standard. A symmetric block cipher. Its presence in a
      cryptographic library does not imply that every wolfBoot configuration
      uses it.

   AES-128
      Chiffrement AES avec une clé symétrique de 128 bits (16 octets). Le fichier de clé wolfBoot AES-CTR contient aussi un IV de 16 octets.

   AES-256
      Chiffrement AES avec une clé symétrique de 256 bits (32 octets). Le fichier de clé wolfBoot AES-CTR contient aussi un IV de 16 octets.

   AES-CTR
      AES en mode compteur. Le flot dérivé d’AES et du compteur chiffre les données, sans authentifier à lui seul le texte chiffré.

   AHB
      Définition en anglais : Advanced High-performance Bus, part of Arm's AMBA family of bus
      specifications. Hazard3 uses an AHB-family interface to access system
      memory and peripherals.

   AHB address phase
      Définition en anglais : The part of an AHB transaction carrying the address and control
      information. It may overlap the data phase of a different transaction.

   AHB data phase
      Définition en anglais : The part of an AHB transaction in which read or write data is transferred
      and the response is completed according to the bus protocol.

   AHB-Lite
      Définition en anglais : A simplified AHB protocol for single-master bus segments. It supports
      pipelined address and data phases and is used in Hazard3 integrations.

   AHB-to-APB bridge
      Définition en anglais : Logic translating transactions on an AHB bus into APB transactions for
      simpler peripheral registers.

   Alias
      Définition en anglais : An alternative name or mapping. A shell alias names a command; a memory
      alias exposes the same underlying resource at different addresses.

   ALU
      Définition en anglais : Arithmetic Logic Unit. CPU hardware that performs operations such as
      addition, subtraction, bitwise logic, and comparisons.

   AMBA
      Définition en anglais : Advanced Microcontroller Bus Architecture. A family of hardware
      interconnect specifications that includes AHB and APB. An open RISC-V
      processor can use these bus protocols without using an Arm CPU.

   Anti-rollback
      Définition en anglais : A security policy preventing installation or execution of firmware
      versions older than an allowed minimum. A signed older image may still be
      authentic, so version enforcement is separate from signature
      verification.

   APB
      Définition en anglais : Advanced Peripheral Bus. A simple AMBA bus suited to low-complexity
      control and status registers such as GPIO and timers.

   APB setup / access phase
      Définition en anglais : APB transfers use a setup phase followed by an access phase. The selected
      peripheral may extend the transfer when supported by the interface.

   API
      Définition en anglais : Application Programming Interface. A defined way for software components
      to communicate. Examples include DoomGeneric platform functions, Python
      libraries, and browser USB APIs.

   Application Binary Interface
      Définition en anglais : See :term:`ABI`.

   Application Programming Interface
      Définition en anglais : See :term:`API`.

   Architecture
      Définition en anglais : The organization of a system. In CPU discussions it may refer to the
      instruction set; in system discussions it may refer to how CPU, memory,
      buses, and peripherals connect.

   Archive
      Définition en anglais : A file that groups other files together, often compressed. ZIP archives
      are used to distribute project files and build outputs.

   Argument
      Définition en anglais : A value passed to a function or a command. On a command line, arguments
      include filenames, values, and options.

   Arithmetic Logic Unit
      Définition en anglais : See :term:`ALU`.

   Arithmetic shift
      Définition en anglais : A bit shift that, for a signed right shift, preserves the sign by filling
      with the original sign bit. Compare with a logical shift.

   ASCII
      Définition en anglais : American Standard Code for Information Interchange. A 7-bit character
      encoding covering English letters, digits, punctuation, and control
      characters. ASCII text is also valid UTF-8.

   ASIC
      Définition en anglais : Application-Specific Integrated Circuit. A chip fabricated for a
      particular hardware design, unlike an FPGA that can be reconfigured after
      manufacture.

   Assembler
      Définition en anglais : A tool that converts assembly language into machine instructions and
      object files.

   Assembly language
      Définition en anglais : Textual representation of processor instructions, often using mnemonics
      such as add or lw. RISC-V assembly describes CPU operations, not FPGA
      logic.

   Assertion
      Définition en anglais : A condition checked by software or a hardware simulator. A failed
      assertion indicates a violated assumption or expected property.

   Asynchronous
      Définition en anglais : Not governed by the same clock or not waiting for a shared operation to
      complete. UART communication and signals crossing unrelated FPGA clock
      domains are common examples.

   Atomic operation
      Définition en anglais : An operation that appears indivisible to relevant observers. RISC-V
      atomic instructions and platform-specific synchronization support depend
      on the selected configuration.

   Authentication
      Définition en anglais : Establishing identity or origin relative to a trusted reference.
      Secure-boot signature checks authenticate firmware relative to the
      configured signing key and policy.

   Authenticity
      Assurance qu'une donnée provient de l'entité identifiée. Une signature valide est liée à la clé de vérification; la confiance dans cette clé doit être établie indépendamment.

      **Définition originale (anglais) :**

      The property that information originates from an authorized or expected
      source. It is distinct from confidentiality and accidental-error
      detection.

   Automatic glossary linking
      Ajout de liens aux termes admissibles lors de la génération de la documentation. Hazard3-Doom lie par défaut la première occurrence admissible par page.

   Backpressure
      Définition en anglais : A mechanism by which a receiver tells a sender to slow down or wait until
      it can accept more data.

   Bandwidth
      Définition en anglais : The amount of data an interface can transfer per unit time under
      specified conditions. Theoretical bandwidth and measured effective
      throughput can differ.

   Bank
      Définition en anglais : A separately organized part of a memory or I/O resource. SDRAM banks and
      FPGA I/O voltage banks are different concepts.

   Bare metal
      Définition en anglais : Software running directly on a processor without a general-purpose
      operating system. The project's monitor and many example programs run
      this way.

   Base address
      Définition en anglais : The starting address of a memory or peripheral region. Add a documented
      register offset to its peripheral base to obtain the register address.

   Bash
      Interpréteur de commandes et langage de scripts utilisé sous Linux et WSL. Les commandes PowerShell ou cmd.exe ne sont pas interchangeables avec Bash.

      **Définition originale (anglais) :**

      Bourne Again SHell. A command interpreter used by the project's Linux and
      WSL build scripts.

   Batch file
      Définition en anglais : A Windows command script, commonly ending in .bat or .cmd, interpreted by
      cmd.exe.

   Baud rate
      Définition en anglais : Number of signaling symbols per second. For conventional binary UART
      signaling, it equals the raw bit rate; start and stop bits reduce useful
      data throughput.

   Benchmark
      Définition en anglais : A program or procedure used to measure performance under defined
      conditions. CoreMark is a CPU benchmark; its score is not the same as
      Doom frame rate.

   BGA
      Définition en anglais : See :term:`QFN / BGA / CABGA`.

   Big endian
      Définition en anglais : Byte order in which the most significant byte of a multi-byte value
      occupies the lowest address. Compare with :term:`Little endian`.

   Binary
      Définition en anglais : Base-2 representation using digits 0 and 1, or a file containing
      machine-oriented bytes. Context determines the meaning.

   Binary digit
      Définition en anglais : See :term:`Bit`.

   Bit
      Définition en anglais : Binary digit, either 0 or 1. The smallest conventional unit of digital
      information.

   Bit field
      Définition en anglais : A group of bits within a larger value, such as the enable or status field
      in a peripheral register.

   Bit mask
      Définition en anglais : A value used with bitwise operations to select, set, clear, or test
      particular bits.

   Bit-banging
      Définition en anglais : Implementing a communication protocol by directly controlling and
      sampling pins in software or simple logic rather than using a dedicated
      controller.

   Bitstream
      Fichier de configuration du FPGA produit par les outils d'implémentation. Il configure le matériel et doit correspondre au composant et à la carte.

      **Définition originale (anglais) :**

      Configuration data that tells an FPGA how to connect and configure its
      internal hardware resources. It creates the hardware on which the RISC-V
      firmware runs.

   Bitwise operation
      Définition en anglais : An operation performed independently on individual bits, such as AND, OR,
      XOR, NOT, or masking. Common when controlling peripheral registers.

   Blanking interval
      Définition en anglais : The part of a video line or frame outside the active visible pixels. It
      is still part of the display timing and contributes to the required pixel
      clock.

   Blinky
      Définition en anglais : A small test program or hardware design that changes LEDs in a
      recognizable pattern. It provides a simple way to confirm programming,
      clocking, execution, and GPIO behavior.

   Blinky example
      Définition en anglais : See :term:`Blinky`.

   Block RAM
      Définition en anglais : Dedicated on-chip FPGA memory blocks. Also called embedded block RAM or
      EBR on Lattice ECP5 devices. Useful for boot code, buffers, and small
      memories.

   BOM
      Définition en anglais : Bill of Materials. A list of components needed to assemble hardware. In
      text-encoding discussions, BOM instead means Byte Order Mark; do not
      confuse the two.

   BOM (byte order mark)
      Définition en anglais : A byte sequence at the start of some Unicode text files identifying
      encoding or byte order. Source and documentation should preserve their
      intended encoding.

   Boolean
      Définition en anglais : A value or expression representing true or false. Digital hardware often
      represents these states with 1 and 0.

   Boot
      Définition en anglais : Starting a system and preparing it to execute software. In an FPGA
      system, hardware configuration and CPU firmware startup are distinct
      steps.

   Boot authorization
      Décision propre à l’appareil autorisant l’exécution selon les ancres de confiance, la version, les permissions et la politique de sécurité. Ghidra ne détermine pas ce résultat.

   Boot chain
      Définition en anglais : The sequence of components that start a system, potentially including
      FPGA configuration, initial CPU code, a bootloader, and an application.

   Boot flag
      Définition en anglais : Stored or runtime metadata indicating a boot or update state. Its precise
      encoding is defined by the bootloader rather than a universal convention.

   Boot monitor
      Définition en anglais : A small resident firmware program that provides commands for diagnostics,
      application upload, memory access, and launching software. It is not
      automatically a cryptographically secure bootloader.

   Boot partition
      Définition en anglais : A region of persistent storage used to hold bootable firmware or related
      metadata. Its meaning and layout depend on the bootloader.

   Boot ROM
      Définition en anglais : Memory containing startup code that executes after reset. In an FPGA it
      may be initialized block RAM rather than physically immutable ROM.

   Boot verification
      Définition en anglais : The bootloader's process of checking an image against its configured
      integrity, authenticity, version, and other requirements before
      execution.

   Bootloader
      Définition en anglais : A program that prepares and starts another program or operating
      environment. The term can also refer to FPGA configuration loaders;
      identify which device and image are involved.

   Boundary scan
      Définition en anglais : A JTAG technique for testing or controlling device pins and internal test
      paths. JTAG can also transport CPU debug requests, which is a different
      function.

   Bounds check
      Définition en anglais : A check that an offset, length, or array index lies within allowed
      limits. Firmware parsers must validate lengths before reading or
      allocating data.

   BRAM
      Définition en anglais : Block Random Access Memory. See :term:`Block RAM`.

   Branch
      Définition en anglais : In CPU code, a change in instruction flow. In Git, a movable reference to
      a line of development. The meanings are unrelated.

   Branch prediction
      Définition en anglais : Hardware that guesses whether a branch will be taken or where it will go
      to reduce pipeline delays. Exact Hazard3 features depend on its
      configuration.

   Breadboard
      Définition en anglais : A reusable board for making temporary electrical connections without
      soldering.

   Breakpoint
      Définition en anglais : A debugger stop condition associated with an instruction or location.
      Hardware breakpoints use debug resources; software breakpoints generally
      replace an instruction temporarily.

   Bring-up
      Définition en anglais : The first staged process of making new hardware or firmware work,
      starting with basic checks such as power, reset, LEDs, clocks, and serial
      output.

   BSP
      Définition en anglais : Board Support Package. Board-specific startup code, drivers,
      configuration, and interfaces that allow software to run on a particular
      hardware platform.

   Buffer
      Définition en anglais : Temporary storage used to hold data during processing or transfer.
      Examples include UART receive buffers and video line buffers.

   Buffer overflow
      Définition en anglais : Writing beyond the allocated bounds of a buffer. It can corrupt memory,
      cause crashes, or introduce security vulnerabilities.

   Build
      Définition en anglais : Converting source files into usable artifacts. FPGA builds create
      hardware configuration; software builds create code that runs on the
      configured processor.

   Build artifact
      Définition en anglais : An output generated by a build, such as a bitstream, ELF file, binary,
      timing report, or Ghidra extension ZIP.

   Build directory
      Définition en anglais : A directory containing generated outputs and intermediate files, normally
      separate from source files.

   Build flag
      Définition en anglais : An option or variable changing a build's behavior, such as a compiler ISA
      selection or preprocessor definition.

   Build system
      Définition en anglais : Tools and configuration that describe dependencies and execute
      compilation or other build steps. Examples include Make, CMake with
      Ninja, and Gradle.

   Burst transfer
      Définition en anglais : A sequence of data transfers grouped into one operation or transaction,
      often improving memory-interface efficiency.

   Bus
      Définition en anglais : A shared or coordinated interface that carries addresses, data, or
      control signals between hardware components.

   Bus arbitration
      Définition en anglais : Selection of which requester may use a shared bus or memory resource at a
      particular time.

   Bus error
      Définition en anglais : An unsuccessful bus transaction, often caused by an unsupported address
      or access. Whether it becomes a CPU exception depends on the integration.

   Bus master
      Définition en anglais : A component initiating transactions on a hardware bus. A CPU or DMA
      controller may be a master; terminology and capabilities depend on the
      bus specification.

   Bus slave
      Définition en anglais : Traditional term for a bus component responding to requests, also called
      a subordinate or target in newer terminology.

   Bus width
      Définition en anglais : The number of data bits transferred in parallel on a particular bus.
      Address width and data width can be different.

   Byte
      Définition en anglais : Eight bits in the project's computing environment. A byte can hold a
      value from 0 to 255 when interpreted as unsigned.

   C
      Définition en anglais : A compiled programming language used for the monitor, DoomGeneric,
      wolfBoot, and embedded examples.

   C extension
      Définition en anglais : The RISC-V standard compressed instruction extension for shorter
      instruction encodings. Support affects binary compatibility and
      instruction alignment.

   C#
      Langage de programmation managé utilisé par Renode et le modèle GPIO du
      projet. Il s’exécute sur l’hôte, pas sur le CPU RISC-V invité.

   C++
      Définition en anglais : A compiled programming language extending C-style syntax with additional
      language features. It is used in some host tools and development
      software.

   CABGA381
      Définition en anglais : A 381-ball ChipArray Ball Grid Array package designation used for
      relevant ECP5 devices. The FPGA implementation must match the fitted
      part.

   Cache
      Définition en anglais : Fast storage holding copies of recently or frequently accessed
      instructions or data. Do not assume the project has a cache simply
      because it uses a CPU or external memory.

   Call stack
      Définition en anglais : Memory holding information needed for active function calls, including
      saved registers, local variables, or return addresses depending on the
      ABI and compiler.

   Carrier board
      Définition en anglais : A board providing connectors, power, or peripherals for a compute module.
      The ULX4M can be used in a carrier-board ecosystem; verify compatibility
      for a specific carrier.

   Carry chain
      Définition en anglais : Dedicated FPGA hardware for efficiently propagating arithmetic carry
      information, often used for adders and counters.

   CBOR
      Définition en anglais : Concise Binary Object Representation. A structured binary data format
      used by some security protocols and software libraries.

   CDC
      Définition en anglais : Clock Domain Crossing. Transfer of signals between clock domains. Special
      synchronization or buffering is needed to avoid metastability and data
      corruption.

   Central Processing Unit
      Définition en anglais : See :term:`CPU`.

   CH340
      Définition en anglais : A family of WCH USB-to-serial interface chips. It may provide a separate
      UART connection on supported board or adapter configurations.

   ChaCha20
      Chiffrement symétrique par flot. Le fichier de clé de test wolfBoot contient la clé de 32 octets suivie du nonce de 12 octets; le chiffrement seul n'authentifie pas les données.

      **Définition originale (anglais) :**

      A symmetric stream cipher used in some cryptographic configurations,
      including supported wolfBoot encryption modes. Exact image handling
      depends on the build configuration.

   Checksum
      Définition en anglais : A value computed over data to detect changes or errors. A simple checksum
      does not establish authenticity or protect against deliberate
      modification.

   Chip
      Définition en anglais : A physical integrated circuit. The FPGA, external SDRAM, and ESP32 are
      separate chips on relevant boards.

   Chip select
      Définition en anglais : A signal used to select a particular device on a shared interface. SPI
      devices commonly use an active-low chip select.

   CI
      Définition en anglais : Continuous Integration. Automated builds, tests, or checks run when
      source changes. GitHub Actions provides the project's CI infrastructure.

   Cipher
      Définition en anglais : A mathematical algorithm that transforms plaintext into ciphertext and
      back using a key.

   Ciphertext
      Données chiffrées, non interprétables directement comme firmware exécutable. Une image wolfBoot entièrement chiffrée ne possède pas d'en-tête WOLF reconnaissable.

      **Définition originale (anglais) :**

      Encrypted data. It is not generally valid executable machine code until
      decrypted using the appropriate algorithm, key, and parameters.

   Ciphertext provenance
      Informations identifiant l’entrée chiffrée originale. Le chargeur Ghidra wolfBoot distingue son chemin et ses empreintes des octets en clair mappés.

   Classical cryptography
      Définition en anglais : In post-quantum discussions, cryptography not designed specifically to
      resist large-scale quantum attacks. Conventional public-key algorithms
      are vulnerable to sufficiently capable quantum computers; symmetric
      algorithms have different considerations.

   CLI
      Définition en anglais : Command-Line Interface. A way of operating an application by entering
      text commands rather than using graphical controls.

   Clock
      Définition en anglais : A periodic signal that coordinates synchronous digital logic. CPU,
      memory, and video logic may operate from different clocks.

   Clock divider
      Définition en anglais : Logic deriving a lower-frequency clock or enable from a higher-frequency
      source. The resulting clocking arrangement must be represented correctly
      in timing constraints.

   Clock domain
      Définition en anglais : A collection of logic driven by a particular clock or related clocking
      arrangement. Transfers across unrelated domains require CDC handling.

   Clock Domain Crossing
      Définition en anglais : See :term:`CDC`.

   Clock enable
      Définition en anglais : A control that determines whether a synchronous register updates on a
      clock edge. It is often preferable to creating a new gated clock in
      ordinary FPGA logic.

   Clock frequency
      Définition en anglais : The number of clock cycles per second. A 40 MHz clock has 40 million
      cycles per second; instruction throughput also depends on stalls and CPI.

   Clock generator
      Définition en anglais : Circuitry producing clock signals, for example an oscillator or a PLL.

   Clock period
      Définition en anglais : The duration of one clock cycle. A 40 MHz clock has a period of 25 ns.

   Clock skew
      Définition en anglais : A difference in arrival time of the same clock at different circuit
      elements.

   Clock tree
      Définition en anglais : The network distributing a clock to synchronous logic. Dedicated FPGA
      clock resources help control delay and skew.

   Clone
      Définition en anglais : Create a local Git repository from another repository. A recursive clone
      can also initialize submodules.

   CMake
      Générateur de systèmes de compilation. Il configure les builds pour Ninja ou Visual Studio, selon les outils et la plateforme sélectionnés.

      **Définition originale (anglais) :**

      A cross-platform build configuration and generation tool. It can generate
      Ninja build files or Visual Studio projects; it is not itself a C
      compiler.

   CMake generator
      Définition en anglais : The CMake component selecting the native build system and generating its
      build files. Examples include Ninja and Visual Studio generators.

   CMakeLists.txt
      Définition en anglais : The main CMake project configuration filename. It declares source files,
      build targets, options, and dependencies.

   CMD / cmd.exe
      Définition en anglais : The traditional Windows command interpreter, distinct from PowerShell and
      Bash.

   CMD0
      Définition en anglais : See :term:`SD command`.

   Cold boot
      Définition en anglais : Starting from a powered-off state. In Hazard3-Doom this can involve
      loading FPGA configuration from flash and then loading an application
      from micro-SD, when configured to do so.

   COM port
      Définition en anglais : Windows name for a serial interface, such as COM3. USB-to-UART bridges
      commonly appear as COM ports.

   Combinational logic
      Définition en anglais : Logic whose output depends on current inputs rather than stored state.
      Logic gates and multiplexers are examples.

   Command line
      Définition en anglais : Text input consisting of a command and any arguments or options passed to
      it.

   Command prompt
      Définition en anglais : The text indicating a shell or console is ready to accept input. Prompt
      characters such as $ or PS are usually not part of the command to copy.

   Commit
      Définition en anglais : A recorded Git snapshot with metadata, a message, and parent history. A
      commit is identified by a hash, often displayed as an abbreviated SHA.

   Compatibility
      Définition en anglais : Whether components can work together under defined hardware, software, or
      protocol requirements. Matching connector shape alone does not establish
      compatibility.

   Compiler
      Définition en anglais : A program that translates source code into machine code or another
      intermediate representation. RISC-V GCC targets Hazard3 firmware; MSVC
      targets native Windows software in the relevant host examples.

   Compiler optimization
      Définition en anglais : Transformations a compiler makes to improve speed, code size, or other
      properties while preserving required program behavior. Debugging and
      timing measurements may differ with optimization settings.

   Compressed instruction
      Définition en anglais : A RISC-V instruction encoded in 16 bits rather than the usual 32-bit base
      instruction length, when the corresponding extension is implemented.

   Confidentiality
      Définition en anglais : Keeping information inaccessible to unauthorized parties. Encryption can
      support confidentiality; a digital signature alone does not conceal
      firmware.

   Configuration
      Définition en anglais : Settings selecting a hardware design, firmware features, or tool
      behavior. It can also mean the process of loading a bitstream into an
      FPGA.

   Configuration flash
      Définition en anglais : Nonvolatile memory holding an FPGA configuration image for startup after
      power is applied. It is distinct from volatile FPGA configuration SRAM.

   Configuration SRAM
      Définition en anglais : Volatile memory inside an SRAM-based FPGA holding its hardware
      configuration. It is distinct from RAM used for program data and loses
      configuration when power is removed.

   Connector
      Définition en anglais : A physical interface allowing electrical connections between components
      or boards. Pin functions and voltages must match the intended connection.

   Console
      Définition en anglais : An interface for commands and textual output. In this project it often
      means the monitor's UART console or its browser-based interface.

   Constant
      Définition en anglais : A value intended not to change in a particular program or hardware
      description. Its representation depends on the language and compilation
      rules.

   Constraint
      Définition en anglais : A requirement or assignment supplied to FPGA design tools, such as target
      clock frequency, pin location, or I/O voltage standard.

   Control and Status Register
      Définition en anglais : See :term:`CSR`.

   Control hazard
      Définition en anglais : A CPU pipeline hazard caused by uncertainty about the next instruction
      address, such as when processing a branch or jump.

   Conventional cryptography
      Définition en anglais : Established cryptographic techniques such as RSA and elliptic-curve
      signatures, contrasted in this context with post-quantum algorithms. The
      term does not imply that all conventional algorithms are obsolete.

   Core
      Définition en anglais : A CPU implementation or reusable hardware block. Hazard3 is a processor
      core; an FPGA can contain many additional logic cores.

   CoreMark
      Définition en anglais : An embedded CPU benchmark from EEMBC. Results depend on compiler
      settings, clock frequency, memory system, and benchmark validation.

   COSE
      Définition en anglais : CBOR Object Signing and Encryption. A family of specifications for
      cryptographic structures represented with CBOR.

   Counter
      Définition en anglais : Hardware or software that increments or otherwise tracks events, elapsed
      cycles, or another quantity.

   CPHA
      Définition en anglais : Clock phase, the SPI mode setting selecting the sampling edge relative to
      clock polarity.

   CPI
      Définition en anglais : Cycles Per Instruction. Average CPU clock cycles required per completed
      instruction. CPI varies with the instruction mix, branches, and memory
      delays.

   CPOL
      Définition en anglais : Clock polarity, the idle clock level in SPI mode configuration.

   CPU
      Définition en anglais : Central Processing Unit. Executes machine instructions, performs
      calculations, and communicates with memory and peripherals. Hazard3 is
      the CPU in the main project.

   CPU clock
      Définition en anglais : The clock driving the processor's synchronous logic. CPU frequency may
      differ from memory, video, or peripheral clock frequencies.

   CPU core
      Définition en anglais : See :term:`Core`.

   CPU probe
      Petit firmware autonome qui teste certaines instructions CPU et
      certains accès mémoire puis écrit en RAM des mots de diagnostic et de
      réussite ou d’échec.

   CPU utilization
      Définition en anglais : The fraction of available processor time spent performing a specified
      class of work, according to a measurement method. It differs from FPGA
      resource utilization.

   CRC
      Définition en anglais : Cyclic Redundancy Check. An error-detection calculation useful for
      detecting accidental changes during storage or transfer. It is not a
      digital signature.

   Critical path
      Définition en anglais : The timing path that most limits a circuit's ability to meet a timing
      requirement, commonly a clock frequency target.

   CRLF
      Définition en anglais : Carriage Return plus Line Feed, a common Windows text line ending.
      Compare with :term:`LF`. Preserve existing line endings when editing
      repository files.

   Cross-compiler
      Définition en anglais : A compiler that runs on one platform and generates code for another. A
      compiler running on an x86-64 host can generate RV32 firmware for
      Hazard3.

   Cross-platform
      Définition en anglais : Able to operate on more than one operating system or host environment.
      This does not mean every build or programming operation uses identical
      commands.

   CRT / C runtime
      Définition en anglais : Startup and supporting code required by a C program before and around
      main. Bare-metal firmware may provide its own startup and runtime
      services.

   Cryptographic digest
      Définition en anglais : The output of a cryptographic hash function. A wolfBoot image digest is
      calculated over the bytes specified by its image format and algorithm,
      not necessarily the entire file.

   Cryptographic field highlighting
      Couleurs persistantes de Listing indiquant les plages et champs vérifiés à l’importation. Ce n’est pas une vérification en direct de la mémoire modifiée.

   Cryptography
      Définition en anglais : Mathematical techniques for protecting information, including encryption,
      hashing, digital signatures, and authentication.

   CS
      Définition en anglais : Chip select in SPI and other hardware interface discussions. See
      :term:`Chip select`.

   CSR
      Control and Status Register, registre de contrôle et d'état RISC-V. Les CSR se lisent et s'écrivent avec des instructions dédiées selon les droits et la configuration.

      **Définition originale (anglais) :**

      Control and Status Register in RISC-V CPU terminology. CSRs control or
      report processor state; they are accessed with special instructions and
      are distinct from ordinary memory-mapped peripheral registers.

   CSR access instructions
      Définition en anglais : RISC-V instructions for reading or writing control and status registers,
      as defined by the relevant ISA extension and privilege rules.

   CTest
      Définition en anglais : CMake's testing tool. Runs configured tests and reports their results,
      for example host-side tests of embedded software.

   CTR mode
      Définition en anglais : Counter mode, a way of using a block cipher to generate a keystream. Its
      security requires correct key and counter/nonce management; encryption
      alone does not authenticate firmware.

   CTS
      Définition en anglais : See :term:`CTS / RTS`.

   CTS / RTS
      Définition en anglais : Clear To Send and Request To Send, signals commonly used for hardware
      serial flow control. Their use depends on hardware wiring and software
      configuration.

   Cycle-accurate simulation
      Simulation reproduisant le comportement pertinent à chaque cycle
      d’horloge de la cible. Le modèle Renode initial est fonctionnel, pas
      précis au cycle près.

   Data bus
      Définition en anglais : Signals carrying data between components. Its physical width need not
      match the CPU register width.

   Data hazard
      Définition en anglais : A pipeline hazard caused by one instruction requiring a value another
      instruction has not yet made available.

   Data width
      Définition en anglais : The number of bits carried or stored in a particular interface, register,
      or memory element per operation.

   Datasheet
      Définition en anglais : A manufacturer document describing device characteristics, electrical
      limits, package details, and operating conditions.

   DDR
      Définition en anglais : Double Data Rate. Transfers data on both edges of a clock. DDR SDRAM
      differs from older single-data-rate SDR SDRAM.

   DDR3
      Définition en anglais : Third-generation DDR SDRAM. Used for external memory on the ULX4M-LD
      board path through LiteDRAM.

   Deadlock
      Définition en anglais : A condition in which components cannot make progress because each waits
      for another condition that cannot occur.

   Debug adapter
      Définition en anglais : Hardware connecting a host debugger or programming tool to target signals
      such as JTAG.

   Debug module
      Définition en anglais : RISC-V hardware supporting external debug operations, such as halting a
      hart, inspecting registers, and accessing memory when supported.

   Debug Transport Module (DTM)
      Définition en anglais : Hardware providing access to a RISC-V debug module through a transport
      such as JTAG.

   Debugger
      Définition en anglais : A tool that inspects or controls program execution. GDB can halt Hazard3,
      inspect registers and memory, and step through code using OpenOCD.

   Debugging
      Définition en anglais : See :term:`Debugger`.

   Decimal
      Définition en anglais : Base-10 number notation using digits 0 through 9. Human-readable clock
      and capacity values are often expressed in decimal.

   Decode
      Définition en anglais : Interpret instruction bits, protocol fields, or other encoded data to
      determine their meaning. CPU instruction decode is a pipeline stage or
      function.

   Decompiler
      Définition en anglais : A tool that reconstructs higher-level, C-like pseudocode from machine
      instructions. Ghidra's decompiler does not recover the original source
      exactly.

   Decryption
      Transformation inverse du chiffrement à l'aide de la clé et des paramètres appropriés. Le résultat doit encore être vérifié; le déchiffrement seul ne garantit pas l'authenticité.

      **Définition originale (anglais) :**

      Recovering plaintext from ciphertext using the appropriate cryptographic
      key and parameters. Encrypted machine code cannot ordinarily be executed
      directly as instructions.

   Dependency
      Définition en anglais : A library, tool, source component, or build output required by another
      component.

   Dependency pinning
      Définition en anglais : Recording a specific dependency revision or version so subsequent builds
      use the intended source or tool rather than an arbitrary latest version.

   Device ID
      Définition en anglais : A hardware identifier used to recognize a device. USB VID/PID, JTAG
      IDCODE, and SPI flash JEDEC IDs are different types of identification.

   Device Tool
      Définition en anglais : The Hazard3-Doom browser interface for supported FPGA programming, serial
      console, uploads, and other device operations. Capabilities depend on the
      board, firmware, browser, and driver.

   Device tree
      Définition en anglais : A structured description of hardware used by certain software
      environments. A wolfBoot device-tree digest TLV is metadata related to
      such a description, not a requirement for every bare-metal example.

   DFU
      Définition en anglais : Device Firmware Upgrade. A USB device class/protocol for transferring
      firmware. Related bootloader projects may use it, but it is not the same
      as the Hazard3 UART upload protocol.

   Diff
      Définition en anglais : A representation of differences between files or source revisions. Git
      diff can show unstaged, staged, or commit-to-commit changes.

   Differential signaling
      Définition en anglais : Transmitting information as a voltage difference between a pair of
      signals. HDMI-compatible TMDS signaling uses differential pairs.

   Digest
      Empreinte de taille fixe calculée sur des octets par une fonction de hachage. Le digest du firmware wolfBoot couvre des plages définies, pas nécessairement le fichier entier.

      **Définition originale (anglais) :**

      See :term:`Cryptographic digest`.

   Digest verification
      Définition en anglais : Recomputing the expected cryptographic digest from the specified image
      bytes and comparing it with the recorded digest. Authenticity requires a
      trusted reference or signature in addition to a matching hash.

   Digital logic
      Définition en anglais : Circuits that operate on discrete logical values, generally 0 and 1. FPGA
      designs are built from combinational and sequential digital logic.

   Digital signature
      Définition en anglais : Cryptographic data created with a private signing key and checked using a
      corresponding public key. It can establish integrity and authenticity
      relative to a trusted key; it does not encrypt the message.

   Direct memory access (DMA)
      Définition en anglais : See :term:`DMA`.

   Directory / folder
      Définition en anglais : A container organizing files and other directories in a file system. The
      same repository paths may have different absolute host paths in Windows
      and WSL.

   Disassembly
      Définition en anglais : Translation of machine instruction bytes into assembly-language
      mnemonics. Data accidentally interpreted as code may produce misleading
      disassembly.

   Disk image
      Définition en anglais : A representation of storage contents, potentially including a partition
      table and file systems. It is not necessarily an FPGA configuration or an
      executable image.

   Display resolution
      Définition en anglais : The number of pixels across and down an image or display. The Doom
      rendering resolution and HDMI output raster are different quantities.

   DLL
      Définition en anglais : Dynamic-Link Library. A Windows library loaded by a program at runtime or
      during startup.

   DMA
      Définition en anglais : Direct Memory Access. Hardware transferring data without requiring the
      CPU to execute each individual transfer. Its availability depends on the
      design.

   DMI
      Définition en anglais : Debug Module Interface. The RISC-V debug interface connecting a debug
      transport module to a debug module.

   Doom
      Définition en anglais : The first-person game originally developed by id Software. In
      Hazard3-Doom it is a demanding application used to exercise an FPGA-based
      computer.

   DoomGeneric
      Adaptation portable du moteur Doom fournissant une interface vers les fonctions de plateforme, comme l'affichage, les entrées et le temps.

      **Définition originale (anglais) :**

      A portable Doom source adaptation with a small platform-specific
      interface for display, input, and timing. The project provides the
      Hazard3-specific integration.

   DRAM
      Définition en anglais : Dynamic Random Access Memory. Stores bits in cells that need periodic
      refresh. SDR SDRAM and DDR3 SDRAM are examples.

   Driver
      Définition en anglais : Software that controls hardware or exposes it to other software. A
      Windows USB driver and an embedded peripheral driver run on different
      sides of the connection.

   DTM
      Définition en anglais : See :term:`Debug Transport Module (DTM)`.

   Dual-port RAM
      Définition en anglais : Memory with two access ports, which can allow two hardware clients to
      access storage independently subject to device collision rules.

   Duty cycle
      Définition en anglais : The fraction of a periodic signal's period spent in its active state. A
      symmetric clock commonly has a 50 percent duty cycle.

   DVI
      Définition en anglais : Digital Visual Interface. DVI digital video signaling is closely related
      to the TMDS video path used by compatible HDMI displays.

   DWARF
      Définition en anglais : A debugging information format often embedded in ELF files. It can
      associate addresses with source lines, variable locations, and types for
      GDB.

   EBR
      Définition en anglais : Embedded Block RAM. Lattice terminology for dedicated FPGA memory blocks.
      See :term:`Block RAM`.

   ECC
      Définition en anglais : Depending on context, Elliptic Curve Cryptography or Error-Correcting
      Code. The former is used in cryptographic systems; the latter detects and
      corrects certain memory or data errors.

   ECDSA
      Définition en anglais : Elliptic Curve Digital Signature Algorithm. A public-key signature
      algorithm used with specified elliptic curves. It is not an encryption
      algorithm.

   ECP5
      Définition en anglais : A family of Lattice FPGAs used on ULX3S and ULX4M boards. Device size,
      package, speed grade, and transceiver capabilities vary.

   ecppack
      Définition en anglais : The Project Trellis ECP5 bitstream packer. It converts supported
      implementation configuration data into a device bitstream; verify command
      spelling and tool version.

   Ed25519
      Algorithme de signature numérique utilisant la courbe Edwards25519. Dans les exercices wolfBoot, la vérification utilise une clé publique explicitement fournie et ne nécessite pas de clé privée.

      **Définition originale (anglais) :**

      An EdDSA digital-signature algorithm using the Edwards25519 curve. It is
      one of the signing options relevant to wolfBoot experiments.

   Edge
      Définition en anglais : A transition of a digital signal from low to high (rising edge) or high
      to low (falling edge). Synchronous logic commonly samples signals at a
      specified clock edge.

   EEPROM
      Définition en anglais : Electrically Erasable Programmable Read-Only Memory. Nonvolatile memory
      typically used for relatively small persistent data or settings.

   ELF
      Executable and Linkable Format. Un fichier ELF peut contenir les sections, adresses, symboles et informations de débogage d'un programme; une image H3IMG brute ne les conserve pas tous.

      **Définition originale (anglais) :**

      Executable and Linkable Format. A structured binary format used by
      compilers, linkers, and debuggers. It can carry entry points, sections,
      program segments, symbols, and debug information.

   ELF header
      Définition en anglais : The initial ELF metadata identifying such properties as file class, byte
      order, machine architecture, and entry point. It is not a wolfBoot
      firmware header.

   Embedded system
      Définition en anglais : A computer integrated into a device for a particular purpose. A soft-core
      FPGA computer can be an embedded system even without an operating system.

   Emulator
      Définition en anglais : Software or hardware that imitates another system's behavior. A native
      host simulator is not necessarily an instruction-accurate RISC-V
      emulator.

   Encrypted firmware
      Définition en anglais : Firmware whose contents are encrypted according to a defined storage or
      update format. A configured bootloader must recover usable plaintext
      before ordinary CPU instruction execution.

   Encryption
      Transformation de données en texte chiffré à l'aide d'une clé pour protéger leur confidentialité. Le chiffrement wolfBoot est facultatif et distinct de la signature.

      **Définition originale (anglais) :**

      Transforming plaintext into ciphertext so that access to the appropriate
      key is required to recover it. Encryption and signature verification
      address different security properties.

   End of file (EOF)
      Définition en anglais : The end of a file or input stream. A parser must distinguish expected
      termination from a truncated structure.

   End-to-end test
      Définition en anglais : A test exercising a complete workflow across multiple components, such as
      building, uploading, and running a known firmware image.

   Endianness
      Définition en anglais : The byte order used to store or transmit multi-byte values. RISC-V
      firmware and wolfBoot fields must be interpreted using the relevant
      format's byte order.

   Entry point
      Définition en anglais : The address at which program execution is intended to begin. It can
      differ from the address where the first file byte is loaded.

   Environment variable
      Définition en anglais : A named value passed to programs by the execution environment, such as
      PATH or GHIDRA_INSTALL_DIR. Variables may be set differently in Bash and
      PowerShell.

   Erase block / sector
      Définition en anglais : A region of flash that must be erased as a unit before certain data can
      be rewritten. Erase granularity and program-page size are typically
      different.

   Error code
      Définition en anglais : A value identifying success or a particular failure. Interpret it using
      the tool, firmware, or protocol that produced it.

   ESP32
      Définition en anglais : A family of Espressif microcontrollers with wireless capabilities. On
      supported ULX3S configurations it is a separate processor from Hazard3
      and may share board resources.

   Exception
      Définition en anglais : A processor event caused by execution, such as an illegal instruction or
      an access fault. RISC-V handles exceptions through traps.

   Executable
      Définition en anglais : Code in a form that can be loaded and executed on the intended processor
      or operating system. A Windows .exe is not a Hazard3 executable.

   Exit code
      Définition en anglais : See :term:`Exit status`.

   Exit status
      Définition en anglais : A process result returned to its caller. Shell commands commonly use zero
      to indicate success and nonzero values to indicate errors or other
      conditions.

   Exponent
      Définition en anglais : The power to which a base is raised. Clock and memory units often use
      powers of ten or two; binary and decimal unit prefixes differ.

   External memory
      Définition en anglais : Memory outside the FPGA chip, such as the SDR SDRAM or DDR3 device fitted
      to a board.

   Fail closed
      Définition en anglais : Rejecting an operation when a required security check fails or cannot be
      completed. Unsupported algorithms and malformed images should not be
      treated as successfully verified.

   FAT
      Définition en anglais : File Allocation Table. A family of file systems used on removable media.

   FAT32
      Définition en anglais : A FAT file system variant commonly used for micro-SD cards. The project's
      SD boot flow expects the supported card and file-system layout described
      in its guide.

   Fault
      Définition en anglais : An abnormal hardware or processor condition, such as an instruction or
      data access fault. The exact cause and recovery mechanism depend on the
      design.

   FENCE.I
      Définition en anglais : See :term:`Zifencei`.

   Fetch
      Définition en anglais : In a CPU, retrieving an instruction from memory. In Git, downloading
      remote objects and references without automatically merging them into the
      current branch.

   Field-Programmable Gate Array
      Définition en anglais : See :term:`FPGA`.

   FIFO
      Définition en anglais : First In, First Out. A queue in which data is removed in the order it
      arrived. Asynchronous FIFOs can transfer data between clock domains.

   File system
      Définition en anglais : The organization of files and directories on storage. FAT32 is an
      example; raw firmware partitions do not necessarily contain a file
      system.

   Finite State Machine
      Définition en anglais : See :term:`State machine (FSM)`.

   Firmware
      Logiciel destiné à un appareil embarqué, par exemple le moniteur ou une application RISC-V. Il est distinct du bitstream qui configure le FPGA.

      **Définition originale (anglais) :**

      Software intended to run on an embedded target. The RISC-V monitor,
      examples, and bootloader are firmware; FPGA configuration data is a
      separate kind of artifact even when loosely called firmware.

   Firmware header
      Définition en anglais : See :term:`Header`.

   Firmware image
      Définition en anglais : A packaged or raw representation of embedded software intended for
      storage or loading. The format may include a header, payload, digest,
      signature, or other metadata.

   Firmware profile identifier
      Identifiant ASCII de quatre octets dans la réponse STATUS (0x5D) de l'ULX5M, indiquant le profil du micrologiciel, et non un fichier, un produit USB ou une version unique. Les développements anglais de FWTN, FWTF et FWPM ci-dessous sont des noms descriptifs adoptés pour les identifiants existants, et non des étymologies historiques.

   Firmware signing
      Définition en anglais : See :term:`Image signing`.

   Firmware update
      Définition en anglais : Replacing or installing embedded software. Secure update mechanisms may
      verify signatures, versions, and state transitions before accepting a new
      image.

   Flash
      Définition en anglais : Nonvolatile semiconductor memory that retains data without power. Also
      used as a verb meaning to program such memory; distinguish that from
      temporary FPGA SRAM programming.

   Flash dump
      Définition en anglais : A byte-for-byte readout of flash contents. It can preserve configuration
      and firmware for analysis or backup; restoring it requires compatible
      hardware and correct offsets.

   Flash offset
      Définition en anglais : A location measured from the beginning of flash storage. It is not
      necessarily equal to the processor's memory-mapped address of that data.

   Flash page
      Définition en anglais : A unit or boundary relevant to writing flash memory. Page programming and
      erase-sector operations have different size and alignment constraints.

   Flip-flop
      Définition en anglais : A digital storage element that updates on a clock edge and holds one bit
      of state.

   Flow
      Définition en anglais : A sequence of development steps. An FPGA flow usually includes synthesis,
      implementation, bitstream generation, and programming.

   Flow control
      Définition en anglais : A mechanism to prevent data loss by coordinating senders and receivers.
      UART hardware flow control, software flow control, and upload protocol
      acknowledgements are different examples.

   Fmax
      Définition en anglais : Maximum clock frequency reported or estimated for a particular design and
      timing analysis. It depends on placement, routing, constraints, and the
      actual device speed grade.

   Fork
      Définition en anglais : A repository derived from another repository, often maintained separately
      on GitHub. A fork can have different changes and branches from upstream.

   Formal verification
      Définition en anglais : Use of mathematical methods to check specified properties of a hardware
      or software design. It differs from testing a finite set of example
      inputs.

   Forwarding / bypass
      Définition en anglais : CPU logic making a result available to a later instruction before it has
      been written to the register file, reducing data-hazard stalls.

   FPGA
      Circuit logique programmable après fabrication (Field-Programmable Gate Array). Hazard3 est synthétisé dans ce circuit plutôt qu'exécuté comme logiciel sur un processeur fixe.

      **Définition originale (anglais) :**

      Field-Programmable Gate Array. A chip whose digital hardware can be
      configured after manufacture. Hazard3 is synthesized into the FPGA rather
      than running as software on a fixed CPU inside it.

   FPGA fabric
      Définition en anglais : The configurable logic, routing, registers, and other programmable
      resources inside an FPGA.

   FPGA utilization
      Définition en anglais : The amount of available FPGA logic, registers, embedded RAM, and other
      resources occupied by a design. A design can fit physically but fail
      timing.

   FPS
      Définition en anglais : Frames Per Second. Number of rendered or displayed frames per second.
      Doom rendering rate and HDMI refresh rate need not be equal.

   Frame
      Définition en anglais : One complete image in a video sequence. A game may render frames at a
      different rate from the display hardware's scanout.

   Frame rate
      Définition en anglais : The number of frames rendered or displayed per second. See :term:`FPS`.

   Framebuffer
      Définition en anglais : Memory containing pixel values or indices for a display image. Doom
      writes image data that the video hardware reads for display.

   Free-running clock
      Définition en anglais : A clock that continues oscillating rather than starting and stopping for
      individual operations.

   FSBL
      Définition en anglais : First-Stage Bootloader. A loader that performs early startup before
      handing control to a later boot stage. The exact stage boundaries vary by
      system.

   FSM
      Définition en anglais : See :term:`State machine (FSM)`.

   FT2232H
      Définition en anglais : An FTDI dual-channel high-speed USB interface device often used by JTAG
      adapters. Its channels can serve different interface functions.

   FT231X
      Définition en anglais : An FTDI USB-to-UART interface device used on relevant ULX3S boards. Its
      driver and interface configuration matter for serial and supported
      programming workflows.

   FTDI
      Définition en anglais : Future Technology Devices International, a maker of USB interface chips.
      FTDI devices are used for serial communication and JTAG on relevant
      boards and adapters.

   fujprog
      Définition en anglais : An FPGA programming utility used with compatible ULX3S hardware. Options
      and supported programming modes depend on its version.

   Full duplex
      Définition en anglais : Communication that supports sending and receiving simultaneously.
      Conventional UART links have independent TX and RX signals.

   Full flash image
      Définition en anglais : A representation of an entire flash device, possibly containing multiple
      configuration images, firmware partitions, and unused areas. Do not treat
      it as a single standalone executable.

   Functional simulation
      Exécution d’un modèle pour vérifier le comportement visible par le
      logiciel (instructions, lectures et écritures de registres), sans
      garantir les cycles ni le comportement électrique exacts.

   Fuzz testing
      Définition en anglais : Testing a parser or program using many varied, malformed, or mutated
      inputs to expose unexpected failures. A successful fuzz test does not
      prove all inputs are safe.

   FWPM
      Firmware Primary Maintenance (maintenance du micrologiciel primaire). Programme de maintenance en SRAM uniquement, destiné à la programmation protégée de la flash primaire. Ne jamais installer ce programme en flash.

   FWTF
      Firmware Transfer - Full Image (transfert d'une image complète). Profil d'écriture d'image complète. Le bootloader USB DFU fourni et les anciens programmes expérimentaux partagent cet identifiant, qui ne désigne pas une version unique.

   FWTN
      Firmware Transfer - Native (transfert natif du micrologiciel). Ancien profil de bootloader restreint, sans mise à jour d'image complète. Le terme Native fait partie du nom adopté et ne désigne pas une prise en charge exclusive de l'USB natif.

   Gate
      Définition en anglais : A digital logic function such as AND, OR, or NOT. FPGA logic implements
      equivalent functions using configurable resources.

   GateMate
      Définition en anglais : A family of FPGAs from Cologne Chip, used by the related ULX5M-GS board
      work. It is not an ECP5 device and requires a different tool and device
      configuration.

   Gateware
      Définition en anglais : An informal name for FPGA hardware designs or the configuration produced
      from them. It is useful for distinguishing FPGA logic from CPU firmware.

   GB
      Définition en anglais : See :term:`MB / GB`.

   GCC
      GNU Compiler Collection. Le compilateur croisé RISC-V produit du code machine pour Hazard3 sur un ordinateur hôte.

      **Définition originale (anglais) :**

      GNU Compiler Collection. The project's RISC-V GCC toolchain compiles C
      and related source code for Hazard3.

   GDB
      GNU Debugger, débogueur permettant notamment de charger un programme, lire les registres, poser des points d'arrêt et exécuter des instructions pas à pas.

      **Définition originale (anglais) :**

      GNU Debugger. Inspects and controls a running or halted program. In the
      project's JTAG workflow, GDB connects to OpenOCD rather than directly
      driving JTAG pins.

   GDB continue
      Définition en anglais : A debugger command that resumes target execution until a stop condition
      occurs. The FPGA and its peripherals may continue operating even when the
      CPU is halted.

   GDB load
      Définition en anglais : A GDB operation that transfers loadable program sections to the connected
      target according to the executable's metadata and target support. It does
      not configure the FPGA fabric.

   GDB register inspection
      Définition en anglais : Reading the stopped target's processor registers through the debugger.
      The syntax and register names depend on the target and debugger.

   GDB remote protocol
      Définition en anglais : A protocol for exchanging debug requests and replies between GDB and a
      remote stub or server. It is not the JTAG electrical protocol.

   GDB server
      Définition en anglais : A process providing the remote debug protocol used by GDB. OpenOCD is the
      GDB server in the usual project JTAG workflow.

   GDSII
      Définition en anglais : A layout data format used in integrated-circuit fabrication. Tiny Tapeout
      ASIC workflows produce layout data; FPGA workflows produce bitstreams
      instead.

   Ghidra
      Outil libre d'analyse de binaires, de désassemblage et de décompilation. Les extensions H3IMG et wolfBoot importent des images de firmware; Ghidra ne les exécute pas sur la carte.

      **Définition originale (anglais) :**

      An open-source software reverse-engineering framework. It can inspect
      RISC-V machine code, disassemble it, and produce decompiled pseudocode.

   Ghidra analyzer
      Définition en anglais : A component that automatically inspects an imported program and annotates
      or identifies relevant structures. Analysis does not itself prove that
      firmware is safe or correctly authenticated.

   Ghidra compiler specification
      Définition en anglais : Analysis metadata describing calling conventions and other
      compiler-specific behavior for a selected Ghidra processor language.

   Ghidra encrypted loader
      Format explicite wolfBoot Encrypted Firmware Image. Il déchiffre un paquet pris en charge avec la clé symétrique fournie, effectue les vérifications requises et mappe le texte clair.

   Ghidra extension
      Définition en anglais : An installable package adding loaders, analyzers, user-interface
      features, or other capabilities to Ghidra. Build and install
      compatibility depend on Ghidra and Java versions.

   Ghidra language ID
      Définition en anglais : An identifier selecting a processor language, endianness, address size,
      and variant for analysis. Raw firmware may require the user to choose it.

   Ghidra loader
      Définition en anglais : An importer that recognizes or handles a binary format and maps its
      contents into Ghidra memory for analysis. It does not upload firmware to
      hardware.

   Ghidra memory block
      Définition en anglais : A region of the imported program address space with defined byte contents
      and attributes, such as readable, writable, or executable.

   Ghidra project
      Définition en anglais : A collection of imported program databases and analysis results managed
      by Ghidra. It is separate from original firmware files and the source
      repository.

   ghidra-wolfBoot
      Définition en anglais : The project's developing Ghidra extension for inspecting wolfBoot
      firmware images, interpreting their headers and payloads, and supporting
      related verification and analysis workflows. Consult the extension
      version for exact capabilities.

   GHz
      Définition en anglais : See :term:`kHz / GHz`.

   GiB
      Définition en anglais : See :term:`KiB / MiB / GiB`.

   Git
      Système distribué de gestion des versions. Il conserve l'historique des modifications et permet de travailler sur des branches et des sous-modules.

      **Définition originale (anglais) :**

      A distributed version-control system that records file changes and
      history in repositories.

   Git checkout / switch
      Définition en anglais : Commands used to select or restore source state or change branches. Their
      exact effects differ; check local changes before switching revisions.

   Git detached HEAD
      Définition en anglais : A checkout of a particular commit without HEAD pointing to a local
      branch. Submodules normally use this state when checked out at a pinned
      commit.

   Git HEAD
      Définition en anglais : The reference to the current Git checkout, typically a branch tip or a
      detached commit. It is unrelated to a firmware image header.

   Git index
      Définition en anglais : Git's staging area, recording the proposed contents of the next commit.
      It is distinct from the working tree and committed history.

   Git submodule
      Définition en anglais : See :term:`Submodule`.

   Git tag
      Définition en anglais : A named reference normally used to identify a specific release or commit.
      Annotated tags can carry metadata and may be signed.

   GitHub
      Plateforme d'hébergement de dépôts Git, de collaboration et d'automatisation. Le projet utilise notamment les pull requests et GitHub Actions.

      **Définition originale (anglais) :**

      A web service for hosting Git repositories, collaborating on code, and
      running automation.

   GitHub Actions
      Définition en anglais : GitHub's workflow automation service, used for builds, regression checks,
      and other CI tasks.

   GitHub Pages
      Définition en anglais : A static website hosting service. The project's browser Device Tool is
      published through GitHub Pages.

   Gitlink
      Définition en anglais : A Git tree entry recording the exact commit of a submodule. Updating the
      submodule working directory alone does not update the parent's recorded
      gitlink.

   Glossary tooltip
      Aperçu d’une définition au survol ou au focus clavier d’un lien du glossaire. Le clic ouvre l’entrée complète.

   GND
      Définition en anglais : See :term:`Ground (GND)`.

   GNU Binutils
      Définition en anglais : A collection of binary-development utilities including the assembler,
      linker, objcopy, objdump, and readelf. Cross-toolchain builds target
      particular architectures.

   GPG
      Définition en anglais : GNU Privacy Guard (GnuPG). Implements OpenPGP cryptography and can sign
      Git commits or verify signatures. Git commit signing is separate from
      signing embedded firmware.

   GPIO
      Définition en anglais : General-Purpose Input/Output. Configurable digital signals used to read
      switches and buttons or drive LEDs and other devices.

   GPIO_OUT
      Registre de sortie GPIO de Hazard3-Doom. Le modèle Renode à 0x40008000
      conserve les huit bits de poids faible et commande huit LED logiques
      actives à l’état haut.

   GPL
      Définition en anglais : GNU General Public License. A copyleft software license family; consult
      the exact version and license notices of each project component.

   GPR
      Définition en anglais : General-Purpose Register. RISC-V integer registers are GPRs, distinct
      from special control and status registers.

   Gradle
      Outil d'automatisation de la compilation, notamment pour Java. Il construit, teste et empaquette les extensions Ghidra; il n'est pas requis pour la compilation FPGA ou Doom habituelle.

      **Définition originale (anglais) :**

      A build automation tool commonly used for Java projects. In Hazard3-Doom
      it builds and tests the Ghidra wolfBoot extension and packages the
      installable extension. It is not needed for an ordinary FPGA or Doom
      firmware build.

   Gradle Wrapper
      Définition en anglais : Project-provided gradlew and gradlew.bat launchers plus configuration
      that select a specified Gradle distribution. They make Java extension
      builds more reproducible.

   Ground (GND)
      Définition en anglais : The electrical reference and return path for signals and power.
      Interconnected boards generally need a common signal ground unless an
      appropriate isolated interface is used.

   GTKWave
      Définition en anglais : A waveform viewer used to inspect simulation traces such as VCD files.

   Guest
      Système cible simulé et son logiciel, distincts de l'ordinateur hôte
      qui exécute Renode.

   GUI
      Définition en anglais : Graphical User Interface. A visual interface using windows, menus, and
      controls rather than text commands alone.

   H3IMG
      Format d'image d'application Hazard3-Doom chargé par le moniteur résident. Il comporte un en-tête et une charge utile, et se distingue d'un ELF, d'un bitstream FPGA et d'une image signée wolfBoot.

      **Définition originale (anglais) :**

      Hazard3-Doom application image format used to package loadable target
      software for the resident monitor. It is distinct from ELF, an FPGA
      bitstream, and a wolfBoot signed image; the project format and uploader
      define its layout.

   H3IMG file
      Définition en anglais : See :term:`H3IMG`.

   H3IMG uploader
      Définition en anglais : The host-side project utility or browser feature that transfers a
      supported H3IMG application to the resident monitor using its defined
      protocol.

   H3SNIP1
      Définition en anglais : A project-specific wire-format identifier used for UART screen capture.
      The browser can reconstruct an image from transmitted palette and pixel
      data according to the protocol.

   HAL
      Définition en anglais : Hardware Abstraction Layer. Code providing a defined software interface
      to hardware-specific operations, allowing higher-level software to avoid
      directly depending on every register or board detail.

   Half duplex
      Définition en anglais : Communication in both directions, but not simultaneously on the same
      shared channel.

   Halt
      Définition en anglais : Stopping instruction execution under debugger control or a defined
      processor mechanism. Halting a CPU does not necessarily stop FPGA
      peripherals or their clocks.

   Handshake
      Définition en anglais : An exchange of control signals or messages establishing readiness or
      successful transfer. Examples include bus ready/valid signaling and
      serial upload negotiation.

   Hard core
      Définition en anglais : A fixed hardware function fabricated into a chip, rather than implemented
      using configurable FPGA logic. A hard CPU differs from a soft CPU
      synthesized into an FPGA.

   Hardware
      Définition en anglais : Physical electronic components and circuits. In FPGA work it can also
      refer to the digital logic described by RTL and realized by
      configuration.

   Hardware Abstraction Layer
      Définition en anglais : See :term:`HAL`.

   Hardware breakpoint
      Définition en anglais : A breakpoint implemented with processor debug comparison or trigger
      resources rather than replacing an instruction in memory.

   Hardware description
      Définition en anglais : Source that expresses circuit behavior and structure for hardware tools.
      It is not simply a software program run on the target processor.

   Hardware Description Language
      Définition en anglais : See :term:`HDL`.

   Hardware trigger
      Définition en anglais : A configurable debug condition implemented in hardware, for example an
      address match used to stop a processor. Availability depends on the core.

   Hart
      Définition en anglais : Hardware thread in RISC-V terminology. An independently executing
      architectural processor context. A single-core design may have one hart;
      the terms are not universally interchangeable.

   Hash
      Définition en anglais : A value calculated from input data by a hash function. Cryptographic
      hashes such as SHA-256 provide a digest suitable for integrity checks,
      but a hash alone does not identify who created the data.

   Hash algorithm
      Définition en anglais : A defined mathematical function mapping input bytes to a digest.
      Cryptographic hash algorithms have additional security properties
      compared with ordinary checksums.

   Hazard
      Définition en anglais : A CPU pipeline condition that prevents an instruction from proceeding
      normally, such as an unresolved data dependency or unavailable resource.

   Hazard3
      Cœur de processeur RISC-V libre et configurable de Luke Wren. Dans ce projet il est intégré dans un FPGA avec des mémoires et des périphériques.

      **Définition originale (anglais) :**

      An open-source, configurable RV32 RISC-V processor core developed by Luke
      Wren. It is implemented as FPGA hardware in this project; the related
      processor is also used in the RP2350 chip.

   Hazard3-Doom
      Définition en anglais : The educational project integrating Hazard3, FPGA boards, memory,
      peripherals, a monitor, DoomGeneric, and supporting development and
      analysis tools.

   Hazard3-libfpga
      Définition en anglais : A project-related fork of libfpga supplying reusable FPGA logic and
      support modules. The exact revision is determined by the parent project's
      submodule state.

   HDL
      Définition en anglais : Hardware Description Language. Describes hardware structure and behavior.
      Verilog, SystemVerilog, and VHDL are examples.

   HDMI
      High-Definition Multimedia Interface, interface numérique audio et vidéo. Le projet fournit une sortie vidéo selon la carte et le mode utilisés.

      **Définition originale (anglais) :**

      High-Definition Multimedia Interface. A digital audio/video interface.
      The project uses HDMI-compatible display signaling for video; audio and
      other HDMI features depend on the design.

   HDR_CMDLINE
      Définition en anglais : A reserved wolfBoot TLV identifier, 0x0034 in the upstream source
      snapshot discussed by the project, for command-line metadata. Check the
      pinned upstream version when interpreting images.

   HDR_DEVICE_TREE_DIGEST
      Définition en anglais : A reserved wolfBoot TLV identifier, 0x0035 in the upstream source
      snapshot discussed by the project, for device-tree digest metadata. It is
      not a general-purpose custom TLV identifier.

   HDR_IMG_TYPE
      Définition en anglais : The wolfBoot image-type TLV identifier, 0x0004 in the upstream format
      discussed in this project. Its value encodes image properties, including
      authentication and partition information according to the format version.

   HDR_PUBKEY
      Définition en anglais : A wolfBoot TLV identifier for public-key identification data, typically a
      public-key digest in the applicable signed-image format. It is not
      necessarily the public key itself.

   HDR_SHA256
      Définition en anglais : A wolfBoot TLV identifier for a SHA-256 digest in the applicable image
      format. Verification must follow wolfBoot's specified hash coverage.

   HDR_SIGNATURE
      Définition en anglais : A wolfBoot TLV identifier for the signature field. Its interpretation
      depends on the image's configured signing algorithm and format.

   HDR_TIMESTAMP
      Définition en anglais : A wolfBoot TLV identifier for timestamp metadata. Its presence alone does
      not enforce freshness or prevent rollback.

   HDR_VERSION
      Définition en anglais : A wolfBoot TLV identifier for the firmware version field. Version policy
      is a separate part of secure boot and update handling.

   Header
      Définition en anglais : Context-dependent term: metadata before a payload in a firmware image, a
      source declaration file, or a physical pin connector on a board.

   Header padding
      Définition en anglais : Bytes reserved in an image header beyond the fields currently used. The
      payload begins at the configured header boundary, not necessarily
      immediately after the last TLV.

   Headless mode
      Définition en anglais : Operating a program without its graphical interface. Ghidra headless
      analysis and automated tests can run without opening the desktop
      application.

   Heap
      Définition en anglais : Memory used for dynamically allocated software objects, such as
      allocations requested with malloc. Its address range and size must fit
      the project's memory map.

   Hex dump
      Définition en anglais : A textual display of file or memory bytes in hexadecimal, often
      accompanied by offsets and printable characters.

   Hexadecimal
      Définition en anglais : Base-16 number notation using digits 0-9 and A-F. One hexadecimal digit
      represents four bits; two digits represent one byte.

   High impedance (Hi-Z)
      Définition en anglais : A state in which an output is effectively disconnected from driving a
      signal. Used for shared and bidirectional buses, with electrical limits
      defined by the hardware.

   Hold time
      Définition en anglais : Minimum time a data signal must remain stable after a sampling clock edge
      for reliable capture.

   Host
      Définition en anglais : The computer running development or programming tools, such as a Windows
      PC or Linux system. The FPGA computer is the target.

   HREADY
      Définition en anglais : An AHB-family signal indicating transaction progress or completion
      according to the bus specification. A low ready condition can extend a
      data phase.

   HRESP
      Définition en anglais : An AHB-family response signal indicating transaction status, such as
      successful completion or error according to the implemented protocol
      variant.

   HSM
      Définition en anglais : Hardware Security Module. A component or service that protects
      cryptographic keys and performs security operations. A software
      simulation of an HSM does not provide the same physical protection as a
      hardware device.

   HSYNC
      Définition en anglais : See :term:`HSYNC / VSYNC`.

   HSYNC / VSYNC
      Définition en anglais : Horizontal and Vertical Synchronization. Video timing signals or timing
      concepts defining line and frame synchronization.

   HTML
      Définition en anglais : HyperText Markup Language. Describes the structure of web pages,
      including the generated documentation and browser Device Tool.

   Hz
      Définition en anglais : Hertz, the SI unit of frequency, equal to one cycle per second.

   I/O
      Définition en anglais : Input/Output. Transfer of information into or out of a system, including
      board pins, peripherals, serial links, and storage.

   I2C
      Définition en anglais : Inter-Integrated Circuit. A two-wire serial bus using SDA and SCL,
      typically with pull-up resistors and open-drain signaling. Used in the
      project's SAO and diagnostic features.

   I2C address
      Définition en anglais : A device address used in I2C transactions, commonly seven bits. An
      eight-bit address byte includes a direction bit, so representations must
      not be confused.

   I2C START / STOP
      Définition en anglais : Bus conditions marking the beginning or end of an I2C transfer. They are
      represented by SDA transitions while SCL is high, as defined by the
      protocol.

   I2CDriver
      Définition en anglais : A hardware/software I2C diagnostic ecosystem by Excamera Labs.
      Hazard3-Doom includes a related diagnostic interface for its supported
      I2C bus.

   IC
      Définition en anglais : Integrated Circuit. An electronic chip containing many interconnected
      circuit elements.

   Icarus Verilog
      Définition en anglais : An open-source Verilog compiler and simulation tool. The generated
      simulation is usually run using vvp.

   IDCODE
      Définition en anglais : An identification value returned by a JTAG device, often encoding
      manufacturer, part, and version fields. Used to identify the attached
      FPGA or debug target.

   IDE
      Définition en anglais : Integrated Development Environment. An application combining editing,
      building, and debugging features, such as Visual Studio.

   IDE project
      Définition en anglais : A collection of source files and settings organized by an integrated
      development environment. Visual Studio project files can be generated by
      CMake.

   IEEE
      Définition en anglais : Institute of Electrical and Electronics Engineers. Publishes technical
      standards, including Verilog and SystemVerilog language standards.

   Image
      Définition en anglais : In embedded development, a sequence of bytes representing a program,
      configuration, or other stored data. It does not necessarily mean a
      picture.

   Image extraction
      Définition en anglais : Writing selected payload bytes from an image to a separate file.
      Extraction alone does not imply decryption, verification, or execution.

   Image header size
      Définition en anglais : The number of bytes reserved for an image header. wolfBoot's
      IMAGE_HEADER_SIZE is a build-time format parameter; do not assume the
      fixed prefix encodes the complete header length.

   Image signing
      Définition en anglais : Creating a signature for an image according to a defined format and
      signing policy, usually using a host-side tool and private key.

   Immediate
      Définition en anglais : A constant encoded directly in a machine instruction rather than fetched
      from a register or separate memory location.

   Implementation
      Définition en anglais : In FPGA development, mapping, placing, and routing synthesized logic onto
      a specific physical FPGA. In software, the code realizing an interface or
      algorithm.

   Indexed color
      Définition en anglais : A representation in which pixel values select entries from a palette
      rather than directly storing full RGB color components. Doom uses indexed
      pixels.

   Initialization
      Définition en anglais : Establishing required initial values or states before a component is
      used. RAM initialization, SD initialization, and C startup initialization
      are distinct operations.

   Instruction
      Définition en anglais : A machine operation encoded as bits and executed by the CPU, such as a
      load, add, branch, or store.

   Instruction alignment
      Définition en anglais : Restrictions on the addresses at which instructions may begin. RISC-V
      instruction alignment depends on the enabled instruction-set features.

   Instruction bus
      Définition en anglais : An interface used to fetch instructions. A processor may expose
      independent instruction and data interfaces or combine their transactions
      into a shared bus.

   Instruction cycle
      Séquence conceptuelle de lecture, décodage et exécution d'une instruction.
      Un pipeline peut superposer ces opérations ; un pas Renode n'est pas
      un cycle d'horloge matériel.

   Instruction fetch
      Définition en anglais : Reading instruction bytes from executable memory for CPU processing.
      Fetch timing and coherency matter when newly loaded code is executed.

   Instruction retirement
      Définition en anglais : Completion of an instruction's architectural effects. An instruction can
      enter the pipeline without eventually retiring if it is discarded or
      traps.

   Instruction set
      Définition en anglais : The operations and encodings defined for a processor architecture. See
      :term:`ISA`.

   Instruction Set Architecture
      Définition en anglais : See :term:`ISA`.

   Integration test
      Définition en anglais : A test verifying that multiple components work together, such as an
      uploader and its image parser or a CPU and memory controller.

   Integrity
      Propriété indiquant que les données correspondent à la valeur attendue. Une empreinte stockée et calculée identique ne prouve pas seule l'authenticité.

      **Définition originale (anglais) :**

      The property that data has not been altered relative to a trusted
      reference. Cryptographic digest verification can check integrity;
      authenticity additionally requires an appropriate trust mechanism.

   Interoperability test
      Définition en anglais : A test verifying that independently implemented tools can process each
      other's valid outputs, such as an upstream wolfBoot signing tool and the
      project's Ghidra parser.

   Interrupt
      Définition en anglais : An event that requests processor attention, such as a timer or peripheral
      event. Unlike ordinary function calls, it is handled through the
      processor's trap mechanism.

   Interrupt vector
      Définition en anglais : An address or table used to select the entry of an interrupt handler. In
      RISC-V, trap dispatch is controlled by architecture-defined CSRs and
      modes.

   IOB
      Définition en anglais : Input/Output Block. FPGA hardware near a package pin that implements
      input, output, and electrical configuration functions.

   ISA
      Définition en anglais : Instruction Set Architecture. The programmer-visible specification of
      instructions, registers, and related behavior. RISC-V defines an ISA;
      Hazard3 is a particular implementation.

   ISR
      Définition en anglais : Interrupt Service Routine. Software invoked to handle an interrupt, often
      after a shared trap entry routine saves state.

   iverilog
      Définition en anglais : The command-line compiler used by Icarus Verilog to prepare supported HDL
      designs for simulation.

   IWAD
      Archive principale des ressources Doom (Internal WAD), distincte du programme exécutable. Utiliser une archive compatible et légalement obtenue.

      **Définition originale (anglais) :**

      Internal WAD. A primary Doom resource archive containing game data such
      as maps, graphics, and sounds. DoomGeneric code and game-data licensing
      are separate.

   JAR
      Définition en anglais : Java Archive. A packaged collection of Java classes and resources, used
      in Java applications and extension builds.

   Java
      Définition en anglais : A programming language and execution platform used by Ghidra and its
      extensions. It is a host-side dependency, not the target firmware
      language.

   JavaScript
      Définition en anglais : A programming language executed by browsers and other runtimes. The
      Device Tool uses browser-side software to communicate with supported
      devices. JavaScript is not Java.

   JDK
      Définition en anglais : Java Development Kit. Includes Java development tools such as javac and a
      Java runtime. Building a Ghidra extension requires a JDK compatible with
      the installed Ghidra version.

   JEDEC
      Définition en anglais : A semiconductor standards organization. A JEDEC flash ID identifies
      manufacturer and device information read from compatible flash chips.

   JRE
      Définition en anglais : Java Runtime Environment. Provides components needed to run Java
      applications; building extensions requires a suitable JDK, not only a
      runtime.

   JSON
      Définition en anglais : JavaScript Object Notation. A text format representing structured data,
      such as objects, arrays, strings, and numbers.

   JTAG
      Interface normalisée de test et de débogage matériel. OpenOCD peut l'utiliser pour accéder au module de débogage RISC-V et commander le processeur.

      **Définition originale (anglais) :**

      Joint Test Action Group, the common name for IEEE 1149.1 test access.
      Used to configure FPGAs and transport RISC-V debug operations; these are
      different operations over related physical signals.

   JTAG adapter
      Définition en anglais : See :term:`Debug adapter`.

   JTAG chain
      Définition en anglais : One or more JTAG devices connected through serial scan paths. Device
      order, instruction-register lengths, and identification values affect
      communication.

   JTAG frequency
      Définition en anglais : The clock frequency of the JTAG TCK signal supplied by a debug adapter.
      It is not the Hazard3 CPU clock frequency.

   Jump
      Définition en anglais : An instruction changing the next execution address, commonly used for
      function calls, returns, or transfers to an application entry point.

   JUnit
      Définition en anglais : A Java testing framework commonly used to run automated Java tests,
      including tests in compatible Gradle projects.

   JVM
      Définition en anglais : Java Virtual Machine. Runs Java bytecode on the host. Ghidra runs in a
      Java environment; Hazard3 firmware does not require a JVM.

   Key
      Définition en anglais : In cryptography, a value controlling signing, verification, encryption,
      or decryption. In computing it can also mean a keyboard input or an
      identifier in a data structure.

   Key fingerprint
      Définition en anglais : A shortened or full hash-based identifier for a cryptographic key. It
      helps identify a key but does not establish trust without a trusted
      comparison.

   Key mismatch
      Définition en anglais : A condition in which a selected key is not the expected key for the image
      or cannot verify its signature. A matching key identifier alone does not
      establish a valid signature.

   Key provisioning
      Définition en anglais : Installing or configuring cryptographic keys and trust anchors in a
      device or system before they are used.

   Key revocation
      Définition en anglais : Removing authorization for a previously trusted key according to a
      defined security policy. Merely deleting a host-side file does not revoke
      a key already trusted by a device.

   Key store
      Définition en anglais : A repository of keys or trusted public-key material. In secure boot, it
      is part of the verification policy and must be protected as required by
      the threat model.

   Keygen
      Définition en anglais : A key-generation tool or operation. wolfBoot's host-side key-generation
      utility prepares key material used by configured signing workflows.

   kHz
      Définition en anglais : See :term:`kHz / GHz`.

   kHz / GHz
      Définition en anglais : Kilohertz and gigahertz, one thousand and one billion cycles per second
      respectively. See :term:`MHz`.

   KiB
      Définition en anglais : See :term:`KiB / MiB / GiB`.

   KiB / MiB / GiB
      Définition en anglais : Kibibyte, mebibyte, and gibibyte: 1024, 1048576, and 1073741824 bytes
      respectively. They differ from decimal kB, MB, and GB.

   Known-answer test
      Définition en anglais : A test comparing the result of a cryptographic or other algorithm against
      a previously established expected result.

   Latch
      Définition en anglais : Storage elements that are sensitive to an enable level rather than only a
      clock edge. Unintended latches in combinational RTL often indicate
      incomplete assignments.

   Latency
      Définition en anglais : The delay between a request or event and the corresponding response. A
      system can have high bandwidth while still having significant latency.

   Lattice Semiconductor
      Définition en anglais : The FPGA manufacturer responsible for the ECP5 family used on the
      project's main boards.

   LBA
      Définition en anglais : Logical Block Addressing. Referring to a numbered block of storage rather
      than its physical internal location. SDHC cards use block addressing for
      applicable data commands.

   LED
      Définition en anglais : Light-Emitting Diode. Board LEDs provide simple visual diagnostics and
      are used by the blinky examples.

   LF
      Définition en anglais : Line Feed, a common Unix/Linux text line ending. See :term:`CRLF`.

   LFE5U / LFE5UM / LFE5UM5G
      Définition en anglais : Lattice ECP5 device-family identifiers. They distinguish variants,
      including transceiver capabilities. Use the exact fitted device when
      selecting nextpnr settings.

   libfpga
      Définition en anglais : A reusable FPGA RTL library associated with the upstream Hazard3
      ecosystem. See :term:`Hazard3-libfpga`.

   libusb
      Définition en anglais : A cross-platform library enabling user-space software to access USB
      devices. Some FPGA programming and debug tools use it with compatible
      operating-system drivers.

   License
      Définition en anglais : Legal terms specifying how source, documentation, data, or binaries may
      be used and redistributed. Each dependency and game resource may have its
      own license.

   Line buffer
      Définition en anglais : Memory storing one or more video lines temporarily so that producers and
      display scanout can operate with appropriate timing.

   Line ending
      Définition en anglais : The character sequence marking the end of a text line. Linux/WSL files
      usually use LF and Windows files may use CRLF; preserve the existing file
      convention.

   Link
      Définition en anglais : In software builds, combine objects into an output executable. In
      hardware or documentation contexts, a link can mean a communication
      connection or hyperlink.

   Linker
      Définition en anglais : Combines object files and libraries into an executable, resolving symbols
      and arranging code and data at addresses defined by the target
      configuration.

   Linker script
      Définition en anglais : A description of memory regions and output section placement used by a
      linker. It must agree with the actual hardware memory map and startup
      code.

   Lint
      Définition en anglais : Static checking of source code for suspicious patterns and mistakes
      without necessarily executing it. ShellCheck is a shell-script linter;
      RTL lint tools check hardware source.

   Linux
      Définition en anglais : An operating-system kernel and commonly a family of operating systems
      built around it. Ubuntu is a Linux distribution used for project builds.

   LiteDRAM
      Définition en anglais : An open-source DRAM controller generator and related components from the
      LiteX ecosystem. The ULX4M-LD path uses generated LiteDRAM logic for DDR3
      access.

   LiteX
      Définition en anglais : An open-source framework for building FPGA-based systems-on-chip and
      generating related logic and software components.

   Little endian
      Définition en anglais : Byte order in which the least significant byte is stored at the lowest
      address. The project's RISC-V software uses little-endian data
      representation; individual file formats still define their own encoding.

   Load address
      Définition en anglais : The memory address where an image or section is placed. It is not always
      the entry point, and it is not the same as an offset in a file.

   Load instruction
      Définition en anglais : A CPU instruction reading data from memory into a register. Its address,
      width, alignment, and sign extension depend on the instruction.

   Loadable segment
      Région décrite par un en-tête de programme ELF, généralement PT_LOAD,
      que le chargeur mappe en mémoire : octets du fichier, taille mémoire,
      adresses et permissions.

   Loader
      Définition en anglais : Software that places a program or data into memory or a tool that
      interprets an image for analysis. A Ghidra loader imports an image into
      an analysis database, not into a running FPGA.

   Localhost
      Définition en anglais : A name referring to the computer on which a program runs, commonly
      resolving to loopback addresses such as 127.0.0.1. GDB can connect to an
      OpenOCD server on localhost.

   Logic analyzer
      Définition en anglais : An instrument or software-assisted capture system for recording digital
      signal states over time. It helps diagnose protocols such as I2C and SPI.

   Logic element
      Définition en anglais : A general term for an FPGA's programmable logic resources. Device
      families count resources differently, so marketing capacities are not
      always directly comparable.

   Logic gate
      Définition en anglais : A basic function producing a digital output from one or more digital
      inputs, such as AND, OR, XOR, or NOT.

   Logic level
      Définition en anglais : A voltage range interpreted as digital 0 or 1. Connected devices must
      have compatible electrical standards, not merely compatible protocol
      names.

   Logical address
      Définition en anglais : An address used by software or a protocol. Its relation to physical
      storage depends on the subsystem, such as an SD card logical block
      address or a processor memory map.

   Logical shift
      Définition en anglais : A bit shift that fills vacated bit positions with zeros.

   LPF
      Définition en anglais : Lattice Preference File. Used to specify pin assignments and certain
      device constraints for ECP5 designs.

   LSB
      Définition en anglais : Least Significant Bit, or sometimes Least Significant Byte in context.
      The bit with the smallest numerical weight in a binary value.

   LTO
      Définition en anglais : Link-Time Optimization. Compiler optimization performed across
      object-file boundaries during linking, when supported.

   Lump
      Définition en anglais : A named data entry inside a Doom WAD archive. Lumps store maps, textures,
      sprites, palettes, sound resources, or other game data.

   LUT
      Look-Up Table, petite table logique configurable du FPGA qui réalise une fonction booléenne.

      **Définition originale (anglais) :**

      Look-Up Table. A configurable FPGA logic resource implementing a Boolean
      function of its inputs. A software or video lookup table is a separate
      use of the term.

   M extension
      Définition en anglais : The RISC-V standard integer multiplication and division extension. Actual
      enabled features must match the configured processor and compiler ISA
      string.

   M-mode
      Définition en anglais : See :term:`Machine mode (M-mode)`.

   Machine code
      Définition en anglais : Binary-encoded instructions executed by a particular CPU architecture.
      RISC-V machine code cannot execute directly as native x86-64 Windows
      instructions.

   Machine mode (M-mode)
      Définition en anglais : The highest standard RISC-V privilege mode, used for low-level control
      and trap handling. Bare-metal Hazard3 software commonly runs in machine
      mode.

   Machine trap CSRs
      Définition en anglais : RISC-V machine-mode registers used to configure and report traps.
      Important examples include mtvec, mepc, mcause, mstatus, and mtval.

   Macro
      Définition en anglais : A named construct expanded before or during compilation. C preprocessor
      macros and Verilog macros have different language rules.

   Magic number
      Définition en anglais : A recognizable fixed value marking a file format or data structure. The
      plaintext wolfBoot image format starts with a WOLF marker; a marker alone
      is not a security check.

   Make
      Définition en anglais : A build automation tool that runs rules, usually described in a Makefile,
      to produce outputs from dependencies.

   Makefile
      Définition en anglais : A file of build rules for Make, describing targets, prerequisites,
      commands, and variables.

   malloc / free
      Définition en anglais : C library functions for dynamically allocating heap memory and releasing
      previously allocated memory. Bare-metal implementations must supply
      suitable memory-management support.

   Manifest
      Définition en anglais : Metadata describing an image, package, or release. In secure firmware
      contexts it may identify the payload, version, algorithms, and
      verification information.

   march / mabi
      Définition en anglais : Common GCC target-selection options, written with a leading hyphen. march
      selects the instruction architecture and extensions; mabi selects the
      binary interface. Both must be compatible with the hardware and
      libraries.

   Markdown
      Définition en anglais : A lightweight markup language used for readable text documents and
      rendered repository README files.

   MB
      Définition en anglais : See :term:`MB / GB`.

   MB / GB
      Définition en anglais : Megabyte and gigabyte in decimal units: one million and one billion
      bytes. Some tools use these labels for binary capacities; check whether
      the value really means MiB or GiB.

   mcause
      Définition en anglais : The RISC-V machine trap cause CSR, conventionally spelled mcause. It
      reports whether a trap was an interrupt or exception and its cause code.

   MCU
      Définition en anglais : See :term:`Microcontroller (MCU)`.

   Memory alignment
      Définition en anglais : Placement of data at addresses meeting a size-related boundary.
      Misaligned accesses can be slower, unsupported, or trap depending on the
      processor and system.

   Memory bandwidth
      Définition en anglais : The rate at which useful data is transferred to or from memory.
      Controller overhead, refresh, access patterns, and arbitration can reduce
      effective bandwidth.

   Memory controller
      Définition en anglais : Logic that translates memory access requests into the commands and timing
      required by a physical memory device.

   Memory initialization file
      Définition en anglais : A file providing initial memory contents for synthesis, simulation, or
      configuration. FPGA block RAM can be initialized with boot-monitor bytes
      when the design and tool flow support it.

   Memory map
      Définition en anglais : A description of which processor address ranges correspond to RAM,
      program regions, memory-mapped devices, and other resources.

   Memory profile
      Définition en anglais : A project configuration defining available memory capacity and address
      allocations for code, heap, WAD, video, and other uses. Profiles must
      match the target board.

   Memory test
      Définition en anglais : A procedure writing and reading patterns to check accessible memory. A
      passing test at one address or configuration does not establish all
      memory timing and capacity are correct.

   Memory-mapped flash
      Définition en anglais : A hardware arrangement allowing flash contents to be accessed through the
      processor address space. Not all SPI flash is directly addressable by
      load or instruction-fetch operations.

   Memory-mapped I/O
      Définition en anglais : See :term:`Memory-mapped I/O (MMIO)`.

   Memory-mapped I/O (MMIO)
      Définition en anglais : Accessing hardware registers through ordinary processor memory addresses.
      Reading or writing an address may cause a peripheral action rather than
      access RAM.

   Memory-mapped register
      Définition en anglais : A hardware register accessed using a processor address. A write can
      change a peripheral state; a read can have side effects depending on the
      register.

   mepc
      Définition en anglais : Machine Exception Program Counter, a RISC-V CSR recording the relevant
      instruction address on entry to a machine-mode trap. MRET uses it when
      returning.

   Merge
      Définition en anglais : Combine Git development histories and changes. A merge can be automatic
      or require manual conflict resolution.

   Metastability
      Définition en anglais : An uncertain internal state that may occur when a storage element samples
      a changing asynchronous signal. Synchronizers reduce the probability of
      propagation into other logic.

   MHz
      Définition en anglais : Megahertz, one million cycles per second. Used to describe clock
      frequencies, not directly the number of completed instructions per
      second.

   Mi-V
      Famille de processeurs et écosystème RISC-V de Microchip. La plateforme
      Mi-V intégrée à Renode sert ici à isoler les instructions de base
      avant de charger le modèle Hazard3-Doom.

   MiB
      Définition en anglais : See :term:`KiB / MiB / GiB`.

   Micro-SD
      Définition en anglais : A small removable Secure Digital memory card used for storing firmware or
      game data on supported boards.

   Microarchitecture
      Définition en anglais : The internal organization used to implement an instruction set, including
      pipelines, execution units, and memory interfaces. Hazard3 and other RV32
      cores can implement the same ISA differently.

   Microcontroller
      Définition en anglais : See :term:`Microcontroller (MCU)`.

   Microcontroller (MCU)
      Définition en anglais : A chip integrating a CPU with memory and peripherals for embedded
      applications. An ESP32 or RP2350 is a physical microcontroller; Hazard3
      is a reusable CPU design.

   mie / mip
      Définition en anglais : Machine Interrupt Enable and Machine Interrupt Pending RISC-V CSRs. They
      represent interrupt control and pending state subject to architecture and
      platform rules.

   misa
      Définition en anglais : Machine ISA CSR, describing architecture width and certain implemented
      ISA extensions. It does not necessarily enumerate every named extension
      supported by the core.

   MISO
      Définition en anglais : Master In, Slave Out, a traditional SPI signal name for data from
      peripheral to controller. Alternative terminology includes CIPO
      (Controller In, Peripheral Out).

   ML-DSA
      Définition en anglais : Module-Lattice-Based Digital Signature Algorithm. A standardized
      post-quantum signature algorithm. Its availability in wolfBoot depends on
      the version and cryptographic configuration.

   MMIO
      Memory-Mapped Input/Output. Des adresses du processeur désignent les registres de périphériques; des instructions de lecture et d'écriture permettent d'y accéder.

      **Définition originale (anglais) :**

      See :term:`Memory-mapped I/O (MMIO)`.

   MMU
      Définition en anglais : Memory Management Unit. Hardware translating virtual addresses and
      enforcing memory access rules. Do not assume a bare-metal Hazard3 system
      has an MMU.

   Module
      Définition en anglais : In Verilog, a named hardware design unit with ports and internal logic.
      In software, a component organized around a defined interface.

   Monitor
      Définition en anglais : See :term:`Boot monitor`.

   Monitor command
      Définition en anglais : A command accepted by the resident target firmware over its console
      interface. It is distinct from a Bash, PowerShell, or GDB command.

   MOSI
      Définition en anglais : Master Out, Slave In, a traditional SPI signal name for data from
      controller to peripheral. Alternative terminology includes COPI
      (Controller Out, Peripheral In).

   MPSSE
      Définition en anglais : Multi-Protocol Synchronous Serial Engine. A feature of certain FTDI
      devices used to implement interfaces such as JTAG and SPI; not all FTDI
      chips provide it.

   MRET
      Définition en anglais : RISC-V instruction that returns from a machine-mode trap and restores
      relevant architectural state according to the privileged specification.

   MSB
      Définition en anglais : Most Significant Bit, or sometimes Most Significant Byte in context. The
      bit with the largest numerical weight in a binary value.

   MSI
      Définition en anglais : See :term:`MSI / timer interrupt`.

   MSI / timer interrupt
      Définition en anglais : A machine software interrupt (MSI) and a machine timer interrupt are
      different RISC-V interrupt classes. Platform logic and enabled CSRs
      determine delivery.

   mstatus
      Définition en anglais : Machine Status CSR. Contains important privilege and interrupt-related
      state defined by the RISC-V privileged architecture.

   MSVC
      Définition en anglais : Microsoft Visual C++ compiler and associated tools. Used for relevant
      native Windows host builds; it is not the project's RISC-V
      cross-compiler.

   mtval
      Définition en anglais : Machine Trap Value CSR. It may contain additional trap information such
      as a faulting address or instruction bits; its meaning depends on the
      trap.

   mtvec
      Définition en anglais : Machine Trap-Vector Base-Address CSR. Configures the machine-mode trap
      entry base and supported dispatch mode.

   Multilib
      Définition en anglais : A toolchain arrangement providing multiple library variants for different
      architectures, ABIs, or compiler options. Selected libraries must match
      the target ISA and ABI.

   Multiplexer (MUX)
      Définition en anglais : Logic that selects one of several inputs according to a control value.

   Mutation test
      Définition en anglais : In parser testing, deliberately changing valid input bytes to check
      rejection or safe handling. This is distinct from proving that every
      malformed input is detected.

   NACK
      Définition en anglais : Negative Acknowledgement or no acknowledgement. On I2C the receiver
      leaves SDA high during the acknowledgement bit; this may indicate normal
      transfer completion or a problem depending on context.

   Native build
      Définition en anglais : A build targeting the same platform on which its output is intended to
      execute, such as an x64 Windows simulator built with MSVC. Distinguish it
      from a RISC-V cross-build.

   Native Windows simulator
      Définition en anglais : A host executable built to exercise embedded software logic directly on
      Windows, without running RISC-V instructions on the FPGA.

   Negative test
      Définition en anglais : A test using invalid, unsupported, or deliberately corrupted input to
      confirm safe rejection rather than only verifying successful cases.

   Net
      Définition en anglais : A logical electrical connection between hardware components or ports,
      represented in RTL or a netlist.

   Netlist
      Définition en anglais : A representation of circuit elements and their interconnections, produced
      during synthesis or implementation.

   Network port
      Définition en anglais : A numerical endpoint for a network connection. The OpenOCD GDB server
      commonly uses TCP port 3333, but configuration can change it.

   Newlib
      Définition en anglais : A C library often used with bare-metal GNU toolchains. Some services
      require platform-provided implementations; confirm the library selected
      by the actual toolchain.

   nextpnr
      Outil libre de placement et de routage FPGA. Les variantes et les options doivent correspondre au composant réel; les résultats temporels dépendent des contraintes.

      **Définition originale (anglais) :**

      An open-source FPGA place-and-route tool. The ECP5-specific executable is
      nextpnr-ecp5. It selects physical resources and routes signals, then
      reports timing.

   nextpnr-ecp5
      Définition en anglais : See :term:`nextpnr`.

   Nibble
      Définition en anglais : Four bits, equivalent to one hexadecimal digit.

   Ninja
      Outil d'exécution de builds à partir d'un graphe de dépendances, souvent généré par CMake.

      **Définition originale (anglais) :**

      A build execution tool designed for efficient incremental builds. CMake
      can generate Ninja build files for host and embedded examples.

   Nonce
      Définition en anglais : A value intended for a particular use, often required to be unique for a
      given cryptographic key. Encryption algorithms have specific nonce
      requirements; a nonce need not be secret.

   Nonvolatile memory
      Définition en anglais : Memory that retains data without power. Flash and EEPROM are examples.

   NOP
      Définition en anglais : No Operation. An instruction that advances execution without performing
      an intended computational operation, often used for alignment, delays, or
      padding.

   NOR flash
      Définition en anglais : A type of nonvolatile flash memory commonly used for firmware and FPGA
      configuration. SPI NOR flash is accessed through a serial interface.

   ns
      Définition en anglais : Nanosecond, one billionth of a second. Used for FPGA timing, clock
      periods, and memory timing.

   Null pointer
      Définition en anglais : A pointer value representing no valid object or target. On embedded
      systems, dereferencing an invalid address may cause a trap or unexpected
      peripheral access.

   Objcopy
      Définition en anglais : A GNU Binutils utility that copies or converts object-file formats. It
      can extract raw bytes from an ELF file, losing metadata such as symbols
      and entry points.

   Objdump
      Définition en anglais : A GNU Binutils utility for inspecting object files, including sections,
      symbols, and disassembled instructions.

   OCR
      Définition en anglais : Operation Conditions Register in the SD card context. Reports card
      voltage and operating-condition information, including capacity-related
      status after initialization.

   Offset
      Définition en anglais : A distance from a specified base, such as a file start, partition start,
      or memory region. Always identify the base when discussing an offset.

   Opcode
      Définition en anglais : The part of an instruction encoding that identifies the operation or
      operation class.

   Opcode decode
      Définition en anglais : CPU logic recognizing encoded instruction operations and selecting
      corresponding controls.

   Open hardware
      Définition en anglais : Hardware designs made available under terms allowing inspection and
      specified reuse or modification. Check the individual design license for
      obligations.

   Open source
      Définition en anglais : Software or other source material made available under a license
      permitting specified use, study, modification, and redistribution.
      Publicly visible source alone is not necessarily open source.

   Open-drain
      Définition en anglais : An output that actively pulls a line low but relies on a pull-up to reach
      high. Multiple devices can share an open-drain bus such as I2C.

   openFPGALoader
      Définition en anglais : An open-source FPGA programming utility supporting numerous boards,
      adapters, and devices. SRAM and flash programming capabilities depend on
      the selected hardware.

   OpenOCD
      Open On-Chip Debugger, serveur de débogage communiquant avec une cible via un adaptateur matériel. GDB s'y connecte pour inspecter et contrôler le processeur.

      **Définition originale (anglais) :**

      Open On-Chip Debugger. Communicates with debug hardware and exposes a
      debugger server that GDB can connect to for target control.

   Operand
      Définition en anglais : An input or destination of a machine instruction or other operation, such
      as a register, constant, or memory reference.

   Operating system (OS)
      Définition en anglais : System software that manages resources and provides services to programs.
      The Hazard3-Doom target does not need a general-purpose OS to run its
      bare-metal applications.

   Option / switch
      Définition en anglais : A command-line argument controlling a tool's behavior, frequently written
      with a leading hyphen. A board switch is instead a physical control.

   Origin
      Définition en anglais : The conventional Git remote name assigned when cloning. It does not
      necessarily identify the canonical upstream project.

   OS
      Définition en anglais : See :term:`Operating system (OS)`.

   Oscillator
      Définition en anglais : An electronic circuit or component generating a periodic reference signal
      used for clocks.

   OSS CAD Suite
      Définition en anglais : A packaged collection of open-source digital hardware development tools,
      including Yosys and nextpnr for supported FPGA families. CAD means
      Computer-Aided Design; OSS means Open-Source Software.

   OTP
      Définition en anglais : One-Time Programmable memory or configuration. Typically cannot be erased
      and rewritten through normal operation; permanent provisioning requires
      special care.

   OD1
      LED verte d'etat integree a l'ULX5M-GS. Voir :term:`OD2`.

   OD2
      LED rouge d'etat integree a l'ULX5M-GS. La proposition de renommer les
      inscriptions D1/D2 en double sur la revision V005 et potentiellement
      les revisions anterieures figure dans la `liste de souhaits materiels
      du projet amont <https://github.com/intergalaktik/ulx5m-gs/issues/36>`_.
      Ce changement n'est confirme pour aucune revision de la carte.

   Out-of-tree build
      Définition en anglais : Generating build output outside the source directory, which helps isolate
      generated files and separate configurations.

   Overflow
      Définition en anglais : A result exceeding the representable numeric range or storage capacity.
      Arithmetic overflow and buffer overflow are different problems.

   P&R
      Définition en anglais : See :term:`Place and route (P&R)`.

   Package
      Définition en anglais : A physical IC enclosure and pin arrangement, or a software distribution
      bundle. FPGA package selection affects pin mapping and implementation.

   Padding
      Définition en anglais : Extra bytes or bits inserted for alignment, reserved space, or format
      requirements. Padding is not necessarily part of the executable payload.

   Palette
      Définition en anglais : A lookup table mapping indexed pixel values to display colors. Doom's
      indexed framebuffer is translated through a palette during presentation.

   Parallel interface
      Définition en anglais : An interface transferring multiple data bits over separate lines in the
      same transfer, unlike a single serial data stream.

   Parity
      Définition en anglais : An extra bit representing whether a selected group of bits has an odd or
      even number of ones. It can detect some transmission errors but does not
      correct them.

   Parser
      Définition en anglais : Software interpreting structured input according to a format. A firmware
      parser must check lengths, offsets, and supported fields rather than
      blindly trusting image contents.

   Partition
      Définition en anglais : A defined region of storage, such as an SD card partition or firmware
      slot in flash. A wolfBoot partition is not necessarily a file-system
      partition.

   Partition identifier
      Définition en anglais : Metadata identifying an intended firmware partition or role. A wolfBoot
      image-type field is interpreted according to the configured format and
      policy.

   Patch
      Définition en anglais : A set of proposed file changes, often represented as a diff. In Doom
      terminology, patch can also refer to graphics or WAD content.

   Path / PATH
      Définition en anglais : A location within a file system or a signal route through a circuit. A
      timing path is a sequence of circuit elements subject to timing analysis.
      In shell environments, PATH is an environment variable listing
      directories searched for executable commands. Windows and Linux use
      different syntax and separators.

   Payload
      Définition en anglais : The main data carried inside a file or protocol envelope. In a firmware
      image it typically means the executable firmware bytes, excluding the
      packaging header.

   PC
      Définition en anglais : Program Counter in CPU/debugging context: the address of an instruction
      in the execution flow. It can also mean Personal Computer when referring
      to the host.

   PCB
      Définition en anglais : Printed Circuit Board. A physical board with conductive traces connecting
      electronic components.

   PCLK
      Définition en anglais : A conventional signal name for a peripheral clock in APB designs; in
      video contexts it may instead mean pixel clock. Consult the RTL.

   PE / COFF
      Définition en anglais : Portable Executable and Common Object File Format. Related formats used
      by native Windows executable and object files, distinct from target
      RISC-V ELF files.

   Peripheral
      Définition en anglais : A hardware component providing a function beyond the CPU core, such as
      GPIO, UART, SPI, timers, or video.

   Peripheral register map
      Définition en anglais : Documentation listing a peripheral's register offsets, access
      permissions, and bit fields. Combine the offsets with the correct base
      address to access MMIO.

   PHY
      Définition en anglais : Physical Layer. Hardware responsible for electrical signaling on an
      interface, such as a DDR3 memory interface or a high-speed serial link.

   PID
      Définition en anglais : See :term:`USB VID / PID`.

   Pin constraint
      Définition en anglais : A requirement assigning a logical FPGA port to a physical package pin or
      specifying its electrical properties.

   Pinout
      Définition en anglais : A description of the functions and positions of a chip's or connector's
      pins.

   PIO
      Définition en anglais : Programmed Input/Output in some processor contexts, or Programmable
      Input/Output in some microcontrollers. The intended meaning depends on
      the architecture.

   pip
      Définition en anglais : A Python package installer used to install Python dependencies, such as
      pySerial, in an appropriate environment.

   Pipeline
      Définition en anglais : CPU organization in which instruction processing is divided into stages
      so multiple instructions can be in progress at once. Dependencies,
      branches, and slow memory can stall it.

   Pixel
      Définition en anglais : Picture element, the smallest addressable unit of a raster image. A pixel
      may store a palette index or explicit color components.

   Pixel clock
      Définition en anglais : The clock governing pixel timing in a video pipeline. Its required
      frequency depends on the complete raster, including blanking, and refresh
      rate.

   PKCS #11
      Définition en anglais : Public-Key Cryptography Standards #11, an API for accessing cryptographic
      tokens and related operations. wolfPKCS11 is an implementation in the
      wolfSSL ecosystem.

   PKCS11
      Définition en anglais : See :term:`PKCS #11`.

   Place and route
      Définition en anglais : See :term:`Place and route (P&R)`.

   Place and route (P&R)
      Définition en anglais : Assigning synthesized logic to physical FPGA resources and connecting
      those resources through programmable routing. The result depends on the
      target, constraints, and seed.

   Plaintext
      Données non chiffrées ou obtenues après déchiffrement. Une image wolfBoot en clair peut néanmoins être signée.

      **Définition originale (anglais) :**

      Unencrypted data. A plaintext firmware image may still be digitally
      signed and therefore subject to authenticity and integrity checks.

   Plaintext export
      Écriture d’un fichier d’image déchiffré distinct. Le chargeur wolfBoot chiffré peut exporter l’image signée vérifiée sans modifier le texte chiffré original.

   Platform description
      Déclaration du CPU, de la mémoire, des plages d’adresses des
      périphériques et des connexions d’un ordinateur virtuel. Renode utilise
      généralement un fichier .repl.

   PLL
      Définition en anglais : Phase-Locked Loop. Circuitry that generates or adjusts clocks with
      defined frequency and phase relationships to a reference clock.

   PMP
      Définition en anglais : Physical Memory Protection. A RISC-V mechanism that can restrict physical
      memory accesses according to configured rules. Availability and behavior
      depend on core configuration and privilege mode.

   PNG
      Définition en anglais : Portable Network Graphics. A lossless image file format used for
      screenshots and browser-generated screen captures.

   Pointer
      Définition en anglais : A software value representing a memory address or object location.
      Bare-metal pointers can refer to memory-mapped hardware registers when
      used correctly.

   Polling
      Définition en anglais : Repeatedly reading a status or checking a condition until it changes. An
      alternative to interrupt-driven operation in some peripheral workflows.

   Port
      Définition en anglais : Context-dependent: a hardware interface, a network endpoint number, a
      serial interface, or the adaptation of software to a different platform.

   Portability
      Définition en anglais : The ability to use source on different platforms or compilers with
      appropriate configuration and minimal platform-specific changes.

   Post-quantum cryptography
      Définition en anglais : See :term:`Post-quantum cryptography (PQC)`.

   Post-quantum cryptography (PQC)
      Définition en anglais : Cryptographic algorithms designed to resist known attacks using classical
      and quantum computers. Distinguish a standardized algorithm from its
      availability in a specific firmware configuration.

   PowerShell
      Interpréteur de commandes et langage de scripts. Dans ce projet, les procédures Windows natives sont explicitement indiquées; les scripts Bash de compilation FPGA nécessitent WSL.

      **Définition originale (anglais) :**

      A Windows-originated command shell and scripting language, also available
      on other platforms. Its syntax differs from Bash; use it for explicitly
      labeled native host workflows.

   PQC
      Définition en anglais : See :term:`Post-quantum cryptography (PQC)`.

   PR
      Définition en anglais : See :term:`Pull request (PR)`.

   Prebuilt image
      Définition en anglais : A previously generated binary artifact that can be used without
      rebuilding source. Check board compatibility, version, and provenance
      before programming it.

   Preprocessor
      Définition en anglais : Processes source directives before compilation or synthesis, such as C
      #include and #define or Verilog include directives.

   Prescaler
      Définition en anglais : A divider or counting stage reducing a clock or event rate before it
      reaches a timer or other circuit.

   Private key
      Partie secrète d'une paire de clés asymétriques, utilisée par exemple pour signer un firmware. Elle ne doit pas être fournie au chargeur Ghidra pour vérifier une signature.

      **Définition originale (anglais) :**

      A secret cryptographic key used, for example, to create digital
      signatures. It should not be embedded in distributed firmware or
      published with a trusted release.

   Privilege mode
      Définition en anglais : A processor execution level determining which operations or resources are
      accessible. RISC-V defines machine, supervisor, and user modes, but
      implementations need not provide all of them.

   PRNG
      Définition en anglais : Pseudorandom Number Generator. An algorithm producing a deterministic
      sequence from its internal state or seed. Cryptographic PRNGs have
      additional security requirements.

   Program
      Définition en anglais : A sequence of instructions, or the act of writing configuration or
      software into a device. Programming an FPGA and loading RISC-V software
      are different steps.

   Program header
      Définition en anglais : ELF metadata describing program segments and how they are intended to be
      loaded. It is not the same as a section header or a secure firmware
      header.

   Programmer
      Définition en anglais : Hardware or software that writes configuration or data to a device. FPGA
      programmers are distinct from C compilers.

   Programmer cable
      Définition en anglais : A physical cable or adapter carrying programming or debug signals between
      host and target. USB connectivity alone does not imply the correct JTAG
      signals or voltage.

   Project Trellis
      Définition en anglais : An open-source effort documenting the ECP5 bitstream format and providing
      related data and tools. Its ecppack utility produces ECP5 configuration
      bitstreams from supported implementation output.

   Protocol
      Définition en anglais : Agreed rules for communicating or exchanging data, including message
      formats, ordering, timing, and error handling.

   Provisioning
      Définition en anglais : Preparing a device with required configuration, identifiers, credentials,
      or trusted keys for later operation.

   PSA Crypto
      Définition en anglais : Platform Security Architecture cryptography API, intended to provide a
      standardized interface to cryptographic operations and key management.

   PT_LOAD
      Type d'en-tête de programme ELF pour un :term:`segment chargeable <Loadable segment>`.
      Le chargeur utilise les tailles, adresses et permissions du segment.

   Public key
      Clé partageable utilisée notamment pour vérifier les signatures. L'empreinte intégrée à une image wolfBoot n'est pas la clé elle-même ni une preuve de confiance.

      **Définition originale (anglais) :**

      A cryptographic key that can be distributed and used to verify
      corresponding signatures. A device must obtain a trusted public key or
      trust anchor through a secure mechanism.

   Public-key cryptography
      Définition en anglais : Cryptography using related public and private keys. Digital signatures
      establish authenticity relative to trusted public keys; key agreement and
      encryption serve other purposes.

   Pull / push
      Définition en anglais : Git operations. Pull fetches and integrates changes using configured
      behavior; push sends local references and objects to a remote repository.

   Pull request
      Définition en anglais : See :term:`Pull request (PR)`.

   Pull request (PR)
      Définition en anglais : A proposal to merge changes into a repository, often reviewed and tested
      before acceptance.

   Pull-up / pull-down
      Définition en anglais : A resistor or circuit that biases a signal toward a high or low level
      when it is not actively driven.

   PWAD
      Définition en anglais : Patch WAD. A Doom resource archive that supplements or replaces content
      from an IWAD. A PWAD is not necessarily a complete standalone game-data
      archive.

   PWM
      Définition en anglais : Pulse-Width Modulation. Varying the duty cycle of a periodic digital
      signal to control an average effect such as LED brightness.

   pySerial
      Définition en anglais : A Python library providing access to serial ports on supported operating
      systems. Used by project UART utilities.

   Python
      Définition en anglais : A programming language used for host-side uploaders, tests, image
      processing, and automation.

   Python virtual environment
      Définition en anglais : An isolated Python package environment, commonly created using venv. It
      helps avoid conflicts between project dependencies and system-wide
      packages.

   QFN / BGA / CABGA
      Définition en anglais : Integrated-circuit package types: Quad Flat No-lead, Ball Grid Array, and
      ChipArray Ball Grid Array. FPGA tooling must match the fitted device
      package.

   QSPI
      Définition en anglais : Quad Serial Peripheral Interface. An SPI-related interface using four
      data lines for supported transfers. Actual flash modes depend on the
      hardware and controller.

   RAM
      Définition en anglais : Random Access Memory. Read/write working storage for code and data;
      ordinary SRAM and DRAM lose their contents when power is removed.

   Raster
      Définition en anglais : The ordered grid of pixels and timing used for a display image. Video
      scanout includes active image and blanking intervals.

   Raw binary
      Définition en anglais : A sequence of bytes without the structural metadata of ELF or another
      container. Its load address, entry point, and architecture may need to be
      supplied separately.

   Read the Docs
      Définition en anglais : A documentation hosting and build service. It renders project Sphinx
      documentation for selected versions.

   Readelf
      Définition en anglais : A GNU Binutils utility for inspecting ELF headers, sections, segments,
      symbols, and other metadata.

   README
      Définition en anglais : A repository document explaining a project's purpose, setup, usage, or
      development procedures, often written in Markdown.

   Ready/valid
      Définition en anglais : A handshake convention in which a producer indicates valid data and a
      consumer indicates readiness. A transfer occurs according to the protocol
      when both conditions are met.

   Refresh
      Définition en anglais : Periodic restoration of charge in DRAM cells, necessary to preserve
      stored data. In display contexts, refresh means updating the visible
      image periodically.

   Refresh rate
      Définition en anglais : Number of display refresh cycles per second, typically expressed in
      hertz. It need not equal the rate at which Doom renders new frames.

   Register
      Définition en anglais : Small storage in a CPU or hardware peripheral. CPU registers hold working
      values; peripheral registers can control hardware or report status.

   Register file
      Définition en anglais : A collection of CPU registers with read and write access logic.

   Register width
      Définition en anglais : The number of bits held by a register. Hazard3 integer registers are 32
      bits wide; peripheral register fields may use fewer bits.

   Regression test
      Définition en anglais : A test designed to detect whether previously working behavior breaks
      after a change.

   Release
      Définition en anglais : A published, identifiable version of software or hardware source and
      artifacts, often associated with a Git tag.

   Release artifact
      Définition en anglais : A generated file distributed with a project version, such as a bitstream,
      firmware binary, or ZIP. Verify its target and recorded checksums before
      use.

   Remote
      Définition en anglais : In Git, a named connection to another repository, commonly origin or
      upstream. In debugging, a target accessed through a connection rather
      than as a native local process.

   Repository
      Définition en anglais : A collection of version-controlled files and their recorded history.
      Hazard3-Doom uses Git repositories and submodules for its source
      dependencies.

   Renode
      Cadre libre de simulation fonctionnelle pour systèmes embarqués.
      Hazard3-Doom utilise son CPU générique RiscV32 et son modèle GPIO pour
      tester le firmware sans FPGA physique.

   Renode Monitor
      Console de commandes de Renode sur l’hôte pour créer des machines
      virtuelles, charger le firmware, avancer le CPU et accéder à la mémoire
      modélisée. Distincte du moniteur de démarrage de la cible.

   Reproducible build
      Définition en anglais : A build performed using sufficiently controlled source, dependencies,
      tools, and configuration to reproduce an intended result. Strict
      bit-for-bit reproducibility also requires controlling other sources of
      variation.

   Reset
      Définition en anglais : A signal or operation returning hardware or software to an initial state.
      Resetting the CPU does not necessarily erase RAM, flash, or FPGA
      configuration.

   Reset vector
      Définition en anglais : The architecture- or implementation-defined starting location used when
      the CPU comes out of reset. It can point to startup code rather than
      directly to an application.

   ReStructuredText
      Définition en anglais : See :term:`RST`.

   Return address
      Définition en anglais : The location at which execution should resume after a function call. The
      RISC-V ABI names x1 ra, commonly used to hold a return address.

   Return code
      Définition en anglais : See :term:`Exit status`.

   Reverse engineering
      Définition en anglais : Analyzing an existing binary or system to understand its structure and
      behavior. Ghidra supports this process through disassembly,
      decompilation, and analysis.

   RGB
      Définition en anglais : Red, Green, Blue, the three color components used in digital displays.

   RGB332
      Définition en anglais : An eight-bit direct color representation with three red bits, three green
      bits, and two blue bits. The project uses it in relevant palette or
      screen-capture representations.

   RGB565 / RGB888
      Définition en anglais : Color encodings using 5/6/5 bits or 8/8/8 bits for red, green, and blue
      respectively. Do not confuse these direct-color values with indexed pixel
      data.

   RISC
      Définition en anglais : Reduced Instruction Set Computer. A processor design tradition
      emphasizing a regular instruction set and relatively simple instruction
      operations.

   RISC-V
      Architecture de jeu d'instructions ouverte. Hazard3 implémente une configuration RISC-V 32 bits; les extensions facultatives dépendent de la configuration du cœur.

      **Définition originale (anglais) :**

      An open instruction set architecture (pronounced risk-five). It defines
      software-visible CPU behavior, not a single physical processor or a
      specific FPGA design.

   RISC-V ABI register names
      Définition en anglais : Conventional names for integer registers, including zero, ra, sp, gp, tp,
      t0-t6, s0-s11, and a0-a7. They describe software conventions over
      architectural registers x0-x31.

   RISC-V debug specification
      Définition en anglais : The specification for external RISC-V debug mechanisms, including debug
      modules and transport interfaces. The implemented version and features
      must be checked against the core and debugger.

   RISC-V GCC
      Définition en anglais : See :term:`RISC-V GNU toolchain`.

   RISC-V GNU toolchain
      Définition en anglais : GNU compiler, assembler, linker, debugger, and related tools built to
      target RISC-V. Toolchain executable prefixes vary, such as
      riscv32-unknown-elf- or riscv-none-elf-.

   RISC-V ISA extensions
      Définition en anglais : Optional standardized or custom instruction-set features. Examples
      include M (integer multiplication and division), A (atomic instructions),
      C (compressed instructions), Zicsr (CSR access), and Zifencei
      (instruction-fetch synchronization). Confirm enabled extensions for the
      actual core and compiler options.

   RISC-V register x0
      Définition en anglais : The architectural integer register that always reads as zero. Writes to
      x0 do not change its value.

   ROM
      Définition en anglais : Read-Only Memory. Storage intended to be read rather than normally
      modified during execution. FPGA boot ROM may be initialized from
      configuration data.

   Root of trust
      Définition en anglais : A component or initial assumption trusted to establish subsequent
      security decisions. A public-key store and protected boot code can form
      part of a secure-boot root of trust; a writable test loader alone is not
      a hardware root of trust.

   RP2350
      Définition en anglais : A Raspberry Pi microcontroller offering selectable Arm Cortex-M33 or
      Hazard3 RISC-V processor pairs. Its Hazard3 implementation shares lineage
      with the project's CPU, but configurations and surrounding hardware
      differ.

   RSA
      Définition en anglais : A public-key cryptographic algorithm family named after Rivest, Shamir,
      and Adleman. RSA signatures and RSA encryption are different operations
      with distinct padding and security requirements.

   RST
      Définition en anglais : Depending on context, a reset signal or an abbreviation for
      reStructuredText documentation. The file extension .rst refers to the
      markup language.

   Robot Framework
      Cadre libre d’automatisation de tests à mots-clés. Le runner Renode
      l’utilise pour exécuter les suites .robot et produire des rapports HTML
      et XML.

   RTL
      Register-Transfer Level, description matérielle des opérations et transferts entre registres, généralement dans un langage comme Verilog.

      **Définition originale (anglais) :**

      Register-Transfer Level. A hardware-description abstraction expressing
      operations on signals and data transfers between registers, typically
      using Verilog in this project.

   RTOS
      Définition en anglais : Real-Time Operating System. An operating system designed to support
      bounded or predictable timing behavior under specified conditions. The
      core project's bare-metal monitor is not an RTOS.

   RTS
      Définition en anglais : See :term:`CTS / RTS`.

   Runtime
      Configuration FPGA de l'application normale. Le runtime USB ULX5M fourni permet le retour au bootloader par DETACH.

   RV32
      Définition en anglais : The 32-bit RISC-V architecture family, in which integer registers have a
      width of 32 bits. Hazard3 implements RV32, with selected extensions.

   RV32I
      Définition en anglais : The base 32-bit RISC-V integer instruction set. Additional letters or
      extension names identify optional instruction-set features.

   RV64
      Définition en anglais : The 64-bit RISC-V architecture family. A binary compiled for RV64 is not
      generally executable by the RV32 Hazard3 core.

   RX
      Définition en anglais : See :term:`RX / TX`.

   RX / TX
      Définition en anglais : Receive and Transmit. Serial RX receives data and TX sends it. When
      directly connecting compatible UART interfaces, the transmitting signal
      normally connects to the other interface's receiver, with a shared
      ground.

   S-mode
      Définition en anglais : See :term:`Supervisor mode (S-mode)`.

   SAO
      Définition en anglais : Simple Add-On, the connector and add-on ecosystem associated with
      Hackaday events, also known by its original informal name. Supported
      project hardware exposes an I2C-capable add-on interface; consult the
      board pinout.

   SBOM
      Définition en anglais : Software Bill of Materials. An inventory of software components and
      dependencies, useful for licensing, maintenance, and security analysis.

   Scanout
      Définition en anglais : Reading framebuffer data and generating the timed pixel stream sent to a
      display.

   SCK
      Définition en anglais : See :term:`SCLK / SCK`.

   SCL
      Définition en anglais : Serial Clock Line in I2C. Carries clock signaling for bus transfers.

   SCLK
      Définition en anglais : See :term:`SCLK / SCK`.

   SCLK / SCK
      Définition en anglais : Serial clock signal used by interfaces such as SPI. Exact naming depends
      on the device and schematic.

   Screen snip
      Définition en anglais : The project's display-capture workflow that transfers indexed frame and
      palette data to the browser, which reconstructs an image for download.

   SD / SDHC / SDXC
      Définition en anglais : Secure Digital card families: SD, High Capacity, and Extended Capacity.
      Card type and file system are distinct; support depends on initialization
      and filesystem implementation.

   SD card
      Définition en anglais : A removable Secure Digital storage device. Full-size SD and micro-SD are
      physical form factors; capacity class, protocol support, and file system
      must also be considered.

   SD card image
      Définition en anglais : A file representing the contents of an SD card or partition. It differs
      from copying individual application and WAD files to an already formatted
      card.

   SD card SPI mode
      Définition en anglais : A mode of accessing compatible SD cards using SPI-style signaling and
      defined SD commands. It is distinct from the card's native SD bus mode.

   SD command
      Définition en anglais : A protocol request sent to an SD card, such as CMD0 for reset/idle
      initialization. Responses must be interpreted according to the SD
      protocol and mode.

   SDA
      Définition en anglais : Serial Data Line in I2C. Carries address, data, and acknowledgement
      information.

   SDHC
      Définition en anglais : See :term:`SD / SDHC / SDXC`.

   SDK
      Kit de développement logiciel : outils et bibliothèques pour construire
      un logiciel. Le SDK .NET inclut des outils de développement en plus du
      runtime.

   SDR
      Définition en anglais : Single Data Rate in memory-interface discussions. Transfers data once per
      clock cycle, unlike DDR interfaces.

   SDRAM
      Synchronous Dynamic Random-Access Memory. Mémoire volatile synchronisée par une horloge, nécessitant un rafraîchissement périodique.

      **Définition originale (anglais) :**

      Synchronous Dynamic Random Access Memory. DRAM operating with a clocked
      interface. The ULX3S and ULX4M-LS paths use SDR SDRAM, while DDR3 is
      another kind of SDRAM.

   SDRAM row / column
      Définition en anglais : Internal DRAM address organization. Memory controllers handle row
      activation and column accesses according to device-specific timing.

   SDXC
      Définition en anglais : See :term:`SD / SDHC / SDXC`.

   Section
      Définition en anglais : A named region of an object or ELF file, often grouping code or data,
      such as .text, .rodata, .data, and .bss. Sections are not always
      identical to loadable program segments.

   Sector
      Définition en anglais : A unit of storage access, often 512 bytes for logical SD card block
      access. Flash erase sectors can be much larger and are defined by the
      device.

   Secure boot
      Processus de démarrage qui vérifie le firmware selon une politique de confiance avant de l'exécuter. Une signature suffit sans chiffrement; la protection du vérificateur et des ancres de confiance est essentielle.

      **Définition originale (anglais) :**

      A startup process that verifies executable firmware against a configured
      trust policy before allowing it to execute. It can use signatures without
      encryption; security depends on protecting the verifier and trust
      anchors.

   Security policy
      Définition en anglais : Rules specifying which firmware, keys, algorithms, versions, and state
      transitions are permitted. Cryptographic operations enforce only the
      rules implemented and configured.

   Seed
      Définition en anglais : A numerical starting value used by an algorithm. In FPGA place-and-route
      it influences implementation choices, potentially changing timing results
      without changing RTL behavior.

   Seed sweep
      Définition en anglais : Running FPGA implementation repeatedly with different seeds, collecting
      timing and other results. A passing seed is meaningful only for the
      correct device, constraints, and tool configuration.

   Segment
      Définition en anglais : In ELF, a region described by a program header, often representing bytes
      to load into memory. A segment can contain multiple sections.

   Semantics
      Définition en anglais : The meaning or behavior of a language construct, instruction, or
      interface, as distinct from its textual syntax.

   Semihosting
      Définition en anglais : A mechanism by which embedded code requests services from a connected
      host debugger. It is not the same as ordinary UART console output.

   Sequential logic
      Définition en anglais : Digital logic with stored state, generally updated by clocked storage
      elements such as flip-flops.

   SerDes
      Définition en anglais : Serializer/Deserializer. Circuitry converting between parallel and
      high-speed serial data. Some ECP5 variants provide dedicated high-speed
      transceivers; availability depends on the device.

   Serial
      Définition en anglais : Transfer of data sequentially over a communication channel. UART, SPI,
      I2C, and JTAG are serial interfaces with different signaling and
      protocols.

   Serial console
      Définition en anglais : A text-based console carried over a serial connection, often UART through
      a USB bridge. It communicates with firmware, not directly with the host
      shell.

   Serial flash
      Définition en anglais : Flash memory accessed over a serial interface such as SPI or QSPI. It may
      contain FPGA configuration, firmware, or other persistent data.

   Serial number
      Définition en anglais : An identifier assigned to an individual device. It is distinct from a USB
      vendor/product identifier identifying a device type.

   Serializer
      Définition en anglais : Logic converting parallel data into a serial bit stream. Video output
      logic may use serializers to generate high-speed signals from parallel
      pixel values.

   SERV
      Définition en anglais : An open-source bit-serial RISC-V CPU core designed for small hardware
      resource usage. It is distinct from Hazard3 and may be used in related
      examples or generated controller configurations.

   Setup time
      Définition en anglais : Minimum time a data signal must be stable before a sampling clock edge
      for reliable capture.

   SHA
      Définition en anglais : Secure Hash Algorithm, a family of cryptographic hash algorithms. In Git
      discussions, SHA also commonly refers to a commit object identifier; this
      is not automatically a firmware digest.

   SHA-256
      Fonction de hachage cryptographique produisant 256 bits (32 octets). Elle permet de comparer une empreinte calculée à une valeur attendue mais ne prouve pas seule l'origine d'un fichier.

      **Définition originale (anglais) :**

      A SHA-2 cryptographic hash algorithm producing a 256-bit (32-byte)
      digest. Used for checking file integrity and in supported firmware
      verification workflows.

   SHA-384 / SHA-512
      Définition en anglais : SHA-2 algorithms producing 384-bit and 512-bit digests respectively.
      Algorithm choice must match the image format and verifier configuration.

   SHA256
      Définition en anglais : See :term:`SHA-256`.

   Shell
      Définition en anglais : A command interpreter that runs programs and scripts. Bash, PowerShell,
      and cmd.exe have different syntax and behavior.

   ShellCheck
      Définition en anglais : A static analysis tool for shell scripts. Useful for identifying quoting,
      portability, and other issues in project Bash scripts; not required for
      normal operation of a prebuilt FPGA image.

   Sign extension
      Définition en anglais : Expanding a signed binary value by copying its sign bit into new
      high-order bits, preserving its signed numeric value.

   Sign tool
      Définition en anglais : Host-side software that produces a signed firmware image in the expected
      format. Its output depends on the selected algorithm, key, header size,
      and build configuration.

   Signal
      Définition en anglais : A wire-like connection or value representing information in a circuit or
      HDL design. A signal may be one bit or a vector of multiple bits.

   Signature
      Valeur cryptographique calculée avec une clé privée et vérifiée avec la clé publique correspondante. Une signature valide ne prouve pas à elle seule l'autorisation de démarrer sur un appareil.

      **Définition originale (anglais) :**

      See :term:`Digital signature`.

   Signature verification
      Définition en anglais : Checking a digital signature against the expected message or digest and a
      corresponding public key. A mathematically valid signature is trustworthy
      only if the key and verification policy are trusted.

   Signed firmware
      Définition en anglais : A firmware image containing or accompanied by a cryptographic signature.
      It may be readable plaintext or additionally encrypted.

   Signed integer
      Définition en anglais : An integer that can represent negative values. RISC-V integer operations
      interpret signed values using two's-complement representation where
      applicable.

   Simulation
      Définition en anglais : Running a model of hardware or software to test behavior without the
      final physical target. RTL simulation and the native wolfBoot simulator
      test different things.

   Single-step debug
      Définition en anglais : See :term:`Step / single step`.

   Slack
      Définition en anglais : The difference between required and actual timing for a path, according
      to a timing analysis. Negative slack generally indicates a timing
      violation.

   Slot
      Définition en anglais : A defined firmware storage region used by a bootloader, for example an
      active or update image location. Layout and state transitions depend on
      the configured update strategy.

   Smoke test
      Petit test initial qui vérifie le fonctionnement essentiel avant des
      tests plus détaillés.

   SoC
      Définition en anglais : System on Chip. An integrated system containing CPU, memory interfaces,
      peripherals, and interconnect. In this project, the FPGA implements an
      SoC around Hazard3.

   Soft core
      Définition en anglais : See :term:`Soft CPU / soft core`.

   Soft CPU
      Définition en anglais : See :term:`Soft CPU / soft core`.

   Soft CPU / soft core
      Définition en anglais : A processor described as configurable hardware logic and implemented in
      an FPGA, unlike a fixed hard CPU fabricated into a chip. Hazard3 is a
      soft core in this project.

   Software breakpoint
      Définition en anglais : A debugger breakpoint implemented by temporarily replacing an instruction
      with a breakpoint instruction, when writable code and target support
      permit it.

   Solder jumper
      Définition en anglais : A board-level connection intended to be opened or joined by solder to
      select a hardware configuration. Consult the schematic before modifying
      it.

   Source code
      Définition en anglais : Human-readable instructions or hardware descriptions used to build
      software or hardware. Examples include C, Verilog, Python, and Java.

   Source revision
      Définition en anglais : A specific version of source code, usually identified by a Git commit. It
      is more precise than the current name of a moving branch.

   Source tree
      Définition en anglais : The hierarchy of source files and directories in a project checkout.
      Generated build outputs should not be confused with canonical source
      files.

   SP
      Définition en anglais : See :term:`Stack pointer (SP)`.

   Speed grade
      Définition en anglais : A manufacturer's device classification related to guaranteed timing
      characteristics. An FPGA build using a faster grade than the physical
      device can produce misleading passing timing results.

   Sphinx
      Générateur de documentation à partir de sources structurées telles que reStructuredText. Il construit ce site et ses références de glossaire.

      **Définition originale (anglais) :**

      A documentation generator that converts reStructuredText (and optionally
      other formats) into HTML and other outputs. The project's documentation
      uses Sphinx.

   Sphinx extension
      Module Python ajoutant un comportement aux builds Sphinx. L’extension locale de glossaire lie les termes analysés et ajoute les aperçus sans modifier les pages sources.

   SPI
      Définition en anglais : Serial Peripheral Interface. A synchronous serial interface typically
      using clock, chip select, and separate data lines. Used with flash and SD
      cards in supported board configurations.

   SPI flash
      Définition en anglais : See :term:`Serial flash`.

   SPI mode
      Définition en anglais : The combination of SPI clock polarity and phase controlling when data is
      sampled and changed. The controller and peripheral must agree on the
      mode.

   SRAM
      Définition en anglais : Static Random Access Memory. Volatile storage that does not require
      DRAM-style periodic refresh. It can refer to CPU data memory or,
      separately, FPGA configuration memory.

   SRAM maintenance programmer
      Configuration FPGA temporaire pour la maintenance protégée de la flash primaire, non persistante.

   STA
      Définition en anglais : See :term:`Static timing analysis (STA)`.

   Stack
      Définition en anglais : A last-in, first-out storage structure. In firmware, a stack is a memory
      region used for function calls, temporary values, and saved processor
      state.

   Stack pointer (SP)
      Définition en anglais : A CPU register holding the current stack location. The RISC-V ABI names
      register x2 sp.

   Stage
      Définition en anglais : A phase of a process, such as CPU fetch/decode/execute or a boot chain.
      In Git, staging means preparing changes in the index for a commit.

   Staged changes
      Définition en anglais : Changes recorded in Git's index for inclusion in a subsequent commit.
      Additional edits to the working tree are not automatically included.

   Stall
      Définition en anglais : A pause in a CPU pipeline or other data-processing circuit while it waits
      for a dependency or resource.

   Startup code
      Définition en anglais : Low-level instructions executed before the application's main function,
      typically establishing the stack, initializing data, clearing BSS, and
      configuring required processor state.

   State machine (FSM)
      Définition en anglais : A Finite State Machine. Logic or software moving between a finite set of
      states based on inputs and rules. Often used in peripheral and memory
      controllers.

   Static timing analysis
      Définition en anglais : See :term:`Static timing analysis (STA)`.

   Static timing analysis (STA)
      Définition en anglais : Analysis of circuit delays against timing constraints without simulating
      every possible input sequence. Passing STA is essential but does not
      replace functional tests.

   Step / single step
      Définition en anglais : A debugger operation that executes one machine instruction or one
      source-level step and then halts, depending on the requested command.

   Store instruction
      Définition en anglais : A CPU instruction writing register data to memory or a memory-mapped
      device. Its address, width, and alignment follow architecture rules.

   Structural hazard
      Définition en anglais : A CPU pipeline hazard caused by competing instructions needing the same
      hardware resource simultaneously.

   Subdirectory
      Définition en anglais : A directory nested inside another directory. Repository-relative paths
      describe locations independently of the host checkout directory.

   Submodule
      Définition en anglais : A Git mechanism for including another repository at a specifically
      recorded commit. The parent repository tracks the submodule reference,
      not all its internal files.

   Supercon
      Définition en anglais : Hackaday Superconference, an electronics and hardware event associated
      with the project's SAO-related and custom Doom features.

   Supervisor mode (S-mode)
      Définition en anglais : A RISC-V privilege mode typically used for operating-system supervision.
      Do not assume Hazard3 is configured with S-mode support.

   SVF
      Définition en anglais : Serial Vector Format. A textual representation of JTAG operations used by
      compatible programmers and test tools.

   Symbol
      Définition en anglais : A name associated with a program address, function, variable, or other
      object. ELF symbols help debuggers and analysis tools identify code and
      data.

   Symbol table
      Définition en anglais : A collection of symbols and their properties, commonly stored in an ELF
      file. Stripped binaries may omit many symbols.

   Symmetric cryptography
      Définition en anglais : Cryptography using a shared secret key, such as AES or ChaCha20
      encryption. In contrast, public-key signatures use distinct private and
      public keys.

   Symmetric key
      Clé secrète utilisée pour chiffrer et déchiffrer avec un algorithme symétrique. Elle est distincte de la clé publique Ed25519 de vérification de signature.

   Synchronizer
      Définition en anglais : Logic used to reduce metastability risk when sampling signals across
      clock domains. A basic single-bit synchronizer does not guarantee safe
      transfer of arbitrary multi-bit data.

   Synchronous
      Définition en anglais : Coordinated with a clock or a defined timing relationship. Most FPGA
      sequential logic is synchronous; unrelated external signals require
      appropriate synchronization.

   Syntax
      Définition en anglais : Rules governing the valid written structure of a programming language or
      command. Correct syntax does not guarantee correct behavior.

   Synthesis
      Définition en anglais : Converting an HDL design into a logical netlist suitable for
      implementation on an FPGA. Yosys performs this step in the open-source
      ECP5 toolchain.

   sysbus
      Nom de l'objet bus système dans le moniteur Renode. Il dirige les accès
      vers la mémoire et les périphériques modélisés ; ``sysbus.cpu``
      identifie le CPU enregistré sur ce bus.

   Syscall
      Définition en anglais : System call. A software request for a service from an operating system or
      runtime environment. Bare-metal C libraries may require minimal service
      implementations without a full operating system.

   System clock
      Définition en anglais : The main clock used by a system or SoC fabric. Actual signal names and
      relationships to CPU, DRAM, and video clocks depend on the design.

   SystemVerilog
      Définition en anglais : An HDL extending Verilog with additional hardware description and
      verification features. Support for particular constructs depends on the
      tools.

   TAP
      Définition en anglais : Test Access Port. A JTAG interface and state machine that selects and
      controls scan operations.

   Target
      Définition en anglais : The hardware or platform being programmed or debugged. In this project it
      often means a specific FPGA board containing a Hazard3 processor.

   TCK
      Définition en anglais : JTAG Test Clock signal.

   Tcl
      Définition en anglais : Tool Command Language. A scripting language used by OpenOCD configuration
      and some hardware tools.

   TCP
      Définition en anglais : Transmission Control Protocol. A reliable byte-stream network protocol
      used by GDB remote connections to OpenOCD in common workflows.

   TDI
      Définition en anglais : JTAG Test Data In signal, carrying serial data into a device's scan path.

   TDO
      Définition en anglais : JTAG Test Data Out signal, carrying serial data out of a device's scan
      path.

   Terminal
      Définition en anglais : An application that displays text and accepts input. It may host a local
      shell or a serial console; those are different connections.

   Test fixture
      Définition en anglais : Known input data or a controlled environment used to test expected
      behavior. Signed, corrupted, and synthetic firmware images are examples
      in the Ghidra/wolfBoot work.

   Test runner
      Programme qui exécute les tests, collecte leurs résultats et signale la
      réussite ou l’échec. Renode fournit renode-test pour les suites Robot.

   Test signing key
      Définition en anglais : A key used in educational or automated testing. Publicly distributed
      sample private keys are unsuitable as trust anchors for production
      devices.

   Test vector
      Définition en anglais : A specific input and expected output used to validate a function,
      protocol, or cryptographic algorithm.

   Testbench
      Définition en anglais : A simulation environment that drives an HDL design with test inputs and
      checks its outputs.

   Text editor
      Définition en anglais : An application for creating and modifying text and source files. It
      should preserve the project's intended encoding and line endings.

   Threat model
      Définition en anglais : A description of which attackers, capabilities, and assets a security
      design intends to address. A secure-boot example loaded through
      unrestricted JTAG demonstrates verification, not necessarily resistance
      to physical attackers.

   Throughput
      Définition en anglais : The quantity of work or data transferred per unit time, distinct from the
      latency of a single operation.

   Tigard
      Définition en anglais : An open hardware USB multi-protocol debug adapter based on an FTDI
      FT2232H, used in related FPGA programming workflows.

   Timeout
      Définition en anglais : A limit on how long a tool or circuit waits for a response. A timeout
      reports missing progress, not necessarily its underlying cause.

   Timing closure
      Définition en anglais : Achieving all required implementation timing constraints on the correct
      FPGA and speed grade. Merely generating a bitstream does not demonstrate
      timing closure.

   Timing constraint
      Définition en anglais : A requirement on signal or clock timing, such as a target clock frequency
      or input/output delay. Correct constraints are essential for meaningful
      timing reports.

   Timing report
      Définition en anglais : A tool-generated analysis of clock frequencies, path delays, slack, and
      timing violations. Interpret it using the actual device and constraints.

   Timing violation
      Définition en anglais : A timing path failing a specified requirement. A design may appear to
      function despite a violation, but reliable operation is not established.

   Tiny Tapeout
      Définition en anglais : An educational chip-design initiative that allows small digital designs
      to share an ASIC fabrication project. The related ULX3S workflow lets
      learners implement suitable designs in an FPGA for experimentation.

   TLV
      Type-Length-Value, représentation d'un champ par son type, sa longueur et sa valeur. Le manifeste wolfBoot utilise des champs TLV pour les métadonnées.

      **Définition originale (anglais) :**

      Type-Length-Value. A data encoding containing an identifier, a length,
      and the value bytes. wolfBoot uses TLVs for image metadata; parse them
      using the correct format and bounds checks.

   TMDS
      Définition en anglais : Transition-Minimized Differential Signaling. The signaling/encoding used
      by DVI and compatible HDMI video paths. Project implementations generate
      timed digital video from pixel data.

   TMS
      Définition en anglais : JTAG Test Mode Select signal, controlling the TAP state machine.

   Tool version
      Définition en anglais : The release or revision of a build or analysis tool. Changes in tool
      versions can affect available options, generated results, and timing.

   Toolchain
      Définition en anglais : A group of tools working together to build or analyze an artifact. The
      FPGA, RISC-V firmware, documentation, and Ghidra extension each have
      their own toolchains.

   Top-level module
      Définition en anglais : The root HDL module representing the complete design for a synthesis run.
      It instantiates or connects lower-level modules and board ports.

   TPM
      Définition en anglais : Trusted Platform Module. A security component providing defined
      operations such as protected keys, measurements, and attestation. Adding
      a TPM does not by itself enforce secure boot.

   Trace
      Définition en anglais : A record of signal transitions, protocol events, or instruction
      execution. A logic-analyzer trace and a CPU instruction trace are
      different types of evidence.

   Transaction
      Définition en anglais : A defined communication operation, such as a bus read or write, which can
      take multiple signal phases or clock cycles.

   Transceiver
      Définition en anglais : Circuitry capable of transmitting and receiving signals. Dedicated FPGA
      high-speed serial transceivers differ from general-purpose I/O pins.

   Trap
      Définition en anglais : A RISC-V transfer of control to a handler in response to an exception or
      interrupt.

   Tri-state
      Définition en anglais : A digital output capability with low, high, and high-impedance states.
      Common on shared or bidirectional external interfaces.

   TRNG / RNG
      Définition en anglais : True Random Number Generator and Random Number Generator.
      Security-sensitive keys and nonces need randomness meeting the relevant
      cryptographic requirements; an FPGA placement seed is not a cryptographic
      key.

   Truncation
      Définition en anglais : Removing high-order bits, low-order bits, or trailing data depending on
      context. In a firmware parser, truncation can mean required bytes are
      missing.

   Trust anchor
      Définition en anglais : A key or other trusted initial reference used to validate additional
      information. A secure-boot public key must be protected against
      unauthorized replacement.

   TTL
      Définition en anglais : Transistor-Transistor Logic, also commonly used informally for
      logic-level serial signaling. Verify actual voltage levels; TTL-level
      UART is not electrically equivalent to RS-232.

   TTY
      Définition en anglais : A Unix/Linux terminal or serial device interface. USB serial adapters may
      appear as /dev/ttyUSB0 or /dev/ttyACM0.

   Two's complement
      Définition en anglais : A binary representation of signed integers in which the highest bit has
      negative weight. In 32 bits the signed range is -2147483648 to
      2147483647.

   TX
      Définition en anglais : See :term:`RX / TX`.

   U-mode
      Définition en anglais : See :term:`User mode (U-mode)`.

   UART
      Universal Asynchronous Receiver/Transmitter, interface série asynchrone. Elle permet de communiquer avec le moniteur et de transférer des données selon la configuration de la carte.

      **Définition originale (anglais) :**

      Universal Asynchronous Receiver/Transmitter. A serial interface sending
      bytes with start and stop bits without a shared clock. Used for the
      monitor console and application uploads.

   UART console
      Définition en anglais : See :term:`Serial console`.

   UART uploader
      Définition en anglais : Host-side software transferring an application, WAD, or other supported
      data to the monitor over a serial link. It is not an FPGA programmer.

   Ubuntu
      Définition en anglais : A Linux distribution used for the project's build environment, including
      Ubuntu running under WSL on Windows.

   ULX3S
      Définition en anglais : An open FPGA development board family using Lattice ECP5 devices.
      Different variants have different FPGA capacities and may have different
      external memory configurations.

   ULX3S 12F / 45F / 85F
      Définition en anglais : ULX3S variants named for their approximate FPGA logic-density class.
      Supported project builds must select the correct device, memory profile,
      package, and speed grade.

   ULX4M
      Définition en anglais : An FPGA compute-module board family used in the project. Its board
      revision and suffix determine physical hardware features; see the
      hardware guide for exact compatibility.

   ULX4M-LD
      Définition en anglais : The ULX4M variant used by the project's DDR3 memory path. The project
      uses LiteDRAM for its external memory controller.

   ULX4M-LS
      Définition en anglais : The ULX4M variant used by the project's SDR SDRAM path. Do not use a
      DDR3-specific bitstream or memory configuration for this board.

   ULX5M-GS
      Définition en anglais : A related FPGA board based on Cologne Chip GateMate hardware. It appears
      in separate bootloader experiments and is not interchangeable with the
      ECP5-based ULX3S or ULX4M project targets.

   Unit test
      Définition en anglais : A test focused on a small software component or hardware function in
      isolation from the full system.

   Unsigned integer
      Définition en anglais : A binary integer interpreted as nonnegative. For an unsigned 32-bit
      integer, the range is 0 through 4294967295.

   Update partition
      Définition en anglais : A storage region holding a candidate firmware update before or during a
      bootloader's update procedure. Its contents may be signed and optionally
      encrypted depending on configuration.

   Upstream
      Définition en anglais : The original or authoritative source project from which a fork or
      dependency is derived. An upstream feature may not be present in the
      pinned local submodule revision.

   URI / URL
      Définition en anglais : Uniform Resource Identifier and Uniform Resource Locator. Web addresses
      are URLs; the project's documentation and Device Tool are accessed
      through such addresses.

   USB
      Définition en anglais : Universal Serial Bus. The host connection used by programming adapters,
      serial bridges, and supported browser interfaces.

   USB bridge
      Définition en anglais : A device translating USB communication to another interface such as UART
      or JTAG. It may expose one or more interfaces with different drivers.

   USB CDC
      Définition en anglais : USB Communications Device Class. Certain devices expose serial-like
      functionality through CDC; not every USB-to-UART bridge implements the
      CDC class.

   USB class
      Définition en anglais : A standardized category of USB device functionality, such as CDC or DFU.
      Some debug adapters instead use vendor-specific interfaces.

   USB driver
      Définition en anglais : Operating-system software exposing a USB device or interface to host
      applications. A serial-port driver and WinUSB may expose different access
      methods.

   USB enumeration
      Définition en anglais : The host's process of detecting and identifying a USB device and its
      interfaces. Enumeration does not establish that firmware execution or
      target JTAG access works.

   USB passthrough
      Définition en anglais : Making a physical USB device available to a virtual machine or another
      environment. Support varies by host, virtualization layer, and USB
      device.

   USB UART
      Définition en anglais : See :term:`USB bridge`.

   USB VID / PID
      Définition en anglais : USB Vendor ID and Product ID. Numbers used by the host to identify a type
      of USB device; they are not the same as a unique serial number or a JTAG
      IDCODE.

   USB-C
      Définition en anglais : A reversible USB connector specification. Connector shape alone does not
      determine supported data, power, or alternate-mode functionality.

   User mode (U-mode)
      Définition en anglais : A lower RISC-V privilege mode intended for less-privileged software.
      Availability depends on the processor configuration and system design.

   UTF-8
      Définition en anglais : A variable-length character encoding compatible with ASCII for basic
      English text. Preserve repository encoding conventions when editing
      files.

   Variable
      Définition en anglais : A named software value or storage location whose contents may change. In
      HDL the storage or combinational behavior depends on the declaration and
      logic.

   VCC
      Définition en anglais : See :term:`VCC / VDD`.

   VCC / VDD
      Définition en anglais : Common schematic labels for positive supply rails. Their actual voltages
      depend on the circuit and must be checked before connecting external
      hardware.

   VCD
      Définition en anglais : Value Change Dump. A simulation waveform file format. See :term:`.vcd`.

   VCP
      Définition en anglais : See :term:`Virtual COM Port (VCP)`.

   VDD
      Définition en anglais : See :term:`VCC / VDD`.

   Verification
      Définition en anglais : Checking whether a design, program, or image meets defined requirements.
      Functional simulation, timing analysis, regression testing, and
      cryptographic verification address different properties.

   Verilator
      Définition en anglais : An open-source tool that compiles supported Verilog and SystemVerilog
      designs into executable simulation models and provides lint capabilities.

   Verilog
      Langage de description matérielle utilisé pour spécifier et simuler des circuits numériques. Le RTL synthétisable décrit du matériel, non une suite d'instructions exécutées par Hazard3.

      **Définition originale (anglais) :**

      A hardware description language used for the processor integration and
      FPGA logic. Unlike C, Verilog can describe parallel hardware that
      operates simultaneously.

   Version control
      Définition en anglais : Tracking changes to source and related files over time. Git is the
      version-control system used by the project.

   Version string
      Définition en anglais : Human-readable text identifying a software, firmware, tool, or image
      version. It is distinct from a cryptographically enforced version field
      or Git commit identifier.

   VexRiscv
      Définition en anglais : An open-source configurable RISC-V CPU generated using SpinalHDL. It is
      distinct from Hazard3 and may appear in related LiteX configurations.

   VHDL
      Définition en anglais : VHSIC Hardware Description Language, where VHSIC stands for Very High
      Speed Integrated Circuit. An HDL distinct from Verilog.

   VID
      Définition en anglais : See :term:`USB VID / PID`.

   Virtual address
      Définition en anglais : An address interpreted through an address-translation mechanism.
      Bare-metal systems without virtual-memory translation generally use
      physical or directly mapped addresses.

   Virtual COM Port (VCP)
      Définition en anglais : A USB driver interface presenting a device as a serial port on the host,
      such as an FTDI virtual COM port.

   Virtual LED
      État logique de LED modélisé, inspectable ou vérifiable sans matériel
      physique ni représentation graphique de la carte.

   Virtual machine (VM)
      Définition en anglais : A software-managed computer environment running a guest operating system.
      USB and timing-sensitive hardware access may differ from a native host.

   Virtual memory
      Définition en anglais : An address abstraction supported by appropriate hardware and software,
      commonly using an MMU. It is not implied by the use of external RAM or a
      linker script.

   Virtual platform
      Modèle logiciel d’un ordinateur comprenant CPU, mémoire et certains
      périphériques. Il peut exécuter le firmware sans carte physique.

   Visual Studio
      Définition en anglais : Microsoft's integrated development environment. Used for native Windows
      host builds and certain debugging workflows; normal project FPGA builds
      use the documented Linux/WSL toolchain.

   Visual Studio Code (VS Code)
      Définition en anglais : A separate cross-platform editor from Microsoft, with extensions and
      integrated terminal support. It is not the same application or compiler
      as Visual Studio.

   VisualGDB
      Définition en anglais : A Visual Studio extension for embedded and cross-platform debugging and
      development, including relevant GDB-based workflows.

   VM
      Définition en anglais : See :term:`Virtual machine (VM)`.

   Volatile memory
      Définition en anglais : Memory whose contents are lost when power is removed, such as ordinary
      RAM or FPGA configuration SRAM.

   Voltage rail
      Définition en anglais : A power supply distribution network providing a particular voltage to
      components. Different FPGA core, I/O, and memory rails may have different
      voltage requirements.

   VS Code
      Définition en anglais : See :term:`Visual Studio Code (VS Code)`.

   VSYNC
      Définition en anglais : See :term:`HSYNC / VSYNC`.

   vvp
      Définition en anglais : The Icarus Verilog runtime used to execute compiled simulation models.

   WAD
      Format d'archive des ressources Doom (Where's All the Data). Un WAD contient des entrées appelées lumps; les IWAD et PWAD ont des rôles différents.

      **Définition originale (anglais) :**

      Doom resource archive format, commonly expanded as Where's All the Data?
      Contains data entries called lumps. IWAD and PWAD identify different
      archive roles.

   WAD uploader
      Définition en anglais : A host utility or browser operation that transfers supported Doom
      resource data to the target's configured storage or memory region.

   Wait state
      Définition en anglais : An extra cycle or delay inserted when a memory or peripheral cannot
      respond immediately to a transaction.

   Warm boot
      Définition en anglais : Restarting a system without removing power. It may preserve some memory
      or hardware state, depending on reset and boot logic.

   Watchdog timer
      Définition en anglais : A timer designed to reset or signal a system if software fails to service
      it as required. Availability depends on the hardware design.

   Watchpoint
      Définition en anglais : A debugger condition that stops execution when a selected memory address
      or expression is accessed or changed, subject to target debug
      capabilities.

   Waveform
      Définition en anglais : A representation of how a signal changes with time. Simulation waveforms
      help diagnose digital hardware behavior.

   Web browser
      Définition en anglais : A host application rendering web pages and executing browser-side code.
      The Device Tool depends on supported browser APIs and user-granted device
      access.

   Web Serial
      Définition en anglais : A browser API allowing authorized web applications to communicate with
      supported serial ports. The project uses it for console and upload
      operations.

   WebUSB
      Définition en anglais : A browser API allowing authorized web applications to communicate with
      compatible USB devices or interfaces. The project uses it for supported
      FPGA programming operations.

   WebUSB flasher
      Définition en anglais : The project's browser-based FPGA programming feature for supported
      hardware. Temporary SRAM programming is not necessarily persistent flash
      programming.

   Windows host
      Définition en anglais : A computer running Windows and native tools such as PowerShell, a
      browser, Visual Studio, or Windows OpenOCD/GDB. WSL processes use a Linux
      environment even on the same PC.

   WinUSB
      Définition en anglais : A Microsoft USB driver enabling compatible user-mode applications to
      access USB interfaces. It may be required for a project's browser
      programmer, depending on the device and Windows driver configuration.

   Wishbone
      Définition en anglais : An open hardware interconnect specification used in FPGA systems,
      including relevant LiteX components. It is distinct from AHB and APB.

   WOLF
      Définition en anglais : The four-byte ASCII magic marker used at the start of the relevant
      plaintext wolfBoot firmware image format. It identifies a candidate
      format but does not verify its authenticity.

   wolfBoot
      Chargeur de démarrage sécurisé libre pour systèmes embarqués, développé par wolfSSL. Il vérifie les images de firmware selon sa configuration. L'extension Ghidra associée analyse le format; elle ne remplace pas le chargeur exécuté sur le matériel.

      **Définition originale (anglais) :**

      An embedded secure bootloader from wolfSSL that can verify firmware
      images and support selected update and encryption configurations. The
      project's educational examples explore it separately from the ordinary
      resident monitor boot flow.

   wolfBoot simulator
      Définition en anglais : A host-side build used to exercise wolfBoot logic without the final
      embedded target. A native Windows or Linux simulation does not establish
      RISC-V execution or board-level security behavior.

   wolfCOSE
      Définition en anglais : A wolfSSL project implementing CBOR Object Signing and Encryption
      functionality. It may appear as a dependency in relevant source trees;
      that does not imply that all wolfBoot images use COSE.

   wolfCrypt
      Définition en anglais : The cryptographic library underlying wolfSSL's cryptographic operations,
      including supported hashes, signatures, and encryption algorithms.

   wolfHAL
      Définition en anglais : A hardware abstraction project in the wolfSSL ecosystem, providing
      interfaces for supported hardware and platform services. Its use and
      target support depend on the selected revision and integration.

   wolfHSM
      Définition en anglais : A wolfSSL hardware security module software framework supporting defined
      client/server cryptographic services. Running it in simulation does not
      make the host a tamper-resistant HSM.

   wolfPKCS11
      Définition en anglais : A wolfSSL implementation of the PKCS #11 cryptographic token API. It is
      distinct from wolfBoot's image format.

   wolfPSA
      Définition en anglais : A wolfSSL project implementing PSA Crypto-related interfaces.
      Availability and integration depend on the selected source revision.

   wolfSSL
      Définition en anglais : The company and name of its embedded TLS library, associated with
      wolfCrypt and related embedded security projects including wolfBoot.

   wolfTPM
      Définition en anglais : A wolfSSL library providing TPM 2.0 communication and functionality on
      supported platforms. TPM use is separate from ordinary wolfBoot signature
      verification.

   Word
      Définition en anglais : A context-dependent unit of data. In RV32 programming a word is typically
      32 bits (four bytes); other systems may use different word sizes.

   Working tree
      Définition en anglais : The files currently checked out in a Git repository, including local
      edits. It can differ from the staged index and the latest commit.

   Workspace
      Définition en anglais : A directory or development-environment grouping containing source, build
      files, and related project resources.

   Write-back
      Définition en anglais : A policy or operation writing modified information back to a destination,
      for example a CPU cache or buffer. Its exact meaning depends on the
      subsystem.

   WSL
      Windows Subsystem for Linux, environnement Linux sous Windows. Les scripts de compilation FPGA et RISC-V du projet utilisent Ubuntu/Bash sous WSL sur les hôtes Windows.

      **Définition originale (anglais) :**

      Windows Subsystem for Linux. Allows Linux environments such as Ubuntu to
      run on Windows. The project uses WSL/Bash for normal source builds on
      Windows and explicit native Windows tools where required.

   WSL 1 / WSL 2
      Définition en anglais : Two WSL architectures. WSL 1 translates Linux system calls; WSL 2 uses a
      lightweight virtualized Linux kernel. Filesystem behavior, USB access,
      and supported features differ.

   WSL1
      Définition en anglais : See :term:`WSL 1 / WSL 2`.

   WSL2
      Définition en anglais : See :term:`WSL 1 / WSL 2`.

   XIP
      Définition en anglais : Execute In Place. Running instructions directly from executable storage,
      such as mapped flash, instead of first copying the entire program into
      RAM. It requires suitable hardware mapping and format support.

   XLEN
      Définition en anglais : The width of RISC-V integer registers, in bits. XLEN is 32 for RV32 and
      64 for RV64.

   XOR
      Définition en anglais : Exclusive OR. A logic operation producing true when its two binary inputs
      differ. Common in digital circuits and cryptographic algorithms.

   xPack
      Définition en anglais : A distribution and packaging ecosystem providing development tools
      including RISC-V GCC, GDB, and OpenOCD builds. The project's native
      Windows workflows may use xPack executables.

   YAML
      Définition en anglais : A text-based structured data format used for configuration, including
      GitHub Actions workflows. Indentation is significant.

   Yosys
      Outil libre de synthèse logique qui transforme notamment du RTL Verilog en représentation matérielle pour l'implémentation FPGA.

      **Définition originale (anglais) :**

      An open-source hardware synthesis framework. Converts supported RTL into
      a netlist for FPGA implementation; it does not compile C firmware.

   Zadig
      Définition en anglais : A Windows utility for installing or selecting USB drivers for a device
      interface, including WinUSB. Select the exact intended interface;
      changing the wrong driver can disrupt other operations.

   Zba
      Extension RISC-V de génération d'adresses, dont les additions avec
      décalage comme SH2ADD. Voir :term:`Zba / Zbb / Zbs`.

   Zba / Zbb / Zbs
      Définition en anglais : RISC-V bit-manipulation extension subsets for address generation, basic
      bit manipulation, and single-bit operations respectively. Confirm actual
      enabled extensions in the core configuration.

   Zbb
      Extension RISC-V de manipulation de bits de base, dont le comptage
      des bits à un (CPOP). Voir :term:`Zba / Zbb / Zbs`.

   Zbs
      Extension RISC-V d'opérations sur un bit, dont la mise à un (BSET).
      Voir :term:`Zba / Zbb / Zbs`.

   Zero extension
      Définition en anglais : Expanding an unsigned binary value by filling new high-order bits with
      zeros.

   Zero wait state
      Définition en anglais : A transaction completed without additional waiting beyond the interface's
      normal timing. This does not imply zero physical delay.

   Zicsr
      Définition en anglais : The RISC-V standard extension defining CSR access instructions.

   Zifencei
      Définition en anglais : The RISC-V standard extension defining instruction-fetch synchronization
      through FENCE.I. System-level behavior matters when code is modified or
      loaded before execution.

   ZIP
      Définition en anglais : An archive format that can bundle and compress files while retaining
      directory structure. A ZIP is not inherently a firmware image; extract
      the intended artifacts before use.
