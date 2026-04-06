"""Search engine for meeting question answering."""
import re
from typing import List, Dict, Any, Optional
from .models import Meeting
from .storage import MeetingStorage


# Common English stopwords to filter out
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
    "to", "was", "were", "will", "with", "what", "when", "where", "who",
    "why", "how", "did", "do", "does", "can", "could", "would", "should"
}


class MeetingSearchEngine:
    """Engine for searching meetings and answering questions."""

    def __init__(self, storage: MeetingStorage):
        """Initialize search engine with storage."""
        self.storage = storage

    def _extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from query by removing stopwords."""
        # Convert to lowercase and split
        words = re.findall(r'\b\w+\b', query.lower())

        # Filter out stopwords and very short words
        keywords = [w for w in words if w not in STOPWORDS and len(w) > 2]

        return keywords

    def _calculate_relevance(self, meeting: Meeting, keywords: List[str], query: str) -> float:
        """Calculate relevance score for a meeting."""
        score = 0.0

        query_lower = query.lower()
        transcript_lower = meeting.transcript.lower()
        title_lower = meeting.title.lower()

        # Exact phrase match in transcript (high value)
        if query_lower in transcript_lower:
            score += 10.0

        # Check each keyword
        for keyword in keywords:
            # Title matches (high value)
            if keyword in title_lower:
                score += 5.0

            # Transcript keyword frequency (moderate value)
            count = transcript_lower.count(keyword)
            score += count * 0.5

            # Attendee name matches (moderate value)
            for attendee in meeting.attendees:
                if keyword in attendee.name.lower():
                    score += 3.0

            # Tag matches (moderate value)
            for tag in meeting.tags:
                if keyword in tag.lower():
                    score += 2.0

        return score

    def _extract_relevant_excerpt(self, text: str, keywords: List[str], max_length: int = 200) -> str:
        """Extract a relevant excerpt from text around keywords."""
        text_lower = text.lower()

        # Find the position of the first keyword
        best_pos = -1
        for keyword in keywords:
            pos = text_lower.find(keyword)
            if pos != -1:
                best_pos = pos
                break

        if best_pos == -1:
            # No keyword found, return start of text
            return text[:max_length] + ("..." if len(text) > max_length else "")

        # Extract context around the keyword
        start = max(0, best_pos - max_length // 2)
        end = min(len(text), best_pos + max_length // 2)

        excerpt = text[start:end]

        # Add ellipsis if needed
        if start > 0:
            excerpt = "..." + excerpt
        if end < len(text):
            excerpt = excerpt + "..."

        return excerpt.strip()

    def _format_results(self, results: List[Dict[str, Any]]) -> str:
        """Format search results into a readable response."""
        if not results:
            return "I couldn't find any meetings matching your question."

        response_parts = []
        response_parts.append(f"Found {len(results)} relevant meeting(s):\n")

        for i, result in enumerate(results, 1):
            meeting = result["meeting"]
            score = result["score"]
            excerpt = result["excerpt"]

            response_parts.append(f"\n{i}. **{meeting.title}**")
            response_parts.append(f"   - Date: {meeting.date}")
            response_parts.append(f"   - Relevance Score: {score:.1f}")

            if meeting.attendees:
                attendee_names = ", ".join(a.name for a in meeting.attendees)
                response_parts.append(f"   - Attendees: {attendee_names}")

            if meeting.tags:
                response_parts.append(f"   - Tags: {', '.join(meeting.tags)}")

            response_parts.append(f"   - Excerpt: {excerpt}")

        return "\n".join(response_parts)

    def search_meetings(
        self,
        query: str,
        meeting_id: Optional[str] = None,
        date_filter: Optional[str] = None,
        limit: int = 5
    ) -> str:
        """
        Search meetings and answer a question.

        Args:
            query: The question to answer
            meeting_id: Optional specific meeting ID to search
            date_filter: Optional date to filter by (YYYY-MM-DD)
            limit: Maximum number of results to return

        Returns:
            Formatted search results
        """
        # Load meetings
        if meeting_id:
            meeting = self.storage.load_meeting(meeting_id)
            if not meeting:
                return f"Meeting with ID '{meeting_id}' not found."
            meetings = [meeting]
        else:
            meetings = self.storage.load_all_meetings()

        # Apply date filter if provided
        if date_filter:
            meetings = [m for m in meetings if m.date == date_filter]

        if not meetings:
            return "No meetings found matching the specified criteria."

        # Extract keywords from query
        keywords = self._extract_keywords(query)

        if not keywords:
            return "Please provide a more specific question with searchable keywords."

        # Calculate relevance scores
        scored_results = []
        for meeting in meetings:
            score = self._calculate_relevance(meeting, keywords, query)

            if score > 0:  # Only include meetings with some relevance
                excerpt = self._extract_relevant_excerpt(meeting.transcript, keywords)
                scored_results.append({
                    "meeting": meeting,
                    "score": score,
                    "excerpt": excerpt
                })

        # Sort by relevance (highest first)
        scored_results.sort(key=lambda x: x["score"], reverse=True)

        # Limit results
        top_results = scored_results[:limit]

        # Format and return
        return self._format_results(top_results)
