"""One-time OAuth Desktop consent. Never commit token or client JSON."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from research.google_ads_keyword_adapter import setup_user_oauth
p=setup_user_oauth(ROOT)
print("OAuth token saved in local ignored secrets directory:",p)
print("The token is private; never paste or commit it.")
