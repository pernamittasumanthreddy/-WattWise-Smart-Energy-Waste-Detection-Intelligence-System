import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from backup_manifest import file_checksum_entry


def test_backup_manifest_checksum(tmp_path):
    f = tmp_path / "sample.bak"
    f.write_bytes(b"wattwise-backup-data")
    entry = file_checksum_entry(f)
    assert entry["file"] == "sample.bak"
    assert entry["size_bytes"] == 20
    assert len(entry["sha256"]) == 64
