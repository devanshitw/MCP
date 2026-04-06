"""Data models for meeting notes."""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


@dataclass
class Attendee:
    """Represents a meeting attendee."""
    name: str
    email: Optional[str] = None
    role: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert attendee to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Attendee":
        """Create attendee from dictionary."""
        return cls(
            name=data["name"],
            email=data.get("email"),
            role=data.get("role")
        )


@dataclass
class Meeting:
    """Represents a meeting with transcript and metadata."""
    id: str
    title: str
    date: str  # ISO format YYYY-MM-DD
    transcript: str
    attendees: List[Attendee] = field(default_factory=list)
    timestamp: Optional[str] = None  # ISO format YYYY-MM-DDTHH:MM:SS
    duration_minutes: Optional[int] = None
    tags: List[str] = field(default_factory=list)
    summary: Optional[str] = None
    action_items: Optional[List[str]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert meeting to dictionary."""
        data = {
            "id": self.id,
            "title": self.title,
            "date": self.date,
            "transcript": self.transcript,
            "attendees": [a.to_dict() for a in self.attendees],
            "timestamp": self.timestamp,
            "duration_minutes": self.duration_minutes,
            "tags": self.tags,
            "summary": self.summary,
            "action_items": self.action_items
        }
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Meeting":
        """Create meeting from dictionary."""
        attendees = [Attendee.from_dict(a) for a in data.get("attendees", [])]
        return cls(
            id=data["id"],
            title=data["title"],
            date=data["date"],
            transcript=data["transcript"],
            attendees=attendees,
            timestamp=data.get("timestamp"),
            duration_minutes=data.get("duration_minutes"),
            tags=data.get("tags", []),
            summary=data.get("summary"),
            action_items=data.get("action_items")
        )


def generate_meeting_id() -> str:
    """Generate a unique meeting ID."""
    return str(uuid.uuid4())
