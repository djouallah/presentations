# Generates the messy till export used by the demo (uploaded to demo.Lakehouse/Files/stores/sales.csv).
import csv, random, datetime as dt
random.seed(2026)
stores = [("S01","Auckland"),("S02","Auckland"),("S03","Wellington"),("S04","Christchurch"),("S05","Hamilton"),("S06","Dunedin")]
city_spelling = {"Auckland":["Auckland","Auckland","auckland ","AUCKLAND"],"Wellington":["Wellington","Wellington","wellington"],
                 "Christchurch":["Christchurch","Christchurch","christchurch "],"Hamilton":["Hamilton"],"Dunedin":["Dunedin","Dunedin","dunedin"]}
cats = {"Coffee":(4.5,7.5),"Bakery":(3.0,9.0),"Sandwiches":(9.0,16.0),"Drinks":(3.5,6.5)}
rows=[]; tid=100000
start=dt.date(2026,9,1)
for d in range(91):
    day=start+dt.timedelta(days=d)
    for sid,city in stores:
        for _ in range(random.randint(2,5)):
            tid+=1; cat=random.choice(list(cats)); qty=random.randint(1,4)
            price=round(random.uniform(*cats[cat]),2)
            amount=f"{qty*price:.2f}"
            r=[f"T{tid}",day.isoformat(),sid,random.choice(city_spelling[city]),cat,"Sale",qty,amount]
            if random.random()<0.01: r[7]="-"            # amount missing
            rows.append(r)
            if random.random()<0.08:                      # click and collect: also logged by the warehouse
                tid+=1; rows.append([f"T{tid}",day.isoformat(),sid,city,cat,"Fulfilment",qty,amount])
    if d%10==0:                                           # till test transactions, no store
        tid+=1; rows.append([f"T{tid}",day.isoformat(),"-","-","Coffee","Sale",1,"0.01"])
random.shuffle(rows)
with open("sales.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["transaction_id","date","store_id","city","category","type","quantity","amount"]); w.writerows(rows)
print(len(rows))
