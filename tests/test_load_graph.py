"""Tests for loading the D3FEND ontology graph cache."""

import importlib.util
from pathlib import Path

import pytest
from rdflib import URIRef

MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "d3fend-expert"
    / "scripts"
    / "load_graph.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("load_graph_module", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeGraph:
    """Simple graph stub that records parse calls."""

    def __init__(self):
        self.parse_calls = []

    def parse(self, location, format):
        self.parse_calls.append((location, format))


class FakeDataset:
    """Dataset stub to track open/graph/close operations."""

    instances = []

    def __init__(self, store):
        self.store = store
        self.open_calls = []
        self.close_called = False
        self.graph_calls = []
        self.graph_object = FakeGraph()
        FakeDataset.instances.append(self)

    def open(self, path, create):
        self.open_calls.append((path, create))

    def graph(self, uri):
        self.graph_calls.append(uri)
        return self.graph_object

    def close(self):
        self.close_called = True


@pytest.fixture(autouse=True)
def reset_fake_dataset_instances():
    FakeDataset.instances = []
    yield
    FakeDataset.instances = []


def test_load_graph_raises_when_ttl_missing(tmp_path, monkeypatch):
    module = _load_module()
    monkeypatch.setattr(module, "D3FEND_TTL", tmp_path / "missing.ttl")
    monkeypatch.setattr(module, "D3FEND_CACHE", tmp_path / "cache" / "d3fend.oxigraph")

    with pytest.raises(FileNotFoundError):
        module.load_graph()


def test_load_graph_builds_cache_when_missing(tmp_path, monkeypatch):
    module = _load_module()
    ttl_path = tmp_path / "d3fend.ttl"
    ttl_path.write_text(
        "@prefix ex: <http://example.org/> .\nex:s ex:p ex:o .\n", encoding="utf-8"
    )
    cache_path = tmp_path / "cache" / "d3fend.oxigraph"

    monkeypatch.setattr(module, "D3FEND_TTL", ttl_path)
    monkeypatch.setattr(module, "D3FEND_CACHE", cache_path)
    monkeypatch.setattr(module, "GRAPH_URI", URIRef("urn:test:graph"))
    monkeypatch.setattr(module, "Dataset", FakeDataset)

    returned_graph = module.load_graph()

    assert len(FakeDataset.instances) == 2

    first_dataset = FakeDataset.instances[0]
    second_dataset = FakeDataset.instances[1]

    assert first_dataset.open_calls == [(cache_path.as_posix(), True)]
    assert first_dataset.graph_calls == [URIRef("urn:test:graph")]
    assert first_dataset.graph_object.parse_calls == [(ttl_path.as_posix(), "ttl")]
    assert first_dataset.close_called is True

    assert second_dataset.open_calls == [(cache_path.as_posix(), False)]
    assert second_dataset.graph_calls == [URIRef("urn:test:graph")]
    assert returned_graph is second_dataset.graph_object


def test_load_graph_uses_cache_when_present(tmp_path, monkeypatch):
    module = _load_module()
    ttl_path = tmp_path / "d3fend.ttl"
    ttl_path.write_text(
        "@prefix ex: <http://example.org/> .\nex:s ex:p ex:o .\n", encoding="utf-8"
    )
    cache_path = tmp_path / "cache" / "d3fend.oxigraph"
    cache_path.mkdir(parents=True)

    monkeypatch.setattr(module, "D3FEND_TTL", ttl_path)
    monkeypatch.setattr(module, "D3FEND_CACHE", cache_path)
    monkeypatch.setattr(module, "GRAPH_URI", URIRef("urn:test:graph"))
    monkeypatch.setattr(module, "Dataset", FakeDataset)

    returned_graph = module.load_graph()

    assert len(FakeDataset.instances) == 1

    dataset = FakeDataset.instances[0]
    assert dataset.open_calls == [(cache_path.as_posix(), False)]
    assert dataset.graph_calls == [URIRef("urn:test:graph")]
    assert dataset.graph_object.parse_calls == []
    assert returned_graph is dataset.graph_object
