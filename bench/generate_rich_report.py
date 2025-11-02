#!/usr/bin/env python3
"""
Generate a richer benchmark HTML report with interactive plots, per-run viewer,
statistics (CSV/JSON), pairwise tests (if scipy present), outlier detection, and
environment metadata. Writes assets into bench/ and an HTML report that links
the interactive pages and static images.
"""
import os
import sys
import csv
import json
import datetime
import platform
import subprocess
from collections import defaultdict

try:
    import pandas as pd
except Exception:
    pd = None

try:
    import plotly.express as px
    import plotly.io as pio
except Exception:
    px = None

try:
    import scipy.stats as stats
except Exception:
    stats = None

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read_csv(path):
    if pd is not None:
        return pd.read_csv(path)
    rows = []
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


def ensure_input():
    candidates = [
        'bench/results_qubo_large.csv',
        'bench/results_qubo_expanded.csv',
        'bench/results_qubo_cli.csv',
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    print('No input CSV found. Run bench/qubo_benchmark.py first.', file=sys.stderr)
    sys.exit(1)


def compute_stats(df):
    result = {}
    if pd is not None and isinstance(df, pd.DataFrame):
        records = df.to_dict('records')
    else:
        records = df

    groups = defaultdict(lambda: defaultdict(list))
    for r in records:
        n = int(r['n'])
        solver = r['solver']
        energy = float(r['energy'])
        time = float(r['time'])
        groups[n][solver].append({'energy': energy, 'time': time})

    for n in sorted(groups.keys()):
        result[n] = {}
        for solver, items in groups[n].items():
            energies = [it['energy'] for it in items]
            times = [it['time'] for it in items]

            def summarize(vals):
                cnt = len(vals)
                mean = sum(vals)/cnt if cnt else float('nan')
                median = sorted(vals)[cnt//2] if cnt else float('nan')
                std = (sum((x-mean)**2 for x in vals)/(cnt-1))**0.5 if cnt>1 else 0.0
                se = std / (cnt**0.5) if cnt>0 else float('nan')
                ci_low = mean - 1.96*se if cnt>0 else float('nan')
                ci_high = mean + 1.96*se if cnt>0 else float('nan')
                return {'count':cnt, 'mean':mean, 'median':median, 'std':std, 'se':se, 'ci95':(ci_low, ci_high)}

            e_stats = summarize(energies)
            t_stats = summarize(times)

            def iqr_outliers(vals):
                if not vals:
                    return []
                s = sorted(vals)
                q1 = s[max(0, len(s)//4)]
                q3 = s[min(len(s)-1, (3*len(s))//4)]
                iqr = q3 - q1
                low = q1 - 1.5*iqr
                high = q3 + 1.5*iqr
                return [v for v in vals if v < low or v > high]

            e_out = iqr_outliers(energies)
            t_out = iqr_outliers(times)

            result[n][solver] = {
                'energy': e_stats,
                'time': t_stats,
                'outliers': {'energy': e_out, 'time': t_out},
                'raw': items,
            }

    if stats is not None:
        for n in list(result.keys()):
            solvers = sorted([s for s in result[n].keys()])
            comparisons = []
            for i in range(len(solvers)):
                for j in range(i+1, len(solvers)):
                    s1 = solvers[i]
                    s2 = solvers[j]
                    vals1 = [it['energy'] for it in result[n][s1]['raw']]
                    vals2 = [it['energy'] for it in result[n][s2]['raw']]
                    try:
                        if len(vals1) == len(vals2) and len(vals1) > 0:
                            stat_v, p_v = stats.wilcoxon(vals1, vals2)
                            test_name = 'wilcoxon'
                        else:
                            stat_v, p_v = stats.mannwhitneyu(vals1, vals2)
                            test_name = 'mannwhitneyu'
                    except Exception:
                        stat_v, p_v, test_name = None, None, None
                    comparisons.append({'solver_a': s1, 'solver_b': s2, 'test': test_name, 'stat': stat_v, 'pvalue': p_v})
            result[n]['comparisons'] = comparisons

    return result


def export_stats(stats, out_json, out_csv):
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump({'generated': datetime.datetime.utcnow().isoformat() + 'Z', 'stats': stats}, f, indent=2)

    rows = []
    for n in sorted(k for k in stats.keys() if isinstance(k, int)):
        for solver, vals in stats[n].items():
            if solver == 'comparisons':
                continue
            er = vals['energy']
            tr = vals['time']
            rows.append({
                'n': n,
                'solver': solver,
                'energy_median': er['median'],
                'energy_mean': er['mean'],
                'energy_std': er['std'],
                'energy_ci95_low': er['ci95'][0],
                'energy_ci95_high': er['ci95'][1],
                'time_median': tr['median'],
                'time_mean': tr['mean'],
                'time_std': tr['std'],
                'time_ci95_low': tr['ci95'][0],
                'time_ci95_high': tr['ci95'][1],
                'count': er['count'],
            })

    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            for r in rows:
                writer.writerow(r)


def make_plots(df, out_energy_png, out_time_png, out_energy_html, out_time_html):
    # static boxplots per n and interactive median-line if plotly available
    if pd is not None and isinstance(df, pd.DataFrame):
        ns = sorted(df['n'].unique())
        solvers = sorted(df['solver'].unique())

        fig, axes = plt.subplots(1, max(1,len(ns)), figsize=(4*len(ns),4), squeeze=False)
        for i, n in enumerate(ns):
            ax = axes[0,i]
            subset = df[df['n']==n]
            data = [subset[subset['solver']==s]['energy'].values for s in solvers]
            ax.boxplot(data, labels=solvers)
            ax.set_title(f'n={n} (energy)')
            ax.set_ylabel('energy')
        fig.tight_layout(); fig.savefig(out_energy_png); plt.close(fig)

        fig, axes = plt.subplots(1, max(1,len(ns)), figsize=(4*len(ns),4), squeeze=False)
        for i, n in enumerate(ns):
            ax = axes[0,i]
            subset = df[df['n']==n]
            data = [subset[subset['solver']==s]['time'].values for s in solvers]
            ax.boxplot(data, labels=solvers)
            ax.set_title(f'n={n} (time)')
            ax.set_ylabel('time (s)')
        fig.tight_layout(); fig.savefig(out_time_png); plt.close(fig)

        med_df = df.groupby(['n','solver'])[['energy','time']].median().reset_index()
        if px is not None:
            fig_e = px.line(med_df, x='n', y='energy', color='solver', markers=True, title='Median energy vs n')
            pio.write_html(fig_e, out_energy_html, include_plotlyjs='cdn')
            fig_t = px.line(med_df, x='n', y='time', color='solver', markers=True, title='Median time vs n')
            pio.write_html(fig_t, out_time_html, include_plotlyjs='cdn')
        else:
            with open(out_energy_html, 'w', encoding='utf-8') as f:
                f.write(f'<html><body><h3>Interactive plot unavailable (plotly not installed)</h3><img src="{out_energy_png}"/></body></html>')
            with open(out_time_html, 'w', encoding='utf-8') as f:
                f.write(f'<html><body><h3>Interactive plot unavailable (plotly not installed)</h3><img src="{out_time_png}"/></body></html>')
        return

    # fallback: simple PNGs and static HTML placeholders
    agg_energy = defaultdict(lambda: defaultdict(list))
    agg_time = defaultdict(lambda: defaultdict(list))
    for r in df:
        n = int(r['n'])
        s = r['solver']
        agg_energy[n][s].append(float(r['energy']))
        agg_time[n][s].append(float(r['time']))

    ns = sorted(agg_energy.keys())
    fig, axes = plt.subplots(1, max(1,len(ns)), figsize=(4*len(ns),4), squeeze=False)
    for i, n in enumerate(ns):
        ax = axes[0,i]
        solvers = sorted(agg_energy[n].keys())
        data = [agg_energy[n][s] for s in solvers]
        ax.boxplot(data, labels=solvers)
        ax.set_title(f'n={n} (energy)')
    fig.tight_layout(); fig.savefig(out_energy_png); plt.close(fig)

    fig, axes = plt.subplots(1, max(1,len(ns)), figsize=(4*len(ns),4), squeeze=False)
    for i, n in enumerate(ns):
        ax = axes[0,i]
        solvers = sorted(agg_time[n].keys())
        data = [agg_time[n][s] for s in solvers]
        ax.boxplot(data, labels=solvers)
        ax.set_title(f'n={n} (time)')
    fig.tight_layout(); fig.savefig(out_time_png); plt.close(fig)

    with open(out_energy_html, 'w', encoding='utf-8') as f:
        f.write(f'<html><body><h3>Interactive plot unavailable (no pandas/plotly)</h3><img src="{out_energy_png}"/></body></html>')
    with open(out_time_html, 'w', encoding='utf-8') as f:
        f.write(f'<html><body><h3>Interactive plot unavailable (no pandas/plotly)</h3><img src="{out_time_png}"/></body></html>')


def gather_env_meta():
    meta = {}
    meta['generated'] = datetime.datetime.utcnow().isoformat() + 'Z'
    meta['python'] = platform.python_version()
    pkgs = {}
    for p in ('pandas','matplotlib','plotly','scipy'):
        try:
            mod = __import__(p)
            pkgs[p] = getattr(mod, '__version__', 'unknown')
        except Exception:
            pkgs[p] = None
    meta['packages'] = pkgs
    try:
        sha = subprocess.check_output(['git','rev-parse','--short','HEAD'], stderr=subprocess.DEVNULL).decode().strip()
        meta['git_sha'] = sha
    except Exception:
        meta['git_sha'] = None
    return meta


def render_html(stats_json_path, energy_png, time_png, energy_html, time_html, meta, raw_csv, out_html):
    with open(stats_json_path, 'r', encoding='utf-8') as f:
        stats_blob = json.load(f)

        # Build HTML as a plain triple-quoted string to avoid f-string brace parsing
        meta_json = json.dumps(meta, indent=2)
        html = '''<!doctype html>
<html><head><meta charset="utf-8"><title>Q-Insight Rich Benchmark Report</title>
<link rel="stylesheet" href="https://cdn.datatables.net/1.13.6/css/jquery.dataTables.min.css">
<style>body{{font-family:system-ui,Segoe UI,Roboto,Arial;margin:20px}} table{{border-collapse:collapse}} td,th{{border:1px solid #ddd;padding:6px}}</style>
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"></script>
</head><body>
<h1>Q-Insight — Rich Benchmark Report</h1>
<p>Generated: __META_GENERATED__</p>
<h2>Environment</h2>
<pre>__META_JSON__</pre>
<h2>Summary statistics (JSON)</h2>
<a href="__STATS_JSON__">Download stats JSON</a>
<h2>Interactive plots</h2>
<h3>Median lines (interactive)</h3>
<iframe src="__ENERGY_HTML__" style="width:100%;height:400px;border:0"></iframe>
<h3>Median lines (interactive)</h3>
<iframe src="__TIME_HTML__" style="width:100%;height:400px;border:0"></iframe>
<h2>Static boxplots</h2>
<img src="__ENERGY_PNG__" style="max-width:100%" alt="energy boxplots"/>
<img src="__TIME_PNG__" style="max-width:100%" alt="time boxplots"/>
<h2>Raw data (interactive table)</h2>
<p>Below is the raw CSV loaded dynamically — use the search box to filter rows.</p>
<table id="rawtable" class="display" style="width:100%"></table>
<script>
fetch('__RAW_CSV__').then(r=>r.text()).then(txt=>{{
    const rows = txt.trim().split('\n');
    const hdr = rows.shift().split(',');
    const data = rows.map(r=>r.split(','));
    const thead = '<thead><tr>'+hdr.map(h=>`<th>${{h}}</th>`).join('')+'</tr></thead>';
    const body = '<tbody>'+data.map(r=>'<tr>'+r.map(c=>`<td>${{c}}</td>`).join('')+'</tr>').join('')+'</tbody>';
    document.getElementById('rawtable').innerHTML = thead+body;
    $('#rawtable').DataTable({pageLength: 25});
}});
</script>
<h2>Notes</h2>
<ul>
    <li>Outliers are detected using IQR per (n, solver) and listed in the stats JSON.</li>
    <li>Pairwise statistical tests are included when <code>scipy</code> is installed; otherwise they're omitted.</li>
    <li>For very large CSVs the interactive table may be slow — prefer loading the CSV externally.</li>
</ul>
</body></html>'''

        # Replace placeholders with actual values (safe because we avoided f-string)
        html = html.replace('__META_GENERATED__', meta.get('generated', ''))
        html = html.replace('__META_JSON__', meta_json)
        html = html.replace('__STATS_JSON__', stats_json_path)
        html = html.replace('__ENERGY_HTML__', energy_html)
        html = html.replace('__TIME_HTML__', time_html)
        html = html.replace('__ENERGY_PNG__', energy_png)
        html = html.replace('__TIME_PNG__', time_png)
        html = html.replace('__RAW_CSV__', raw_csv)

        with open(out_html, 'w', encoding='utf-8') as f:
                f.write(html)


def main():
    inp = ensure_input()
    print('Using input:', inp)
    df = read_csv(inp)
    stats = compute_stats(df)
    outdir = 'bench'
    os.makedirs(outdir, exist_ok=True)
    stats_json = os.path.join(outdir, 'stats_summary.json')
    stats_csv = os.path.join(outdir, 'stats_summary.csv')
    export_stats(stats, stats_json, stats_csv)

    energy_png = os.path.join(outdir, 'plot_energy_box.png')
    time_png = os.path.join(outdir, 'plot_time_box.png')
    energy_html = os.path.join(outdir, 'plot_energy_interactive.html')
    time_html = os.path.join(outdir, 'plot_time_interactive.html')
    make_plots(df, energy_png, time_png, energy_html, time_html)

    meta = gather_env_meta()
    out_html = os.path.join(outdir, 'report_rich.html')
    render_html(stats_json, energy_png, time_png, energy_html, time_html, meta, inp, out_html)
    print('Wrote:', stats_json, stats_csv, energy_png, time_png, energy_html, time_html, out_html)


if __name__ == '__main__':
    main()
