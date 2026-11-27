# Lightweight source-level smoke marker. Full integration tests should run after installing backend requirements.
def test_project_structure():
    from pathlib import Path
    root = Path(__file__).parents[1]
    assert (root / "app" / "main.py").exists()
    assert (root / "requirements.txt").exists()
