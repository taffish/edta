taf-edta 2.3.0-r1

TAFFISH wrapper for EDTA, the Extensive de novo TE Annotator. EDTA builds
high-quality transposable element libraries and can annotate repeats across a
genome. This app packages the BioContainers EDTA 2.3.0 environment.

Usage:
  taf-edta [TAF-APP-OPTION]
  taf-edta [COMMAND] [ARGS...]
  taf-edta -- [EDTA.PL-OPTION] [EDTA.PL-ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Recommended EDTA command:
  taf-edta EDTA.pl -h
  taf-edta EDTA.pl --check_dependencies
  taf-edta EDTA.pl --genome genome.fa --threads 10
  taf-edta EDTA.pl --genome genome.fa --cds genome.cds.fa --curatedlib curated.fa --exclude exclude.bed --overwrite 1 --sensitive 1 --anno 1 --threads 10

Default-command option passthrough:
  taf-edta -- -h
  taf-edta -- --check_dependencies
  taf-edta -- --genome genome.fa --threads 10

EDTA helper commands:
  taf-edta EDTA_raw.pl -h
  taf-edta EDTA_raw.pl --genome genome.fa --type ltr --threads 10
  taf-edta EDTA_processK.pl -h
  taf-edta lib-test.pl -h
  taf-edta panEDTA.sh
  taf-edta panEDTA.sh -g genome_list.txt -c cds.fa -t 10

Bundled runtime tools:
  taf-edta RepeatMasker -h
  taf-edta RepeatModeler -h
  taf-edta BuildDatabase -h
  taf-edta LTR_retriever -h
  taf-edta TEsorter -h
  taf-edta makeblastdb -version
  taf-edta samtools --version
  taf-edta Rscript --version
  taf-edta python3 --version

Core EDTA inputs:
  --genome      Genome FASTA. Required for EDTA.pl.
  --species     Rice, Maize, or others. Default: others.
  --cds         Coding sequence FASTA used to purge gene sequences.
  --curatedlib  Curated TE library trusted by EDTA.
  --rmlib       RepeatModeler classified library.
  --sensitive   Use RepeatModeler to recover additional TEs.
  --anno        Perform whole-genome TE annotation after library construction.
  --exclude     BED regions to exclude from masking output.
  --threads/-t  Number of threads.

Common outputs:
  genome.fa.mod.EDTA.TElib.fa       Final non-redundant TE library
  genome.fa.mod.EDTA.intact.gff3    Structurally intact TE annotation
  genome.fa.mod.EDTA.TEanno.gff3    Whole-genome TE annotation, with --anno 1
  genome.fa.mod.EDTA.TEanno.sum     Whole-genome TE annotation summary
  genome.fa.mod.MAKER.masked        Low-threshold masked genome, with --anno 1

Notes:
  - taf-edta --help and taf-edta --version are handled by the TAFFISH
    wrapper. Use taf-edta EDTA.pl -h or taf-edta -- -h for upstream EDTA help.
  - EDTA is path-sensitive. Run from the working directory containing your
    input files, and prefer plain local filenames such as genome.fa instead of
    absolute paths or symlinks.
  - EDTA performs substantial I/O. Use a fast local working directory for real
    genomes.
  - The app keeps the full BioContainers/Bioconda dependency set: RepeatMasker,
    RepeatModeler, BLAST+, LTR_retriever, LTR_FINDER_parallel,
    LTR_HARVEST_parallel, TIR-Learner, HelitronScanner, AnnoSINE, TEsorter,
    GenomeTools, TRF, GRF, CD-HIT, SAMtools, BEDTools, R, Python, Java, and
    Perl modules.
  - The image is large because EDTA is a full repeat-annotation pipeline with
    many frozen third-party tools and runtime data.
  - This release is native linux/amd64 only. On arm64 machines such as Apple
    Silicon Macs, Docker can run the amd64 image through emulation:
      DOCKER_DEFAULT_PLATFORM=linux/amd64 TAFFISH_CONTAINER_BACKEND=docker taf-edta EDTA.pl --check_dependencies
    This is not native arm64 support; Podman or Apptainer on arm64 may require
    separate amd64 compatibility support.

Container:
  image: ghcr.io/taffish/edta:2.3.0-r1
  base:  quay.io/biocontainers/edta:2.3.0--hdfd78af_0
  supported backends: apptainer, podman, docker
  supported platforms: linux/amd64

Upstream:
  project: EDTA
  repo:    https://github.com/oushujun/EDTA
  wiki:    https://github.com/oushujun/EDTA/wiki
  license: GPL-3.0-only
  citation: Ou et al. 2019, doi:10.1186/s13059-019-1905-y, PMID:31843001
