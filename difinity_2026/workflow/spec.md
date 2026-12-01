# Spec: registered generation capacity

## What I have
A CSV in OneLake: `power/nem.Lakehouse/Files/csv/duid/duid_data.csv`, the AEMO registration list.
One row per unit: participant, station, region, dispatch type, fuel, registered capacity (MW).

## What I want
A table for a Power BI report: **registered generation capacity (MW) by region and fuel**, with the number of units.
Written to the `demo` lakehouse, schema `mart`.

## Business rules
1. A unit is identified by its DUID. Rows whose DUID is `-` are not units: leave them out.
2. Generation only. Keep `Generating Unit` and `Bidirectional Unit`; drop `Load` rows. A battery is listed once as a
   generator and once as a load, so counting both would count it twice.
3. Capacity is `Reg Cap generation (MW)`. `-` or blank means unknown: keep the unit, capacity null, never zero.
4. Fuel names are tidied: `Battery storage` and `Battery Storage` are the same fuel; `-` or blank becomes `Unknown`.
5. Regions are the five NEM regions: NSW1, QLD1, SA1, TAS1, VIC1.

## How I'll know it's right (the tests, written before any model)
- every unit appears once (DUID unique, never null)
- no `Load` rows in the units
- region is one of the five NEM regions
- capacity is never negative
- one row per region and fuel in the result
- the result adds up: total capacity in the mart equals total capacity of the units
