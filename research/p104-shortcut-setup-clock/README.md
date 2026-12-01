# Price the five-shortcut P104 installation on fixed tapes

The two fixed profiles in [Clear1nsight's PR #8089][target] admit a portable
installation in fewer than **2^113 tape transitions**. The producer generates
the complete directory. A second interpreter links the seven getters and
constructs the five direct ordinary receivers and two positive suppliers.
The metered execution supplies the inputs to a tape invoice independent of
#8089's proposed allowance of 2^64 indexed actions for the changed Gaussian
compiler. This is a scoped setup bound for the specified portable
installer. The recurring bound at conditional κ = 39/10000 and the five
multiplication premises come from #8089. [Original setup scope][proof]

## What the two executions cover

The checked source is #8089 at
`39a03a1317b6d066c76f7fea6a5fcbbcd10cf738`. The host bootstrap reconstructs
the 107 runtime files from the archived patches and inputs. Their complete
name-and-content digest is in [CLOCK.json](CLOCK.json). The portable tape
machine starts with these fixed source bytes and the pinned interpreter
and library. Its first invocation opens the inner archives, reconstructs
the five-shortcut Gaussian graph and atlas, and compiles both profiles.
The ordinary/Gaussian heights are `(3000, 3080, 1024)` and
`(8192, 106000, 1681001, 85406)`. Expanding a lazy recipe or materializing
its width during directory emission raises an error.

The emitted 2,492,269 records occupy 36,702,384 bytes. Their SHA-256 is
`d6444797e1b7e3b0348e842b2efc12b9462da55ba8e1530abc477ecdcc021211`.
The native producer at #8089 emits the same bytes. The second invocation starts
in a fresh file namespace seeded with that output and the same runtime image.
It applies the existing seven-getter binding and loads the full directory.
It calls the ordinary and positive supplier constructors directly. The signed
multiplier's top-level import also loads a host-only short-product route, so the
getter check uses the two supplier modules at that boundary. The linked
`grades.py`, `raw_binary_stage.py` and `strong_binary.py` agree byte for byte
with the native link. Both positive recipes have multiplicities (5, 451) and
88 typed cells. The largest instantiated ordinary owner has 154,652,093 bits.
[Native receiver and corruption controls][receiver]

## Tape invoice

Use the scalar WebAssembly interpreter and separate files, code, memory, frame,
label and operand tapes from [Ali Romman's full-store proof][full] and
[active-frame proof][local]. The current runs use the same pinned guest and
deterministic file service. The code census checks the 106,184-byte maximum
function body, 284 control-label depth, 187 locals, 18 parameters and one result.
On the listed guest opcodes, every unpaid step within a function advances or
exits. The largest unpaid interval has length 274, including forward jumps at
`else`. Every loop jump and call consumes fuel. With F charged fuel units, at
most F+2 exits split the remaining work into unpaid intervals. Thus
`(2F+4)*275` bounds the guest instruction count. The tape simulation charges
file operations separately from their guest call opcodes. [Cranelift fuel
rules][fuel] · [Opcode census and input binding](meter.py)

Let `D` be the number of file-service calls, `L = 2^64` the workspace extent
ceiling, and `A = 2^40` the accessible span of one non-host instruction.
The price per invocation is

```text
2^111 + (2F+4)*275*(2^20*A+2^58)
      + (F+2)*512*2^14 + D*2^92 + 2^110 + 4*L*2^12 .
```

The first allowance covers initialization and seeding all source and library
bytes. The per-instruction allowance covers movement and exact arithmetic.
The separate operand charge erases records discarded at branches or returns.
The last allowances cover emitting, linking and clearing the workspace,
including the second invocation's complete source and directory handoff.
The metered file, live memory, seed and pathname bounds satisfy the hypotheses
of the cited tape proof. Both invocations stay below 2^40 fuel and 2^16 host
calls. Their sum is below 2^113 even if both use those ceilings. The
full-store check uses the maximum raw body length and charges each ordinary
operation against L. It gives a combined bound below 2^142.

| Fixed phase | Guest fuel | File-service calls | Guest linear memory |
| --- | ---: | ---: | ---: |
| Produce directory | 809,298,236,428 | 25,043 | 351,666,176 bytes |
| Link and initialize suppliers | 139,987,177,096 | 24,506 | 231,997,440 bytes |

[Trace and exact integer prices](CLOCK.json) · [Invoice checks](verify.py)

The bound concerns an operand-independent setup with a fixed runtime source
image. The checkout bootstrap constructs that image for verification. The tape
invoice pays for materializing it on the machine, for generating the directory
and for receiving the directory. It is a bound in tape transitions under the
written simulation, with Wasmtime fuel and the checked file service providing
the finite execution evidence. The registered replay checks the recorded
invoice and reproduces the native installation. No production-width calendar,
terminal multiplier execution, host speed comparison or proof-kernel replay
is included.

## Reproduce

Run from the repository root with CPython 3.12 and Git.

```sh
python3.12 -B scripts/research_package.py --package research/p104-shortcut-setup-clock
python3.12 -B scripts/check_research_commit.py --package research/p104-shortcut-setup-clock --check-source-history
```

The registered checks recompute both prices, reject four corrupted receipts,
restore the whole native source image and compare the resulting producer and
receiver receipts with #8089, including its five directory corruption tests.

To regenerate tool fuel as well, install Wasmtime 38.0.0 in a private Python
environment and download the two byte-pinned inputs. The host driver
authenticates the guest and archive before execution. The recorded runs used
Wasmtime 38.0.0 and CPython 3.12.15 on macOS 27.0.1 arm64, with CPython 3.12.0
inside the guest.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
"$work/venv/bin/python3.12" -m pip install wasmtime==38.0.0
release='https://github.com/vmware-labs/webassembly-language-runtimes/releases/download/python/3.12.0%2B20231211-040d5a6'
curl -fL "$release/python-3.12.0.wasm" -o "$work/python.wasm"
curl -fL "$release/python-3.12.0-wasi-sdk-20.0.tar.gz" -o "$work/library.tar.gz"
"$work/venv/bin/python3.12" -B research/p104-shortcut-setup-clock/meter.py \
  --wasm "$work/python.wasm" --archive "$work/library.tar.gz" --work "$work/meter"
diff -u research/p104-shortcut-setup-clock/CLOCK.json "$work/meter/clock.json"
```

## Open next questions

- Can a smaller interpreter generate and link the same directory? Start with
  byte equality and all seven getter bindings. Then derive its own opcode,
  file and movement charges.
- Do the higher-rate five-shortcut profiles fit the same tape allowance?
  Rebuild one exact profile and meter both phases. Their different recipe
  widths and directory contents require fresh evidence.

## Credit

Produced by Nick Petalas. Clear1nsight's #8089 supplies the target profiles
and native comparison. Floration's #8088 supplies the five-shortcut source
word. Ali Romman's portable compiler supplies the typed directory, link
adapter and both tape clocks. All predecessor files retain their existing
notices. New work is Apache-2.0.
[Five-shortcut predecessor][shortcuts] · [Portable predecessor][portable]

[target]: https://github.com/CrocSwap/integer-mult-bounds/pull/8089
[proof]: ../p104-shortcut-eta-target/PROOF.md
[receiver]: ../p104-shortcut-eta-target/DIRECTORY.json
[full]: ../frequency-weighted-native-multiplier/portable/TRACE-CLOCK.md
[local]: ../frequency-weighted-native-multiplier/portable/STACK-LOCALITY.md
[portable]: ../frequency-weighted-native-multiplier/portable/README.md
[shortcuts]: https://github.com/CrocSwap/integer-mult-bounds/pull/8088
[fuel]: https://github.com/bytecodealliance/wasmtime/blob/399f857f28ee8845d0cfd4ec71680912b5375831/crates/cranelift/src/func_environ.rs#L368-L474
