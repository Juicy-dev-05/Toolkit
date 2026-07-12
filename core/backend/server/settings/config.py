"""Configuration loader for the Toolkit backend."""

import os
from pathlib import Path

from dotenv import load_dotenv

from server.settings.paths import ENV_FILE, ROOT_DIR

# Load .env from core/backend/.env
load_dotenv(ENV_FILE)

HOST = os.getenv("TOOLKIT_HOST", "127.0.0.1")
PORT = int(os.getenv("TOOLKIT_PORT", "8787"))
ENV = os.getenv("TOOLKIT_ENV", "development")

DB_PATH = os.getenv("TOOLKIT_DB_PATH", "core/storage/data/database/toolkit.db")
AUTO_UPDATE = os.getenv("TOOLKIT_AUTO_UPDATE", "true").lower() == "true"
GITHUB_BRANCH = os.getenv("TOOLKIT_GITHUB_BRANCH", "main")

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
