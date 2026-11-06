"""Congreso 2026 (MMV escrutinio 2026-03-14) -> data/out. Run: python etl_congreso2026.py"""
import duckdb, heapq, pandas as pd
SRC = r"D:/Personal/Todo/Proyectos/Proyectos 2026/EscrutinioPH/Nuevo Reporte/Mmv20260314.csv"
OUT = r"D:/Personal/Todo/Proyectos/Proyectos 2026/PC/data/out/"
c = duckdb.connect()
c.execute(f"""create table mmv as select * exclude(totalVotos), cast(totalVotos as bigint) votos,
  case when candidatoCodigo='00996' then 'blanco' when candidatoCodigo='00997' then 'nulo' when candidatoCodigo='00998' then 'no_marcado'
       when candidatoCodigo='00000' or candidatoCedula is null then 'lista' else 'persona' end tipo
  from read_csv('{SRC}', delim=';', header=true, all_varchar=true, quote='')""")
q = lambda s: c.execute(s).df()
cp = lambda t, f, csv=False: c.execute(f"copy {t} to '{OUT}{f}'" + (" (header)" if csv else ""))

# 1. municipio x corporacion x circ x partido x candidato (Antioquia)
c.execute("""create table ant_mun as select municipioCodigo, municipioNombre, corporacionCodigo, corporacionNombre,
  circunscripcionCodigo, circunscripcionNombre, partidoCodigo, partidoNombre, candidatoCodigo, candidatoCedula,
  trim(candidatoNombre) candidatoNombre, tipo, sum(votos) votos
  from mmv where departamentoCodigo='01' group by all order by municipioCodigo, corporacionCodigo, circunscripcionCodigo, votos desc""")
cp('ant_mun', 'congreso2026_antioquia_municipio_candidato.parquet')
cp('ant_mun', 'congreso2026_antioquia_municipio_candidato.csv', True)

# 5. puesto (key = mun-zona-puesto)
c.execute("""create table ant_puesto as select municipioCodigo||'-'||zonaCodigo||'-'||puestoCodigo puesto_key,
  municipioCodigo, municipioNombre, zonaCodigo, puestoCodigo, puestoNombre, comunaCodigo, comunaNombre,
  corporacionCodigo, corporacionNombre, circunscripcionCodigo, circunscripcionNombre, partidoCodigo, partidoNombre,
  candidatoCodigo, candidatoCedula, trim(candidatoNombre) candidatoNombre, tipo, count(distinct mesa) n_mesas, sum(votos) votos
  from mmv where departamentoCodigo='01' group by all order by puesto_key, corporacionCodigo, circunscripcionCodigo, votos desc""")
cp('ant_puesto', 'congreso2026_antioquia_puesto.parquet')

# 2. top person per municipio for Senado / Camara (all circs). Also the winning party (list+preferential), because
#    the biggest lists are closed (PH Senado/Camara, CD Senado) and have no person rows.
c.execute("""create table top_mun as
with tot as (select municipioCodigo, corporacionCodigo, sum(votos) total,
             sum(votos) filter (where tipo in ('persona','lista','blanco')) validos from ant_mun group by all),
par as (select municipioCodigo, corporacionCodigo, partidoNombre, sum(votos) v,
        row_number() over (partition by municipioCodigo, corporacionCodigo order by sum(votos) desc) rk
        from ant_mun where tipo in ('persona','lista') group by 1, 2, 3),
p as (select *, row_number() over (partition by municipioCodigo, corporacionCodigo order by votos desc) rk
      from ant_mun where tipo='persona' and corporacionCodigo in ('001','002'))
select p.municipioCodigo, p.municipioNombre, p.corporacionNombre, p.circunscripcionNombre, p.candidatoNombre, p.candidatoCedula,
  p.partidoNombre, p.votos, round(100.0*p.votos/validos,2) pct_validos, round(100.0*p.votos/total,2) pct_total, validos, total,
  par.partidoNombre partido_mas_votado, par.v votos_partido_mas_votado, round(100.0*par.v/validos,2) pct_partido_mas_votado
from p join tot using (municipioCodigo, corporacionCodigo)
join par on par.municipioCodigo=p.municipioCodigo and par.corporacionCodigo=p.corporacionCodigo and par.rk=1
where p.rk=1 order by p.municipioCodigo, p.corporacionNombre desc""")
cp('top_mun', 'top_por_municipio_antioquia_2026.csv', True)

# 3. national top 5 persons
for corp, f in [('001', 'senado'), ('002', 'camara')]:
    dep = 'departamentoNombre,' if f == 'camara' else ''
    c.execute(f"""create table top5_{f} as select corporacionNombre, circunscripcionNombre, {dep}
      partidoNombre, candidatoCedula, any_value(trim(candidatoNombre)) candidatoNombre, sum(votos) votos
      from mmv where tipo='persona' and corporacionCodigo='{corp}' group by all order by votos desc limit 5""")
    cp(f'top5_{f}', f'top5_nacional_{f}_2026.csv', True)

# Elected: D'Hondt over this MMV (Senado nacional 100 seats, umbral 3% validos; Camara umbral 50% cociente, 30% if <=2 seats).
# Preferential lists: top-N by preferential votes. Closed lists elect nobody here (their members are not in the MMV).
def dhondt(where, seats, umbral):
    df = q(f"select partidoNombre p, tipo t, candidatoCedula ced, sum(votos) v from mmv where {where} group by all")
    lists = df[df.t.isin(['lista', 'persona'])].groupby('p').v.sum()
    validos = lists.sum() + df[df.t == 'blanco'].v.sum()
    ok = lists[lists >= umbral(validos, seats)]
    top = heapq.nlargest(seats, [(v / d, p) for p, v in ok.items() for d in range(1, seats + 1)])
    cur = pd.Series([p for _, p in top]).value_counts()
    per = df[df.t == 'persona'].groupby(['p', 'ced']).v.sum().reset_index()
    per['rank_en_lista'] = per.groupby('p').v.rank(ascending=False, method='first').astype(int)
    per['curules_lista'] = per.p.map(cur).fillna(0).astype(int)
    per['elegido'] = per.rank_en_lista <= per.curules_lista
    return per[['ced', 'rank_en_lista', 'curules_lista', 'elegido']]

# ponytail: Camara seat counts hardcoded only for the departments present in the seed list; add more if seeds grow
CAM_SEATS = {'01': 17, '16': 18, '05': 6, '13': 5}  # Antioquia, Bogota, Bolivar, Cordoba
el = [dhondt("corporacionCodigo='001' and circunscripcionCodigo='0'", 100, lambda v, s: .03 * v).assign(corporacion='SENADO')]
el += [dhondt(f"corporacionCodigo='002' and circunscripcionCodigo='1' and departamentoCodigo='{d}'", s,
              lambda v, s: (.5 if s > 2 else .3) * v / s).assign(corporacion='CAMARA') for d, s in CAM_SEATS.items()]
c.register('el', pd.concat(el))

# 4. personajes
pers = q("""with seeds as (select candidatoCedula ced, corporacionNombre corp from top_mun
               union select candidatoCedula, corporacionNombre from top5_senado
               union select candidatoCedula, corporacionNombre from top5_camara),
nac as (select candidatoCedula ced, corporacionNombre corp, any_value(trim(candidatoNombre)) nombre, any_value(partidoNombre) partido,
        string_agg(distinct circunscripcionNombre, '|') circunscripcion,
        string_agg(distinct departamentoNombre, '|') filter (where corporacionCodigo='002') departamento_camara,
        sum(votos) votos_nacional, sum(votos) filter (where departamentoCodigo='01') votos_antioquia
        from mmv where tipo='persona' and corporacionCodigo in ('001','002') group by all),
w as (select candidatoCedula ced, corporacionNombre corp, string_agg(municipioNombre, '|' order by municipioCodigo) municipios_donde_gana,
      count(*) n_municipios_gana from top_mun group by all)
select nombre, s.ced cedula, partido, s.corp corporacion, circunscripcion, departamento_camara, coalesce(votos_antioquia,0) votos_antioquia,
  votos_nacional, municipios_donde_gana, coalesce(n_municipios_gana,0) n_municipios_gana, el.rank_en_lista, el.curules_lista, el.elegido
from seeds s join nac using (ced, corp) left join w using (ced, corp) left join el on el.ced=s.ced and el.corporacion=s.corp
order by n_municipios_gana desc, votos_nacional desc""")
pers.to_csv(OUT + 'personajes_prototipo.csv', index=False)

# validation: municipio totals raw == municipio file == puesto file
bad = q("""select * from (select municipioCodigo, corporacionCodigo, sum(votos) v from mmv where departamentoCodigo='01' group by all) a
  full join (select municipioCodigo, corporacionCodigo, sum(votos) v from ant_mun group by all) b using (municipioCodigo, corporacionCodigo)
  full join (select municipioCodigo, corporacionCodigo, sum(votos) v from ant_puesto group by all) p using (municipioCodigo, corporacionCodigo)
  where a.v is distinct from b.v or b.v is distinct from p.v""")
assert bad.empty, bad
assert q("select count(distinct municipioCodigo) n from top_mun").n[0] == 125
assert q("select count(*) n from mmv").n[0] == 10635076  # = file lines - header
assert pers.cedula.is_unique or pers.duplicated(['cedula', 'corporacion']).sum() == 0
print(q("""select (select count(*) from mmv) filas_mmv, (select sum(votos) from mmv) votos_mmv, (select sum(votos) from ant_mun) votos_ant,
  (select count(*) from ant_mun) filas_mun, (select count(*) from ant_puesto) filas_puesto,
  (select count(distinct puesto_key) from ant_puesto) puestos, (select count(*) from top_mun) filas_top""").T)
print(len(pers), 'personajes;', int(pers.elegido.sum()), 'elegidos')
print(pers.drop(columns='municipios_donde_gana').to_string())
