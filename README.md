# EDTA

EDTA builds transposable element libraries and annotates repeats in genome assemblies.

EDTA is developed by the [EDTA project](https://github.com/oushujun/EDTA). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `edta` · `2.3.5-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/edta/2.3.5-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/edta) and [GHCR](https://github.com/taffish/edta/pkgs/container/edta).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**EDTA 2.3.5** includes fixed reference data and CPU models for Linux amd64. Select scripts by name after the launcher.

- **Annotation and library tools** include `EDTA.pl`, `EDTA_raw.pl`, `EDTA_processK.pl` and the multi-genome script `panEDTA.sh`.
- **Comparison and plotting** use `lib-test.py` and `TE_sankey_plotter.py`. The comparison script can write a genome index.
- Bundled repeat tools include `RepeatMasker`, `RepeatModeler`, `LTR_retriever`, `TIR-Learner` and `TEsorter`.

**MAKER warning.** Resuming with `--maker 1` and the default `--overwrite 0` can silently replace the MAKER mask. Use a fresh project directory for MAKER output.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`.

```sh
taf update
taf install edta 2.3.5-r1
```

## Quick Start

Place the genome FASTA `genome.fa` in a fresh writable directory. Use simple paths without spaces or shell metacharacters.

```sh
taf-edta-v2.3.5-r1 EDTA.pl --genome genome.fa --threads 4
```

Check `genome.fa.mod.EDTA.TElib.fa` for the repeat library and `genome.fa.mod.EDTA.intact.gff3` for intact elements.

## Usage

### Install and start

Install this release from TAFFISH Hub:

```sh
taf update
taf install edta 2.3.5-r1
taf-edta --help
taf-edta EDTA.pl -h
```

For a local source checkout, use `taf install --from .`. App help and
`--version` describe the wrapper; `taf-edta EDTA.pl -h` describes EDTA.
The app is command-mode: name an executable explicitly, or use
`taf-edta -- --genome genome.fa --threads 4` for the default `EDTA.pl`.

Run in a writable project directory with simple filenames:

```sh
cd edta-run
taf-edta EDTA.pl --check_dependencies
taf-edta EDTA.pl --genome genome.fa --threads 4
taf-edta EDTA.pl --genome genome.fa --cds genome.cds.fa \
  --curatedlib curated.fa --exclude exclude.bed --sensitive 1 \
  --anno 1 --evaluate 1 --threads 4
```

EDTA and its native plotter invoke shell commands. Quoting a host path does not make
all upstream processing safe for spaces or shell metacharacters. Use plain
project, input, output and contig names; do not rename inputs midway through a
run. Copy the genome/CDS/BED into the project directory. Reserve ample local
disk space and RAM for intermediates; the tiny validation example is not a
production resource estimate. No network is needed for the installed toolchain.

### Helpers and offline plots

```sh
taf-edta EDTA_raw.pl -h
taf-edta EDTA_processK.pl -h
taf-edta panEDTA.sh
taf-edta panEDTA.sh -g genome_list.txt -c genome.cds.fa -t 4
taf-edta lib-test.py --help
taf-edta lib-test.py --genome genome.fa --test query.out \
  --reference reference.out --extended_report
taf-edta TE_sankey_plotter.py --query query.out --reference reference.out \
  --genome_length genome.lengths.tsv --output_dir plots
```

These are separate upstream scripts, not EDTA subcommands. `panEDTA.sh` without
arguments prints usage and returns 1. Its list must reference accessible,
simple-named genomes. The new `lib-test.py` accepts compressed RepeatMasker
output, but each row must retain column 11 (`class/family`). Missing classes
must be recovered from the matching source annotation, not filled with an
invented `Unknown`. The evaluator may create a FASTA index next to the genome,
so use a writable local copy.

The native plotter writes a self-contained Plotly Sankey HTML, heatmap/spider
PDFs and a metrics text file. `genome.lengths.tsv` has sequence name and length
in two tab-separated columns. Open the generated HTML directly in a host
browser; PDF viewing is also external. There is no server, port, GPU, notebook
or desktop GUI requirement. This is upstream visualization, not a replacement
report written by TAFFISH. Inputs are local RepeatMasker results.

The native plotter also requires simple input/output paths without spaces or
shell metacharacters. A quoted path can reach Python correctly and still fail
in its internal bedtools shell commands. Use a simple project directory and
filenames; this package does not patch the upstream script.

### Changes from 2.3.0-r2

- Official 2.3.5 source replaces the old 2.3.0 BioContainers image. Scientific
  source files remain byte-identical to the fixed official archive.
- TIR-Learner 4.07 uses the bundled CPU model and `grfmite-rs`; the old
  `grf-main` interface is no longer advertised.
- `lib-test.py` replaces `lib-test.pl`; consult its new long-option help.
- Annotation evaluation defaults to 1 when annotation is requested.
  MAKER masking now defaults to 0; explicitly request `--maker 1`.
- Rice 7.0.1/MTEC2026 references and native Sankey/heatmap/spider plotting
  are included. EDTA's optional `install_ProcessRepeats.sh` patch is not applied.
- This remains a runtime image. Compilers, development sysroots and static
  archives pulled in by R packaging are removed after notices are retained;
  compiling new R/Python extensions in the image is not supported.

### TAFFISH help

```sh
taf-edta-v2.3.5-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/edta/2.3.5-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Outputs and resume

Common outputs, relative to the input genome basename:

| File | Purpose |
| --- | --- |
| `genome.fa.mod.EDTA.TElib.fa` | Non-redundant TE library |
| `genome.fa.mod.EDTA.intact.gff3` | Structurally intact TE annotation |
| `genome.fa.mod.EDTA.TEanno.gff3` | Whole-genome annotation, with `--anno 1` |
| `genome.fa.mod.EDTA.TEanno.sum` | Whole-genome class summary |
| `genome.fa.mod.MAKER.masked` | Additional masked genome, only with `--maker 1 --anno 1` |

Keep intermediate directories if interrupted. For ordinary annotation **without
MAKER output**, resolve the logged error and rerun unchanged inputs with
`--maker 0 --overwrite 0` to reuse completed modules. Resume may repeat
post-processing; it is not a promise of byte-identical intermediate files.
Do not equate a cached result with validation of changed inputs.

**EDTA 2.3.5 upstream limitation: do not combine `--maker 1` with
`--overwrite 0`, including its implicit default.** On a completed run, the
upstream script can replace the existing MAKER-specific masked genome with the
ordinary annotation mask. The command can still exit successfully. This package
preserves the official script unchanged; this combination is not supported.
To produce or recover MAKER output, preserve the old run and start a **new,
empty project directory** with fresh input copies and explicit
`--anno 1 --maker 1 --overwrite 1`. Do not reuse the old output directory or
trust a MAKER file from an affected resume; retain it only as diagnostic evidence.

A lack of detected elements can be biological or technical; inspect logs before
using upstream `--force 1`. The wrapper does not silently ignore failed stages.

## Technical Details

Release: [v2.3.5-r1](https://github.com/taffish/edta/tree/v2.3.5-r1) · [Package manifest](https://github.com/taffish/edta/blob/4c3905a1a9e4b21b62337404fc56a853485b47e3/taffish.toml) · Image: `ghcr.io/taffish/edta:2.3.5-r1`

<details>
<summary>Package overview</summary>

[EDTA](https://github.com/oushujun/EDTA) constructs transposable-element libraries
and genome repeat annotations. This release packages **EDTA 2.3.5-r1** from
the fixed official source, with a separately locked CPU runtime.

| Package | Identity |
| --- | --- |
| Kind / command | tool / `taf-edta` |
| Version / platform | 2.3.5-r1 / linux/amd64 |
| Image | `ghcr.io/taffish/edta:2.3.5-r1` |
| Wrapper / upstream license | Apache-2.0 / GPL-3.0-only |

</details>

<details>
<summary>Build identity and reproducibility</summary>

| Component | Fixed identity |
| --- | --- |
| EDTA | 2.3.5, commit `1863b320bd4a219ed21249fa1e7a2ed9b0446487` |
| Source archive SHA256 | `cfad52c16656c28384e15ce7e2ed667fff7433efca90e6c4ccefd82b55ae0b3e` |
| Base | `mambaorg/micromamba:2.10.0@sha256:e1476182cd40eb1f7c0cfae4adec9bfd78f3d7f05c61368306abfdc8939c1198` |
| Dependencies | `docker/locks/linux-64.lock`: explicit artifact URLs and SHA256 |
| Main runtimes | Python 3.12.16, R 4.5.3, PyTorch 2.11.0 CPU, Keras 3.14.1 |
| Core tools | TIR-Learner 4.07, RepeatMasker 4.2.3, RepeatModeler 2.0.8, LTR_retriever 3.0.5 |
| Container | `ghcr.io/taffish/edta:2.3.5-r1` |

Build from the repository root with `docker build -f docker/Dockerfile .`.
The canonical GitHub Action is copied unchanged from a fresh `taf new` scaffold.
The Dockerfile uses only lightweight installation/identity checks. Annotation,
model inference, evaluation and plotting are runtime acceptance tests.

Pinned hashes detect changed content, but do not guarantee that external
GitHub/Conda artifacts remain downloadable forever. The Dockerfile frontend
uses a moving major tag. Rebuilding later may fail if an artifact disappears;
the image is not a permanent offline or bit-identical rebuild promise.
On a failed fetch, distinguish a network/TLS failure from a missing artifact or
changed/truncated content. An original artifact may only be restored from a
trusted copy matching its recorded hash. New artifacts require provenance and
license review plus fresh validation; do not bypass checks or blindly refresh
the dependency lock.

Installed package identities, bundled-resource hashes and the explicit
development-file removal list are under `/usr/local/share/taffish/edta/`.
Dependency notices/recipes are retained under
`/usr/share/licenses/edta-dependencies/`. Models, CPU libraries, R/Java,
BLAST/RepeatMasker and reference data account for most runtime size.
The validated amd64 image is 5,252,138,675 bytes (about 5.25 GB, Docker's
uncompressed accounting); the local SIF is 1,725,997,056 bytes. The dependency
prefix occupies about 4.9 GiB, the official EDTA tree 89 MiB and dependency
notices 45 MiB. The package cache is about 72 KiB. These are measured candidate
sizes, not peak build or analysis workspace requirements.

</details>

<details>
<summary>Validation scope</summary>

The current linux/amd64 candidate was built and tested natively on Linux with
Docker, Podman and an actual read-only Apptainer SIF. Acceptance covers all
manifest checks (including Docker/Podman read-only-root runs), the real frozen
wrapper, ordinary-user output ownership, read-only shared inputs, local model
inference, fresh MAKER annotation, non-MAKER resume, evaluation and native plots.
The upstream Sankey HTML was opened directly in a browser and its two PDFs were
visually checked. Tests use the official tiny fixture and synthetic evaluation
rows; they are software checks, not scientific or production-scale validation.
The independent multi-genome panEDTA workflow was not run end-to-end; its
original script and dependencies remain available, with its help entry tested.
Published CI/GHCR/Index identities must be checked separately after publication.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: GPL-3.0-only.

### Backends and shared references

The supported image platform remains **linux/amd64**. Docker and Podman receive
`--platform linux/amd64` from the thin wrapper. ARM hosts may use engine
emulation; this is not native ARM64 support. The TIR-Learner CPU/Conda dependency
closure is locked for Linux x86_64 only.

Select the backend explicitly when needed:

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-edta EDTA.pl --check_dependencies
TAFFISH_CONTAINER_BACKEND=podman taf-edta EDTA.pl --check_dependencies
TAFFISH_CONTAINER_BACKEND=apptainer taf-edta EDTA.pl --check_dependencies
```

Fixed reference data and the TIR-Learner neural model are already included in the
image. They are read-only runtime assets shared by every user, not downloaded
into each user's home. CPU inference is supported; the image does not require
CUDA. Admins need not run a model installer.

The fixed resource inventory contains 455 files (617,055,649 bytes, about
617 MB): EDTA references 84.5 MB, TIR-Learner model formats 1.44 MB and joint
references 87.7 MB, TEsorter databases 271.0 MB, and AnnoSINE data 172.5 MB.
These identities are tied to the EDTA source and locked dependency artifacts;
they are not a separately updated, runtime-selected download catalog. Preserve
the image version when reusing them. Project intermediates require additional
space beyond the image and input files.

A small TIR-Learner launch adapter supplies private temporary PyTorch/Keras
caches for host UIDs that have no passwd entry in the image, forwards termination
signals and removes its own cache after the child stops. It does not change the
upstream program or model. Explicit TORCHINDUCTOR_CACHE_DIR/KERAS_HOME settings
are respected and never removed by this adapter.

For an additional curated library, an administrator can prepare a versioned
directory such as `/srv/taffish/edta/references/v1` once. Preserve its origin,
license and checksum manifest. Make directories traversable and files readable
by intended users, but not writable by them. Avoid credentials or private data
in a broadly readable reference directory. Each user writes results to their
own project, not to the shared library:

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS='-v /srv/taffish/edta/references/v1:/reference:ro' \
  taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4

TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS='-v /srv/taffish/edta/references/v1:/reference:ro' \
  taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4

TAFFISH_CONTAINER_BACKEND=apptainer \
TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/taffish/edta/references/v1:/reference:ro' \
  taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4
```

The host reference path must exist; mount the parent when a file is a symlink,
and ensure its target stays inside that mounted tree. Explicit paths are not
auto-discovered, installed or rewritten. Validate the chosen FASTA and checksum
before running. This app does not download external databases or licensed
Repbase data. To update shared references, publish a new versioned directory
instead of replacing an in-use tree.

### Licenses and citations

The TAFFISH wrapper is Apache-2.0 ([LICENSE](LICENSE)); EDTA's official source is
GPL-3.0-only. Dependency and data licenses are distinct from the wrapper license:

| Material | Source / terms |
| --- | --- |
| EDTA scripts and bundled reference provenance | Official EDTA source, `LICENSE` and `database/README.md` |
| TIR-Learner code/model/reference payload | KGerhardt/TIR-Learner 4.07 distribution, GPL-3.0-or-later notices |
| TEsorter / AnnoSINE | Packaged GPL-3.0-or-later / MIT notices; preserve underlying data attribution |
| Dfam consensus/HMM data | Dfam CC0; installed provenance retained |
| UniProt-derived protein data | UniProt CC BY 4.0; retain attribution and applicable third-party rights |
| RepeatMasker / RepeatModeler | Their installed licenses and notices; no separately licensed Repbase add-on |
| PyTorch, MKL, Java, R and other dependencies | Individual package licenses in the notice archive |

Bundling a tool does not grant additional rights to user-supplied data.
For official resource attribution, see the retained upstream database README
and the licenses shipped with each dependency.

Cite Ou et al. (2019), *Genome Biology*, DOI
[10.1186/s13059-019-1905-y](https://doi.org/10.1186/s13059-019-1905-y)
for EDTA, and Ou et al. (2024), *Genome Research*, DOI
[10.1101/gr.278131.123](https://doi.org/10.1101/gr.278131.123) for panEDTA.
Also cite the underlying tools and data used in your analysis.

- [Official release](https://github.com/oushujun/EDTA/releases/tag/v2.3.5)
- [Upstream usage/wiki](https://github.com/oushujun/EDTA/wiki)
- [RepeatMasker libraries](https://repeatmasker.org/libraries/)
- [UniProt terms](https://www.uniprot.org/help/license)

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
