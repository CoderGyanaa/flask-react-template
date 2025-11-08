# diagnostic.py
import sys
from pathlib import Path

print("Python path:")
for p in sys.path:
    print(f"  {p}")

print("\nChecking files:")
files_to_check = [
    'config.py',
    'app/__init__.py',
    'tests/conftest.py',
    'tests/__init__.py'
]

for file in files_to_check:
    exists = Path(file).exists()
    status = "✅" if exists else "❌"
    print(f"{status} {file}")

try:
    from config import Config, TestConfig
    print("\n✅ Config imports successfully")
except Exception as e:
    print(f"\n❌ Config import failed: {e}")