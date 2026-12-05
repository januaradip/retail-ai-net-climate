"""Agreement between the first author's extraction and the second extractor's workbook (27 quantitative studies).
Usage: python compare_double_extraction.py second_extractor_JSMA.xlsx
Categorical fields: percent agreement, Cohen's kappa and PABAK; numeric headline values are listed for adjudication."""
import sys, pandas as pd, numpy as np
from sklearn.metrics import cohen_kappa_score
s2 = pd.read_csv('first_extractor_S2_quantitative.csv', dtype={'study_id': str})   # first author's codes before adjudication
s3 = pd.read_csv('first_extractor_S3.csv')
j = pd.read_excel(sys.argv[1], sheet_name='Ekstraksi', dtype={'ID': str})
m = j.merge(s2, left_on='ID', right_on='study_id', how='left').merge(s3, left_on='Sitasi', right_on='study', how='left')
norm = lambda x: str(x).strip().lower() if pd.notna(x) else ''
PAIRS = [('Klaster teknologi', 'technology_cluster'), ('Level bukti', 'evidence_level_x'), ('Footprint teknologi', 'technology_footprint'),
         ('Rebound', 'rebound'), ('Negara asal data', 'data_origin'),
         ('A1 Data input dunia nyata', 'Real-world input data'), ('A2 Efek lingkungan diukur di lapangan', 'Environmental effect measured in the field'),
         ('A3 Kuantitas absolut dilaporkan', 'Absolute quantity reported'), ('A4 Lingkup seluruh toko/multi-kategori', 'Whole-store or multi-category scope'),
         ('A5 Footprint teknologi dihitung', 'Technology footprint counted'), ('A6 Rebound dipertimbangkan', 'Rebound considered'), ('A7 Dinilai dari full text', 'Full text assessed')]
out, disagree = [], []
for a, b in PAIRS:
    if b not in m: continue
    x, y = m[a].map(norm), m[b].map(norm); ok = (x != '') & (y != '')
    po = float((x[ok] == y[ok]).mean()) if ok.any() else np.nan
    k = cohen_kappa_score(x[ok], y[ok]) if ok.sum() > 1 and len(set(x[ok]) | set(y[ok])) > 1 else np.nan
    out.append(dict(field=a, n=int(ok.sum()), agreement=round(po, 3), kappa=round(k, 3) if k == k else None, pabak=round(2 * po - 1, 3)))
    for i in m.index[ok & (x != y)]: disagree.append(dict(ID=m.at[i, 'ID'], study=m.at[i, 'Sitasi'], field=a, second=m.at[i, a], first=m.at[i, b]))
res = pd.DataFrame(out); print(res.to_string(index=False))
pd.DataFrame(disagree).to_csv('disagreements_for_adjudication.csv', index=False)
m[['ID', 'Sitasi', 'Nilai utama', 'Batas bawah', 'Batas atas', 'Satuan / metrik seperti dilaporkan', 'Baseline / pembanding', 'Halaman/tabel sumber']].to_csv('headline_values_second_extractor.csv', index=False)
res.to_csv('agreement_summary.csv', index=False)
print(len(disagree), 'disagreements written to disagreements_for_adjudication.csv')
