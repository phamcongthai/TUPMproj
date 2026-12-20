"""Rebuild report illustrations and measured plots; never runs a phone benchmark."""
from pathlib import Path
import csv
import json
import os
import shutil
import statistics

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'
OUT.mkdir(exist_ok=True)
if not shutil.which('dot'):
    candidates = list((ROOT / 'build/guide-tools/graphviz').glob('*/bin/dot.exe'))
    if candidates:
        os.environ['PATH'] = str(candidates[0].parent) + os.pathsep + os.environ['PATH']

from diagrams import Diagram, Node, Edge, Cluster
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

BLUE, GREEN, GRAY = '#2563A6', '#087F73', '#657382'
GRAPH = dict(fontname='Arial', fontsize='15', bgcolor='white', pad='0.2', nodesep='0.32', ranksep='0.35', dpi='220')
NODE = dict(fontname='Arial', fontsize='13', shape='box', style='rounded,filled', fillcolor='#EEF4FA', color='#59718A', width='2.1', height='0.7', margin='0.12', fixedsize='false')
EDGE = dict(fontname='Arial', fontsize='11', color='#59718A', arrowsize='0.7')

def graph(name, direction='LR'):
    return Diagram('', filename=str(OUT / name), outformat=['png', 'svg'], show=False,
                   direction=direction, graph_attr=GRAPH, node_attr=NODE, edge_attr=EDGE)

with graph('01-build', 'TB'):
    a = Node('Kotlin / Java\nMã nguồn và thư viện')
    b = Node('Biên dịch\nMã trung gian JVM')
    c = Node('R8\nTối ưu mã, tạo DEX')
    d = Node('APK\nBộ cài ứng dụng')
    e = Node('ART trên điện thoại\nThực thi mã chương trình')
    a >> b >> c >> d >> e

with graph('02-art', 'TB'):
    a = Node('DEX\nMã có trong bộ cài')
    with Cluster('Thực thi trên thiết bị', graph_attr={'fontname': 'Arial', 'fontsize': '14'}):
        b = Node('Thông dịch hoặc JIT\nKhi chưa có mã AOT phù hợp')
        c = Node('Phần mã đã được\nbiên dịch trước (AOT)')
    d = Node('Chạy các bước\nmở ứng dụng')
    a >> b >> d
    a >> c >> d
    p = Node('Baseline Profile\nChọn mã cần biên dịch trước', fillcolor='#E4F3EF')
    p >> Edge(style='dashed', label='hướng dẫn biên dịch') >> c

with graph('03-app', 'TB'):
    a = Node('Người dùng mở Food App\nTiến trình cũ đã dừng')
    b = Node('Khởi tạo ứng dụng\nvà MainActivity')
    c = Node('Tạo giao diện\nChuẩn bị chuyển màn hình')
    d = Node('Đọc token đăng nhập\nđã lưu trong DataStore')
    e = Node('Không có token\nLoginScreen + ReportDrawn', fillcolor='#E4F3EF')
    f = Node('Đã có token\nKiểm tra tài khoản, vào Main', fillcolor='#F1F1F1')
    a >> b >> c >> d
    d >> Edge(label='trường hợp được đo') >> e
    d >> Edge(label='không đo', style='dashed') >> f

with graph('04-baseline', 'TB'):
    a = Node('Chạy Food App thật\nThu thông tin mã đã chạy')
    b = Node('baseline-prof.txt\nQuy tắc cho lớp và hàm')
    c = Node('Tạo APK\nChứa Baseline đã xử lý')
    d = Node('Cài profile trên điện thoại\nbằng ProfileInstaller')
    e = Node('Biên dịch trước mã\nChế độ speed-profile')
    a >> b >> c >> d >> e

with graph('05-capture', 'TB'):
    a = Node('APK dùng để thu profile\nChưa thu gọn mã; tắt debug')
    b = Node('Dừng tiến trình cũ, mở lại\nam start -S -W')
    c = Node('Đã có khung hình đầu tiên\nGửi yêu cầu lưu profile')
    d = Node('Đợi Android lưu xong\nLấy và lọc quy tắc')
    e = Node('Thu lại để so sánh\n3 tập cuối trong 11 lần giống nhau')
    a >> b >> c >> d >> e

with graph('06-dex', 'TB'):
    p = Node('Cùng mã nguồn, Baseline\nvà các thiết lập tối ưu khác')
    with Cluster('E: không thêm Startup Profile', graph_attr={'fontname':'Arial'}):
        e = Node('classes.dex\n3.815.796 byte')
    with Cluster('F: thêm Startup Profile', graph_attr={'fontname':'Arial'}):
        f = Node('classes.dex: startup = true\n1.584.720 byte\nCó MainActivity', fillcolor='#E4F3EF')
        g = Node('classes2.dex: startup = false\n2.458.108 byte')
    p >> e
    p >> f
    p >> g

with graph('07-protocol', 'TB'):
    a = Node('Đầu mỗi nhóm đo\nCài mới APK benchmark')
    b = Node('Kiểm soát tự cài profile\nĐưa về chế độ verify')
    c = Node('D: chưa AOT\nE/F: biên dịch theo profile')
    d = Node('Kiểm tra đã chuẩn bị đúng\nLưu log của Android')
    e = Node('Mở lại ứng dụng, đo thời gian\nKiểm tra màn hình đăng nhập')
    f = Node('Lưu số đo và bản ghi\nKiểm tra dữ liệu, tính kết quả')
    a >> b >> c >> d >> e >> f

plt.rcParams.update({'font.family':'Arial', 'font.size':11, 'axes.spines.top':False,
                     'axes.spines.right':False, 'svg.fonttype':'none', 'figure.dpi':140})
BASE = ROOT / 'docs/measurements/2026-11-07/physical-profiles'
studies = {'baseline': BASE/'phone-captured-idle',
           'exploratory': BASE/'initial-display/exploratory',
           'confirmation': BASE/'initial-display/confirmation'}
METRICS = [('timeToInitialDisplayMs','TTID'), ('timeToFullDisplayMs','TTFD')]
summary = {}
for key, folder in studies.items():
    rows = list(csv.DictReader((folder/'raw-runs.csv').open(encoding='utf-8-sig')))
    configs = ['D','E'] if key == 'baseline' else ['E','F']
    stored = json.loads((folder/'statistics.json').read_text(encoding='utf-8-sig'))
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.1), layout='constrained')
    summary[key] = {}
    for ax, (metric, short) in zip(axes, METRICS):
        vals = [[float(r['milliseconds']) for r in rows if r['configuration']==c and r['metric']==metric] for c in configs]
        colors = [GRAY, BLUE] if key == 'baseline' else [BLUE, GREEN]
        for i, (c, values, color) in enumerate(zip(configs, vals, colors)):
            stat = next(s for s in stored if s['configuration']==c and s['metric']==metric)
            median = statistics.median(values)
            assert len(values)==stat['n'] and abs(median-stat['medianMs'])<1e-6
            summary[key][f'{c}_{short}'] = {'n':len(values), 'median':median,
                'mean':statistics.mean(values), 'min':min(values), 'max':max(values)}
            ax.scatter(i + np.linspace(-.1,.1,len(values)), values, s=32, color=color, alpha=.7, zorder=3)
            ax.plot([i-.23,i+.23],[median,median], color=color, linewidth=3, zorder=4)
            ax.text(i, median+65, f'{median:.1f}', ha='center', fontsize=10,
                    bbox={'facecolor':'white','alpha':.85,'edgecolor':'none','pad':1.5})
        ax.set_xticks([0,1], configs)
        ax.set_xlim(-.6,1.6)
        ax.set_ylim(0, max(max(v) for v in vals)*1.13)
        ax.set_ylabel('Thời gian (ms)')
        ax.set_title(short)
        ax.grid(axis='y', alpha=.18)
    fig.savefig(OUT/f'08-{key}.png', dpi=300)
    fig.savefig(OUT/f'08-{key}.svg')
    plt.close(fig)

(HERE/'verified-statistics.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print('Generated 7 diagrams (mingrammer/diagrams), 3 measured plots; raw CSV medians verified.')
