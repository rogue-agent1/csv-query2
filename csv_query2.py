#!/usr/bin/env python3
"""csv_query2 - SQL-like CSV query engine."""
import sys, csv, re, operator
def load_csv(path):
    with open(path) as f:
        reader=csv.DictReader(f); return list(reader), reader.fieldnames
def where_filter(rows, condition):
    if not condition: return rows
    m=re.match(r"(\w+)\s*(=|!=|>|<|>=|<=|contains)\s*(.+)", condition.strip())
    if not m: return rows
    col,op_str,val=m.group(1),m.group(2),m.group(3).strip("'"")
    ops={"=":operator.eq,"!=":operator.ne,">":operator.gt,"<":operator.lt,">=":operator.ge,"<=":operator.le}
    result=[]
    for r in rows:
        v=r.get(col,"")
        if op_str=="contains": match=val.lower() in v.lower()
        else:
            try: match=ops[op_str](float(v),float(val))
            except: match=ops[op_str](v,val)
        if match: result.append(r)
    return result
def select_cols(rows, cols, fields):
    if cols=="*": return rows, fields
    selected=[c.strip() for c in cols.split(",")]
    return [{c:r.get(c,"") for c in selected} for r in rows], selected
if __name__=="__main__":
    if len(sys.argv)<2: print("Usage: csv_query2 <file> [--select cols] [--where cond] [--sort col] [--limit n]"); sys.exit(1)
    rows,fields=load_csv(sys.argv[1])
    cols="*"; cond=None; sort_col=None; limit=None
    args=sys.argv[2:]
    for i,a in enumerate(args):
        if a=="--select" and i+1<len(args): cols=args[i+1]
        elif a=="--where" and i+1<len(args): cond=args[i+1]
        elif a=="--sort" and i+1<len(args): sort_col=args[i+1]
        elif a=="--limit" and i+1<len(args): limit=int(args[i+1])
    rows=where_filter(rows,cond)
    if sort_col:
        try: rows.sort(key=lambda r:float(r.get(sort_col,0)))
        except: rows.sort(key=lambda r:r.get(sort_col,""))
    rows,fields=select_cols(rows,cols,fields)
    if limit: rows=rows[:limit]
    print("\t".join(fields))
    for r in rows: print("\t".join(str(r.get(f,"")) for f in fields))
    print(f"\n({len(rows)} rows)")
