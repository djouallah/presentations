-- Energy (MWh) by region: 5-minute MW readings, so MWh = MW / 12.
select region, round(sum(mw) / 12, 2) as mwh
from 'scada.csv'
group by region
order by region
