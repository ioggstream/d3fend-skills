# D3FEND Expert

Requires `rdflib`, `oxrdflib`, `pyoxigraph`, `pandas` (install if missing:
`pip install rdflib oxrdflib pyoxigraph pandas`).

Two data sources:

- **d3fend.ttl** — full ontology (classes, properties, subclass/subproperty
  hierarchy, annotations). Use for structural questions: "which properties
  have the most subproperties", "subclasses of X", "annotations on Y".
- **d3fend-full-mappings.csv** — denormalized attack/defense technique
  mappings (tactics, techniques, artifacts). Use for tabular/analytical
  questions: "which techniques counter T1059", "artifacts related to
  technique Y".

## Ontology queries (d3fend.ttl)

Use `rdflib` with SPARQL. Load the graph via `scripts/load_graph.py`, which
parses `d3fend.ttl` into an on-disk Oxigraph store once and just opens that
store on every later call (same session or a fresh process) — no reparsing.

```python
from scripts.load_graph import load_graph
g = load_graph()

q = '''
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?s (COUNT(?c) AS ?cnt)
WHERE { ?c rdfs:subPropertyOf ?s . }
GROUP BY ?s
ORDER BY DESC(?cnt)
'''
for row in g.query(q):
    print(row.cnt, row.s)
```

The Oxigraph cache lives on disk (`cache/d3fend.oxigraph`), so it persists
across subagent invocations, not just within one session — only the first
call after cache creation pays the parse cost.

Lightweight alternative: `grep`/`rg` on the `.ttl` file, only for a quick
existence check (e.g. "does `d3f:Foo` appear"). Not reliable for counting
relationships (turtle `;`/`,`/blank nodes break naive line counts).

Do not use a full OWL reasoner or a triple-store server (Jena/Fuseki).
Oxigraph here is an embedded on-disk store accessed in-process via rdflib —
not a server — and is sufficient for this ontology's size.

## Mapping queries (d3fend-full-mappings.csv)

```python
import pandas as pd
df = pd.read_csv('d3fend-full-mappings.csv')
```

Cache the dataframe within a session/subagent.

## Future work

Consider pre-computing common structural queries (property/class hierarchy
depth, fan-out counts) into a baked-in table shipped with the skill.

## Subagents

Use subagents for queries so the main context isn't loaded with intermediate
query output.
