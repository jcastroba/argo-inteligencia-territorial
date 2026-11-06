# Esquema de actores (un JSON por persona: data/actores/<slug>.json)

Inspirado en FollowTheMoney (OCCRP Aleph), simplificado.
Cada dato lleva `fuentes: [{url, medio, fecha}]`. Sin fuente pública no entra.
`confianza`: "verificado" (registro oficial), "prensa" (medio reconocido), "inferido" (deducción del analista, explicada en `nota`).

```json
{
  "id": "maria-eugenia-lopera-monsalve",
  "nombre": "María Eugenia Lopera Monsalve",
  "cedula": "…solo si viene en datos oficiales (MMV/Cuentas Claras)…",
  "tipo": "persona",
  "rol_actual": "Senadora 2026-2030",
  "partido": "Partido Liberal Colombiano",
  "familia_politica": "centro|centro-derecha|derecha|centro-izquierda|izquierda",
  "territorio_base": ["05001", "05045"],
  "redes": {"x": "", "instagram": "", "facebook": "", "tiktok": "", "youtube": "", "web": ""},
  "resumen": "3-4 líneas: quién es, de dónde viene su fuerza electoral",
  "perfil_tecnico": {"formacion": [...], "profesion": "..."},
  "timeline": [{"desde": "2016", "hasta": "2019", "cargo": "...", "entidad": "...", "tipo": "electo|designado|privado|partido|academico", "fuentes": [...]}],
  "electoral": [{"eleccion": "congreso2026", "corporacion": "SENADO", "votos": 0, "elegido": true, "fuentes": [...]}],
  "legislativo": [{"periodo": "2022-2026", "proyecto": "...", "numero": "...", "rol": "autor|ponente", "estado": "radicado|aprobado|archivado|ley", "tema": "...", "fuentes": [...]}],
  "posturas": [{"tema": "reforma a la salud", "postura": "a favor|en contra|matizada", "evidencia": "cita o voto", "fecha": "...", "fuentes": [...]}],
  "relaciones": [{"con": "slug-o-nombre", "tipo_entidad": "persona|partido|empresa|entidad|medio|organizacion",
                  "relacion": "familiar|aliado|padrino_politico|rival|socio|donante|contratista|empleador|medio_afin",
                  "detalle": "...", "desde": "", "hasta": "", "confianza": "verificado|prensa|inferido", "fuentes": [...]}],
  "contratos": [{"fuente": "SECOP I|SECOP II", "id_contrato": "", "entidad": "", "contratista": "", "nit_contratista": "",
                 "objeto": "", "valor": 0, "fecha_firma": "", "duracion_dias": 0, "vinculo": "cómo se relaciona con el actor", "url": ""}],
  "financiacion": [{"campana": "2022|2026", "donante": "", "tipo": "persona|empresa", "valor": 0, "fuente": "Cuentas Claras", "url": ""}],
  "alertas": [{"patron": "donante_contratista|familiar_contratista|puerta_giratoria|concentracion_contratos|otro",
               "descripcion": "hecho verificable, sin acusar", "severidad": "baja|media|alta", "fuentes": [...]}],
  "controversias": [{"titulo": "", "estado": "investigación|archivado|condena|denuncia_prensa", "fecha": "", "fuentes": [...]}],
  "actualizado": "2026-11-06"
}
```

Reglas:
- Solo figuras públicas; familiares y terceros solo cuando aparecen en registros públicos o prensa reconocida en relación con la vida pública del actor.
- Nunca afirmar delitos que no estén en una decisión judicial; usar `estado`.
- Rumores no van aquí: van a la Bitácora de la app, marcados "no verificado".
