import pytest

from bodega.paths import bottles_root
from bodega.store import BottleStore, StoreError, slugify


def store():
    return BottleStore(bottles_root())


def test_create_get_list_roundtrip():
    s = store()
    b = s.create("Mi Oficina", profile="generic", backend="native")
    assert b.id == "mi-oficina"
    assert s.prefix_dir(b.id).is_dir()
    assert s.get(b.id).backend == "native"
    assert [x.id for x in s.list()] == ["mi-oficina"]


def test_duplicate_names_get_unique_ids():
    s = store()
    assert s.create("Juegos").id == "juegos"
    assert s.create("Juegos").id == "juegos-2"


def test_delete_removes_directory():
    s = store()
    b = s.create("x")
    s.delete(b.id)
    assert not s.bottle_dir(b.id).exists()
    with pytest.raises(StoreError):
        s.get(b.id)


def test_delete_refuses_paths_outside_root():
    s = store()
    s.create("x")
    with pytest.raises(StoreError):
        s.delete("../..")


def test_slugify_rejects_empty():
    with pytest.raises(StoreError):
        slugify("!!!")
