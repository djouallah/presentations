-- One row per generating unit. Spec rules 1 to 4.
select
    "DUID"                                   as duid,
    "Station Name"                           as station,
    "Region"                                 as region,
    "Dispatch Type"                          as dispatch_type,
    case
        when nullif(trim("Fuel Source - Primary"), '-') is null then 'Unknown'
        when lower("Fuel Source - Primary") = 'battery storage' then 'Battery storage'
        else trim("Fuel Source - Primary")
    end                                      as fuel,
    try_cast("Reg Cap generation (MW)" as double) as capacity_mw
from {{ source('aemo', 'duid_data') }}
where "DUID" <> '-'
  and "Dispatch Type" in ('Generating Unit', 'Bidirectional Unit')
