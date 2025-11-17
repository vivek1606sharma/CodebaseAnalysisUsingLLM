"""Configuration settings for the codebase analyzer."""
import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4")
MAX_TOKENS_PER_CHUNK = int(os.getenv("MAX_TOKENS_PER_CHUNK", "6000"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))

# Analysis Configuration
TARGET_CODEBASE = os.getenv("TARGET_CODEBASE", "./SakilaProject")
OUTPUT_FILE = os.getenv("OUTPUT_FILE", "codebase_knowledge.json")

# File patterns to include/exclude
INCLUDE_EXTENSIONS = [".sql", ".py", ".java", ".js", ".ts", ".md", ".txt"]
EXCLUDE_PATTERNS = [
    ".git/*",
    "*.pyc",
    "__pycache__/*",
    ".venv/*",
    "node_modules/*",
    "*.log"
]
