# Read-only BRAM qualification evidence - 2026-12-30

See [test procedure and results](../../README.md).

The archived mapping is the exact supplied build mapping. The supplied
bitstream and mapping were independently checked against operator-reported
hashes. The two result CSVs were reconstructed from the reported results
and mapping; both match the original hashes exactly. Raw binary captures
were not supplied for independent decoding.

Keep Session 93.sal, the full export, the timing-marker export and exact
build artifacts outside Git. The original session and full export have
not yet been checksummed. Record those hashes when available.

## Verify evidence

From the diagnostic directory, using GNU sha256sum:

```bash
EVIDENCE="$PWD/evidence/2026-12-30-readonly"
(cd "$EVIDENCE" && sha256sum -c SHA256SUMS)
sha256sum -c "$EVIDENCE/SHA256SUMS.build"
```

The first command verifies the three committed CSVs; the second requires
the original build artifacts in readonly-build/. For the external cropped
capture, substitute its actual path:

```bash
CROPPED=/mnt/c/workspace/ulx5m-captures/bram-readonly-20261230-cropped
(cd "$CROPPED" && sha256sum -c "$EVIDENCE/SHA256SUMS.capture")
```

The capture manifest includes the six raw binary files and two original
decoder outputs. To independently decode again, use a fresh directory
containing copies of the six binary files only (the decoder refuses to
overwrite result CSVs), and use the archived mapping:

```bash
REPLAY=$(mktemp -d)
cp "$CROPPED"/digital_*.bin "$REPLAY/"
python3 decode_readonly.py "$REPLAY" "$EVIDENCE/mapping.csv"
(cd "$REPLAY" && sha256sum -c "$EVIDENCE/SHA256SUMS.capture")
```

Require decoder exit status zero and all checksum checks to pass. The
replay directory is separate from the original evidence. Checksums alone
do not make external raw evidence publicly accessible.
