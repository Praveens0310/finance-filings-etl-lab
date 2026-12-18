"""Synthetic finance-filings scraping/ETL lab (local, no live scraping).
Parses sample HTML filings table, cleans/dedupes, computes KPIs."""
from html.parser import HTMLParser
import csv, json, re
SAMPLE_HTML="""<table><tr><th>company</th><th>period</th><th>revenue_cr</th><th>profit_cr</th></tr>
<tr><td> Acme Ltd </td><td>2025-Q1</td><td>1,200.5</td><td>180.2</td></tr>
<tr><td>Acme Ltd</td><td>2025-Q1</td><td>1200.5</td><td>180.2</td></tr>
<tr><td>Beta Corp</td><td>2025-Q1</td><td>850</td><td>-42.5</td></tr>
<tr><td>Gamma plc</td><td>2025-Q2</td><td>2,000</td><td>310</td></tr></table>"""
class T(HTMLParser):
    def __init__(self): super().__init__(); self.rows=[]; self.cur=None; self.cell=None
    def handle_starttag(self,t,a):
        if t=='tr': self.cur=[]
        if t in('td','th'): self.cell=''
    def handle_data(self,d):
        if self.cell is not None: self.cell+=d
    def handle_endtag(self,t):
        if t in('td','th') and self.cur is not None: self.cur.append(self.cell.strip()); self.cell=None
        if t=='tr' and self.cur: self.rows.append(self.cur); self.cur=None
def num(s): return float(re.sub(r'[^0-9.\-]','',s))
def run(html=SAMPLE_HTML):
    p=T(); p.feed(html); head,rows=p.rows[0],p.rows[1:]
    seen=set(); out=[]
    for r in rows:
        d=dict(zip(head,r)); key=(d['company'].lower(),d['period'])
        if key in seen: continue
        seen.add(key); rev,prof=num(d['revenue_cr']),num(d['profit_cr'])
        out.append({'company':d['company'],'period':d['period'],'revenue_cr':rev,'profit_cr':prof,'margin_pct':round(100*prof/rev,2) if rev else None})
    return out
if __name__=='__main__':
    data=run(); print(json.dumps(data,indent=2))
    with open('filings_clean.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys()); w.writeheader(); w.writerows(data)
