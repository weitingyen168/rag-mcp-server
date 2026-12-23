import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from store import FtsStore  # noqa: E402


def _store():
    # In-memory DB; no files, no shipped data.
    return FtsStore(path=":memory:")


def test_add_and_search_finds_matching_chunk():
    s = _store()
    s.add("doc-a", ["alpha bravo charlie", "delta echo foxtrot"])
    hits = s.search("echo", k=5)
    assert len(hits) == 1
    assert hits[0]["path"] == "doc-a"
    assert "echo" in hits[0]["content"]
    s.close()


def test_search_ranks_and_limits():
    s = _store()
    s.add("doc-a", ["term term term other", "term once"])
    hits = s.search("term", k=1)
    assert len(hits) == 1
    s.close()


def test_question_matches_without_every_word():
    s = _store()
    s.add("dino", ["Buoyancy makes the dino float", "The dino has a red board"])
    s.add("other", ["Quarterly sales report"])
    hits = s.search("how does the dino float?")
    assert [h["content"] for h in hits] == [
        "Buoyancy makes the dino float",  # more words match, so it ranks first
        "The dino has a red board",
    ]
    s.close()


def test_delete_path_removes_chunks():
    s = _store()
    s.add("doc-a", ["hello there"])
    s.delete_path("doc-a")
    assert s.search("hello") == []
    s.close()


def test_empty_query_returns_nothing():
    s = _store()
    s.add("doc-a", ["content"])
    assert s.search("   ") == []
    s.close()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("store tests passed")
