.. NOTE: English fallback - Croatian translation pending.

V005 blank-flash installation gates
===================================

Preparation only. No erase or write is authorized. A board with a working
primary and runtime is not a blank target. Preserve its independent backup.
Never install the FWPM SRAM maintenance image. No automatic rollback,
protection edits, status writes, bit realignment or retries.

Offline checks
--------------

From the repository root run::

   python3 -B openocd/test-ulx5m-evidence.py
   python3 -B openocd/ulx5m_evidence.py /path/to/stock/build/openFPGALoader

This hashes the actual ELF and packaged primary and reconstructs the
512 KiB padded payload in memory. A shell wrapper or version string is
insufficient. To compare already acquired primary-only evidence, append
``--compare JTAG_FILE NATIVE_FILE``. This checks every byte, including the
erased tail, and rejects all-FF files even if identical. File comparison
cannot establish device identity, freshness or transport independence.

The canonical primary from PR #42 is the seed-160 FWTF-RUNTIME release
from source revision ``914447610b705d12c2132ba6f2cfd25785708761``.
The packaged ``bin/fpga_ulx5m_gs_bootloader.bit`` is 421539 bytes:

* SHA256:
  ``a757e0378cd7975d165644e0cf19a297996faab348507fc7080ae87f093ce2c5``.
* Primary-only payload (524288 bytes, including 102749 FF padding bytes):
  ``20a17c098c85b5afb495d61e254f6bb19d60a5cbe4e11fa6c27bc530319bbc08``.

These pins replace the historical primary and padded-payload pins. The
payload is the raw packaged bitstream followed by FF to the end of the
512 KiB partition; it does not include the runtime. The one-board
persistent boot qualification does not qualify blank-flash erase,
programming or SRAM evidence acquisition. See :doc:`hardware-test-preflight`
before any separately approved bench work. The read-only BRAM qualification
in PR #41 does not demonstrate flash erasure or authorize a write.

What the pinned program establishes
-----------------------------------

Reviewed openFPGALoader v1.2.0 at
``befbab4f646207dbaf1daf8b144dd980ad283dd5``, ELF SHA256
``fdfb074c15bd7416ab54458ba4b1781c81686b53b992d8f5639e4e3e7804b508``.
Line references are relative to that revision's src directory.

* spiFlash.cpp:97 and flashInterface.cpp:149 check protection, issue
  write-enable and chip erase, then wait for WIP to clear. An idle status
  alone cannot prove the command ran. spiFlashdb.hpp:901 has bp_len zero
  for 1F4216. This agrees with the
  `Renesas AT25QL321 Rev. E datasheet <https://www.renesas.com/en/document/dst/at25ql321-datasheet>`_,
  section 7, Tables 2-4. SR1 bits 6..2 are reserved. SRP1/SRP0 protect
  status-register writes. They are not an array block mask. Leave the
  database unchanged. Reject unknown status patterns without changing
  protection, QE or OTP. Sections 8.5 and 8.20 describe polling during
  chip erase and the BUSY transition. A zero mask cannot prove an erase.
* main.cpp:650 and :686 discard JTAG bulk-erase and dump results.
  colognechip.cpp:396 discards erase_and_prog and optional verify results,
  also visible in the ELF calls at 0x1f35fa and 0x1f362a. Programming erases
  covered sectors and writes pages up to 256 bytes (spiFlash.cpp:527).
  Internal verification compares the requested range on the same path.
  The dump implementation at :325 ignores fwrite and fclose failures.
* An external preflight cannot prevent a later process from issuing a
  command after a bad in-process ID. Stock can continue with an unknown
  chip. Before any destructive use require an audited same-session identity,
  geometry and protection check before write-enable, plus propagated errors
  through final drain. The pinned executable remains a read reference.

Staged procedure and stop points
--------------------------------

#. Bind one board and fresh evidence directory to the tool and payload
   hashes. Require a clean powered-off SW1 ON/ON start, board before
   Tigard, 1 MHz, one TAP 0x20000001, IR length 6. Stop on any diagnostic,
   missing completion, nonzero exit, short or stale output, conflicting ID
   or geometry. For every 128 KiB chunk require exactly 1F 42 16 and
   Renesas AT25QL321, 64 sectors, 32 Mbit. Reject 0F A1 0B, 8F A1 0B and
   3E 84 2C without correction.
#. Treat all FF as **indeterminate**. Two identical JTAG dumps can share
   a stuck data path. Require independent native SPI full-array evidence
   from a claimed, hash-pinned SRAM primary, bracketed by valid native
   JEDEC and idle, write-disabled status. Require a live, known non-FF
   control on each path and same-board continuity. A blank array alone
   cannot distinguish a common array-read fault. Stop without independent
   evidence. Existing maintenance backup requires a programmed sync word
   and retries some reads. It cannot serve as the blank verifier unchanged.
   A factory-blank target needs no bulk erase. Preparing a nonblank test
   unit would require a separate explicit erase decision and verification.
#. After independent review and separate primary authorization, require
   another clean JTAG start after SRAM use. Recheck identity and staged
   bytes. Limit the payload to [0, 0x80000), containing only the qualified
   primary padded with FF. Never infer success from progress or exit zero.
   Require a fresh complete 4 MiB guarded JTAG readback equal to that
   payload followed by FF. Stop on any difference or uncertain result.
#. Cold boot from SPI with probes disconnected, claim revision 0002 and
   verify idle FWTF. Independently compare the complete native SPI data
   with the expected image and JTAG data before any runtime authorization.
   Keep runtime at 0x201000 under its existing separately authorized
   workflow. A successful recovery read does not demonstrate restoration.

Reuse draft #11 at ``c20665b9ebd47029a4ade81b36368db4224ed27a`` for
packaged_image, expected_flash(factory=True), geometry-aware chunking,
authorization-time evidence rechecks and finish-bootstrap verification.
Its base differs from develop. Do not run bootstrap-blank unchanged.
Its ERASED classification accepts uniform FF, its command completion check
covers dumps and SRAM but skips persistent -f, and its error expression
misses standalone FAIL. Keep the existing tests and add fault injection
for those cases before enabling a writer. No upstream OpenOCD change is
needed to implement these project gates.

Read-only erase evidence implementation
---------------------------------------

Run ``python3 -B openocd/test-ulx5m-blank.py`` for synthetic fault injection.
The functions in ``openocd/ulx5m_blank.py`` have no write or erase command.
They are separate from the installer. No evidence file authorizes a write.

* For a previously populated board, retain independently collected JTAG
  and native preimages and their trusted off-host digest. Bind the board,
  physical port and capture times to one supervised session. A factory-blank
  device cannot supply this transition and requires separate provenance.
* A future approved erase implementation must check the exact part and
  status in the same session before write-enable and record its own
  observations. Require clean command completion and final drain. Never
  synthesize missing data from a Done message. The stock reader cannot
  supply this record. The cycle verifier consumes consecutive five-byte
  observations (three JEDEC bytes, SR1, SR2). Capture real RDID at the
  two idle endpoints. In the intervening WEL and BUSY observations only
  status is read, with three zero padding bytes. Require at least one
  BUSY sample and return to the original idle state. Preserve the raw
  trace for independent review. Parsed bytes alone cannot authenticate
  the source, board, operation or freshness of a trace.
* After that operation, read_jtag requires the pinned ELF, a new output
  directory and one clean ID scan. All 32 addressed chunks must carry
  exact part, geometry, completion and length evidence. It never declares
  a board erased. Keep the board identified across the clean power-up
  needed for a separately authorized guarded volatile primary load.
* Supply verify_erasure with the evidence directory, the already claimed
  FWTF handle, expected port, two preimage paths, trusted digest and
  captured cycle. It checks the saved reader outputs again and independently
  reads all 4 MiB through vendor IN requests. The qualified firmware in
  bootloader-serv/fw/ulx5m_bootloader.c performs physical RDID before each
  32-byte 0x5b read. The verifier brackets each 128 KiB region with native
  0x5a identity and status checks. It requires the exact layout, idle FWTF
  and dfuIDLE before and after. No USB retry or automatic reconnection.
  Retain native.bin and observations.json with the raw reader evidence.
* A stuck-high transport cannot supply the required varying control
  responses. A path returning FF only for array reads is checked by the
  independent path. A common fault affecting only array data on both
  paths cannot be excluded by passive contents alone. Stop on missing
  provenance, ambiguous telemetry or any discrepancy. The experiment
  testing loss and recovery of the TAP did not exercise this erase path.
