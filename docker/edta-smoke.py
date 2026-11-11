#!/usr/bin/env python3
"""Small offline runtime checks; full EDTA annotation is validated separately."""
import gzip
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

STAGE = sys.argv[1] if len(sys.argv) == 2 else ''


def run(argv, accepted=(0,)):
    print('RUN', json.dumps(argv), flush=True)
    process = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, timeout=240)
    print(process.stdout[-18000:], flush=True)
    if process.returncode not in accepted:
        raise RuntimeError(f'exit={process.returncode}: {argv}')
    return process.stdout


def fixture():
    Path('genome.fa').write_text('>testchr\n' + 'ACGT' * 250 + '\n')
    Path('lengths.txt').write_text('testchr\t1000\n')
    rows = ['   SW   perc perc perc  query position in query matching repeat',
            ' score div. del. ins. sequence begin end (left) repeat class/family', '']
    for i, classification in enumerate(('LTR/Gypsy', 'LINE/L1', 'SINE/Alu', 'DNA/hAT', 'RC/Helitron')):
        start, end = 1 + i * 150, 100 + i * 150
        rows.append(f' 500 0.0 0.0 0.0 testchr {start} {end} ({1000-end}) + TE{i} {classification} 1 100 (0) {i+1}')
    text = '\n'.join(rows) + '\n'
    Path('query.out').write_text(text)
    Path('reference.out').write_text(text)
    with gzip.open('query.out.gz', 'wt') as stream:
        stream.write(text)


def identity():
    output = run(['EDTA.pl', '-h'])
    assert re.search(r'^##### Extensive de-novo TE Annotator \(EDTA\) v2\.3\.5 +#####$', output, re.M)
    for argv, marker, accepted in (
        (['EDTA_raw.pl', '-h'], 'Obtain raw TE libraries', (0, 255)),
        (['EDTA_processK.pl', '-h'], 'Perform EDTA', (0, 255)),
        (['panEDTA.sh'], 'Pan-genome', (1,)),
        (['lib-test.py', '--help'], '--extended_report', (0,)),
        (['TE_sankey_plotter.py', '--help'], '--query', (0,)),
    ):
        assert marker in run(argv, accepted)


def dependencies():
    assert 'All passed' in run(['EDTA.pl', '--check_dependencies'])
    run(['TIR-Learner', '--help'])
    run(['Rscript', '-e', 'library(ggplot2); library(dplyr); library(tidyr); library(here); cat("R dependencies OK\\n")'])


def resources():
    inventory = json.loads(Path('/usr/local/share/taffish/edta/bundled-resources.json').read_text())
    assert inventory
    for entry in inventory:
        file = Path(entry['path'])
        assert file.is_file() and file.stat().st_size == entry['bytes'], file
        assert hashlib.sha256(file.read_bytes()).hexdigest() == entry['sha256'], file
    os.environ['KERAS_BACKEND'] = 'torch'
    import keras
    import numpy as np
    model = keras.models.load_model('/opt/edta/lib/tir-learner4/cnn0912/cnn0912.keras')
    shape = [1] + [int(n) for n in model.input_shape[1:]]
    prediction = model.predict(np.zeros(shape, dtype=np.float32), verbose=0)
    assert prediction.shape == (1, 6) and np.isfinite(prediction).all()
    assert np.allclose(prediction.sum(axis=1), 1, atol=0.001)
    print(f'Bundled identity verified: {len(inventory)} files; CPU model inference OK')


def evaluation():
    fixture()
    run(['lib-test.py', '--genome', 'genome.fa', '--test', 'query.out.gz',
         '--reference', 'reference.out', '--extended_report'])
    report = Path('query.out.repeatmasker.lib.report').read_text()
    assert 'TP:\t500' in report and 'FP:\t0' in report
    assert Path('query.out.superfamily_confusion_matrix.tsv').stat().st_size > 50
    # A missing class must produce an actionable failure, not a shifted score.
    Path('bad.out').write_text('500 0 0 0 testchr 1 100 (900) + TE0\n')
    output = run(['lib-test.py', '--genome', 'genome.fa', '--test', 'bad.out',
                  '--reference', 'reference.out'], accepted=(1,))
    assert 'expected >=11' in output


class Assets(HTMLParser):
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script' and attrs.get('src'):
            raise AssertionError(f'external script: {attrs["src"]}')


def plot():
    fixture()
    run(['TE_sankey_plotter.py', '--query', 'query.out', '--reference', 'reference.out',
         '--genome_length', 'lengths.txt', '--output_dir', 'plots'])
    html = Path('plots/query.out_sankey.html').read_text()
    assert 'Plotly.newPlot' in html and len(html) > 50000
    Assets().feed(html)
    for name in ('heatmap_proportion_plot', 'spider_plot'):
        file = Path(f'plots/query.out_{name}.pdf')
        assert file.read_bytes().startswith(b'%PDF-') and file.stat().st_size > 1000
    assert Path('plots/query.out_confusion_metrics.txt').stat().st_size > 50


functions = {'identity': identity, 'dependencies': dependencies, 'resources': resources,
             'evaluation': evaluation, 'plot': plot}
if STAGE not in functions:
    raise SystemExit('usage: edta-smoke.py identity|dependencies|resources|evaluation|plot')
try:
    with tempfile.TemporaryDirectory(prefix='edta-smoke-') as scratch:
        os.chdir(scratch)
        os.environ['MPLCONFIGDIR'] = str(Path(scratch) / 'matplotlib')
        os.environ['KERAS_HOME'] = str(Path(scratch) / 'keras')
        os.environ['XDG_CACHE_HOME'] = str(Path(scratch) / 'cache')
        os.environ['TORCHINDUCTOR_CACHE_DIR'] = str(Path(scratch) / 'torch')
        functions[STAGE]()
    print(f'PASS stage={STAGE}', flush=True)
except Exception as error:
    print(f'FAIL stage={STAGE}: {error}', file=sys.stderr, flush=True)
    raise
