"""Configured, auditable scientific plots. Python 3.10+, pandas/numpy/matplotlib/Pillow.
Not a substitute for reading the case dictionary. No imputation or significance tests.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import shutil
import statistics
from pathlib import Path

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def run(source, config, output):
    source, config, output = map(Path, (source, config, output))
    cfg = json.loads(config.read_text(encoding='utf-8'))
    if output.exists() and any(output.iterdir()):
        raise ValueError('Use a fresh output directory; prior artifacts must not be overwritten')
    output.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR', str(output/'mpl-cache'))
    import numpy as np
    import pandas as pd
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    kind = cfg['kind']
    if kind not in ('scatter', 'group', 'histogram', 'line', 'correlation'):
        raise ValueError('Unsupported plot kind')
    width = float(cfg.get('width_mm', 180 if kind == 'correlation' else 120))
    height = float(cfg.get('height_mm', 90))
    dpi = int(cfg.get('dpi', 300))
    if width < 60 or height < 50 or dpi < 300:
        raise ValueError('Figure too small or DPI below 300')
    raw = pd.read_csv(source, dtype=str, keep_default_na=False, encoding=cfg.get('encoding','utf-8-sig'))
    if '_source_row' in raw:
        raise ValueError('reserved column _source_row')
    raw.insert(0, '_source_row', np.arange(2, len(raw)+2))
    numeric = cfg.get('columns', []) if kind == 'correlation' else [cfg['y']]
    if kind in ('scatter','line'):
        numeric = [cfg['x']] + numeric
    required = list(dict.fromkeys(numeric + ([cfg['group']] if cfg.get('group') else [])))
    if set(required) - set(raw.columns):
        raise ValueError('Required columns absent')
    if kind == 'correlation' and len(numeric) < 2:
        raise ValueError('Correlation requires at least two explicit numeric fields')
    units = cfg.get('units', {})
    issues, data = [], raw.copy()
    for col in numeric:
        sentinels = set(cfg.get('missing', {}).get(col, ['']))
        series = raw[col].map(lambda x: None if x in sentinels else x)
        parsed = pd.to_numeric(series, errors='coerce')
        for i in raw.index:
            if pd.isna(parsed[i]) or not np.isfinite(parsed[i]):
                issues.append(dict(source_row=int(raw.loc[i,'_source_row']), field=col,
                                   raw=raw.loc[i,col], status='missing' if series[i] is None else 'parse_failure'))
                parsed[i] = np.nan
        data[col] = parsed
    # Explicit complete-case policy, never silently impute or remove finite outliers.
    valid = data[numeric].notna().all(axis=1)
    if cfg.get('group'):
        valid &= raw[cfg['group']].ne('')
        for i in raw.index[raw[cfg['group']].eq('')]:
            issues.append(dict(source_row=int(raw.loc[i,'_source_row']), field=cfg['group'],raw='',status='missing_group'))
    plotted = data.loc[valid].copy()
    if plotted.empty:
        dump(output/'quality.json', {'status':'failed','issues':issues,'reason':'No complete records'})
        raise ValueError('No complete records')
    line_rows = data.loc[data[cfg['x']].notna() & (raw[cfg['group']].ne('') if cfg.get('group') else True)] if kind == 'line' else None
    if kind == 'line' and line_rows.duplicated(([cfg['group']] if cfg.get('group') else [])+[cfg['x']]).any():
        raise ValueError('Duplicate time/x within group: define an aggregation explicitly')
    interval = cfg.get('interval', 'sd')
    if interval not in ('sd','se','none'):
        raise ValueError('Supported intervals: sd, se, none; CI needs case-specific implementation')
    colors = ['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#000000']
    markers = ['o','s','^','D','v','P']
    groups = sorted(plotted[cfg['group']].unique()) if cfg.get('group') else ['all']
    if len(groups) > 6:
        raise ValueError('More than 6 groups: use case-specific faceting')
    from matplotlib import font_manager, ft2font
    text = ' '.join(map(str, list(cfg.get('labels',{}).values()) + list(units.values()) + list(groups) +
                          [cfg.get('title',kind),cfg.get('group',''),'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ()-=+.,/']))
    needed = {ord(c) for c in text if not c.isspace()}
    preferred = [cfg['font']] if cfg.get('font') else ['DejaVu Sans','Noto Sans CJK SC','Microsoft YaHei','SimHei','Arial Unicode MS']
    candidates = sorted(font_manager.fontManager.ttflist,key=lambda f: (preferred.index(f.name) if f.name in preferred else len(preferred),f.name,f.fname))
    selected = None
    for font in candidates:
        if cfg.get('font') and font.name != cfg['font']:
            continue
        try:
            if needed <= set(ft2font.FT2Font(font.fname).get_charmap()):
                selected = font; break
        except (OSError,RuntimeError):
            continue
    if selected is None:
        raise ValueError('No installed font covers all labels; supply a supported font or explicit translated labels')
    plt.rcParams.update({'font.size':8,'axes.labelsize':9,'axes.titlesize':10,'lines.linewidth':0.9,
                         'pdf.fonttype':42,'svg.fonttype':'none','font.family':selected.name})
    fig, ax = plt.subplots(figsize=(width/25.4,height/25.4), layout='constrained')
    label = lambda col: cfg.get('labels',{}).get(col,col) + ' ('+units.get(col,'unit unknown')+')'
    checks, summaries, mapping = [], [], []
    dump(output/'font_check.json',dict(font=selected.name,path=selected.fname,all_label_glyphs_supported=True))
    for j, group in enumerate(groups):
        sub = plotted[plotted[cfg['group']].eq(group)] if cfg.get('group') else plotted
        vals = sub[cfg['y']].to_numpy(dtype=float) if kind != 'correlation' else None
        mapping.append(dict(group=str(group),color=colors[j],marker=markers[j],source_rows=sub['_source_row'].astype(int).tolist()))
        if kind == 'scatter':
            artist=ax.scatter(sub[cfg['x']], vals, s=18, color=colors[j], marker=markers[j],label=str(group),alpha=.8)
            checks.append(dict(check='scatter_points_'+str(group),observed=len(artist.get_offsets()),expected=len(vals),pass_=len(artist.get_offsets())==len(vals)))
        elif kind == 'line':
            # Retain missing y as gaps; do not connect across missing observations.
            allsub = data[data[cfg['group']].eq(group)] if cfg.get('group') else data
            allsub = allsub[allsub[cfg['x']].notna()].sort_values(cfg['x'],kind='stable')
            artist,=ax.plot(allsub[cfg['x']],allsub[cfg['y']],color=colors[j],marker=markers[j],markersize=3,label=str(group))
            mapping[-1]['line_source_rows_including_gaps']=allsub['_source_row'].astype(int).tolist()
            checks.append(dict(check='line_finite_points_'+str(group),observed=int(np.isfinite(artist.get_ydata()).sum()),expected=len(vals),pass_=int(np.isfinite(artist.get_ydata()).sum())==len(vals)))
        elif kind == 'histogram':
            bins = cfg.get('bins', 10)
            edges = np.histogram_bin_edges(plotted[cfg['y']], bins=bins)
            counts, _ = np.histogram(vals,bins=edges)
            ax.hist(vals,bins=edges,histtype='step',color=colors[j],linestyle=['-','--',':','-.','--',':'][j],label=str(group))
            summaries.append(dict(group=str(group),bin_edges=edges.tolist(),counts=counts.tolist()))
            checks.append(dict(check='hist_count_'+str(group),observed=int(counts.sum()),expected=len(vals),pass_=int(counts.sum())==len(vals)))
        elif kind == 'group':
            mean = float(np.mean(vals)); sd = float(np.std(vals,ddof=1)) if len(vals)>1 else None
            err = None if sd is None or interval=='none' else sd/(math.sqrt(len(vals)) if interval=='se' else 1)
            artist=ax.scatter(j+(np.linspace(-.12,.12,len(vals)) if len(vals)>1 else np.zeros(1)),vals,color=colors[j],marker=markers[j],s=14,alpha=.65)
            checks.append(dict(check='group_points_'+str(group),observed=len(artist.get_offsets()),expected=len(vals),pass_=len(artist.get_offsets())==len(vals)))
            ax.errorbar(j,mean,yerr=err,fmt='o',color='black',capsize=4,markersize=5)
            summaries.append(dict(group=str(group),n=len(vals),mean=mean,sd=sd,error=err,interval=interval))
            expected = statistics.mean(vals.tolist())
            checks.append(dict(check='independent_mean_'+str(group),observed=mean,expected=expected,pass_=math.isclose(mean,expected,rel_tol=1e-12,abs_tol=1e-12)))
    if kind == 'correlation':
        corr = plotted[numeric].corr(method='pearson')
        corr.to_csv(output/'correlation.csv', index=True)
        cmap = plt.get_cmap('RdBu_r').copy(); cmap.set_bad('#cccccc')
        im = ax.imshow(corr,vmin=-1,vmax=1,cmap=cmap)
        ax.set_xticks(range(len(numeric)),[cfg.get('labels',{}).get(c,c) for c in numeric],rotation=45,ha='right')
        ax.set_yticks(range(len(numeric)),[cfg.get('labels',{}).get(c,c) for c in numeric])
        fig.colorbar(im,ax=ax,label='Pearson r')
        if len(numeric)<=8:
            for i in range(len(numeric)):
                for j in range(len(numeric)):
                    v = corr.iloc[i,j]
                    ax.text(j,i,'NA' if pd.isna(v) else f'{v:.2f}',ha='center',va='center',fontsize=7,color='white' if pd.notna(v) and abs(v)>.65 else 'black')
    elif kind == 'group':
        ax.set_xticks(range(len(groups)),[str(g)+'\nn='+str(len(plotted[plotted[cfg['group']].eq(g)])) if cfg.get('group') else 'all' for g in groups])
        ax.set_xlabel(cfg.get('labels',{}).get(cfg.get('group',''),'Group')); ax.set_ylabel(label(cfg['y']))
    elif kind == 'histogram':
        ax.set_xlabel(label(cfg['y'])); ax.set_ylabel('Count')
    else:
        ax.set_xlabel(label(cfg['x'])); ax.set_ylabel(label(cfg['y']))
    if kind != 'correlation':
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.2); ax.set_axisbelow(True)
    if cfg.get('group') and kind not in ('group','correlation'):
        ax.legend(title=cfg['group'],fontsize=7)
    ax.set_title('A  '+cfg.get('title',kind.capitalize()),loc='left')
    for ext in ('png','pdf','svg'):
        fig.savefig(output/('figure.'+ext),dpi=dpi)
    img=Image.open(output/'figure.png')
    checks.append(dict(check='png_resolution',observed=list(img.size),expected=[round(width/25.4*dpi),round(height/25.4*dpi)],pass_=all(abs(a-b)<=1 for a,b in zip(img.size,[width/25.4*dpi,height/25.4*dpi]))))
    checks.append(dict(check='row_conservation',observed=len(plotted)+int((~valid).sum()),expected=len(raw),pass_=len(plotted)+int((~valid).sum())==len(raw)))
    caption = (f"Source: {source.name}; {cfg.get('source_description','supplied table')}. "
               f"{kind}; input n={len(raw)}, complete-case n={len(plotted)}, excluded rows={int((~valid).sum())}. "
               f"Replication unit: {cfg.get('replication_unit','unknown; inferential claims not supported')}. "
               "No imputation, outlier removal, transformations or significance tests. ")
    caption += {'group':f'Colored marks are observations; black points are arithmetic means; error bars are {interval} (sample SD ddof=1; SE=SD/sqrt(n)); unavailable for n<2. Horizontal offsets are deterministic visual spacing, not measured values.',
                'scatter':'Each mark is one complete source record; shapes and colors distinguish groups.',
                'histogram':'Step lines show counts in shared bins; bin boundaries and counts are in statistics.json.',
                'line':'Points follow numeric x order; missing y creates gaps. Lines do not imply causality.',
                'correlation':'Pearson correlation on common complete records; fixed color scale [-1,1]; gray/NA denotes undefined correlation (e.g. constant field).'}[kind]
    (output/'caption.md').write_text(caption,encoding='utf-8')
    raw.to_csv(output/'raw.csv',index=False)
    data.to_csv(output/'cleaned.csv',index=False)
    plotted.to_csv(output/'plot_data.csv',index=False)
    dump(output/'issues.json',issues); dump(output/'statistics.json',summaries)
    dump(output/'quality.json',dict(input_rows=len(raw),plotted_rows=len(plotted),excluded_source_rows=raw.loc[~valid,'_source_row'].astype(int).tolist(),issues=len(issues),checks=checks,status='passed' if all(c['pass_'] for c in checks) else 'partial',visual_inspection='required by calling Agent; not performed by this script'))
    dump(output/'figure_manifest.json',dict(kind=kind,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),fields=numeric,units=units,groups=mapping,complete_case=True,axis_limits={'x':list(ax.get_xlim()),'y':list(ax.get_ylim())},axis_scales={'x':ax.get_xscale(),'y':ax.get_yscale()},statistics='statistics.json',plot_data='plot_data.csv',caption='caption.md',width_mm=width,height_mm=height,dpi=dpi,versions={'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__,'matplotlib':matplotlib.__version__}))
    shutil.copyfile(config,output/'plot_config.json')
    shutil.copyfile(__file__,output/'plot_table.py')
    shutil.copyfile(source,output/'source.csv')
    (output/'reproduce.txt').write_text('python plot_table.py source.csv plot_config.json FRESH_OUTPUT_DIRECTORY\n',encoding='utf-8')
    plt.close(fig)
    return output

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input_csv');p.add_argument('config_json');p.add_argument('output_dir')
    a=p.parse_args();run(a.input_csv,a.config_json,a.output_dir)
