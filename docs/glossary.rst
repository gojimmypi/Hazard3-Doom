.. _hazard3-doom-glossary:

Glossary
========

This glossary explains terminology used in Hazard3-Doom and its related
educational examples. It assumes no previous experience with FPGA development,
RISC-V processors, embedded programming, debugging, or firmware security.
Definitions explain both the general meaning and, where applicable, how the
term is used in this project.

Use the documentation search or your browser's find command to locate a term.
Entries include abbreviations, tools, file extensions, and alternative names.
Terms covering optional hardware, experimental examples, or upstream features
do not imply that those features are enabled in every project build. Consult
the board profile, source revision, and relevant guide for exact support.

Related documentation:

* :doc:`architecture/hazard3/index` - processor and instruction architecture.
* :doc:`architecture/system` - overall hardware and software organization.
* :doc:`architecture/memory-map` - processor address regions.
* :doc:`reference/index` - commands, scripts, board profiles, and timing.
* :doc:`user-guide/index` - loading, debugging, and operating the system.
* :doc:`getting-started/index` - tools and build prerequisites.
* :doc:`walkthroughs/renode` - Functional simulation and regression testing.

Terms
-----

.. glossary::

   .bat / .cmd
      Windows command-script extensions. These scripts normally run under
      cmd.exe; PowerShell and Bash scripts use different syntax.

   .bin
      Binary file. Contains bytes rather than human-readable source code. Its
      meaning depends on the producer: it may be raw firmware, a flash dump, or
      a signed image. The extension alone does not identify its format or load
      address.

   .bit
      FPGA bitstream file. Contains configuration information for the FPGA, not
      ordinary RISC-V machine instructions. Use an image built for the exact
      FPGA and board profile.

   .bss
      A program section containing zero-initialized or initially uninitialized
      static storage. Startup code normally clears it; a raw firmware file need
      not contain every zero byte.

   .c
      C source file. Contains functions, data, and other C language
      declarations that a compiler translates into target machine code.

   .cfg
      Configuration file. For example, an OpenOCD configuration identifies a
      debug adapter and target and sets up the JTAG connection.

   .data
      An executable section containing initialized writable data. Startup code
      may copy its initial contents from the load location into working RAM.

   .elf
      Executable and Linkable Format file. May contain executable sections,
      addresses, symbols, and debugging information. See :term:`ELF`.

   .exe
      A Windows executable filename extension. A native Windows executable is
      intended for the host rather than the Hazard3 RV32 target.

   .gitmodules
      A Git configuration file recording submodule paths and repository URLs,
      and sometimes optional branch settings. The actual pinned commit is
      stored separately as a gitlink.

   .h
      C or C++ header file, usually containing declarations, constants, type
      definitions, and macros shared by source files.

   .h3img
      Filename extension for a Hazard3-Doom loadable application image. See
      :term:`H3IMG`.

   .hex
      A file often containing hexadecimal data, such as Intel HEX records.
      Check the expected format before loading it; an ASCII hex dump is not
      necessarily an Intel HEX file.

   .json
      JSON data file. Used for structured information such as tool reports or
      metadata. See :term:`JSON`.

   .ld
      Common extension for a linker script, which describes the placement of
      program sections in memory.

   .lpf
      Lattice Preference File. Describes physical pin assignments and other
      constraints for a Lattice FPGA design. See :term:`LPF`.

   .map
      Linker map file. Lists output sections, symbol addresses, and memory
      usage; useful for locating code and checking that firmware fits.

   .md
      Markdown documentation file. See :term:`Markdown`.

   .NET
      Microsoft managed-code development platform. Renode uses its runtime on
      the host; the RISC-V guest does not execute .NET code.

   .o
      Object file. Contains compiled or assembled code and data before the
      final link step.

   .ps1
      PowerShell script file. Run it with PowerShell, not Bash.

   .py
      Python source or script file. Run it with an appropriate Python
      interpreter.

   .repl
      Renode platform description file. Declares modeled CPUs, memory ranges,
      peripherals and their connections.

   .resc
      Renode script containing Monitor commands, for example to create a
      machine, load platform descriptions and load firmware.

   .robot
      Robot Framework test suite source. Renode uses keyword-driven
      assertions to check registers, memory and virtual peripherals.

   .rodata
      Read-only data section of a compiled program, commonly holding constants
      and string literals.

   .rst
      reStructuredText documentation file, used by Sphinx to generate the
      project documentation.

   .S / .s
      Assembly source file. With GCC, uppercase .S normally receives C
      preprocessing before assembly; lowercase .s normally does not.

   .sh
      Shell script file. Project Bash scripts normally run under Linux or
      Ubuntu in WSL, not directly in PowerShell.

   .svf
      Serial Vector Format file. Describes JTAG operations that a compatible
      programming tool can execute.

   .text
      An executable's conventional code section, typically containing machine
      instructions.

   .v
      Verilog source file describing digital hardware.

   .vcd
      Value Change Dump file. Records simulated signal changes over time for
      inspection in a waveform viewer.

   .vh
      Verilog header or include file, often defining shared constants and
      macros.

   .vhd / .vhdl
      VHDL hardware description source file.

   .wad
      Doom resource archive. See :term:`WAD`, :term:`IWAD` and :term:`PWAD`.

   .yml / .yaml
      YAML configuration file. GitHub Actions workflow definitions use this
      format.

   0b
      Prefix commonly used for binary numbers in languages and tools that
      support it. For example, 0b1010 represents decimal 10.

   0x
      Prefix for hexadecimal numbers. For example, 0x100 equals decimal 256.
      Memory addresses and register values are frequently written in this
      notation.

   8-bit / 16-bit / 32-bit / 64-bit
      The number of bits in a quantity, register, address, data transfer, or
      other object. These widths are independent; a 32-bit CPU can access an
      8-bit peripheral or memory over a wider physical bus.

   8N1
      A UART frame setting of eight data bits, no parity, and one stop bit. It
      is not a baud rate.

   A extension
      The RISC-V standard atomic instruction extension. The full A extension
      and its component subsets should not be assumed to be enabled on every
      Hazard3 build.

   ABI
      Application Binary Interface. Rules governing how compiled code works
      together, including register use, argument passing, data layout, and
      stack alignment. Hazard3 firmware must use an ABI compatible with its
      RV32 target.

   ACK
      Acknowledgement. A protocol response indicating receipt or acceptance.
      For I2C, the receiver signals acknowledgement by pulling SDA low during
      the ninth clock pulse.

   Active high / active low
      A signal whose asserted state is high or low, respectively. A signal
      named reset_n is commonly active low, but the schematic or RTL defines
      its actual behavior.

   Address
      A number identifying a location in a processor's memory or peripheral
      address space. A hexadecimal address is not necessarily a physical chip
      pin or file offset.

   Address bus
      Signals that identify the memory location or peripheral register being
      accessed.

   Address decoding
      Hardware logic that selects a memory or peripheral according to the CPU
      address.

   Address space
      The range of addresses a processor or bus interface can represent. Only
      some addresses may correspond to implemented memory or devices.

   AES
      Advanced Encryption Standard. A symmetric block cipher. Its presence in a
      cryptographic library does not imply that every wolfBoot configuration
      uses it.

   AES-128
      AES encryption using a 128-bit (16-byte) symmetric key. The supported wolfBoot AES-CTR key file also contains a 16-byte IV.

   AES-256
      AES encryption using a 256-bit (32-byte) symmetric key. The supported wolfBoot AES-CTR key file also contains a 16-byte IV.

   AES-CTR
      AES in counter mode. It encrypts data using a keystream derived from AES and a counter; encryption alone does not authenticate ciphertext.

   AHB
      Advanced High-performance Bus, part of Arm's AMBA family of bus
      specifications. Hazard3 uses an AHB-family interface to access system
      memory and peripherals.

   AHB address phase
      The part of an AHB transaction carrying the address and control
      information. It may overlap the data phase of a different transaction.

   AHB data phase
      The part of an AHB transaction in which read or write data is transferred
      and the response is completed according to the bus protocol.

   AHB-Lite
      A simplified AHB protocol for single-master bus segments. It supports
      pipelined address and data phases and is used in Hazard3 integrations.

   AHB-to-APB bridge
      Logic translating transactions on an AHB bus into APB transactions for
      simpler peripheral registers.

   Alias
      An alternative name or mapping. A shell alias names a command; a memory
      alias exposes the same underlying resource at different addresses.

   ALU
      Arithmetic Logic Unit. CPU hardware that performs operations such as
      addition, subtraction, bitwise logic, and comparisons.

   AMBA
      Advanced Microcontroller Bus Architecture. A family of hardware
      interconnect specifications that includes AHB and APB. An open RISC-V
      processor can use these bus protocols without using an Arm CPU.

   Anti-rollback
      A security policy preventing installation or execution of firmware
      versions older than an allowed minimum. A signed older image may still be
      authentic, so version enforcement is separate from signature
      verification.

   APB
      Advanced Peripheral Bus. A simple AMBA bus suited to low-complexity
      control and status registers such as GPIO and timers.

   APB setup / access phase
      APB transfers use a setup phase followed by an access phase. The selected
      peripheral may extend the transfer when supported by the interface.

   API
      Application Programming Interface. A defined way for software components
      to communicate. Examples include DoomGeneric platform functions, Python
      libraries, and browser USB APIs.

   Application Binary Interface
      See :term:`ABI`.

   Application Programming Interface
      See :term:`API`.

   Architecture
      The organization of a system. In CPU discussions it may refer to the
      instruction set; in system discussions it may refer to how CPU, memory,
      buses, and peripherals connect.

   Archive
      A file that groups other files together, often compressed. ZIP archives
      are used to distribute project files and build outputs.

   Argument
      A value passed to a function or a command. On a command line, arguments
      include filenames, values, and options.

   Arithmetic Logic Unit
      See :term:`ALU`.

   Arithmetic shift
      A bit shift that, for a signed right shift, preserves the sign by filling
      with the original sign bit. Compare with a logical shift.

   ASCII
      American Standard Code for Information Interchange. A 7-bit character
      encoding covering English letters, digits, punctuation, and control
      characters. ASCII text is also valid UTF-8.

   ASIC
      Application-Specific Integrated Circuit. A chip fabricated for a
      particular hardware design, unlike an FPGA that can be reconfigured after
      manufacture.

   Assembler
      A tool that converts assembly language into machine instructions and
      object files.

   Assembly language
      Textual representation of processor instructions, often using mnemonics
      such as add or lw. RISC-V assembly describes CPU operations, not FPGA
      logic.

   Assertion
      A condition checked by software or a hardware simulator. A failed
      assertion indicates a violated assumption or expected property.

   Asynchronous
      Not governed by the same clock or not waiting for a shared operation to
      complete. UART communication and signals crossing unrelated FPGA clock
      domains are common examples.

   Atomic operation
      An operation that appears indivisible to relevant observers. RISC-V
      atomic instructions and platform-specific synchronization support depend
      on the selected configuration.

   Authentication
      Establishing identity or origin relative to a trusted reference.
      Secure-boot signature checks authenticate firmware relative to the
      configured signing key and policy.

   Authenticity
      The property that information originates from an authorized or expected
      source. It is distinct from confidentiality and accidental-error
      detection.

   Automatic glossary linking
      Adding links to eligible glossary terms during documentation generation. Hazard3-Doom links the first eligible occurrence per page by default.

   Backpressure
      A mechanism by which a receiver tells a sender to slow down or wait until
      it can accept more data.

   Bandwidth
      The amount of data an interface can transfer per unit time under
      specified conditions. Theoretical bandwidth and measured effective
      throughput can differ.

   Bank
      A separately organized part of a memory or I/O resource. SDRAM banks and
      FPGA I/O voltage banks are different concepts.

   Bare metal
      Software running directly on a processor without a general-purpose
      operating system. The project's monitor and many example programs run
      this way.

   Base address
      The starting address of a memory or peripheral region. Add a documented
      register offset to its peripheral base to obtain the register address.

   Bash
      Bourne Again SHell. A command interpreter used by the project's Linux and
      WSL build scripts.

   Batch file
      A Windows command script, commonly ending in .bat or .cmd, interpreted by
      cmd.exe.

   Baud rate
      Number of signaling symbols per second. For conventional binary UART
      signaling, it equals the raw bit rate; start and stop bits reduce useful
      data throughput.

   Benchmark
      A program or procedure used to measure performance under defined
      conditions. CoreMark is a CPU benchmark; its score is not the same as
      Doom frame rate.

   BGA
      See :term:`QFN / BGA / CABGA`.

   Big endian
      Byte order in which the most significant byte of a multi-byte value
      occupies the lowest address. Compare with :term:`Little endian`.

   Binary
      Base-2 representation using digits 0 and 1, or a file containing
      machine-oriented bytes. Context determines the meaning.

   Binary digit
      See :term:`Bit`.

   Bit
      Binary digit, either 0 or 1. The smallest conventional unit of digital
      information.

   Bit field
      A group of bits within a larger value, such as the enable or status field
      in a peripheral register.

   Bit mask
      A value used with bitwise operations to select, set, clear, or test
      particular bits.

   Bit-banging
      Implementing a communication protocol by directly controlling and
      sampling pins in software or simple logic rather than using a dedicated
      controller.

   Bitstream
      Configuration data that tells an FPGA how to connect and configure its
      internal hardware resources. It creates the hardware on which the RISC-V
      firmware runs.

   Bitwise operation
      An operation performed independently on individual bits, such as AND, OR,
      XOR, NOT, or masking. Common when controlling peripheral registers.

   Blanking interval
      The part of a video line or frame outside the active visible pixels. It
      is still part of the display timing and contributes to the required pixel
      clock.

   Blinky
      A small test program or hardware design that changes LEDs in a
      recognizable pattern. It provides a simple way to confirm programming,
      clocking, execution, and GPIO behavior.

   Blinky example
      See :term:`Blinky`.

   Block RAM
      Dedicated on-chip FPGA memory blocks. Also called embedded block RAM or
      EBR on Lattice ECP5 devices. Useful for boot code, buffers, and small
      memories.

   BOM
      Bill of Materials. A list of components needed to assemble hardware. In
      text-encoding discussions, BOM instead means Byte Order Mark; do not
      confuse the two.

   BOM (byte order mark)
      A byte sequence at the start of some Unicode text files identifying
      encoding or byte order. Source and documentation should preserve their
      intended encoding.

   Boolean
      A value or expression representing true or false. Digital hardware often
      represents these states with 1 and 0.

   Boot
      Starting a system and preparing it to execute software. In an FPGA
      system, hardware configuration and CPU firmware startup are distinct
      steps.

   Boot authorization
      A device-specific decision to permit firmware execution according to its trust anchors, version, partition permissions and security policy. Ghidra does not determine this status.

   Boot chain
      The sequence of components that start a system, potentially including
      FPGA configuration, initial CPU code, a bootloader, and an application.

   Boot flag
      Stored or runtime metadata indicating a boot or update state. Its precise
      encoding is defined by the bootloader rather than a universal convention.

   Boot monitor
      A small resident firmware program that provides commands for diagnostics,
      application upload, memory access, and launching software. It is not
      automatically a cryptographically secure bootloader.

   Boot partition
      A region of persistent storage used to hold bootable firmware or related
      metadata. Its meaning and layout depend on the bootloader.

   Boot ROM
      Memory containing startup code that executes after reset. In an FPGA it
      may be initialized block RAM rather than physically immutable ROM.

   Boot verification
      The bootloader's process of checking an image against its configured
      integrity, authenticity, version, and other requirements before
      execution.

   Bootloader
      A program that prepares and starts another program or operating
      environment. The term can also refer to FPGA configuration loaders;
      identify which device and image are involved.

   Boundary scan
      A JTAG technique for testing or controlling device pins and internal test
      paths. JTAG can also transport CPU debug requests, which is a different
      function.

   Bounds check
      A check that an offset, length, or array index lies within allowed
      limits. Firmware parsers must validate lengths before reading or
      allocating data.

   BRAM
      Block Random Access Memory. See :term:`Block RAM`.

   Branch
      In CPU code, a change in instruction flow. In Git, a movable reference to
      a line of development. The meanings are unrelated.

   Branch prediction
      Hardware that guesses whether a branch will be taken or where it will go
      to reduce pipeline delays. Exact Hazard3 features depend on its
      configuration.

   Breadboard
      A reusable board for making temporary electrical connections without
      soldering.

   Breakpoint
      A debugger stop condition associated with an instruction or location.
      Hardware breakpoints use debug resources; software breakpoints generally
      replace an instruction temporarily.

   Bring-up
      The first staged process of making new hardware or firmware work,
      starting with basic checks such as power, reset, LEDs, clocks, and serial
      output.

   BSP
      Board Support Package. Board-specific startup code, drivers,
      configuration, and interfaces that allow software to run on a particular
      hardware platform.

   Buffer
      Temporary storage used to hold data during processing or transfer.
      Examples include UART receive buffers and video line buffers.

   Buffer overflow
      Writing beyond the allocated bounds of a buffer. It can corrupt memory,
      cause crashes, or introduce security vulnerabilities.

   Build
      Converting source files into usable artifacts. FPGA builds create
      hardware configuration; software builds create code that runs on the
      configured processor.

   Build artifact
      An output generated by a build, such as a bitstream, ELF file, binary,
      timing report, or Ghidra extension ZIP.

   Build directory
      A directory containing generated outputs and intermediate files, normally
      separate from source files.

   Build flag
      An option or variable changing a build's behavior, such as a compiler ISA
      selection or preprocessor definition.

   Build system
      Tools and configuration that describe dependencies and execute
      compilation or other build steps. Examples include Make, CMake with
      Ninja, and Gradle.

   Burst transfer
      A sequence of data transfers grouped into one operation or transaction,
      often improving memory-interface efficiency.

   Bus
      A shared or coordinated interface that carries addresses, data, or
      control signals between hardware components.

   Bus arbitration
      Selection of which requester may use a shared bus or memory resource at a
      particular time.

   Bus error
      An unsuccessful bus transaction, often caused by an unsupported address
      or access. Whether it becomes a CPU exception depends on the integration.

   Bus master
      A component initiating transactions on a hardware bus. A CPU or DMA
      controller may be a master; terminology and capabilities depend on the
      bus specification.

   Bus slave
      Traditional term for a bus component responding to requests, also called
      a subordinate or target in newer terminology.

   Bus width
      The number of data bits transferred in parallel on a particular bus.
      Address width and data width can be different.

   Byte
      Eight bits in the project's computing environment. A byte can hold a
      value from 0 to 255 when interpreted as unsigned.

   C
      A compiled programming language used for the monitor, DoomGeneric,
      wolfBoot, and embedded examples.

   C extension
      The RISC-V standard compressed instruction extension for shorter
      instruction encodings. Support affects binary compatibility and
      instruction alignment.

   C#
      Managed programming language used to implement Renode and the project's
      GPIO peripheral model. It runs on the host, not on the guest RISC-V
      CPU.

   C++
      A compiled programming language extending C-style syntax with additional
      language features. It is used in some host tools and development
      software.

   CABGA381
      A 381-ball ChipArray Ball Grid Array package designation used for
      relevant ECP5 devices. The FPGA implementation must match the fitted
      part.

   Cache
      Fast storage holding copies of recently or frequently accessed
      instructions or data. Do not assume the project has a cache simply
      because it uses a CPU or external memory.

   Call stack
      Memory holding information needed for active function calls, including
      saved registers, local variables, or return addresses depending on the
      ABI and compiler.

   Carrier board
      A board providing connectors, power, or peripherals for a compute module.
      The ULX4M can be used in a carrier-board ecosystem; verify compatibility
      for a specific carrier.

   Carry chain
      Dedicated FPGA hardware for efficiently propagating arithmetic carry
      information, often used for adders and counters.

   CBOR
      Concise Binary Object Representation. A structured binary data format
      used by some security protocols and software libraries.

   CDC
      Clock Domain Crossing. Transfer of signals between clock domains. Special
      synchronization or buffering is needed to avoid metastability and data
      corruption.

   Central Processing Unit
      See :term:`CPU`.

   CH340
      A family of WCH USB-to-serial interface chips. It may provide a separate
      UART connection on supported board or adapter configurations.

   ChaCha20
      A symmetric stream cipher used in some cryptographic configurations,
      including supported wolfBoot encryption modes. Exact image handling
      depends on the build configuration.

   Checksum
      A value computed over data to detect changes or errors. A simple checksum
      does not establish authenticity or protect against deliberate
      modification.

   Chip
      A physical integrated circuit. The FPGA, external SDRAM, and ESP32 are
      separate chips on relevant boards.

   Chip select
      A signal used to select a particular device on a shared interface. SPI
      devices commonly use an active-low chip select.

   CI
      Continuous Integration. Automated builds, tests, or checks run when
      source changes. GitHub Actions provides the project's CI infrastructure.

   Cipher
      A mathematical algorithm that transforms plaintext into ciphertext and
      back using a key.

   Ciphertext
      Encrypted data. It is not generally valid executable machine code until
      decrypted using the appropriate algorithm, key, and parameters.

   Ciphertext provenance
      Information identifying the original encrypted input. The wolfBoot Ghidra loader distinguishes original ciphertext hashes and path from the mapped plaintext bytes.

   Classical cryptography
      In post-quantum discussions, cryptography not designed specifically to
      resist large-scale quantum attacks. Conventional public-key algorithms
      are vulnerable to sufficiently capable quantum computers; symmetric
      algorithms have different considerations.

   CLI
      Command-Line Interface. A way of operating an application by entering
      text commands rather than using graphical controls.

   Clock
      A periodic signal that coordinates synchronous digital logic. CPU,
      memory, and video logic may operate from different clocks.

   Clock divider
      Logic deriving a lower-frequency clock or enable from a higher-frequency
      source. The resulting clocking arrangement must be represented correctly
      in timing constraints.

   Clock domain
      A collection of logic driven by a particular clock or related clocking
      arrangement. Transfers across unrelated domains require CDC handling.

   Clock Domain Crossing
      See :term:`CDC`.

   Clock enable
      A control that determines whether a synchronous register updates on a
      clock edge. It is often preferable to creating a new gated clock in
      ordinary FPGA logic.

   Clock frequency
      The number of clock cycles per second. A 40 MHz clock has 40 million
      cycles per second; instruction throughput also depends on stalls and CPI.

   Clock generator
      Circuitry producing clock signals, for example an oscillator or a PLL.

   Clock period
      The duration of one clock cycle. A 40 MHz clock has a period of 25 ns.

   Clock skew
      A difference in arrival time of the same clock at different circuit
      elements.

   Clock tree
      The network distributing a clock to synchronous logic. Dedicated FPGA
      clock resources help control delay and skew.

   Clone
      Create a local Git repository from another repository. A recursive clone
      can also initialize submodules.

   CMake
      A cross-platform build configuration and generation tool. It can generate
      Ninja build files or Visual Studio projects; it is not itself a C
      compiler.

   CMake generator
      The CMake component selecting the native build system and generating its
      build files. Examples include Ninja and Visual Studio generators.

   CMakeLists.txt
      The main CMake project configuration filename. It declares source files,
      build targets, options, and dependencies.

   CMD / cmd.exe
      The traditional Windows command interpreter, distinct from PowerShell and
      Bash.

   CMD0
      See :term:`SD command`.

   Cold boot
      Starting from a powered-off state. In Hazard3-Doom this can involve
      loading FPGA configuration from flash and then loading an application
      from micro-SD, when configured to do so.

   COM port
      Windows name for a serial interface, such as COM3. USB-to-UART bridges
      commonly appear as COM ports.

   Combinational logic
      Logic whose output depends on current inputs rather than stored state.
      Logic gates and multiplexers are examples.

   Command line
      Text input consisting of a command and any arguments or options passed to
      it.

   Command prompt
      The text indicating a shell or console is ready to accept input. Prompt
      characters such as $ or PS are usually not part of the command to copy.

   Commit
      A recorded Git snapshot with metadata, a message, and parent history. A
      commit is identified by a hash, often displayed as an abbreviated SHA.

   Compatibility
      Whether components can work together under defined hardware, software, or
      protocol requirements. Matching connector shape alone does not establish
      compatibility.

   Compiler
      A program that translates source code into machine code or another
      intermediate representation. RISC-V GCC targets Hazard3 firmware; MSVC
      targets native Windows software in the relevant host examples.

   Compiler optimization
      Transformations a compiler makes to improve speed, code size, or other
      properties while preserving required program behavior. Debugging and
      timing measurements may differ with optimization settings.

   Compressed instruction
      A RISC-V instruction encoded in 16 bits rather than the usual 32-bit base
      instruction length, when the corresponding extension is implemented.

   Confidentiality
      Keeping information inaccessible to unauthorized parties. Encryption can
      support confidentiality; a digital signature alone does not conceal
      firmware.

   Configuration
      Settings selecting a hardware design, firmware features, or tool
      behavior. It can also mean the process of loading a bitstream into an
      FPGA.

   Configuration flash
      Nonvolatile memory holding an FPGA configuration image for startup after
      power is applied. It is distinct from volatile FPGA configuration SRAM.

   Configuration SRAM
      Volatile memory inside an SRAM-based FPGA holding its hardware
      configuration. It is distinct from RAM used for program data and loses
      configuration when power is removed.

   Connector
      A physical interface allowing electrical connections between components
      or boards. Pin functions and voltages must match the intended connection.

   Console
      An interface for commands and textual output. In this project it often
      means the monitor's UART console or its browser-based interface.

   Constant
      A value intended not to change in a particular program or hardware
      description. Its representation depends on the language and compilation
      rules.

   Constraint
      A requirement or assignment supplied to FPGA design tools, such as target
      clock frequency, pin location, or I/O voltage standard.

   Control and Status Register
      See :term:`CSR`.

   Control hazard
      A CPU pipeline hazard caused by uncertainty about the next instruction
      address, such as when processing a branch or jump.

   Conventional cryptography
      Established cryptographic techniques such as RSA and elliptic-curve
      signatures, contrasted in this context with post-quantum algorithms. The
      term does not imply that all conventional algorithms are obsolete.

   Core
      A CPU implementation or reusable hardware block. Hazard3 is a processor
      core; an FPGA can contain many additional logic cores.

   CoreMark
      An embedded CPU benchmark from EEMBC. Results depend on compiler
      settings, clock frequency, memory system, and benchmark validation.

   COSE
      CBOR Object Signing and Encryption. A family of specifications for
      cryptographic structures represented with CBOR.

   Counter
      Hardware or software that increments or otherwise tracks events, elapsed
      cycles, or another quantity.

   CPHA
      Clock phase, the SPI mode setting selecting the sampling edge relative to
      clock polarity.

   CPI
      Cycles Per Instruction. Average CPU clock cycles required per completed
      instruction. CPI varies with the instruction mix, branches, and memory
      delays.

   CPOL
      Clock polarity, the idle clock level in SPI mode configuration.

   CPU
      Central Processing Unit. Executes machine instructions, performs
      calculations, and communicates with memory and peripherals. Hazard3 is
      the CPU in the main project.

   CPU clock
      The clock driving the processor's synchronous logic. CPU frequency may
      differ from memory, video, or peripheral clock frequencies.

   CPU core
      See :term:`Core`.

   CPU probe
      Small standalone firmware program that exercises selected CPU
      instructions and memory accesses, then records diagnostic and pass/fail
      words in RAM.

   CPU utilization
      The fraction of available processor time spent performing a specified
      class of work, according to a measurement method. It differs from FPGA
      resource utilization.

   CRC
      Cyclic Redundancy Check. An error-detection calculation useful for
      detecting accidental changes during storage or transfer. It is not a
      digital signature.

   Critical path
      The timing path that most limits a circuit's ability to meet a timing
      requirement, commonly a clock frequency target.

   CRLF
      Carriage Return plus Line Feed, a common Windows text line ending.
      Compare with :term:`LF`. Preserve existing line endings when editing
      repository files.

   Cross-compiler
      A compiler that runs on one platform and generates code for another. A
      compiler running on an x86-64 host can generate RV32 firmware for
      Hazard3.

   Cross-platform
      Able to operate on more than one operating system or host environment.
      This does not mean every build or programming operation uses identical
      commands.

   CRT / C runtime
      Startup and supporting code required by a C program before and around
      main. Bare-metal firmware may provide its own startup and runtime
      services.

   Cryptographic digest
      The output of a cryptographic hash function. A wolfBoot image digest is
      calculated over the bytes specified by its image format and algorithm,
      not necessarily the entire file.

   Cryptographic field highlighting
      Persistent Ghidra Listing background colors showing the ranges and fields involved in import-time cryptographic checks. It is not live verification of edited memory.

   Cryptography
      Mathematical techniques for protecting information, including encryption,
      hashing, digital signatures, and authentication.

   CS
      Chip select in SPI and other hardware interface discussions. See
      :term:`Chip select`.

   CSR
      Control and Status Register in RISC-V CPU terminology. CSRs control or
      report processor state; they are accessed with special instructions and
      are distinct from ordinary memory-mapped peripheral registers.

   CSR access instructions
      RISC-V instructions for reading or writing control and status registers,
      as defined by the relevant ISA extension and privilege rules.

   CTest
      CMake's testing tool. Runs configured tests and reports their results,
      for example host-side tests of embedded software.

   CTR mode
      Counter mode, a way of using a block cipher to generate a keystream. Its
      security requires correct key and counter/nonce management; encryption
      alone does not authenticate firmware.

   CTS
      See :term:`CTS / RTS`.

   CTS / RTS
      Clear To Send and Request To Send, signals commonly used for hardware
      serial flow control. Their use depends on hardware wiring and software
      configuration.

   Cycle-accurate simulation
      Simulation that reproduces relevant clock-cycle behavior of the target.
      The initial Renode model is functional, not cycle-accurate.

   Data bus
      Signals carrying data between components. Its physical width need not
      match the CPU register width.

   Data hazard
      A pipeline hazard caused by one instruction requiring a value another
      instruction has not yet made available.

   Data width
      The number of bits carried or stored in a particular interface, register,
      or memory element per operation.

   Datasheet
      A manufacturer document describing device characteristics, electrical
      limits, package details, and operating conditions.

   DDR
      Double Data Rate. Transfers data on both edges of a clock. DDR SDRAM
      differs from older single-data-rate SDR SDRAM.

   DDR3
      Third-generation DDR SDRAM. Used for external memory on the ULX4M-LD
      board path through LiteDRAM.

   Deadlock
      A condition in which components cannot make progress because each waits
      for another condition that cannot occur.

   Debug adapter
      Hardware connecting a host debugger or programming tool to target signals
      such as JTAG.

   Debug module
      RISC-V hardware supporting external debug operations, such as halting a
      hart, inspecting registers, and accessing memory when supported.

   Debug Transport Module (DTM)
      Hardware providing access to a RISC-V debug module through a transport
      such as JTAG.

   Debugger
      A tool that inspects or controls program execution. GDB can halt Hazard3,
      inspect registers and memory, and step through code using OpenOCD.

   Debugging
      See :term:`Debugger`.

   Decimal
      Base-10 number notation using digits 0 through 9. Human-readable clock
      and capacity values are often expressed in decimal.

   Decode
      Interpret instruction bits, protocol fields, or other encoded data to
      determine their meaning. CPU instruction decode is a pipeline stage or
      function.

   Decompiler
      A tool that reconstructs higher-level, C-like pseudocode from machine
      instructions. Ghidra's decompiler does not recover the original source
      exactly.

   Decryption
      Recovering plaintext from ciphertext using the appropriate cryptographic
      key and parameters. Encrypted machine code cannot ordinarily be executed
      directly as instructions.

   Dependency
      A library, tool, source component, or build output required by another
      component.

   Dependency pinning
      Recording a specific dependency revision or version so subsequent builds
      use the intended source or tool rather than an arbitrary latest version.

   Device ID
      A hardware identifier used to recognize a device. USB VID/PID, JTAG
      IDCODE, and SPI flash JEDEC IDs are different types of identification.

   Device Tool
      The Hazard3-Doom browser interface for supported FPGA programming, serial
      console, uploads, and other device operations. Capabilities depend on the
      board, firmware, browser, and driver.

   Device tree
      A structured description of hardware used by certain software
      environments. A wolfBoot device-tree digest TLV is metadata related to
      such a description, not a requirement for every bare-metal example.

   DFU
      Device Firmware Upgrade. A USB device class/protocol for transferring
      firmware. Related bootloader projects may use it, but it is not the same
      as the Hazard3 UART upload protocol.

   Diff
      A representation of differences between files or source revisions. Git
      diff can show unstaged, staged, or commit-to-commit changes.

   Differential signaling
      Transmitting information as a voltage difference between a pair of
      signals. HDMI-compatible TMDS signaling uses differential pairs.

   Digest
      See :term:`Cryptographic digest`.

   Digest verification
      Recomputing the expected cryptographic digest from the specified image
      bytes and comparing it with the recorded digest. Authenticity requires a
      trusted reference or signature in addition to a matching hash.

   Digital logic
      Circuits that operate on discrete logical values, generally 0 and 1. FPGA
      designs are built from combinational and sequential digital logic.

   Digital signature
      Cryptographic data created with a private signing key and checked using a
      corresponding public key. It can establish integrity and authenticity
      relative to a trusted key; it does not encrypt the message.

   Direct memory access (DMA)
      See :term:`DMA`.

   Directory / folder
      A container organizing files and other directories in a file system. The
      same repository paths may have different absolute host paths in Windows
      and WSL.

   Disassembly
      Translation of machine instruction bytes into assembly-language
      mnemonics. Data accidentally interpreted as code may produce misleading
      disassembly.

   Disk image
      A representation of storage contents, potentially including a partition
      table and file systems. It is not necessarily an FPGA configuration or an
      executable image.

   Display resolution
      The number of pixels across and down an image or display. The Doom
      rendering resolution and HDMI output raster are different quantities.

   DLL
      Dynamic-Link Library. A Windows library loaded by a program at runtime or
      during startup.

   DMA
      Direct Memory Access. Hardware transferring data without requiring the
      CPU to execute each individual transfer. Its availability depends on the
      design.

   DMI
      Debug Module Interface. The RISC-V debug interface connecting a debug
      transport module to a debug module.

   Doom
      The first-person game originally developed by id Software. In
      Hazard3-Doom it is a demanding application used to exercise an FPGA-based
      computer.

   DoomGeneric
      A portable Doom source adaptation with a small platform-specific
      interface for display, input, and timing. The project provides the
      Hazard3-specific integration.

   DRAM
      Dynamic Random Access Memory. Stores bits in cells that need periodic
      refresh. SDR SDRAM and DDR3 SDRAM are examples.

   Driver
      Software that controls hardware or exposes it to other software. A
      Windows USB driver and an embedded peripheral driver run on different
      sides of the connection.

   DTM
      See :term:`Debug Transport Module (DTM)`.

   Dual-port RAM
      Memory with two access ports, which can allow two hardware clients to
      access storage independently subject to device collision rules.

   Duty cycle
      The fraction of a periodic signal's period spent in its active state. A
      symmetric clock commonly has a 50 percent duty cycle.

   DVI
      Digital Visual Interface. DVI digital video signaling is closely related
      to the TMDS video path used by compatible HDMI displays.

   DWARF
      A debugging information format often embedded in ELF files. It can
      associate addresses with source lines, variable locations, and types for
      GDB.

   EBR
      Embedded Block RAM. Lattice terminology for dedicated FPGA memory blocks.
      See :term:`Block RAM`.

   ECC
      Depending on context, Elliptic Curve Cryptography or Error-Correcting
      Code. The former is used in cryptographic systems; the latter detects and
      corrects certain memory or data errors.

   ECDSA
      Elliptic Curve Digital Signature Algorithm. A public-key signature
      algorithm used with specified elliptic curves. It is not an encryption
      algorithm.

   ECP5
      A family of Lattice FPGAs used on ULX3S and ULX4M boards. Device size,
      package, speed grade, and transceiver capabilities vary.

   ecppack
      The Project Trellis ECP5 bitstream packer. It converts supported
      implementation configuration data into a device bitstream; verify command
      spelling and tool version.

   Ed25519
      An EdDSA digital-signature algorithm using the Edwards25519 curve. It is
      one of the signing options relevant to wolfBoot experiments.

   Edge
      A transition of a digital signal from low to high (rising edge) or high
      to low (falling edge). Synchronous logic commonly samples signals at a
      specified clock edge.

   EEPROM
      Electrically Erasable Programmable Read-Only Memory. Nonvolatile memory
      typically used for relatively small persistent data or settings.

   ELF
      Executable and Linkable Format. A structured binary format used by
      compilers, linkers, and debuggers. It can carry entry points, sections,
      program segments, symbols, and debug information.

   ELF header
      The initial ELF metadata identifying such properties as file class, byte
      order, machine architecture, and entry point. It is not a wolfBoot
      firmware header.

   Embedded system
      A computer integrated into a device for a particular purpose. A soft-core
      FPGA computer can be an embedded system even without an operating system.

   Emulator
      Software or hardware that imitates another system's behavior. A native
      host simulator is not necessarily an instruction-accurate RISC-V
      emulator.

   Encrypted firmware
      Firmware whose contents are encrypted according to a defined storage or
      update format. A configured bootloader must recover usable plaintext
      before ordinary CPU instruction execution.

   Encryption
      Transforming plaintext into ciphertext so that access to the appropriate
      key is required to recover it. Encryption and signature verification
      address different security properties.

   End of file (EOF)
      The end of a file or input stream. A parser must distinguish expected
      termination from a truncated structure.

   End-to-end test
      A test exercising a complete workflow across multiple components, such as
      building, uploading, and running a known firmware image.

   Endianness
      The byte order used to store or transmit multi-byte values. RISC-V
      firmware and wolfBoot fields must be interpreted using the relevant
      format's byte order.

   Entry point
      The address at which program execution is intended to begin. It can
      differ from the address where the first file byte is loaded.

   Environment variable
      A named value passed to programs by the execution environment, such as
      PATH or GHIDRA_INSTALL_DIR. Variables may be set differently in Bash and
      PowerShell.

   Erase block / sector
      A region of flash that must be erased as a unit before certain data can
      be rewritten. Erase granularity and program-page size are typically
      different.

   Error code
      A value identifying success or a particular failure. Interpret it using
      the tool, firmware, or protocol that produced it.

   ESP32
      A family of Espressif microcontrollers with wireless capabilities. On
      supported ULX3S configurations it is a separate processor from Hazard3
      and may share board resources.

   Exception
      A processor event caused by execution, such as an illegal instruction or
      an access fault. RISC-V handles exceptions through traps.

   Executable
      Code in a form that can be loaded and executed on the intended processor
      or operating system. A Windows .exe is not a Hazard3 executable.

   Exit code
      See :term:`Exit status`.

   Exit status
      A process result returned to its caller. Shell commands commonly use zero
      to indicate success and nonzero values to indicate errors or other
      conditions.

   Exponent
      The power to which a base is raised. Clock and memory units often use
      powers of ten or two; binary and decimal unit prefixes differ.

   External memory
      Memory outside the FPGA chip, such as the SDR SDRAM or DDR3 device fitted
      to a board.

   Fail closed
      Rejecting an operation when a required security check fails or cannot be
      completed. Unsupported algorithms and malformed images should not be
      treated as successfully verified.

   FAT
      File Allocation Table. A family of file systems used on removable media.

   FAT32
      A FAT file system variant commonly used for micro-SD cards. The project's
      SD boot flow expects the supported card and file-system layout described
      in its guide.

   Fault
      An abnormal hardware or processor condition, such as an instruction or
      data access fault. The exact cause and recovery mechanism depend on the
      design.

   FENCE.I
      See :term:`Zifencei`.

   Fetch
      In a CPU, retrieving an instruction from memory. In Git, downloading
      remote objects and references without automatically merging them into the
      current branch.

   Field-Programmable Gate Array
      See :term:`FPGA`.

   FIFO
      First In, First Out. A queue in which data is removed in the order it
      arrived. Asynchronous FIFOs can transfer data between clock domains.

   File system
      The organization of files and directories on storage. FAT32 is an
      example; raw firmware partitions do not necessarily contain a file
      system.

   Finite State Machine
      See :term:`State machine (FSM)`.

   Firmware
      Software intended to run on an embedded target. The RISC-V monitor,
      examples, and bootloader are firmware; FPGA configuration data is a
      separate kind of artifact even when loosely called firmware.

   Firmware header
      See :term:`Header`.

   Firmware image
      A packaged or raw representation of embedded software intended for
      storage or loading. The format may include a header, payload, digest,
      signature, or other metadata.

   Firmware profile identifier
      Four-byte ASCII value in the ULX5M vendor STATUS (0x5D) response, identifying the firmware profile, not a filename, USB product ID or unique release. The expansions of FWTN, FWTF and FWPM below are adopted descriptive names for existing identifiers, not historical acronym derivations.

   Firmware signing
      See :term:`Image signing`.

   Firmware update
      Replacing or installing embedded software. Secure update mechanisms may
      verify signatures, versions, and state transitions before accepting a new
      image.

   Flash
      Nonvolatile semiconductor memory that retains data without power. Also
      used as a verb meaning to program such memory; distinguish that from
      temporary FPGA SRAM programming.

   Flash dump
      A byte-for-byte readout of flash contents. It can preserve configuration
      and firmware for analysis or backup; restoring it requires compatible
      hardware and correct offsets.

   Flash offset
      A location measured from the beginning of flash storage. It is not
      necessarily equal to the processor's memory-mapped address of that data.

   Flash page
      A unit or boundary relevant to writing flash memory. Page programming and
      erase-sector operations have different size and alignment constraints.

   Flip-flop
      A digital storage element that updates on a clock edge and holds one bit
      of state.

   Flow
      A sequence of development steps. An FPGA flow usually includes synthesis,
      implementation, bitstream generation, and programming.

   Flow control
      A mechanism to prevent data loss by coordinating senders and receivers.
      UART hardware flow control, software flow control, and upload protocol
      acknowledgements are different examples.

   Fmax
      Maximum clock frequency reported or estimated for a particular design and
      timing analysis. It depends on placement, routing, constraints, and the
      actual device speed grade.

   Fork
      A repository derived from another repository, often maintained separately
      on GitHub. A fork can have different changes and branches from upstream.

   Formal verification
      Use of mathematical methods to check specified properties of a hardware
      or software design. It differs from testing a finite set of example
      inputs.

   Forwarding / bypass
      CPU logic making a result available to a later instruction before it has
      been written to the register file, reducing data-hazard stalls.

   FPGA
      Field-Programmable Gate Array. A chip whose digital hardware can be
      configured after manufacture. Hazard3 is synthesized into the FPGA rather
      than running as software on a fixed CPU inside it.

   FPGA fabric
      The configurable logic, routing, registers, and other programmable
      resources inside an FPGA.

   FPGA utilization
      The amount of available FPGA logic, registers, embedded RAM, and other
      resources occupied by a design. A design can fit physically but fail
      timing.

   FPS
      Frames Per Second. Number of rendered or displayed frames per second.
      Doom rendering rate and HDMI refresh rate need not be equal.

   Frame
      One complete image in a video sequence. A game may render frames at a
      different rate from the display hardware's scanout.

   Frame rate
      The number of frames rendered or displayed per second. See :term:`FPS`.

   Framebuffer
      Memory containing pixel values or indices for a display image. Doom
      writes image data that the video hardware reads for display.

   Free-running clock
      A clock that continues oscillating rather than starting and stopping for
      individual operations.

   FSBL
      First-Stage Bootloader. A loader that performs early startup before
      handing control to a later boot stage. The exact stage boundaries vary by
      system.

   FSM
      See :term:`State machine (FSM)`.

   FT2232H
      An FTDI dual-channel high-speed USB interface device often used by JTAG
      adapters. Its channels can serve different interface functions.

   FT231X
      An FTDI USB-to-UART interface device used on relevant ULX3S boards. Its
      driver and interface configuration matter for serial and supported
      programming workflows.

   FTDI
      Future Technology Devices International, a maker of USB interface chips.
      FTDI devices are used for serial communication and JTAG on relevant
      boards and adapters.

   fujprog
      An FPGA programming utility used with compatible ULX3S hardware. Options
      and supported programming modes depend on its version.

   Full duplex
      Communication that supports sending and receiving simultaneously.
      Conventional UART links have independent TX and RX signals.

   Full flash image
      A representation of an entire flash device, possibly containing multiple
      configuration images, firmware partitions, and unused areas. Do not treat
      it as a single standalone executable.

   Functional simulation
      Execution of a model to verify software-visible behavior such as
      instructions and register reads or writes, without claiming exact
      clock-cycle or electrical behavior.

   Fuzz testing
      Testing a parser or program using many varied, malformed, or mutated
      inputs to expose unexpected failures. A successful fuzz test does not
      prove all inputs are safe.

   FWPM
      Firmware Primary Maintenance. SRAM-only maintenance programmer for guarded primary flash programming. Never install the programmer itself in flash.

   FWTF
      Firmware Transfer - Full Image. Full-image writer profile. The packaged USB DFU bootloader and earlier experimental writers share this identifier; it does not uniquely identify a release.

   FWTN
      Firmware Transfer - Native. Legacy restricted bootloader profile; not the full-image updater. Native is part of the adopted name, not a claim of exclusive native USB support.

   Gate
      A digital logic function such as AND, OR, or NOT. FPGA logic implements
      equivalent functions using configurable resources.

   GateMate
      A family of FPGAs from Cologne Chip, used by the related ULX5M-GS board
      work. It is not an ECP5 device and requires a different tool and device
      configuration.

   Gateware
      An informal name for FPGA hardware designs or the configuration produced
      from them. It is useful for distinguishing FPGA logic from CPU firmware.

   GB
      See :term:`MB / GB`.

   GCC
      GNU Compiler Collection. The project's RISC-V GCC toolchain compiles C
      and related source code for Hazard3.

   GDB
      GNU Debugger. Inspects and controls a running or halted program. In the
      project's JTAG workflow, GDB connects to OpenOCD rather than directly
      driving JTAG pins.

   GDB continue
      A debugger command that resumes target execution until a stop condition
      occurs. The FPGA and its peripherals may continue operating even when the
      CPU is halted.

   GDB load
      A GDB operation that transfers loadable program sections to the connected
      target according to the executable's metadata and target support. It does
      not configure the FPGA fabric.

   GDB register inspection
      Reading the stopped target's processor registers through the debugger.
      The syntax and register names depend on the target and debugger.

   GDB remote protocol
      A protocol for exchanging debug requests and replies between GDB and a
      remote stub or server. It is not the JTAG electrical protocol.

   GDB server
      A process providing the remote debug protocol used by GDB. OpenOCD is the
      GDB server in the usual project JTAG workflow.

   GDSII
      A layout data format used in integrated-circuit fabrication. Tiny Tapeout
      ASIC workflows produce layout data; FPGA workflows produce bitstreams
      instead.

   Ghidra
      An open-source software reverse-engineering framework. It can inspect
      RISC-V machine code, disassemble it, and produce decompiled pseudocode.

   Ghidra analyzer
      A component that automatically inspects an imported program and annotates
      or identifies relevant structures. Analysis does not itself prove that
      firmware is safe or correctly authenticated.

   Ghidra compiler specification
      Analysis metadata describing calling conventions and other
      compiler-specific behavior for a selected Ghidra processor language.

   Ghidra encrypted loader
      The explicit wolfBoot Encrypted Firmware Image import format. It decrypts a supported update package using a supplied symmetric key, verifies required checks, and maps plaintext for analysis.

   Ghidra extension
      An installable package adding loaders, analyzers, user-interface
      features, or other capabilities to Ghidra. Build and install
      compatibility depend on Ghidra and Java versions.

   Ghidra language ID
      An identifier selecting a processor language, endianness, address size,
      and variant for analysis. Raw firmware may require the user to choose it.

   Ghidra loader
      An importer that recognizes or handles a binary format and maps its
      contents into Ghidra memory for analysis. It does not upload firmware to
      hardware.

   Ghidra memory block
      A region of the imported program address space with defined byte contents
      and attributes, such as readable, writable, or executable.

   Ghidra project
      A collection of imported program databases and analysis results managed
      by Ghidra. It is separate from original firmware files and the source
      repository.

   ghidra-wolfBoot
      The project's developing Ghidra extension for inspecting wolfBoot
      firmware images, interpreting their headers and payloads, and supporting
      related verification and analysis workflows. Consult the extension
      version for exact capabilities.

   GHz
      See :term:`kHz / GHz`.

   GiB
      See :term:`KiB / MiB / GiB`.

   Git
      A distributed version-control system that records file changes and
      history in repositories.

   Git checkout / switch
      Commands used to select or restore source state or change branches. Their
      exact effects differ; check local changes before switching revisions.

   Git detached HEAD
      A checkout of a particular commit without HEAD pointing to a local
      branch. Submodules normally use this state when checked out at a pinned
      commit.

   Git HEAD
      The reference to the current Git checkout, typically a branch tip or a
      detached commit. It is unrelated to a firmware image header.

   Git index
      Git's staging area, recording the proposed contents of the next commit.
      It is distinct from the working tree and committed history.

   Git submodule
      See :term:`Submodule`.

   Git tag
      A named reference normally used to identify a specific release or commit.
      Annotated tags can carry metadata and may be signed.

   GitHub
      A web service for hosting Git repositories, collaborating on code, and
      running automation.

   GitHub Actions
      GitHub's workflow automation service, used for builds, regression checks,
      and other CI tasks.

   GitHub Pages
      A static website hosting service. The project's browser Device Tool is
      published through GitHub Pages.

   Gitlink
      A Git tree entry recording the exact commit of a submodule. Updating the
      submodule working directory alone does not update the parent's recorded
      gitlink.

   Glossary tooltip
      A short definition preview shown when hovering over or focusing a glossary link. Clicking the link navigates to the full glossary entry.

   GND
      See :term:`Ground (GND)`.

   GNU Binutils
      A collection of binary-development utilities including the assembler,
      linker, objcopy, objdump, and readelf. Cross-toolchain builds target
      particular architectures.

   GPG
      GNU Privacy Guard (GnuPG). Implements OpenPGP cryptography and can sign
      Git commits or verify signatures. Git commit signing is separate from
      signing embedded firmware.

   GPIO
      General-Purpose Input/Output. Configurable digital signals used to read
      switches and buttons or drive LEDs and other devices.

   GPIO_OUT
      Hazard3-Doom GPIO output register. The Renode model at 0x40008000
      retains the low eight bits and drives eight active-high logical LEDs.

   GPL
      GNU General Public License. A copyleft software license family; consult
      the exact version and license notices of each project component.

   GPR
      General-Purpose Register. RISC-V integer registers are GPRs, distinct
      from special control and status registers.

   Gradle
      A build automation tool commonly used for Java projects. In Hazard3-Doom
      it builds and tests the Ghidra wolfBoot extension and packages the
      installable extension. It is not needed for an ordinary FPGA or Doom
      firmware build.

   Gradle Wrapper
      Project-provided gradlew and gradlew.bat launchers plus configuration
      that select a specified Gradle distribution. They make Java extension
      builds more reproducible.

   Ground (GND)
      The electrical reference and return path for signals and power.
      Interconnected boards generally need a common signal ground unless an
      appropriate isolated interface is used.

   GTKWave
      A waveform viewer used to inspect simulation traces such as VCD files.

   Guest
      The simulated target system and its software, as distinct from the
      host computer running Renode.

   GUI
      Graphical User Interface. A visual interface using windows, menus, and
      controls rather than text commands alone.

   H3IMG
      Hazard3-Doom application image format used to package loadable target
      software for the resident monitor. It is distinct from ELF, an FPGA
      bitstream, and a wolfBoot signed image; the project format and uploader
      define its layout.

   H3IMG file
      See :term:`H3IMG`.

   H3IMG uploader
      The host-side project utility or browser feature that transfers a
      supported H3IMG application to the resident monitor using its defined
      protocol.

   H3SNIP1
      A project-specific wire-format identifier used for UART screen capture.
      The browser can reconstruct an image from transmitted palette and pixel
      data according to the protocol.

   HAL
      Hardware Abstraction Layer. Code providing a defined software interface
      to hardware-specific operations, allowing higher-level software to avoid
      directly depending on every register or board detail.

   Half duplex
      Communication in both directions, but not simultaneously on the same
      shared channel.

   Halt
      Stopping instruction execution under debugger control or a defined
      processor mechanism. Halting a CPU does not necessarily stop FPGA
      peripherals or their clocks.

   Handshake
      An exchange of control signals or messages establishing readiness or
      successful transfer. Examples include bus ready/valid signaling and
      serial upload negotiation.

   Hard core
      A fixed hardware function fabricated into a chip, rather than implemented
      using configurable FPGA logic. A hard CPU differs from a soft CPU
      synthesized into an FPGA.

   Hardware
      Physical electronic components and circuits. In FPGA work it can also
      refer to the digital logic described by RTL and realized by
      configuration.

   Hardware Abstraction Layer
      See :term:`HAL`.

   Hardware breakpoint
      A breakpoint implemented with processor debug comparison or trigger
      resources rather than replacing an instruction in memory.

   Hardware description
      Source that expresses circuit behavior and structure for hardware tools.
      It is not simply a software program run on the target processor.

   Hardware Description Language
      See :term:`HDL`.

   Hardware trigger
      A configurable debug condition implemented in hardware, for example an
      address match used to stop a processor. Availability depends on the core.

   Hart
      Hardware thread in RISC-V terminology. An independently executing
      architectural processor context. A single-core design may have one hart;
      the terms are not universally interchangeable.

   Hash
      A value calculated from input data by a hash function. Cryptographic
      hashes such as SHA-256 provide a digest suitable for integrity checks,
      but a hash alone does not identify who created the data.

   Hash algorithm
      A defined mathematical function mapping input bytes to a digest.
      Cryptographic hash algorithms have additional security properties
      compared with ordinary checksums.

   Hazard
      A CPU pipeline condition that prevents an instruction from proceeding
      normally, such as an unresolved data dependency or unavailable resource.

   Hazard3
      An open-source, configurable RV32 RISC-V processor core developed by Luke
      Wren. It is implemented as FPGA hardware in this project; the related
      processor is also used in the RP2350 chip.

   Hazard3-Doom
      The educational project integrating Hazard3, FPGA boards, memory,
      peripherals, a monitor, DoomGeneric, and supporting development and
      analysis tools.

   Hazard3-libfpga
      A project-related fork of libfpga supplying reusable FPGA logic and
      support modules. The exact revision is determined by the parent project's
      submodule state.

   HDL
      Hardware Description Language. Describes hardware structure and behavior.
      Verilog, SystemVerilog, and VHDL are examples.

   HDMI
      High-Definition Multimedia Interface. A digital audio/video interface.
      The project uses HDMI-compatible display signaling for video; audio and
      other HDMI features depend on the design.

   HDR_CMDLINE
      A reserved wolfBoot TLV identifier, 0x0034 in the upstream source
      snapshot discussed by the project, for command-line metadata. Check the
      pinned upstream version when interpreting images.

   HDR_DEVICE_TREE_DIGEST
      A reserved wolfBoot TLV identifier, 0x0035 in the upstream source
      snapshot discussed by the project, for device-tree digest metadata. It is
      not a general-purpose custom TLV identifier.

   HDR_IMG_TYPE
      The wolfBoot image-type TLV identifier, 0x0004 in the upstream format
      discussed in this project. Its value encodes image properties, including
      authentication and partition information according to the format version.

   HDR_PUBKEY
      A wolfBoot TLV identifier for public-key identification data, typically a
      public-key digest in the applicable signed-image format. It is not
      necessarily the public key itself.

   HDR_SHA256
      A wolfBoot TLV identifier for a SHA-256 digest in the applicable image
      format. Verification must follow wolfBoot's specified hash coverage.

   HDR_SIGNATURE
      A wolfBoot TLV identifier for the signature field. Its interpretation
      depends on the image's configured signing algorithm and format.

   HDR_TIMESTAMP
      A wolfBoot TLV identifier for timestamp metadata. Its presence alone does
      not enforce freshness or prevent rollback.

   HDR_VERSION
      A wolfBoot TLV identifier for the firmware version field. Version policy
      is a separate part of secure boot and update handling.

   Header
      Context-dependent term: metadata before a payload in a firmware image, a
      source declaration file, or a physical pin connector on a board.

   Header padding
      Bytes reserved in an image header beyond the fields currently used. The
      payload begins at the configured header boundary, not necessarily
      immediately after the last TLV.

   Headless mode
      Operating a program without its graphical interface. Ghidra headless
      analysis and automated tests can run without opening the desktop
      application.

   Heap
      Memory used for dynamically allocated software objects, such as
      allocations requested with malloc. Its address range and size must fit
      the project's memory map.

   Hex dump
      A textual display of file or memory bytes in hexadecimal, often
      accompanied by offsets and printable characters.

   Hexadecimal
      Base-16 number notation using digits 0-9 and A-F. One hexadecimal digit
      represents four bits; two digits represent one byte.

   High impedance (Hi-Z)
      A state in which an output is effectively disconnected from driving a
      signal. Used for shared and bidirectional buses, with electrical limits
      defined by the hardware.

   Hold time
      Minimum time a data signal must remain stable after a sampling clock edge
      for reliable capture.

   Host
      The computer running development or programming tools, such as a Windows
      PC or Linux system. The FPGA computer is the target.

   HREADY
      An AHB-family signal indicating transaction progress or completion
      according to the bus specification. A low ready condition can extend a
      data phase.

   HRESP
      An AHB-family response signal indicating transaction status, such as
      successful completion or error according to the implemented protocol
      variant.

   HSM
      Hardware Security Module. A component or service that protects
      cryptographic keys and performs security operations. A software
      simulation of an HSM does not provide the same physical protection as a
      hardware device.

   HSYNC
      See :term:`HSYNC / VSYNC`.

   HSYNC / VSYNC
      Horizontal and Vertical Synchronization. Video timing signals or timing
      concepts defining line and frame synchronization.

   HTML
      HyperText Markup Language. Describes the structure of web pages,
      including the generated documentation and browser Device Tool.

   Hz
      Hertz, the SI unit of frequency, equal to one cycle per second.

   I/O
      Input/Output. Transfer of information into or out of a system, including
      board pins, peripherals, serial links, and storage.

   I2C
      Inter-Integrated Circuit. A two-wire serial bus using SDA and SCL,
      typically with pull-up resistors and open-drain signaling. Used in the
      project's SAO and diagnostic features.

   I2C address
      A device address used in I2C transactions, commonly seven bits. An
      eight-bit address byte includes a direction bit, so representations must
      not be confused.

   I2C START / STOP
      Bus conditions marking the beginning or end of an I2C transfer. They are
      represented by SDA transitions while SCL is high, as defined by the
      protocol.

   I2CDriver
      A hardware/software I2C diagnostic ecosystem by Excamera Labs.
      Hazard3-Doom includes a related diagnostic interface for its supported
      I2C bus.

   IC
      Integrated Circuit. An electronic chip containing many interconnected
      circuit elements.

   Icarus Verilog
      An open-source Verilog compiler and simulation tool. The generated
      simulation is usually run using vvp.

   IDCODE
      An identification value returned by a JTAG device, often encoding
      manufacturer, part, and version fields. Used to identify the attached
      FPGA or debug target.

   IDE
      Integrated Development Environment. An application combining editing,
      building, and debugging features, such as Visual Studio.

   IDE project
      A collection of source files and settings organized by an integrated
      development environment. Visual Studio project files can be generated by
      CMake.

   IEEE
      Institute of Electrical and Electronics Engineers. Publishes technical
      standards, including Verilog and SystemVerilog language standards.

   Image
      In embedded development, a sequence of bytes representing a program,
      configuration, or other stored data. It does not necessarily mean a
      picture.

   Image extraction
      Writing selected payload bytes from an image to a separate file.
      Extraction alone does not imply decryption, verification, or execution.

   Image header size
      The number of bytes reserved for an image header. wolfBoot's
      IMAGE_HEADER_SIZE is a build-time format parameter; do not assume the
      fixed prefix encodes the complete header length.

   Image signing
      Creating a signature for an image according to a defined format and
      signing policy, usually using a host-side tool and private key.

   Immediate
      A constant encoded directly in a machine instruction rather than fetched
      from a register or separate memory location.

   Implementation
      In FPGA development, mapping, placing, and routing synthesized logic onto
      a specific physical FPGA. In software, the code realizing an interface or
      algorithm.

   Indexed color
      A representation in which pixel values select entries from a palette
      rather than directly storing full RGB color components. Doom uses indexed
      pixels.

   Initialization
      Establishing required initial values or states before a component is
      used. RAM initialization, SD initialization, and C startup initialization
      are distinct operations.

   Instruction
      A machine operation encoded as bits and executed by the CPU, such as a
      load, add, branch, or store.

   Instruction alignment
      Restrictions on the addresses at which instructions may begin. RISC-V
      instruction alignment depends on the enabled instruction-set features.

   Instruction bus
      An interface used to fetch instructions. A processor may expose
      independent instruction and data interfaces or combine their transactions
      into a shared bus.

   Instruction cycle
      The conceptual sequence of fetching an instruction, decoding its meaning
      and executing it. Pipelined CPUs may overlap these operations; one
      Renode step is not one hardware clock cycle.

   Instruction fetch
      Reading instruction bytes from executable memory for CPU processing.
      Fetch timing and coherency matter when newly loaded code is executed.

   Instruction retirement
      Completion of an instruction's architectural effects. An instruction can
      enter the pipeline without eventually retiring if it is discarded or
      traps.

   Instruction set
      The operations and encodings defined for a processor architecture. See
      :term:`ISA`.

   Instruction Set Architecture
      See :term:`ISA`.

   Integration test
      A test verifying that multiple components work together, such as an
      uploader and its image parser or a CPU and memory controller.

   Integrity
      The property that data has not been altered relative to a trusted
      reference. Cryptographic digest verification can check integrity;
      authenticity additionally requires an appropriate trust mechanism.

   Interoperability test
      A test verifying that independently implemented tools can process each
      other's valid outputs, such as an upstream wolfBoot signing tool and the
      project's Ghidra parser.

   Interrupt
      An event that requests processor attention, such as a timer or peripheral
      event. Unlike ordinary function calls, it is handled through the
      processor's trap mechanism.

   Interrupt vector
      An address or table used to select the entry of an interrupt handler. In
      RISC-V, trap dispatch is controlled by architecture-defined CSRs and
      modes.

   IOB
      Input/Output Block. FPGA hardware near a package pin that implements
      input, output, and electrical configuration functions.

   ISA
      Instruction Set Architecture. The programmer-visible specification of
      instructions, registers, and related behavior. RISC-V defines an ISA;
      Hazard3 is a particular implementation.

   ISR
      Interrupt Service Routine. Software invoked to handle an interrupt, often
      after a shared trap entry routine saves state.

   iverilog
      The command-line compiler used by Icarus Verilog to prepare supported HDL
      designs for simulation.

   IWAD
      Internal WAD. A primary Doom resource archive containing game data such
      as maps, graphics, and sounds. DoomGeneric code and game-data licensing
      are separate.

   JAR
      Java Archive. A packaged collection of Java classes and resources, used
      in Java applications and extension builds.

   Java
      A programming language and execution platform used by Ghidra and its
      extensions. It is a host-side dependency, not the target firmware
      language.

   JavaScript
      A programming language executed by browsers and other runtimes. The
      Device Tool uses browser-side software to communicate with supported
      devices. JavaScript is not Java.

   JDK
      Java Development Kit. Includes Java development tools such as javac and a
      Java runtime. Building a Ghidra extension requires a JDK compatible with
      the installed Ghidra version.

   JEDEC
      A semiconductor standards organization. A JEDEC flash ID identifies
      manufacturer and device information read from compatible flash chips.

   JRE
      Java Runtime Environment. Provides components needed to run Java
      applications; building extensions requires a suitable JDK, not only a
      runtime.

   JSON
      JavaScript Object Notation. A text format representing structured data,
      such as objects, arrays, strings, and numbers.

   JTAG
      Joint Test Action Group, the common name for IEEE 1149.1 test access.
      Used to configure FPGAs and transport RISC-V debug operations; these are
      different operations over related physical signals.

   JTAG adapter
      See :term:`Debug adapter`.

   JTAG chain
      One or more JTAG devices connected through serial scan paths. Device
      order, instruction-register lengths, and identification values affect
      communication.

   JTAG frequency
      The clock frequency of the JTAG TCK signal supplied by a debug adapter.
      It is not the Hazard3 CPU clock frequency.

   Jump
      An instruction changing the next execution address, commonly used for
      function calls, returns, or transfers to an application entry point.

   JUnit
      A Java testing framework commonly used to run automated Java tests,
      including tests in compatible Gradle projects.

   JVM
      Java Virtual Machine. Runs Java bytecode on the host. Ghidra runs in a
      Java environment; Hazard3 firmware does not require a JVM.

   Key
      In cryptography, a value controlling signing, verification, encryption,
      or decryption. In computing it can also mean a keyboard input or an
      identifier in a data structure.

   Key fingerprint
      A shortened or full hash-based identifier for a cryptographic key. It
      helps identify a key but does not establish trust without a trusted
      comparison.

   Key mismatch
      A condition in which a selected key is not the expected key for the image
      or cannot verify its signature. A matching key identifier alone does not
      establish a valid signature.

   Key provisioning
      Installing or configuring cryptographic keys and trust anchors in a
      device or system before they are used.

   Key revocation
      Removing authorization for a previously trusted key according to a
      defined security policy. Merely deleting a host-side file does not revoke
      a key already trusted by a device.

   Key store
      A repository of keys or trusted public-key material. In secure boot, it
      is part of the verification policy and must be protected as required by
      the threat model.

   Keygen
      A key-generation tool or operation. wolfBoot's host-side key-generation
      utility prepares key material used by configured signing workflows.

   kHz
      See :term:`kHz / GHz`.

   kHz / GHz
      Kilohertz and gigahertz, one thousand and one billion cycles per second
      respectively. See :term:`MHz`.

   KiB
      See :term:`KiB / MiB / GiB`.

   KiB / MiB / GiB
      Kibibyte, mebibyte, and gibibyte: 1024, 1048576, and 1073741824 bytes
      respectively. They differ from decimal kB, MB, and GB.

   Known-answer test
      A test comparing the result of a cryptographic or other algorithm against
      a previously established expected result.

   Latch
      Storage elements that are sensitive to an enable level rather than only a
      clock edge. Unintended latches in combinational RTL often indicate
      incomplete assignments.

   Latency
      The delay between a request or event and the corresponding response. A
      system can have high bandwidth while still having significant latency.

   Lattice Semiconductor
      The FPGA manufacturer responsible for the ECP5 family used on the
      project's main boards.

   LBA
      Logical Block Addressing. Referring to a numbered block of storage rather
      than its physical internal location. SDHC cards use block addressing for
      applicable data commands.

   LED
      Light-Emitting Diode. Board LEDs provide simple visual diagnostics and
      are used by the blinky examples.

   LF
      Line Feed, a common Unix/Linux text line ending. See :term:`CRLF`.

   LFE5U / LFE5UM / LFE5UM5G
      Lattice ECP5 device-family identifiers. They distinguish variants,
      including transceiver capabilities. Use the exact fitted device when
      selecting nextpnr settings.

   libfpga
      A reusable FPGA RTL library associated with the upstream Hazard3
      ecosystem. See :term:`Hazard3-libfpga`.

   libusb
      A cross-platform library enabling user-space software to access USB
      devices. Some FPGA programming and debug tools use it with compatible
      operating-system drivers.

   License
      Legal terms specifying how source, documentation, data, or binaries may
      be used and redistributed. Each dependency and game resource may have its
      own license.

   Line buffer
      Memory storing one or more video lines temporarily so that producers and
      display scanout can operate with appropriate timing.

   Line ending
      The character sequence marking the end of a text line. Linux/WSL files
      usually use LF and Windows files may use CRLF; preserve the existing file
      convention.

   Link
      In software builds, combine objects into an output executable. In
      hardware or documentation contexts, a link can mean a communication
      connection or hyperlink.

   Linker
      Combines object files and libraries into an executable, resolving symbols
      and arranging code and data at addresses defined by the target
      configuration.

   Linker script
      A description of memory regions and output section placement used by a
      linker. It must agree with the actual hardware memory map and startup
      code.

   Lint
      Static checking of source code for suspicious patterns and mistakes
      without necessarily executing it. ShellCheck is a shell-script linter;
      RTL lint tools check hardware source.

   Linux
      An operating-system kernel and commonly a family of operating systems
      built around it. Ubuntu is a Linux distribution used for project builds.

   LiteDRAM
      An open-source DRAM controller generator and related components from the
      LiteX ecosystem. The ULX4M-LD path uses generated LiteDRAM logic for DDR3
      access.

   LiteX
      An open-source framework for building FPGA-based systems-on-chip and
      generating related logic and software components.

   Little endian
      Byte order in which the least significant byte is stored at the lowest
      address. The project's RISC-V software uses little-endian data
      representation; individual file formats still define their own encoding.

   Load address
      The memory address where an image or section is placed. It is not always
      the entry point, and it is not the same as an offset in a file.

   Load instruction
      A CPU instruction reading data from memory into a register. Its address,
      width, alignment, and sign extension depend on the instruction.

   Loadable segment
      An ELF program-header region, normally PT_LOAD, that the loader maps
      into memory. It describes file bytes, memory size, addresses and
      permissions.

   Loader
      Software that places a program or data into memory or a tool that
      interprets an image for analysis. A Ghidra loader imports an image into
      an analysis database, not into a running FPGA.

   Localhost
      A name referring to the computer on which a program runs, commonly
      resolving to loopback addresses such as 127.0.0.1. GDB can connect to an
      OpenOCD server on localhost.

   Logic analyzer
      An instrument or software-assisted capture system for recording digital
      signal states over time. It helps diagnose protocols such as I2C and SPI.

   Logic element
      A general term for an FPGA's programmable logic resources. Device
      families count resources differently, so marketing capacities are not
      always directly comparable.

   Logic gate
      A basic function producing a digital output from one or more digital
      inputs, such as AND, OR, XOR, or NOT.

   Logic level
      A voltage range interpreted as digital 0 or 1. Connected devices must
      have compatible electrical standards, not merely compatible protocol
      names.

   Logical address
      An address used by software or a protocol. Its relation to physical
      storage depends on the subsystem, such as an SD card logical block
      address or a processor memory map.

   Logical shift
      A bit shift that fills vacated bit positions with zeros.

   LPF
      Lattice Preference File. Used to specify pin assignments and certain
      device constraints for ECP5 designs.

   LSB
      Least Significant Bit, or sometimes Least Significant Byte in context.
      The bit with the smallest numerical weight in a binary value.

   LTO
      Link-Time Optimization. Compiler optimization performed across
      object-file boundaries during linking, when supported.

   Lump
      A named data entry inside a Doom WAD archive. Lumps store maps, textures,
      sprites, palettes, sound resources, or other game data.

   LUT
      Look-Up Table. A configurable FPGA logic resource implementing a Boolean
      function of its inputs. A software or video lookup table is a separate
      use of the term.

   M extension
      The RISC-V standard integer multiplication and division extension. Actual
      enabled features must match the configured processor and compiler ISA
      string.

   M-mode
      See :term:`Machine mode (M-mode)`.

   Machine code
      Binary-encoded instructions executed by a particular CPU architecture.
      RISC-V machine code cannot execute directly as native x86-64 Windows
      instructions.

   Machine mode (M-mode)
      The highest standard RISC-V privilege mode, used for low-level control
      and trap handling. Bare-metal Hazard3 software commonly runs in machine
      mode.

   Machine trap CSRs
      RISC-V machine-mode registers used to configure and report traps.
      Important examples include mtvec, mepc, mcause, mstatus, and mtval.

   Macro
      A named construct expanded before or during compilation. C preprocessor
      macros and Verilog macros have different language rules.

   Magic number
      A recognizable fixed value marking a file format or data structure. The
      plaintext wolfBoot image format starts with a WOLF marker; a marker alone
      is not a security check.

   Make
      A build automation tool that runs rules, usually described in a Makefile,
      to produce outputs from dependencies.

   Makefile
      A file of build rules for Make, describing targets, prerequisites,
      commands, and variables.

   malloc / free
      C library functions for dynamically allocating heap memory and releasing
      previously allocated memory. Bare-metal implementations must supply
      suitable memory-management support.

   Manifest
      Metadata describing an image, package, or release. In secure firmware
      contexts it may identify the payload, version, algorithms, and
      verification information.

   march / mabi
      Common GCC target-selection options, written with a leading hyphen. march
      selects the instruction architecture and extensions; mabi selects the
      binary interface. Both must be compatible with the hardware and
      libraries.

   Markdown
      A lightweight markup language used for readable text documents and
      rendered repository README files.

   MB
      See :term:`MB / GB`.

   MB / GB
      Megabyte and gigabyte in decimal units: one million and one billion
      bytes. Some tools use these labels for binary capacities; check whether
      the value really means MiB or GiB.

   mcause
      The RISC-V machine trap cause CSR, conventionally spelled mcause. It
      reports whether a trap was an interrupt or exception and its cause code.

   MCU
      See :term:`Microcontroller (MCU)`.

   Memory alignment
      Placement of data at addresses meeting a size-related boundary.
      Misaligned accesses can be slower, unsupported, or trap depending on the
      processor and system.

   Memory bandwidth
      The rate at which useful data is transferred to or from memory.
      Controller overhead, refresh, access patterns, and arbitration can reduce
      effective bandwidth.

   Memory controller
      Logic that translates memory access requests into the commands and timing
      required by a physical memory device.

   Memory initialization file
      A file providing initial memory contents for synthesis, simulation, or
      configuration. FPGA block RAM can be initialized with boot-monitor bytes
      when the design and tool flow support it.

   Memory map
      A description of which processor address ranges correspond to RAM,
      program regions, memory-mapped devices, and other resources.

   Memory profile
      A project configuration defining available memory capacity and address
      allocations for code, heap, WAD, video, and other uses. Profiles must
      match the target board.

   Memory test
      A procedure writing and reading patterns to check accessible memory. A
      passing test at one address or configuration does not establish all
      memory timing and capacity are correct.

   Memory-mapped flash
      A hardware arrangement allowing flash contents to be accessed through the
      processor address space. Not all SPI flash is directly addressable by
      load or instruction-fetch operations.

   Memory-mapped I/O
      See :term:`Memory-mapped I/O (MMIO)`.

   Memory-mapped I/O (MMIO)
      Accessing hardware registers through ordinary processor memory addresses.
      Reading or writing an address may cause a peripheral action rather than
      access RAM.

   Memory-mapped register
      A hardware register accessed using a processor address. A write can
      change a peripheral state; a read can have side effects depending on the
      register.

   mepc
      Machine Exception Program Counter, a RISC-V CSR recording the relevant
      instruction address on entry to a machine-mode trap. MRET uses it when
      returning.

   Merge
      Combine Git development histories and changes. A merge can be automatic
      or require manual conflict resolution.

   Metastability
      An uncertain internal state that may occur when a storage element samples
      a changing asynchronous signal. Synchronizers reduce the probability of
      propagation into other logic.

   MHz
      Megahertz, one million cycles per second. Used to describe clock
      frequencies, not directly the number of completed instructions per
      second.

   Mi-V
      Microchip RISC-V processor and ecosystem family. Renode supplies a Mi-V
      reference platform used here to isolate basic instruction execution
      before loading the Hazard3-Doom model.

   MiB
      See :term:`KiB / MiB / GiB`.

   Micro-SD
      A small removable Secure Digital memory card used for storing firmware or
      game data on supported boards.

   Microarchitecture
      The internal organization used to implement an instruction set, including
      pipelines, execution units, and memory interfaces. Hazard3 and other RV32
      cores can implement the same ISA differently.

   Microcontroller
      See :term:`Microcontroller (MCU)`.

   Microcontroller (MCU)
      A chip integrating a CPU with memory and peripherals for embedded
      applications. An ESP32 or RP2350 is a physical microcontroller; Hazard3
      is a reusable CPU design.

   mie / mip
      Machine Interrupt Enable and Machine Interrupt Pending RISC-V CSRs. They
      represent interrupt control and pending state subject to architecture and
      platform rules.

   misa
      Machine ISA CSR, describing architecture width and certain implemented
      ISA extensions. It does not necessarily enumerate every named extension
      supported by the core.

   MISO
      Master In, Slave Out, a traditional SPI signal name for data from
      peripheral to controller. Alternative terminology includes CIPO
      (Controller In, Peripheral Out).

   ML-DSA
      Module-Lattice-Based Digital Signature Algorithm. A standardized
      post-quantum signature algorithm. Its availability in wolfBoot depends on
      the version and cryptographic configuration.

   MMIO
      See :term:`Memory-mapped I/O (MMIO)`.

   MMU
      Memory Management Unit. Hardware translating virtual addresses and
      enforcing memory access rules. Do not assume a bare-metal Hazard3 system
      has an MMU.

   Module
      In Verilog, a named hardware design unit with ports and internal logic.
      In software, a component organized around a defined interface.

   Monitor
      See :term:`Boot monitor`.

   Monitor command
      A command accepted by the resident target firmware over its console
      interface. It is distinct from a Bash, PowerShell, or GDB command.

   MOSI
      Master Out, Slave In, a traditional SPI signal name for data from
      controller to peripheral. Alternative terminology includes COPI
      (Controller Out, Peripheral In).

   MPSSE
      Multi-Protocol Synchronous Serial Engine. A feature of certain FTDI
      devices used to implement interfaces such as JTAG and SPI; not all FTDI
      chips provide it.

   MRET
      RISC-V instruction that returns from a machine-mode trap and restores
      relevant architectural state according to the privileged specification.

   MSB
      Most Significant Bit, or sometimes Most Significant Byte in context. The
      bit with the largest numerical weight in a binary value.

   MSI
      See :term:`MSI / timer interrupt`.

   MSI / timer interrupt
      A machine software interrupt (MSI) and a machine timer interrupt are
      different RISC-V interrupt classes. Platform logic and enabled CSRs
      determine delivery.

   mstatus
      Machine Status CSR. Contains important privilege and interrupt-related
      state defined by the RISC-V privileged architecture.

   MSVC
      Microsoft Visual C++ compiler and associated tools. Used for relevant
      native Windows host builds; it is not the project's RISC-V
      cross-compiler.

   mtval
      Machine Trap Value CSR. It may contain additional trap information such
      as a faulting address or instruction bits; its meaning depends on the
      trap.

   mtvec
      Machine Trap-Vector Base-Address CSR. Configures the machine-mode trap
      entry base and supported dispatch mode.

   Multilib
      A toolchain arrangement providing multiple library variants for different
      architectures, ABIs, or compiler options. Selected libraries must match
      the target ISA and ABI.

   Multiplexer (MUX)
      Logic that selects one of several inputs according to a control value.

   Mutation test
      In parser testing, deliberately changing valid input bytes to check
      rejection or safe handling. This is distinct from proving that every
      malformed input is detected.

   NACK
      Negative Acknowledgement or no acknowledgement. On I2C the receiver
      leaves SDA high during the acknowledgement bit; this may indicate normal
      transfer completion or a problem depending on context.

   Native build
      A build targeting the same platform on which its output is intended to
      execute, such as an x64 Windows simulator built with MSVC. Distinguish it
      from a RISC-V cross-build.

   Native Windows simulator
      A host executable built to exercise embedded software logic directly on
      Windows, without running RISC-V instructions on the FPGA.

   Negative test
      A test using invalid, unsupported, or deliberately corrupted input to
      confirm safe rejection rather than only verifying successful cases.

   Net
      A logical electrical connection between hardware components or ports,
      represented in RTL or a netlist.

   Netlist
      A representation of circuit elements and their interconnections, produced
      during synthesis or implementation.

   Network port
      A numerical endpoint for a network connection. The OpenOCD GDB server
      commonly uses TCP port 3333, but configuration can change it.

   Newlib
      A C library often used with bare-metal GNU toolchains. Some services
      require platform-provided implementations; confirm the library selected
      by the actual toolchain.

   nextpnr
      An open-source FPGA place-and-route tool. The ECP5-specific executable is
      nextpnr-ecp5. It selects physical resources and routes signals, then
      reports timing.

   nextpnr-ecp5
      See :term:`nextpnr`.

   Nibble
      Four bits, equivalent to one hexadecimal digit.

   Ninja
      A build execution tool designed for efficient incremental builds. CMake
      can generate Ninja build files for host and embedded examples.

   Nonce
      A value intended for a particular use, often required to be unique for a
      given cryptographic key. Encryption algorithms have specific nonce
      requirements; a nonce need not be secret.

   Nonvolatile memory
      Memory that retains data without power. Flash and EEPROM are examples.

   NOP
      No Operation. An instruction that advances execution without performing
      an intended computational operation, often used for alignment, delays, or
      padding.

   NOR flash
      A type of nonvolatile flash memory commonly used for firmware and FPGA
      configuration. SPI NOR flash is accessed through a serial interface.

   ns
      Nanosecond, one billionth of a second. Used for FPGA timing, clock
      periods, and memory timing.

   Null pointer
      A pointer value representing no valid object or target. On embedded
      systems, dereferencing an invalid address may cause a trap or unexpected
      peripheral access.

   Objcopy
      A GNU Binutils utility that copies or converts object-file formats. It
      can extract raw bytes from an ELF file, losing metadata such as symbols
      and entry points.

   Objdump
      A GNU Binutils utility for inspecting object files, including sections,
      symbols, and disassembled instructions.

   OCR
      Operation Conditions Register in the SD card context. Reports card
      voltage and operating-condition information, including capacity-related
      status after initialization.

   Offset
      A distance from a specified base, such as a file start, partition start,
      or memory region. Always identify the base when discussing an offset.

   Opcode
      The part of an instruction encoding that identifies the operation or
      operation class.

   Opcode decode
      CPU logic recognizing encoded instruction operations and selecting
      corresponding controls.

   Open hardware
      Hardware designs made available under terms allowing inspection and
      specified reuse or modification. Check the individual design license for
      obligations.

   Open source
      Software or other source material made available under a license
      permitting specified use, study, modification, and redistribution.
      Publicly visible source alone is not necessarily open source.

   Open-drain
      An output that actively pulls a line low but relies on a pull-up to reach
      high. Multiple devices can share an open-drain bus such as I2C.

   openFPGALoader
      An open-source FPGA programming utility supporting numerous boards,
      adapters, and devices. SRAM and flash programming capabilities depend on
      the selected hardware.

   OpenOCD
      Open On-Chip Debugger. Communicates with debug hardware and exposes a
      debugger server that GDB can connect to for target control.

   Operand
      An input or destination of a machine instruction or other operation, such
      as a register, constant, or memory reference.

   Operating system (OS)
      System software that manages resources and provides services to programs.
      The Hazard3-Doom target does not need a general-purpose OS to run its
      bare-metal applications.

   Option / switch
      A command-line argument controlling a tool's behavior, frequently written
      with a leading hyphen. A board switch is instead a physical control.

   Origin
      The conventional Git remote name assigned when cloning. It does not
      necessarily identify the canonical upstream project.

   OS
      See :term:`Operating system (OS)`.

   Oscillator
      An electronic circuit or component generating a periodic reference signal
      used for clocks.

   OSS CAD Suite
      A packaged collection of open-source digital hardware development tools,
      including Yosys and nextpnr for supported FPGA families. CAD means
      Computer-Aided Design; OSS means Open-Source Software.

   OTP
      One-Time Programmable memory or configuration. Typically cannot be erased
      and rewritten through normal operation; permanent provisioning requires
      special care.

   OD1
      Onboard green status LED on the ULX5M-GS. See :term:`OD2`.

   OD2
      Onboard red status LED on the ULX5M-GS. The proposal to rename the
      duplicated D1/D2 silkscreen labels on V005 and potentially earlier
      revisions is tracked as a suggestion in the `upstream hardware wishlist
      <https://github.com/intergalaktik/ulx5m-gs/issues/36>`_. It is not a
      confirmed change for any board revision.

   Out-of-tree build
      Generating build output outside the source directory, which helps isolate
      generated files and separate configurations.

   Overflow
      A result exceeding the representable numeric range or storage capacity.
      Arithmetic overflow and buffer overflow are different problems.

   P&R
      See :term:`Place and route (P&R)`.

   Package
      A physical IC enclosure and pin arrangement, or a software distribution
      bundle. FPGA package selection affects pin mapping and implementation.

   Padding
      Extra bytes or bits inserted for alignment, reserved space, or format
      requirements. Padding is not necessarily part of the executable payload.

   Palette
      A lookup table mapping indexed pixel values to display colors. Doom's
      indexed framebuffer is translated through a palette during presentation.

   Parallel interface
      An interface transferring multiple data bits over separate lines in the
      same transfer, unlike a single serial data stream.

   Parity
      An extra bit representing whether a selected group of bits has an odd or
      even number of ones. It can detect some transmission errors but does not
      correct them.

   Parser
      Software interpreting structured input according to a format. A firmware
      parser must check lengths, offsets, and supported fields rather than
      blindly trusting image contents.

   Partition
      A defined region of storage, such as an SD card partition or firmware
      slot in flash. A wolfBoot partition is not necessarily a file-system
      partition.

   Partition identifier
      Metadata identifying an intended firmware partition or role. A wolfBoot
      image-type field is interpreted according to the configured format and
      policy.

   Patch
      A set of proposed file changes, often represented as a diff. In Doom
      terminology, patch can also refer to graphics or WAD content.

   Path / PATH
      A location within a file system or a signal route through a circuit. A
      timing path is a sequence of circuit elements subject to timing analysis.
      In shell environments, PATH is an environment variable listing
      directories searched for executable commands. Windows and Linux use
      different syntax and separators.

   Payload
      The main data carried inside a file or protocol envelope. In a firmware
      image it typically means the executable firmware bytes, excluding the
      packaging header.

   PC
      Program Counter in CPU/debugging context: the address of an instruction
      in the execution flow. It can also mean Personal Computer when referring
      to the host.

   PCB
      Printed Circuit Board. A physical board with conductive traces connecting
      electronic components.

   PCLK
      A conventional signal name for a peripheral clock in APB designs; in
      video contexts it may instead mean pixel clock. Consult the RTL.

   PE / COFF
      Portable Executable and Common Object File Format. Related formats used
      by native Windows executable and object files, distinct from target
      RISC-V ELF files.

   Peripheral
      A hardware component providing a function beyond the CPU core, such as
      GPIO, UART, SPI, timers, or video.

   Peripheral register map
      Documentation listing a peripheral's register offsets, access
      permissions, and bit fields. Combine the offsets with the correct base
      address to access MMIO.

   PHY
      Physical Layer. Hardware responsible for electrical signaling on an
      interface, such as a DDR3 memory interface or a high-speed serial link.

   PID
      See :term:`USB VID / PID`.

   Pin constraint
      A requirement assigning a logical FPGA port to a physical package pin or
      specifying its electrical properties.

   Pinout
      A description of the functions and positions of a chip's or connector's
      pins.

   PIO
      Programmed Input/Output in some processor contexts, or Programmable
      Input/Output in some microcontrollers. The intended meaning depends on
      the architecture.

   pip
      A Python package installer used to install Python dependencies, such as
      pySerial, in an appropriate environment.

   Pipeline
      CPU organization in which instruction processing is divided into stages
      so multiple instructions can be in progress at once. Dependencies,
      branches, and slow memory can stall it.

   Pixel
      Picture element, the smallest addressable unit of a raster image. A pixel
      may store a palette index or explicit color components.

   Pixel clock
      The clock governing pixel timing in a video pipeline. Its required
      frequency depends on the complete raster, including blanking, and refresh
      rate.

   PKCS #11
      Public-Key Cryptography Standards #11, an API for accessing cryptographic
      tokens and related operations. wolfPKCS11 is an implementation in the
      wolfSSL ecosystem.

   PKCS11
      See :term:`PKCS #11`.

   Place and route
      See :term:`Place and route (P&R)`.

   Place and route (P&R)
      Assigning synthesized logic to physical FPGA resources and connecting
      those resources through programmable routing. The result depends on the
      target, constraints, and seed.

   Plaintext
      Unencrypted data. A plaintext firmware image may still be digitally
      signed and therefore subject to authenticity and integrity checks.

   Plaintext export
      Writing a separate decrypted image file. The wolfBoot encrypted loader can export a checked signed plaintext image without changing the original ciphertext.

   Platform description
      A declaration of a virtual computer's CPU, memory, peripheral address
      ranges and connections. In Renode this normally uses a .repl file.

   PLL
      Phase-Locked Loop. Circuitry that generates or adjusts clocks with
      defined frequency and phase relationships to a reference clock.

   PMP
      Physical Memory Protection. A RISC-V mechanism that can restrict physical
      memory accesses according to configured rules. Availability and behavior
      depend on core configuration and privilege mode.

   PNG
      Portable Network Graphics. A lossless image file format used for
      screenshots and browser-generated screen captures.

   Pointer
      A software value representing a memory address or object location.
      Bare-metal pointers can refer to memory-mapped hardware registers when
      used correctly.

   Polling
      Repeatedly reading a status or checking a condition until it changes. An
      alternative to interrupt-driven operation in some peripheral workflows.

   Port
      Context-dependent: a hardware interface, a network endpoint number, a
      serial interface, or the adaptation of software to a different platform.

   Portability
      The ability to use source on different platforms or compilers with
      appropriate configuration and minimal platform-specific changes.

   Post-quantum cryptography
      See :term:`Post-quantum cryptography (PQC)`.

   Post-quantum cryptography (PQC)
      Cryptographic algorithms designed to resist known attacks using classical
      and quantum computers. Distinguish a standardized algorithm from its
      availability in a specific firmware configuration.

   PowerShell
      A Windows-originated command shell and scripting language, also available
      on other platforms. Its syntax differs from Bash; use it for explicitly
      labeled native host workflows.

   PQC
      See :term:`Post-quantum cryptography (PQC)`.

   PR
      See :term:`Pull request (PR)`.

   Prebuilt image
      A previously generated binary artifact that can be used without
      rebuilding source. Check board compatibility, version, and provenance
      before programming it.

   Preprocessor
      Processes source directives before compilation or synthesis, such as C
      #include and #define or Verilog include directives.

   Prescaler
      A divider or counting stage reducing a clock or event rate before it
      reaches a timer or other circuit.

   Private key
      A secret cryptographic key used, for example, to create digital
      signatures. It should not be embedded in distributed firmware or
      published with a trusted release.

   Privilege mode
      A processor execution level determining which operations or resources are
      accessible. RISC-V defines machine, supervisor, and user modes, but
      implementations need not provide all of them.

   PRNG
      Pseudorandom Number Generator. An algorithm producing a deterministic
      sequence from its internal state or seed. Cryptographic PRNGs have
      additional security requirements.

   Program
      A sequence of instructions, or the act of writing configuration or
      software into a device. Programming an FPGA and loading RISC-V software
      are different steps.

   Program header
      ELF metadata describing program segments and how they are intended to be
      loaded. It is not the same as a section header or a secure firmware
      header.

   Programmer
      Hardware or software that writes configuration or data to a device. FPGA
      programmers are distinct from C compilers.

   Programmer cable
      A physical cable or adapter carrying programming or debug signals between
      host and target. USB connectivity alone does not imply the correct JTAG
      signals or voltage.

   Project Trellis
      An open-source effort documenting the ECP5 bitstream format and providing
      related data and tools. Its ecppack utility produces ECP5 configuration
      bitstreams from supported implementation output.

   Protocol
      Agreed rules for communicating or exchanging data, including message
      formats, ordering, timing, and error handling.

   Provisioning
      Preparing a device with required configuration, identifiers, credentials,
      or trusted keys for later operation.

   PSA Crypto
      Platform Security Architecture cryptography API, intended to provide a
      standardized interface to cryptographic operations and key management.

   PT_LOAD
      ELF program-header type for a :term:`Loadable segment`. The loader uses
      its file and memory sizes, addresses and permissions to map the image.

   Public key
      A cryptographic key that can be distributed and used to verify
      corresponding signatures. A device must obtain a trusted public key or
      trust anchor through a secure mechanism.

   Public-key cryptography
      Cryptography using related public and private keys. Digital signatures
      establish authenticity relative to trusted public keys; key agreement and
      encryption serve other purposes.

   Pull / push
      Git operations. Pull fetches and integrates changes using configured
      behavior; push sends local references and objects to a remote repository.

   Pull request
      See :term:`Pull request (PR)`.

   Pull request (PR)
      A proposal to merge changes into a repository, often reviewed and tested
      before acceptance.

   Pull-up / pull-down
      A resistor or circuit that biases a signal toward a high or low level
      when it is not actively driven.

   PWAD
      Patch WAD. A Doom resource archive that supplements or replaces content
      from an IWAD. A PWAD is not necessarily a complete standalone game-data
      archive.

   PWM
      Pulse-Width Modulation. Varying the duty cycle of a periodic digital
      signal to control an average effect such as LED brightness.

   pySerial
      A Python library providing access to serial ports on supported operating
      systems. Used by project UART utilities.

   Python
      A programming language used for host-side uploaders, tests, image
      processing, and automation.

   Python virtual environment
      An isolated Python package environment, commonly created using venv. It
      helps avoid conflicts between project dependencies and system-wide
      packages.

   QFN / BGA / CABGA
      Integrated-circuit package types: Quad Flat No-lead, Ball Grid Array, and
      ChipArray Ball Grid Array. FPGA tooling must match the fitted device
      package.

   QSPI
      Quad Serial Peripheral Interface. An SPI-related interface using four
      data lines for supported transfers. Actual flash modes depend on the
      hardware and controller.

   RAM
      Random Access Memory. Read/write working storage for code and data;
      ordinary SRAM and DRAM lose their contents when power is removed.

   Raster
      The ordered grid of pixels and timing used for a display image. Video
      scanout includes active image and blanking intervals.

   Raw binary
      A sequence of bytes without the structural metadata of ELF or another
      container. Its load address, entry point, and architecture may need to be
      supplied separately.

   Read the Docs
      A documentation hosting and build service. It renders project Sphinx
      documentation for selected versions.

   Readelf
      A GNU Binutils utility for inspecting ELF headers, sections, segments,
      symbols, and other metadata.

   README
      A repository document explaining a project's purpose, setup, usage, or
      development procedures, often written in Markdown.

   Ready/valid
      A handshake convention in which a producer indicates valid data and a
      consumer indicates readiness. A transfer occurs according to the protocol
      when both conditions are met.

   Refresh
      Periodic restoration of charge in DRAM cells, necessary to preserve
      stored data. In display contexts, refresh means updating the visible
      image periodically.

   Refresh rate
      Number of display refresh cycles per second, typically expressed in
      hertz. It need not equal the rate at which Doom renders new frames.

   Register
      Small storage in a CPU or hardware peripheral. CPU registers hold working
      values; peripheral registers can control hardware or report status.

   Register file
      A collection of CPU registers with read and write access logic.

   Register width
      The number of bits held by a register. Hazard3 integer registers are 32
      bits wide; peripheral register fields may use fewer bits.

   Regression test
      A test designed to detect whether previously working behavior breaks
      after a change.

   Release
      A published, identifiable version of software or hardware source and
      artifacts, often associated with a Git tag.

   Release artifact
      A generated file distributed with a project version, such as a bitstream,
      firmware binary, or ZIP. Verify its target and recorded checksums before
      use.

   Remote
      In Git, a named connection to another repository, commonly origin or
      upstream. In debugging, a target accessed through a connection rather
      than as a native local process.

   Repository
      A collection of version-controlled files and their recorded history.
      Hazard3-Doom uses Git repositories and submodules for its source
      dependencies.

   Renode
      Open-source functional simulation framework for embedded systems.
      Hazard3-Doom uses its generic RiscV32 CPU and custom GPIO model to test
      firmware without a physical FPGA.

   Renode Monitor
      Renode's host-side command console for creating virtual machines,
      loading firmware, stepping CPUs and reading or writing modeled memory.
      Distinct from the target boot monitor.

   Reproducible build
      A build performed using sufficiently controlled source, dependencies,
      tools, and configuration to reproduce an intended result. Strict
      bit-for-bit reproducibility also requires controlling other sources of
      variation.

   Reset
      A signal or operation returning hardware or software to an initial state.
      Resetting the CPU does not necessarily erase RAM, flash, or FPGA
      configuration.

   Reset vector
      The architecture- or implementation-defined starting location used when
      the CPU comes out of reset. It can point to startup code rather than
      directly to an application.

   ReStructuredText
      See :term:`RST`.

   Return address
      The location at which execution should resume after a function call. The
      RISC-V ABI names x1 ra, commonly used to hold a return address.

   Return code
      See :term:`Exit status`.

   Reverse engineering
      Analyzing an existing binary or system to understand its structure and
      behavior. Ghidra supports this process through disassembly,
      decompilation, and analysis.

   RGB
      Red, Green, Blue, the three color components used in digital displays.

   RGB332
      An eight-bit direct color representation with three red bits, three green
      bits, and two blue bits. The project uses it in relevant palette or
      screen-capture representations.

   RGB565 / RGB888
      Color encodings using 5/6/5 bits or 8/8/8 bits for red, green, and blue
      respectively. Do not confuse these direct-color values with indexed pixel
      data.

   RISC
      Reduced Instruction Set Computer. A processor design tradition
      emphasizing a regular instruction set and relatively simple instruction
      operations.

   RISC-V
      An open instruction set architecture (pronounced risk-five). It defines
      software-visible CPU behavior, not a single physical processor or a
      specific FPGA design.

   RISC-V ABI register names
      Conventional names for integer registers, including zero, ra, sp, gp, tp,
      t0-t6, s0-s11, and a0-a7. They describe software conventions over
      architectural registers x0-x31.

   RISC-V debug specification
      The specification for external RISC-V debug mechanisms, including debug
      modules and transport interfaces. The implemented version and features
      must be checked against the core and debugger.

   RISC-V GCC
      See :term:`RISC-V GNU toolchain`.

   RISC-V GNU toolchain
      GNU compiler, assembler, linker, debugger, and related tools built to
      target RISC-V. Toolchain executable prefixes vary, such as
      riscv32-unknown-elf- or riscv-none-elf-.

   RISC-V ISA extensions
      Optional standardized or custom instruction-set features. Examples
      include M (integer multiplication and division), A (atomic instructions),
      C (compressed instructions), Zicsr (CSR access), and Zifencei
      (instruction-fetch synchronization). Confirm enabled extensions for the
      actual core and compiler options.

   RISC-V register x0
      The architectural integer register that always reads as zero. Writes to
      x0 do not change its value.

   ROM
      Read-Only Memory. Storage intended to be read rather than normally
      modified during execution. FPGA boot ROM may be initialized from
      configuration data.

   Root of trust
      A component or initial assumption trusted to establish subsequent
      security decisions. A public-key store and protected boot code can form
      part of a secure-boot root of trust; a writable test loader alone is not
      a hardware root of trust.

   RP2350
      A Raspberry Pi microcontroller offering selectable Arm Cortex-M33 or
      Hazard3 RISC-V processor pairs. Its Hazard3 implementation shares lineage
      with the project's CPU, but configurations and surrounding hardware
      differ.

   RSA
      A public-key cryptographic algorithm family named after Rivest, Shamir,
      and Adleman. RSA signatures and RSA encryption are different operations
      with distinct padding and security requirements.

   RST
      Depending on context, a reset signal or an abbreviation for
      reStructuredText documentation. The file extension .rst refers to the
      markup language.

   Robot Framework
      Open-source keyword-driven test automation framework. Renode's test
      runner uses it to execute .robot suites and produce HTML and XML
      reports.

   RTL
      Register-Transfer Level. A hardware-description abstraction expressing
      operations on signals and data transfers between registers, typically
      using Verilog in this project.

   RTOS
      Real-Time Operating System. An operating system designed to support
      bounded or predictable timing behavior under specified conditions. The
      core project's bare-metal monitor is not an RTOS.

   RTS
      See :term:`CTS / RTS`.

   Runtime
      Normal FPGA application configuration. The packaged ULX5M USB runtime supports USB DETACH back to the bootloader.

   RV32
      The 32-bit RISC-V architecture family, in which integer registers have a
      width of 32 bits. Hazard3 implements RV32, with selected extensions.

   RV32I
      The base 32-bit RISC-V integer instruction set. Additional letters or
      extension names identify optional instruction-set features.

   RV64
      The 64-bit RISC-V architecture family. A binary compiled for RV64 is not
      generally executable by the RV32 Hazard3 core.

   RX
      See :term:`RX / TX`.

   RX / TX
      Receive and Transmit. Serial RX receives data and TX sends it. When
      directly connecting compatible UART interfaces, the transmitting signal
      normally connects to the other interface's receiver, with a shared
      ground.

   S-mode
      See :term:`Supervisor mode (S-mode)`.

   SAO
      Simple Add-On, the connector and add-on ecosystem associated with
      Hackaday events, also known by its original informal name. Supported
      project hardware exposes an I2C-capable add-on interface; consult the
      board pinout.

   SBOM
      Software Bill of Materials. An inventory of software components and
      dependencies, useful for licensing, maintenance, and security analysis.

   Scanout
      Reading framebuffer data and generating the timed pixel stream sent to a
      display.

   SCK
      See :term:`SCLK / SCK`.

   SCL
      Serial Clock Line in I2C. Carries clock signaling for bus transfers.

   SCLK
      See :term:`SCLK / SCK`.

   SCLK / SCK
      Serial clock signal used by interfaces such as SPI. Exact naming depends
      on the device and schematic.

   Screen snip
      The project's display-capture workflow that transfers indexed frame and
      palette data to the browser, which reconstructs an image for download.

   SD / SDHC / SDXC
      Secure Digital card families: SD, High Capacity, and Extended Capacity.
      Card type and file system are distinct; support depends on initialization
      and filesystem implementation.

   SD card
      A removable Secure Digital storage device. Full-size SD and micro-SD are
      physical form factors; capacity class, protocol support, and file system
      must also be considered.

   SD card image
      A file representing the contents of an SD card or partition. It differs
      from copying individual application and WAD files to an already formatted
      card.

   SD card SPI mode
      A mode of accessing compatible SD cards using SPI-style signaling and
      defined SD commands. It is distinct from the card's native SD bus mode.

   SD command
      A protocol request sent to an SD card, such as CMD0 for reset/idle
      initialization. Responses must be interpreted according to the SD
      protocol and mode.

   SDA
      Serial Data Line in I2C. Carries address, data, and acknowledgement
      information.

   SDHC
      See :term:`SD / SDHC / SDXC`.

   SDK
      Software development kit: tools and libraries for building software.
      The .NET SDK includes development tools in addition to a runtime.

   SDR
      Single Data Rate in memory-interface discussions. Transfers data once per
      clock cycle, unlike DDR interfaces.

   SDRAM
      Synchronous Dynamic Random Access Memory. DRAM operating with a clocked
      interface. The ULX3S and ULX4M-LS paths use SDR SDRAM, while DDR3 is
      another kind of SDRAM.

   SDRAM row / column
      Internal DRAM address organization. Memory controllers handle row
      activation and column accesses according to device-specific timing.

   SDXC
      See :term:`SD / SDHC / SDXC`.

   Section
      A named region of an object or ELF file, often grouping code or data,
      such as .text, .rodata, .data, and .bss. Sections are not always
      identical to loadable program segments.

   Sector
      A unit of storage access, often 512 bytes for logical SD card block
      access. Flash erase sectors can be much larger and are defined by the
      device.

   Secure boot
      A startup process that verifies executable firmware against a configured
      trust policy before allowing it to execute. It can use signatures without
      encryption; security depends on protecting the verifier and trust
      anchors.

   Security policy
      Rules specifying which firmware, keys, algorithms, versions, and state
      transitions are permitted. Cryptographic operations enforce only the
      rules implemented and configured.

   Seed
      A numerical starting value used by an algorithm. In FPGA place-and-route
      it influences implementation choices, potentially changing timing results
      without changing RTL behavior.

   Seed sweep
      Running FPGA implementation repeatedly with different seeds, collecting
      timing and other results. A passing seed is meaningful only for the
      correct device, constraints, and tool configuration.

   Segment
      In ELF, a region described by a program header, often representing bytes
      to load into memory. A segment can contain multiple sections.

   Semantics
      The meaning or behavior of a language construct, instruction, or
      interface, as distinct from its textual syntax.

   Semihosting
      A mechanism by which embedded code requests services from a connected
      host debugger. It is not the same as ordinary UART console output.

   Sequential logic
      Digital logic with stored state, generally updated by clocked storage
      elements such as flip-flops.

   SerDes
      Serializer/Deserializer. Circuitry converting between parallel and
      high-speed serial data. Some ECP5 variants provide dedicated high-speed
      transceivers; availability depends on the device.

   Serial
      Transfer of data sequentially over a communication channel. UART, SPI,
      I2C, and JTAG are serial interfaces with different signaling and
      protocols.

   Serial console
      A text-based console carried over a serial connection, often UART through
      a USB bridge. It communicates with firmware, not directly with the host
      shell.

   Serial flash
      Flash memory accessed over a serial interface such as SPI or QSPI. It may
      contain FPGA configuration, firmware, or other persistent data.

   Serial number
      An identifier assigned to an individual device. It is distinct from a USB
      vendor/product identifier identifying a device type.

   Serializer
      Logic converting parallel data into a serial bit stream. Video output
      logic may use serializers to generate high-speed signals from parallel
      pixel values.

   SERV
      An open-source bit-serial RISC-V CPU core designed for small hardware
      resource usage. It is distinct from Hazard3 and may be used in related
      examples or generated controller configurations.

   Setup time
      Minimum time a data signal must be stable before a sampling clock edge
      for reliable capture.

   SHA
      Secure Hash Algorithm, a family of cryptographic hash algorithms. In Git
      discussions, SHA also commonly refers to a commit object identifier; this
      is not automatically a firmware digest.

   SHA-256
      A SHA-2 cryptographic hash algorithm producing a 256-bit (32-byte)
      digest. Used for checking file integrity and in supported firmware
      verification workflows.

   SHA-384 / SHA-512
      SHA-2 algorithms producing 384-bit and 512-bit digests respectively.
      Algorithm choice must match the image format and verifier configuration.

   SHA256
      See :term:`SHA-256`.

   Shell
      A command interpreter that runs programs and scripts. Bash, PowerShell,
      and cmd.exe have different syntax and behavior.

   ShellCheck
      A static analysis tool for shell scripts. Useful for identifying quoting,
      portability, and other issues in project Bash scripts; not required for
      normal operation of a prebuilt FPGA image.

   Sign extension
      Expanding a signed binary value by copying its sign bit into new
      high-order bits, preserving its signed numeric value.

   Sign tool
      Host-side software that produces a signed firmware image in the expected
      format. Its output depends on the selected algorithm, key, header size,
      and build configuration.

   Signal
      A wire-like connection or value representing information in a circuit or
      HDL design. A signal may be one bit or a vector of multiple bits.

   Signature
      See :term:`Digital signature`.

   Signature verification
      Checking a digital signature against the expected message or digest and a
      corresponding public key. A mathematically valid signature is trustworthy
      only if the key and verification policy are trusted.

   Signed firmware
      A firmware image containing or accompanied by a cryptographic signature.
      It may be readable plaintext or additionally encrypted.

   Signed integer
      An integer that can represent negative values. RISC-V integer operations
      interpret signed values using two's-complement representation where
      applicable.

   Simulation
      Running a model of hardware or software to test behavior without the
      final physical target. RTL simulation and the native wolfBoot simulator
      test different things.

   Single-step debug
      See :term:`Step / single step`.

   Slack
      The difference between required and actual timing for a path, according
      to a timing analysis. Negative slack generally indicates a timing
      violation.

   Slot
      A defined firmware storage region used by a bootloader, for example an
      active or update image location. Layout and state transitions depend on
      the configured update strategy.

   Smoke test
      Small initial test that checks whether essential behavior works before
      more detailed tests are attempted.

   SoC
      System on Chip. An integrated system containing CPU, memory interfaces,
      peripherals, and interconnect. In this project, the FPGA implements an
      SoC around Hazard3.

   Soft core
      See :term:`Soft CPU / soft core`.

   Soft CPU
      See :term:`Soft CPU / soft core`.

   Soft CPU / soft core
      A processor described as configurable hardware logic and implemented in
      an FPGA, unlike a fixed hard CPU fabricated into a chip. Hazard3 is a
      soft core in this project.

   Software breakpoint
      A debugger breakpoint implemented by temporarily replacing an instruction
      with a breakpoint instruction, when writable code and target support
      permit it.

   Solder jumper
      A board-level connection intended to be opened or joined by solder to
      select a hardware configuration. Consult the schematic before modifying
      it.

   Source code
      Human-readable instructions or hardware descriptions used to build
      software or hardware. Examples include C, Verilog, Python, and Java.

   Source revision
      A specific version of source code, usually identified by a Git commit. It
      is more precise than the current name of a moving branch.

   Source tree
      The hierarchy of source files and directories in a project checkout.
      Generated build outputs should not be confused with canonical source
      files.

   SP
      See :term:`Stack pointer (SP)`.

   Speed grade
      A manufacturer's device classification related to guaranteed timing
      characteristics. An FPGA build using a faster grade than the physical
      device can produce misleading passing timing results.

   Sphinx
      A documentation generator that converts reStructuredText (and optionally
      other formats) into HTML and other outputs. The project's documentation
      uses Sphinx.

   Sphinx extension
      A Python module that adds behavior to Sphinx documentation builds. The local glossary extension links parsed terms and adds previews without changing the source pages.

   SPI
      Serial Peripheral Interface. A synchronous serial interface typically
      using clock, chip select, and separate data lines. Used with flash and SD
      cards in supported board configurations.

   SPI flash
      See :term:`Serial flash`.

   SPI mode
      The combination of SPI clock polarity and phase controlling when data is
      sampled and changed. The controller and peripheral must agree on the
      mode.

   SRAM
      Static Random Access Memory. Volatile storage that does not require
      DRAM-style periodic refresh. It can refer to CPU data memory or,
      separately, FPGA configuration memory.

   SRAM maintenance programmer
      Temporary FPGA configuration used for guarded primary flash maintenance; not a persistent bootloader.

   STA
      See :term:`Static timing analysis (STA)`.

   Stack
      A last-in, first-out storage structure. In firmware, a stack is a memory
      region used for function calls, temporary values, and saved processor
      state.

   Stack pointer (SP)
      A CPU register holding the current stack location. The RISC-V ABI names
      register x2 sp.

   Stage
      A phase of a process, such as CPU fetch/decode/execute or a boot chain.
      In Git, staging means preparing changes in the index for a commit.

   Staged changes
      Changes recorded in Git's index for inclusion in a subsequent commit.
      Additional edits to the working tree are not automatically included.

   Stall
      A pause in a CPU pipeline or other data-processing circuit while it waits
      for a dependency or resource.

   Startup code
      Low-level instructions executed before the application's main function,
      typically establishing the stack, initializing data, clearing BSS, and
      configuring required processor state.

   State machine (FSM)
      A Finite State Machine. Logic or software moving between a finite set of
      states based on inputs and rules. Often used in peripheral and memory
      controllers.

   Static timing analysis
      See :term:`Static timing analysis (STA)`.

   Static timing analysis (STA)
      Analysis of circuit delays against timing constraints without simulating
      every possible input sequence. Passing STA is essential but does not
      replace functional tests.

   Step / single step
      A debugger operation that executes one machine instruction or one
      source-level step and then halts, depending on the requested command.

   Store instruction
      A CPU instruction writing register data to memory or a memory-mapped
      device. Its address, width, and alignment follow architecture rules.

   Structural hazard
      A CPU pipeline hazard caused by competing instructions needing the same
      hardware resource simultaneously.

   Subdirectory
      A directory nested inside another directory. Repository-relative paths
      describe locations independently of the host checkout directory.

   Submodule
      A Git mechanism for including another repository at a specifically
      recorded commit. The parent repository tracks the submodule reference,
      not all its internal files.

   Supercon
      Hackaday Superconference, an electronics and hardware event associated
      with the project's SAO-related and custom Doom features.

   Supervisor mode (S-mode)
      A RISC-V privilege mode typically used for operating-system supervision.
      Do not assume Hazard3 is configured with S-mode support.

   SVF
      Serial Vector Format. A textual representation of JTAG operations used by
      compatible programmers and test tools.

   Symbol
      A name associated with a program address, function, variable, or other
      object. ELF symbols help debuggers and analysis tools identify code and
      data.

   Symbol table
      A collection of symbols and their properties, commonly stored in an ELF
      file. Stripped binaries may omit many symbols.

   Symmetric cryptography
      Cryptography using a shared secret key, such as AES or ChaCha20
      encryption. In contrast, public-key signatures use distinct private and
      public keys.

   Symmetric key
      A secret key used for encryption and decryption with a symmetric cipher. It is distinct from an Ed25519 public signature-verification key.

   Synchronizer
      Logic used to reduce metastability risk when sampling signals across
      clock domains. A basic single-bit synchronizer does not guarantee safe
      transfer of arbitrary multi-bit data.

   Synchronous
      Coordinated with a clock or a defined timing relationship. Most FPGA
      sequential logic is synchronous; unrelated external signals require
      appropriate synchronization.

   Syntax
      Rules governing the valid written structure of a programming language or
      command. Correct syntax does not guarantee correct behavior.

   Synthesis
      Converting an HDL design into a logical netlist suitable for
      implementation on an FPGA. Yosys performs this step in the open-source
      ECP5 toolchain.

   sysbus
      Name of the system-bus object in the Renode Monitor. It routes accesses
      to mapped memory and peripheral models; for example, ``sysbus.cpu``
      identifies the CPU registered on that bus.

   Syscall
      System call. A software request for a service from an operating system or
      runtime environment. Bare-metal C libraries may require minimal service
      implementations without a full operating system.

   System clock
      The main clock used by a system or SoC fabric. Actual signal names and
      relationships to CPU, DRAM, and video clocks depend on the design.

   SystemVerilog
      An HDL extending Verilog with additional hardware description and
      verification features. Support for particular constructs depends on the
      tools.

   TAP
      Test Access Port. A JTAG interface and state machine that selects and
      controls scan operations.

   Target
      The hardware or platform being programmed or debugged. In this project it
      often means a specific FPGA board containing a Hazard3 processor.

   TCK
      JTAG Test Clock signal.

   Tcl
      Tool Command Language. A scripting language used by OpenOCD configuration
      and some hardware tools.

   TCP
      Transmission Control Protocol. A reliable byte-stream network protocol
      used by GDB remote connections to OpenOCD in common workflows.

   TDI
      JTAG Test Data In signal, carrying serial data into a device's scan path.

   TDO
      JTAG Test Data Out signal, carrying serial data out of a device's scan
      path.

   Terminal
      An application that displays text and accepts input. It may host a local
      shell or a serial console; those are different connections.

   Test fixture
      Known input data or a controlled environment used to test expected
      behavior. Signed, corrupted, and synthetic firmware images are examples
      in the Ghidra/wolfBoot work.

   Test runner
      Program that executes tests, gathers their results and reports success
      or failure. Renode provides renode-test for Robot suites.

   Test signing key
      A key used in educational or automated testing. Publicly distributed
      sample private keys are unsuitable as trust anchors for production
      devices.

   Test vector
      A specific input and expected output used to validate a function,
      protocol, or cryptographic algorithm.

   Testbench
      A simulation environment that drives an HDL design with test inputs and
      checks its outputs.

   Text editor
      An application for creating and modifying text and source files. It
      should preserve the project's intended encoding and line endings.

   Threat model
      A description of which attackers, capabilities, and assets a security
      design intends to address. A secure-boot example loaded through
      unrestricted JTAG demonstrates verification, not necessarily resistance
      to physical attackers.

   Throughput
      The quantity of work or data transferred per unit time, distinct from the
      latency of a single operation.

   Tigard
      An open hardware USB multi-protocol debug adapter based on an FTDI
      FT2232H, used in related FPGA programming workflows.

   Timeout
      A limit on how long a tool or circuit waits for a response. A timeout
      reports missing progress, not necessarily its underlying cause.

   Timing closure
      Achieving all required implementation timing constraints on the correct
      FPGA and speed grade. Merely generating a bitstream does not demonstrate
      timing closure.

   Timing constraint
      A requirement on signal or clock timing, such as a target clock frequency
      or input/output delay. Correct constraints are essential for meaningful
      timing reports.

   Timing report
      A tool-generated analysis of clock frequencies, path delays, slack, and
      timing violations. Interpret it using the actual device and constraints.

   Timing violation
      A timing path failing a specified requirement. A design may appear to
      function despite a violation, but reliable operation is not established.

   Tiny Tapeout
      An educational chip-design initiative that allows small digital designs
      to share an ASIC fabrication project. The related ULX3S workflow lets
      learners implement suitable designs in an FPGA for experimentation.

   TLV
      Type-Length-Value. A data encoding containing an identifier, a length,
      and the value bytes. wolfBoot uses TLVs for image metadata; parse them
      using the correct format and bounds checks.

   TMDS
      Transition-Minimized Differential Signaling. The signaling/encoding used
      by DVI and compatible HDMI video paths. Project implementations generate
      timed digital video from pixel data.

   TMS
      JTAG Test Mode Select signal, controlling the TAP state machine.

   Tool version
      The release or revision of a build or analysis tool. Changes in tool
      versions can affect available options, generated results, and timing.

   Toolchain
      A group of tools working together to build or analyze an artifact. The
      FPGA, RISC-V firmware, documentation, and Ghidra extension each have
      their own toolchains.

   Top-level module
      The root HDL module representing the complete design for a synthesis run.
      It instantiates or connects lower-level modules and board ports.

   TPM
      Trusted Platform Module. A security component providing defined
      operations such as protected keys, measurements, and attestation. Adding
      a TPM does not by itself enforce secure boot.

   Trace
      A record of signal transitions, protocol events, or instruction
      execution. A logic-analyzer trace and a CPU instruction trace are
      different types of evidence.

   Transaction
      A defined communication operation, such as a bus read or write, which can
      take multiple signal phases or clock cycles.

   Transceiver
      Circuitry capable of transmitting and receiving signals. Dedicated FPGA
      high-speed serial transceivers differ from general-purpose I/O pins.

   Trap
      A RISC-V transfer of control to a handler in response to an exception or
      interrupt.

   Tri-state
      A digital output capability with low, high, and high-impedance states.
      Common on shared or bidirectional external interfaces.

   TRNG / RNG
      True Random Number Generator and Random Number Generator.
      Security-sensitive keys and nonces need randomness meeting the relevant
      cryptographic requirements; an FPGA placement seed is not a cryptographic
      key.

   Truncation
      Removing high-order bits, low-order bits, or trailing data depending on
      context. In a firmware parser, truncation can mean required bytes are
      missing.

   Trust anchor
      A key or other trusted initial reference used to validate additional
      information. A secure-boot public key must be protected against
      unauthorized replacement.

   TTL
      Transistor-Transistor Logic, also commonly used informally for
      logic-level serial signaling. Verify actual voltage levels; TTL-level
      UART is not electrically equivalent to RS-232.

   TTY
      A Unix/Linux terminal or serial device interface. USB serial adapters may
      appear as /dev/ttyUSB0 or /dev/ttyACM0.

   Two's complement
      A binary representation of signed integers in which the highest bit has
      negative weight. In 32 bits the signed range is -2147483648 to
      2147483647.

   TX
      See :term:`RX / TX`.

   U-mode
      See :term:`User mode (U-mode)`.

   UART
      Universal Asynchronous Receiver/Transmitter. A serial interface sending
      bytes with start and stop bits without a shared clock. Used for the
      monitor console and application uploads.

   UART console
      See :term:`Serial console`.

   UART uploader
      Host-side software transferring an application, WAD, or other supported
      data to the monitor over a serial link. It is not an FPGA programmer.

   Ubuntu
      A Linux distribution used for the project's build environment, including
      Ubuntu running under WSL on Windows.

   ULX3S
      An open FPGA development board family using Lattice ECP5 devices.
      Different variants have different FPGA capacities and may have different
      external memory configurations.

   ULX3S 12F / 45F / 85F
      ULX3S variants named for their approximate FPGA logic-density class.
      Supported project builds must select the correct device, memory profile,
      package, and speed grade.

   ULX4M
      An FPGA compute-module board family used in the project. Its board
      revision and suffix determine physical hardware features; see the
      hardware guide for exact compatibility.

   ULX4M-LD
      The ULX4M variant used by the project's DDR3 memory path. The project
      uses LiteDRAM for its external memory controller.

   ULX4M-LS
      The ULX4M variant used by the project's SDR SDRAM path. Do not use a
      DDR3-specific bitstream or memory configuration for this board.

   ULX5M-GS
      A related FPGA board based on Cologne Chip GateMate hardware. It appears
      in separate bootloader experiments and is not interchangeable with the
      ECP5-based ULX3S or ULX4M project targets.

   Unit test
      A test focused on a small software component or hardware function in
      isolation from the full system.

   Unsigned integer
      A binary integer interpreted as nonnegative. For an unsigned 32-bit
      integer, the range is 0 through 4294967295.

   Update partition
      A storage region holding a candidate firmware update before or during a
      bootloader's update procedure. Its contents may be signed and optionally
      encrypted depending on configuration.

   Upstream
      The original or authoritative source project from which a fork or
      dependency is derived. An upstream feature may not be present in the
      pinned local submodule revision.

   URI / URL
      Uniform Resource Identifier and Uniform Resource Locator. Web addresses
      are URLs; the project's documentation and Device Tool are accessed
      through such addresses.

   USB
      Universal Serial Bus. The host connection used by programming adapters,
      serial bridges, and supported browser interfaces.

   USB bridge
      A device translating USB communication to another interface such as UART
      or JTAG. It may expose one or more interfaces with different drivers.

   USB CDC
      USB Communications Device Class. Certain devices expose serial-like
      functionality through CDC; not every USB-to-UART bridge implements the
      CDC class.

   USB class
      A standardized category of USB device functionality, such as CDC or DFU.
      Some debug adapters instead use vendor-specific interfaces.

   USB driver
      Operating-system software exposing a USB device or interface to host
      applications. A serial-port driver and WinUSB may expose different access
      methods.

   USB enumeration
      The host's process of detecting and identifying a USB device and its
      interfaces. Enumeration does not establish that firmware execution or
      target JTAG access works.

   USB passthrough
      Making a physical USB device available to a virtual machine or another
      environment. Support varies by host, virtualization layer, and USB
      device.

   USB UART
      See :term:`USB bridge`.

   USB VID / PID
      USB Vendor ID and Product ID. Numbers used by the host to identify a type
      of USB device; they are not the same as a unique serial number or a JTAG
      IDCODE.

   USB-C
      A reversible USB connector specification. Connector shape alone does not
      determine supported data, power, or alternate-mode functionality.

   User mode (U-mode)
      A lower RISC-V privilege mode intended for less-privileged software.
      Availability depends on the processor configuration and system design.

   UTF-8
      A variable-length character encoding compatible with ASCII for basic
      English text. Preserve repository encoding conventions when editing
      files.

   Variable
      A named software value or storage location whose contents may change. In
      HDL the storage or combinational behavior depends on the declaration and
      logic.

   VCC
      See :term:`VCC / VDD`.

   VCC / VDD
      Common schematic labels for positive supply rails. Their actual voltages
      depend on the circuit and must be checked before connecting external
      hardware.

   VCD
      Value Change Dump. A simulation waveform file format. See :term:`.vcd`.

   VCP
      See :term:`Virtual COM Port (VCP)`.

   VDD
      See :term:`VCC / VDD`.

   Verification
      Checking whether a design, program, or image meets defined requirements.
      Functional simulation, timing analysis, regression testing, and
      cryptographic verification address different properties.

   Verilator
      An open-source tool that compiles supported Verilog and SystemVerilog
      designs into executable simulation models and provides lint capabilities.

   Verilog
      A hardware description language used for the processor integration and
      FPGA logic. Unlike C, Verilog can describe parallel hardware that
      operates simultaneously.

   Version control
      Tracking changes to source and related files over time. Git is the
      version-control system used by the project.

   Version string
      Human-readable text identifying a software, firmware, tool, or image
      version. It is distinct from a cryptographically enforced version field
      or Git commit identifier.

   VexRiscv
      An open-source configurable RISC-V CPU generated using SpinalHDL. It is
      distinct from Hazard3 and may appear in related LiteX configurations.

   VHDL
      VHSIC Hardware Description Language, where VHSIC stands for Very High
      Speed Integrated Circuit. An HDL distinct from Verilog.

   VID
      See :term:`USB VID / PID`.

   Virtual address
      An address interpreted through an address-translation mechanism.
      Bare-metal systems without virtual-memory translation generally use
      physical or directly mapped addresses.

   Virtual COM Port (VCP)
      A USB driver interface presenting a device as a serial port on the host,
      such as an FTDI virtual COM port.

   Virtual LED
      Modeled logical LED state that can be inspected or asserted without
      physical hardware or a graphical board display.

   Virtual machine (VM)
      A software-managed computer environment running a guest operating system.
      USB and timing-sensitive hardware access may differ from a native host.

   Virtual memory
      An address abstraction supported by appropriate hardware and software,
      commonly using an MMU. It is not implied by the use of external RAM or a
      linker script.

   Virtual platform
      Software model of a computer, including a CPU, memory and selected
      peripherals. It can execute firmware without the physical board.

   Visual Studio
      Microsoft's integrated development environment. Used for native Windows
      host builds and certain debugging workflows; normal project FPGA builds
      use the documented Linux/WSL toolchain.

   Visual Studio Code (VS Code)
      A separate cross-platform editor from Microsoft, with extensions and
      integrated terminal support. It is not the same application or compiler
      as Visual Studio.

   VisualGDB
      A Visual Studio extension for embedded and cross-platform debugging and
      development, including relevant GDB-based workflows.

   VM
      See :term:`Virtual machine (VM)`.

   Volatile memory
      Memory whose contents are lost when power is removed, such as ordinary
      RAM or FPGA configuration SRAM.

   Voltage rail
      A power supply distribution network providing a particular voltage to
      components. Different FPGA core, I/O, and memory rails may have different
      voltage requirements.

   VS Code
      See :term:`Visual Studio Code (VS Code)`.

   VSYNC
      See :term:`HSYNC / VSYNC`.

   vvp
      The Icarus Verilog runtime used to execute compiled simulation models.

   WAD
      Doom resource archive format, commonly expanded as Where's All the Data?
      Contains data entries called lumps. IWAD and PWAD identify different
      archive roles.

   WAD uploader
      A host utility or browser operation that transfers supported Doom
      resource data to the target's configured storage or memory region.

   Wait state
      An extra cycle or delay inserted when a memory or peripheral cannot
      respond immediately to a transaction.

   Warm boot
      Restarting a system without removing power. It may preserve some memory
      or hardware state, depending on reset and boot logic.

   Watchdog timer
      A timer designed to reset or signal a system if software fails to service
      it as required. Availability depends on the hardware design.

   Watchpoint
      A debugger condition that stops execution when a selected memory address
      or expression is accessed or changed, subject to target debug
      capabilities.

   Waveform
      A representation of how a signal changes with time. Simulation waveforms
      help diagnose digital hardware behavior.

   Web browser
      A host application rendering web pages and executing browser-side code.
      The Device Tool depends on supported browser APIs and user-granted device
      access.

   Web Serial
      A browser API allowing authorized web applications to communicate with
      supported serial ports. The project uses it for console and upload
      operations.

   WebUSB
      A browser API allowing authorized web applications to communicate with
      compatible USB devices or interfaces. The project uses it for supported
      FPGA programming operations.

   WebUSB flasher
      The project's browser-based FPGA programming feature for supported
      hardware. Temporary SRAM programming is not necessarily persistent flash
      programming.

   Windows host
      A computer running Windows and native tools such as PowerShell, a
      browser, Visual Studio, or Windows OpenOCD/GDB. WSL processes use a Linux
      environment even on the same PC.

   WinUSB
      A Microsoft USB driver enabling compatible user-mode applications to
      access USB interfaces. It may be required for a project's browser
      programmer, depending on the device and Windows driver configuration.

   Wishbone
      An open hardware interconnect specification used in FPGA systems,
      including relevant LiteX components. It is distinct from AHB and APB.

   WOLF
      The four-byte ASCII magic marker used at the start of the relevant
      plaintext wolfBoot firmware image format. It identifies a candidate
      format but does not verify its authenticity.

   wolfBoot
      An embedded secure bootloader from wolfSSL that can verify firmware
      images and support selected update and encryption configurations. The
      project's educational examples explore it separately from the ordinary
      resident monitor boot flow.

   wolfBoot simulator
      A host-side build used to exercise wolfBoot logic without the final
      embedded target. A native Windows or Linux simulation does not establish
      RISC-V execution or board-level security behavior.

   wolfCOSE
      A wolfSSL project implementing CBOR Object Signing and Encryption
      functionality. It may appear as a dependency in relevant source trees;
      that does not imply that all wolfBoot images use COSE.

   wolfCrypt
      The cryptographic library underlying wolfSSL's cryptographic operations,
      including supported hashes, signatures, and encryption algorithms.

   wolfHAL
      A hardware abstraction project in the wolfSSL ecosystem, providing
      interfaces for supported hardware and platform services. Its use and
      target support depend on the selected revision and integration.

   wolfHSM
      A wolfSSL hardware security module software framework supporting defined
      client/server cryptographic services. Running it in simulation does not
      make the host a tamper-resistant HSM.

   wolfPKCS11
      A wolfSSL implementation of the PKCS #11 cryptographic token API. It is
      distinct from wolfBoot's image format.

   wolfPSA
      A wolfSSL project implementing PSA Crypto-related interfaces.
      Availability and integration depend on the selected source revision.

   wolfSSL
      The company and name of its embedded TLS library, associated with
      wolfCrypt and related embedded security projects including wolfBoot.

   wolfTPM
      A wolfSSL library providing TPM 2.0 communication and functionality on
      supported platforms. TPM use is separate from ordinary wolfBoot signature
      verification.

   Word
      A context-dependent unit of data. In RV32 programming a word is typically
      32 bits (four bytes); other systems may use different word sizes.

   Working tree
      The files currently checked out in a Git repository, including local
      edits. It can differ from the staged index and the latest commit.

   Workspace
      A directory or development-environment grouping containing source, build
      files, and related project resources.

   Write-back
      A policy or operation writing modified information back to a destination,
      for example a CPU cache or buffer. Its exact meaning depends on the
      subsystem.

   WSL
      Windows Subsystem for Linux. Allows Linux environments such as Ubuntu to
      run on Windows. The project uses WSL/Bash for normal source builds on
      Windows and explicit native Windows tools where required.

   WSL 1 / WSL 2
      Two WSL architectures. WSL 1 translates Linux system calls; WSL 2 uses a
      lightweight virtualized Linux kernel. Filesystem behavior, USB access,
      and supported features differ.

   WSL1
      See :term:`WSL 1 / WSL 2`.

   WSL2
      See :term:`WSL 1 / WSL 2`.

   XIP
      Execute In Place. Running instructions directly from executable storage,
      such as mapped flash, instead of first copying the entire program into
      RAM. It requires suitable hardware mapping and format support.

   XLEN
      The width of RISC-V integer registers, in bits. XLEN is 32 for RV32 and
      64 for RV64.

   XOR
      Exclusive OR. A logic operation producing true when its two binary inputs
      differ. Common in digital circuits and cryptographic algorithms.

   xPack
      A distribution and packaging ecosystem providing development tools
      including RISC-V GCC, GDB, and OpenOCD builds. The project's native
      Windows workflows may use xPack executables.

   YAML
      A text-based structured data format used for configuration, including
      GitHub Actions workflows. Indentation is significant.

   Yosys
      An open-source hardware synthesis framework. Converts supported RTL into
      a netlist for FPGA implementation; it does not compile C firmware.

   Zadig
      A Windows utility for installing or selecting USB drivers for a device
      interface, including WinUSB. Select the exact intended interface;
      changing the wrong driver can disrupt other operations.

   Zba
      RISC-V address-generation extension, including shifted-add instructions
      such as SH2ADD. See :term:`Zba / Zbb / Zbs`.

   Zba / Zbb / Zbs
      RISC-V bit-manipulation extension subsets for address generation, basic
      bit manipulation, and single-bit operations respectively. Confirm actual
      enabled extensions in the core configuration.

   Zbb
      RISC-V basic bit-manipulation extension, including population count
      (CPOP). See :term:`Zba / Zbb / Zbs`.

   Zbs
      RISC-V single-bit extension, including setting an individual bit (BSET).
      See :term:`Zba / Zbb / Zbs`.

   Zero extension
      Expanding an unsigned binary value by filling new high-order bits with
      zeros.

   Zero wait state
      A transaction completed without additional waiting beyond the interface's
      normal timing. This does not imply zero physical delay.

   Zicsr
      The RISC-V standard extension defining CSR access instructions.

   Zifencei
      The RISC-V standard extension defining instruction-fetch synchronization
      through FENCE.I. System-level behavior matters when code is modified or
      loaded before execution.

   ZIP
      An archive format that can bundle and compress files while retaining
      directory structure. A ZIP is not inherently a firmware image; extract
      the intended artifacts before use.
