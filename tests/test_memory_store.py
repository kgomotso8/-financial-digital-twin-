from src.brain import sql_memory


def test_delete_removes_persisted_twin_memory(tmp_path, monkeypatch):
    monkeypatch.setattr(sql_memory, "_DB_PATH", tmp_path / "memory.db")
    sql_memory.save("TWIN_TEST_1", {"profile": {"preferred_name": "Test"}})

    assert sql_memory.delete("TWIN_TEST_1") is True
    assert sql_memory.load("TWIN_TEST_1") is None
    assert sql_memory.delete("TWIN_TEST_1") is False
