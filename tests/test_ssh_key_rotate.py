import tempfile
from pathlib import Path
from ssh_key_rotate.__main__ import load_fleet, save_fleet, ensure_dirs, __version__


def test_version():
    assert __version__ == "0.1.0"


def test_save_load_fleet(tmp_path):
    import ssh_key_rotate.__main__ as m
    old = m.CONFIG_DIR
    m.CONFIG_DIR = tmp_path
    try:
        data = {"hosts": ["192.168.1.1"], "user": "root", "port": 22}
        save_fleet("prod", data)
        loaded = load_fleet("prod")
        assert loaded["hosts"] == ["192.168.1.1"]
    finally:
        m.CONFIG_DIR = old
