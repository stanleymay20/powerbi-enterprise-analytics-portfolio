"""Run with the original UCI Online Retail II workbook and a local output directory.
Outputs aggregate analytics only; no customer identifiers are exported.
Source: https://doi.org/10.24432/C5CG6D (CC BY 4.0).
"""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import pandas as pd

def analyse(raw, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    d = raw.rename(columns={"Invoice":"InvoiceNo","Price":"UnitPrice","Customer ID":"CustomerID"}).copy()
    d["InvoiceDate"] = pd.to_datetime(d["InvoiceDate"], errors="coerce")
    d["Quantity"] = pd.to_numeric(d["Quantity"], errors="coerce")
    d["UnitPrice"] = pd.to_numeric(d["UnitPrice"], errors="coerce")
    d = d.dropna(subset=["InvoiceNo","StockCode","InvoiceDate","Quantity","UnitPrice"])
    d = d[(d.Quantity > 0) & (d.UnitPrice > 0) & ~d.InvoiceNo.astype(str).str.upper().str.startswith("C")].copy()
    d["Sales"] = d.Quantity * d.UnitPrice
    d["InvoiceKey"] = d.InvoiceDate.dt.date.astype(str) + "|" + d.InvoiceNo.astype(str)
    known = d.dropna(subset=["CustomerID"])
    cutoff = d.InvoiceDate.max().normalize() + pd.Timedelta(days=1)
    rfm = known.groupby("CustomerID").agg(last=("InvoiceDate","max"), frequency=("InvoiceKey","nunique"), monetary=("Sales","sum"))
    rfm["recency"] = (cutoff - rfm["last"].dt.normalize()).dt.days
    for col in ["recency","frequency","monetary"]:
        rank = rfm[col].rank(pct=True, ascending=col != "recency")
        rfm[col+"_score"] = (rank*5).apply(__import__("math").ceil).astype(int)
    rfm["segment"] = "Other"
    rfm.loc[(rfm.recency_score >= 4) & (rfm.frequency_score >= 4), "segment"] = "Active repeat"
    rfm.loc[(rfm.recency_score <= 2) & (rfm.monetary_score >= 4), "segment"] = "High value lapsed"
    rfm.groupby("segment").agg(customers=("monetary","size"), positive_sales=("monetary","sum"), median_recency=("recency","median")).reset_index().to_csv(out/"rfm_segments.csv",index=False)
    # Restrict to product-like codes and the 100 most common items by basket count.
    goods = d[d.StockCode.astype(str).str.fullmatch(r"\d{5}[A-Za-z]*")].copy()
    goods["StockCode"] = goods.StockCode.astype(str)
    baskets = goods.groupby("InvoiceKey").StockCode.agg(set)
    counts = Counter(x for basket in baskets for x in basket)
    top = set(x for x,_ in counts.most_common(100))
    pairs = Counter(pair for basket in baskets for pair in combinations(sorted(basket & top),2))
    n = len(baskets)
    rows = []
    for (a,b), c in pairs.items():
        if c < 10: continue
        for x,y in [(a,b),(b,a)]:
            rows.append((x,y,c,c/n,c/counts[x],c*n/(counts[x]*counts[y])))
    pd.DataFrame(rows,columns=["antecedent","consequent","count","support","confidence","lift"]).sort_values(["lift","count"],ascending=False).to_csv(out/"basket_rules.csv",index=False)
    # Complete calendar weeks only; compare prior week vs trailing four weeks.
    daily = d.set_index("InvoiceDate").Sales.resample("D").sum()
    weekly = daily.resample("W-SUN").sum()
    weekly = weekly[(weekly.index-pd.Timedelta(days=6)>=daily.index.min()) & (weekly.index<=daily.index.max())]
    backtest = pd.DataFrame({"actual":weekly,"naive":weekly.shift(1),"mean4":weekly.shift(1).rolling(4).mean()}).dropna()
    backtest.to_csv(out/"weekly_backtest.csv",index_label="week_end")
    metrics = [{"model":m,"mae":(backtest.actual-backtest[m]).abs().mean(),"wape":(backtest.actual-backtest[m]).abs().sum()/backtest.actual.abs().sum()} for m in ["naive","mean4"]] if len(backtest) and backtest.actual.abs().sum()>0 else []
    pd.DataFrame(metrics,columns=["model","mae","wape"]).to_csv(out/"forecast_metrics.csv",index=False)
    pd.DataFrame([{"positive_lines":len(d),"identified_lines":len(known),"identified_sales_share":known.Sales.sum()/d.Sales.sum() if d.Sales.sum() else None,"basket_denominator":n,"rfm_cutoff":cutoff}]).to_csv(out/"coverage.csv",index=False)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    analyse(pd.concat(pd.read_excel(args.workbook,sheet_name=None).values(),ignore_index=True),args.output)
