"""Content ingestion: notes, build logs, and manual ideas."""

from desk_social.ingestion.pipeline import IngestionPipeline
from desk_social.ingestion.sources import FileNoteSource, ManualSource

__all__ = ["IngestionPipeline", "FileNoteSource", "ManualSource"]
