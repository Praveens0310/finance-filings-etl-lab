from etl import run
def test_dedupe_and_margin():
    d=run(); assert len(d)==3; assert d[0]['margin_pct']==15.01; assert d[1]['profit_cr']==-42.5
if __name__=='__main__': test_dedupe_and_margin(); print('1/1 passed')
