"""Demo script — run with: python examples/demo.py"""
import os
import sys

# Set up demo env vars
os.environ["SG_DB_URL"] = "postgresql://user:pass@localhost:5432/demo"
os.environ["SG_PORT"] = "8080"
os.environ["SG_DEBUG"] = "true"
os.environ["SG_HOSTS"] = "localhost,example.com"

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from safeguard import Env

env = Env(
    SG_DB_URL=str,
    SG_PORT=(int, 8080),
    SG_DEBUG=(bool, False),
    SG_HOSTS=(list, ["localhost"]),
)

print(f"  DB_URL:   {env.SG_DB_URL}")
print(f"  PORT:     {env.SG_PORT}")
print(f"  DEBUG:    {env.SG_DEBUG}")
print(f"  HOSTS:    {env.SG_HOSTS}")
print()
print("  ✓ All env vars validated at import time!")
print(f"  Config: {env.to_dict()}")
