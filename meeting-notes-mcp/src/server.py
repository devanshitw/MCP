"""MCP server for meeting notes management."""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .models import Meeting, Attendee, generate_meeting_id
from .storage import MeetingStorage
from .search import MeetingSearchEngine


# Initialize FastMCP server
mcp = FastMCP("meeting-notes")

# Initialize storage and search engine
storage = MeetingStorage("data/meetings")
search_engine = MeetingSearchEngine(storage)


@mcp.tool()
def import_meeting_from_file(
    file_path: str,
    title: Optional[str] = None,
    date: Optional[str] = None,
    attendees: Optional[str] = None,
    tags: Optional[str] = None
) -> str:
    """
    Import a meeting transcript from a file.

    Args:
        file_path: Path to the transcript file (.txt or .json)
        title: Meeting title (if not provided in JSON, will use filename)
        date: Meeting date in YYYY-MM-DD format (defaults to today)
        attendees: Comma-separated list of attendee names
        tags: Comma-separated list of tags

    Returns:
        Success message with meeting ID
    """
    try:
        # Validate file exists
        path = Path(file_path)
        if not path.exists():
            return f"Error: File not found: {file_path}"

        # Read file content
        with open(path, 'r') as f:
            content = f.read()

        # Check file type and parse accordingly
        if path.suffix.lower() == '.json':
            # Parse JSON format
            try:
                data = json.loads(content)
                meeting_id = generate_meeting_id()

                # Extract or use provided metadata
                title = title or data.get("title", path.stem)
                date = date or data.get("date", datetime.now().strftime("%Y-%m-%d"))
                transcript = data.get("transcript", content)

                # Parse attendees
                attendee_list = []
                if attendees:
                    # Use provided attendees string
                    for name in attendees.split(","):
                        attendee_list.append(Attendee(name=name.strip()))
                elif "attendees" in data and isinstance(data["attendees"], list):
                    # Use attendees from JSON
                    for att in data["attendees"]:
                        if isinstance(att, dict):
                            attendee_list.append(Attendee.from_dict(att))
                        elif isinstance(att, str):
                            attendee_list.append(Attendee(name=att))

                # Parse tags
                tag_list = []
                if tags:
                    tag_list = [t.strip() for t in tags.split(",")]
                elif "tags" in data:
                    tag_list = data.get("tags", [])

                # Create meeting
                meeting = Meeting(
                    id=meeting_id,
                    title=title,
                    date=date,
                    transcript=transcript,
                    attendees=attendee_list,
                    timestamp=data.get("timestamp"),
                    duration_minutes=data.get("duration_minutes"),
                    tags=tag_list,
                    summary=data.get("summary"),
                    action_items=data.get("action_items")
                )

            except json.JSONDecodeError:
                return f"Error: Invalid JSON format in file: {file_path}"

        else:
            # Plain text format
            meeting_id = generate_meeting_id()

            title = title or path.stem
            date = date or datetime.now().strftime("%Y-%m-%d")
            transcript = content

            # Parse attendees
            attendee_list = []
            if attendees:
                for name in attendees.split(","):
                    attendee_list.append(Attendee(name=name.strip()))

            # Parse tags
            tag_list = []
            if tags:
                tag_list = [t.strip() for t in tags.split(",")]

            meeting = Meeting(
                id=meeting_id,
                title=title,
                date=date,
                transcript=transcript,
                attendees=attendee_list,
                tags=tag_list
            )

        # Save meeting
        storage.save_meeting(meeting)

        return f"Successfully imported meeting '{meeting.title}' with ID: {meeting.id}"

    except Exception as e:
        return f"Error importing meeting: {str(e)}"


@mcp.tool()
def add_meeting_transcript(
    title: str,
    transcript: str,
    date: Optional[str] = None,
    attendees: Optional[str] = None,
    duration_minutes: Optional[int] = None,
    tags: Optional[str] = None
) -> str:
    """
    Add a meeting transcript directly.

    Args:
        title: Meeting title
        transcript: Full meeting transcript text
        date: Meeting date in YYYY-MM-DD format (defaults to today)
        attendees: Comma-separated list of attendee names
        duration_minutes: Meeting duration in minutes
        tags: Comma-separated list of tags

    Returns:
        Success message with meeting ID
    """
    try:
        meeting_id = generate_meeting_id()

        # Use today's date if not provided
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")

        # Parse attendees
        attendee_list = []
        if attendees:
            for name in attendees.split(","):
                attendee_list.append(Attendee(name=name.strip()))

        # Parse tags
        tag_list = []
        if tags:
            tag_list = [t.strip() for t in tags.split(",")]

        # Create meeting
        meeting = Meeting(
            id=meeting_id,
            title=title,
            date=date,
            transcript=transcript,
            attendees=attendee_list,
            duration_minutes=duration_minutes,
            tags=tag_list,
            timestamp=datetime.now().isoformat()
        )

        # Save meeting
        storage.save_meeting(meeting)

        return f"Successfully added meeting '{meeting.title}' with ID: {meeting.id}"

    except Exception as e:
        return f"Error adding meeting: {str(e)}"


@mcp.tool()
def answer_meeting_question(
    question: str,
    meeting_id: Optional[str] = None,
    date: Optional[str] = None,
    limit: int = 5
) -> str:
    """
    Answer a question about stored meetings using keyword search.

    Args:
        question: The question to answer about meetings
        meeting_id: Optional specific meeting ID to search
        date: Optional date filter in YYYY-MM-DD format
        limit: Maximum number of results to return (default 5)

    Returns:
        Formatted answer with relevant meeting excerpts
    """
    try:
        return search_engine.search_meetings(
            query=question,
            meeting_id=meeting_id,
            date_filter=date,
            limit=limit
        )
    except Exception as e:
        return f"Error searching meetings: {str(e)}"


@mcp.tool()
def list_all_meetings() -> str:
    """
    List all stored meetings with basic metadata.

    Returns:
        Formatted list of all meetings
    """
    try:
        meetings = storage.list_meetings()

        if not meetings:
            return "No meetings found in storage."

        lines = [f"Found {len(meetings)} meeting(s):\n"]

        for i, meeting in enumerate(meetings, 1):
            lines.append(f"{i}. **{meeting['title']}**")
            lines.append(f"   - ID: {meeting['id']}")
            lines.append(f"   - Date: {meeting['date']}")
            if meeting.get('timestamp'):
                lines.append(f"   - Time: {meeting['timestamp']}")
            lines.append("")

        return "\n".join(lines)

    except Exception as e:
        return f"Error listing meetings: {str(e)}"


@mcp.tool()
def get_meeting_details(meeting_id: str) -> str:
    """
    Get full details of a specific meeting including transcript.

    Args:
        meeting_id: The unique ID of the meeting

    Returns:
        Formatted meeting details
    """
    try:
        meeting = storage.load_meeting(meeting_id)

        if not meeting:
            return f"Meeting with ID '{meeting_id}' not found."

        lines = [f"# {meeting.title}\n"]
        lines.append(f"**ID:** {meeting.id}")
        lines.append(f"**Date:** {meeting.date}")

        if meeting.timestamp:
            lines.append(f"**Timestamp:** {meeting.timestamp}")

        if meeting.duration_minutes:
            lines.append(f"**Duration:** {meeting.duration_minutes} minutes")

        if meeting.attendees:
            lines.append(f"\n**Attendees:**")
            for attendee in meeting.attendees:
                attendee_info = f"- {attendee.name}"
                if attendee.email:
                    attendee_info += f" ({attendee.email})"
                if attendee.role:
                    attendee_info += f" - {attendee.role}"
                lines.append(attendee_info)

        if meeting.tags:
            lines.append(f"\n**Tags:** {', '.join(meeting.tags)}")

        if meeting.summary:
            lines.append(f"\n**Summary:**\n{meeting.summary}")

        if meeting.action_items:
            lines.append(f"\n**Action Items:**")
            for item in meeting.action_items:
                lines.append(f"- {item}")

        lines.append(f"\n**Transcript:**\n{meeting.transcript}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error getting meeting details: {str(e)}"


@mcp.tool()
def delete_meeting(meeting_id: str) -> str:
    """
    Delete a meeting from storage.

    Args:
        meeting_id: The unique ID of the meeting to delete

    Returns:
        Success or error message
    """
    try:
        if storage.delete_meeting(meeting_id):
            return f"Successfully deleted meeting with ID: {meeting_id}"
        else:
            return f"Meeting with ID '{meeting_id}' not found."

    except Exception as e:
        return f"Error deleting meeting: {str(e)}"


@mcp.resource("meeting://{meeting_id}")
def get_meeting_resource(meeting_id: str) -> str:
    """
    Resource for accessing individual meeting data via URI.

    Args:
        meeting_id: The unique ID of the meeting

    Returns:
        Meeting data as JSON string
    """
    meeting = storage.load_meeting(meeting_id)

    if not meeting:
        return json.dumps({"error": f"Meeting with ID '{meeting_id}' not found"})

    return json.dumps(meeting.to_dict(), indent=2)


@mcp.resource("meetings://list")
def get_meetings_list_resource() -> str:
    """
    Resource for accessing the meeting index via URI.

    Returns:
        Meeting index as JSON string
    """
    meetings = storage.list_meetings()
    return json.dumps(meetings, indent=2)


def main():
    """Main entry point for the MCP server."""
    # Run the server with stdio transport
    mcp.run()


if __name__ == "__main__":
    main()
