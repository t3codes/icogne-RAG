"""icogne: local, deterministic evidence-ledger retrieval."""
from .config import Settings
from .ledger import Ledger
from .retrieval import Agent, Retriever

__version__ = "1.0.0"
__all__ = ["Agent", "Ledger", "Retriever", "Settings", "__version__"]
