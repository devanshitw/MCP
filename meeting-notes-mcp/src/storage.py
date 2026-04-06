"""Storage layer for meeting notes using JSON files."""
import json
import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from .models import Meeting


class MeetingStorage:
    """Manages storage of meetings in JSON files with an index."""

    def __init__(self, storage_dir: str = "data/meetings"):
        """Initialize storage with specified directory."""
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.storage_dir / "index.json"
        self._ensure_index()

    def _ensure_index(self) -> None:
        """Ensure the index file exists."""
        if not self.index_path.exists():
            self._save_index([])

    def _load_index(self) -> List[Dict[str, Any]]:
        """Load the meeting index."""
        try:
            with open(self.index_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_index(self, index: List[Dict[str, Any]]) -> None:
        """Save the meeting index."""
        with open(self.index_path, 'w') as f:
            json.dump(index, f, indent=2)

    def _get_meeting_path(self, meeting_id: str) -> Path:
        """Get the file path for a meeting."""
        return self.storage_dir / f"{meeting_id}.json"

    def save_meeting(self, meeting: Meeting) -> None:
        """Save a meeting to storage and update the index."""
        # Save full meeting data
        meeting_path = self._get_meeting_path(meeting.id)
        with open(meeting_path, 'w') as f:
            json.dump(meeting.to_dict(), f, indent=2)

        # Update index
        index = self._load_index()

        # Remove existing entry if present
        index = [m for m in index if m["id"] != meeting.id]

        # Add new entry
        index_entry = {
            "id": meeting.id,
            "title": meeting.title,
            "date": meeting.date,
            "timestamp": meeting.timestamp,
            "filename": f"{meeting.id}.json"
        }
        index.append(index_entry)

        # Sort by date (newest first)
        index.sort(key=lambda m: m.get("date", ""), reverse=True)

        self._save_index(index)

    def load_meeting(self, meeting_id: str) -> Optional[Meeting]:
        """Load a meeting by ID."""
        meeting_path = self._get_meeting_path(meeting_id)

        if not meeting_path.exists():
            return None

        try:
            with open(meeting_path, 'r') as f:
                data = json.load(f)
            return Meeting.from_dict(data)
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            return None

    def list_meetings(self) -> List[Dict[str, Any]]:
        """List all meetings (lightweight index only)."""
        return self._load_index()

    def load_all_meetings(self) -> List[Meeting]:
        """Load all meetings with full data."""
        meetings = []
        index = self._load_index()

        for entry in index:
            meeting = self.load_meeting(entry["id"])
            if meeting:
                meetings.append(meeting)

        return meetings

    def delete_meeting(self, meeting_id: str) -> bool:
        """Delete a meeting and update the index."""
        meeting_path = self._get_meeting_path(meeting_id)

        if not meeting_path.exists():
            return False

        # Delete the file
        meeting_path.unlink()

        # Update index
        index = self._load_index()
        index = [m for m in index if m["id"] != meeting_id]
        self._save_index(index)

        return True

    def meeting_exists(self, meeting_id: str) -> bool:
        """Check if a meeting exists."""
        return self._get_meeting_path(meeting_id).exists()
