"""Load the D3FEND ontology graph, caching a parsed Oxigraph store on disk.

First call parses d3fend.ttl into an on-disk Oxigraph store (slow, once).
Every later call — including from a fresh process — just opens that store.
"""

import logging
from pathlib import Path

from rdflib import Dataset, URIRef

SKILL_DIR = Path(__file__).resolve().parent.parent
D3FEND_TTL = SKILL_DIR / "d3fend.ttl"
D3FEND_CACHE = SKILL_DIR / "cache" / "d3fend.oxigraph"
GRAPH_URI = URIRef("http://d3fend.mitre.org/ontologies/d3fend/1.4.0/d3fend.owl")


def load_graph():
    """Return an rdflib Graph for the D3FEND ontology, backed by a cached Oxigraph store."""
    if not D3FEND_TTL.exists():
        raise FileNotFoundError(f"{D3FEND_TTL} not found")

    if not D3FEND_CACHE.exists():
        D3FEND_CACHE.parent.mkdir(parents=True, exist_ok=True)
        logging.info("Creating Oxigraph store at %s", D3FEND_CACHE)
        ds = Dataset(store="Oxigraph")
        ds.open(D3FEND_CACHE.as_posix(), create=True)
        logging.info("Parsing %s (this can take a while)", D3FEND_TTL)
        g = ds.graph(GRAPH_URI)
        g.parse(D3FEND_TTL.as_posix(), format="ttl")
        ds.close()
    else:
        logging.info("Using cached %s", D3FEND_CACHE)

    ds = Dataset(store="Oxigraph")
    ds.open(D3FEND_CACHE.as_posix(), create=False)
    return ds.graph(GRAPH_URI)
