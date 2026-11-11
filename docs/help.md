taf-edta 2.3.5-r1

Usage:
  taf-edta [TAF-APP-OPTION]
  taf-edta [COMMAND] [ARGS...]
  taf-edta -- [EDTA.PL-OPTION] [EDTA.PL-ARGS...]

Wrapper options:
  -h, --help       Show this usage help
  -v, --version    Show wrapper version
  --compile        Print generated shell code
  --               Pass option-leading arguments to EDTA.pl

Start:
  taf-edta EDTA.pl -h
  taf-edta EDTA.pl --check_dependencies
  taf-edta EDTA.pl --genome genome.fa --threads 4
  taf-edta -- --genome genome.fa --threads 4

Full annotation:
  taf-edta EDTA.pl --genome genome.fa --cds genome.cds.fa --curatedlib curated.fa --exclude exclude.bed --sensitive 1 --anno 1 --evaluate 1 --threads 4

Inputs and recovery:
  Run in a writable project directory with plain filenames. Upstream shell
  commands do not reliably support spaces or metacharacters, even when quoted.
  Copy genome/CDS/BED inputs into the project. Keep sufficient disk space for
  intermediates. Keep failed-run intermediates; for non-MAKER annotation, rerun
  unchanged inputs with --maker 0 --overwrite 0 to reuse completed modules.
  --anno 1 enables genome annotation; --evaluate defaults to 1.
  MAKER warning: never use --maker 1 with --overwrite 0 (also the default).
  Upstream 2.3.5 can silently replace the MAKER-specific mask on resume.
  For MAKER output/recovery, keep the old run and use a new empty directory,
  fresh input copies and explicit --anno 1 --maker 1 --overwrite 1.

Common outputs:
  genome.fa.mod.EDTA.TElib.fa       TE library
  genome.fa.mod.EDTA.intact.gff3    Structurally intact elements
  genome.fa.mod.EDTA.TEanno.gff3    Genome annotation (--anno 1)
  genome.fa.mod.EDTA.TEanno.sum     Class summary (--anno 1)
  genome.fa.mod.MAKER.masked        Masked genome (--anno 1 --maker 1)

Helpers:
  taf-edta EDTA_raw.pl -h
  taf-edta EDTA_processK.pl -h
  taf-edta panEDTA.sh
  taf-edta panEDTA.sh -g genome_list.txt -c genome.cds.fa -t 4
  taf-edta lib-test.py --help
  taf-edta lib-test.py --genome genome.fa --test query.out --reference reference.out --extended_report
  taf-edta TE_sankey_plotter.py --query query.out --reference reference.out --genome_length genome.lengths.tsv --output_dir plots

  panEDTA without arguments prints help and returns 1.
  lib-test needs RepeatMasker class/family column 11; it may index the genome,
  so use a writable local copy. genome.lengths.tsv has name and length columns.
  Open the plotter's HTML in a host browser and PDFs in a PDF reader.
  No server, port or GPU setup is required.

Backends:
  TAFFISH_CONTAINER_BACKEND=docker taf-edta EDTA.pl --check_dependencies
  TAFFISH_CONTAINER_BACKEND=podman taf-edta EDTA.pl --check_dependencies
  TAFFISH_CONTAINER_BACKEND=apptainer taf-edta EDTA.pl --check_dependencies

Shared resources:
  Fixed reference data and CPU models are already shared through the image;
  no per-user download/installer is needed. For an admin-prepared curated FASTA,
  make the host directory readable/traversable, keep it versioned and read-only.
  Each user writes outputs in their own project. Example for all three backends:

  TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-v /srv/taffish/edta/references/v1:/reference:ro' taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4
  TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-v /srv/taffish/edta/references/v1:/reference:ro' taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4
  TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/taffish/edta/references/v1:/reference:ro' taf-edta EDTA.pl --genome genome.fa --curatedlib /reference/curated.fa --threads 4

  The host directory must exist; validate FASTA/checksums before using it.
  No external database is auto-downloaded. Native platform: linux/amd64 only.
  Docker/Podman request amd64 explicitly; ARM hosts require engine emulation.
  See README for version changes, source identity, resource licenses and scope.
