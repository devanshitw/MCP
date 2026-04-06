# Meeting Notes MCP Server

A Python-based [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server for managing meeting notes and transcripts. Inspired by Fireflies.ai, this server enables Claude Desktop (or any MCP client) to store, search, and interact with meeting data.

## Features

- **Import Transcripts**: Load meetings from text or JSON files
- **Keyword Search**: Ask natural language questions about your meetings
- **Structured Storage**: JSON-based storage with fast metadata indexing
- **Rich Metadata**: Track attendees, tags, action items, and summaries
- **MCP Resources**: Access meeting data via URI patterns
- **Full CRUD Operations**: Create, read, list, and delete meetings

## Installation

### Prerequisites

- Python 3.10 or higher
- pip or uv package manager

### Install Dependencies

```bash
cd meeting-notes-mcp
pip install -r requirements.txt
```

Or using `uv` for better isolation:

```bash
uv pip install -r requirements.txt
```

## Usage

### Running the Server Standalone

For testing purposes, you can run the server directly:

```bash
python src/server.py
```

The server uses stdio transport and will wait for MCP protocol messages.

### Testing with MCP Inspector

The [MCP Inspector](https://github.com/modelcontextprotocol/inspector) is a great tool for testing:

```bash
npx @modelcontextprotocol/inspector python src/server.py
```

This will open a web interface where you can:
- View all available tools and resources
- Test tool invocations with different parameters
- Inspect responses and debug issues

## Configuration for Claude Desktop

Add the following to your Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

### Option 1: Direct Python Execution

```json
{
  "mcpServers": {
    "meeting-notes": {
      "command": "python",
      "args": ["/Users/devanshishah/Desktop/Trying/meeting-notes-mcp/src/server.py"]
    }
  }
}
```

### Option 2: Using uvx (Recommended)

```json
{
  "mcpServers": {
    "meeting-notes": {
      "command": "uvx",
      "args": ["--from", "/Users/devanshishah/Desktop/Trying/meeting-notes-mcp", "meeting-notes-server"]
    }
  }
}
```

After updating the configuration:
1. Restart Claude Desktop
2. Look for the hammer icon (🔨) indicating MCP tools are available
3. The "meeting-notes" server should appear in the connected servers list

## Available Tools

### 1. `import_meeting_from_file`

Import a meeting transcript from a file.

**Parameters:**
- `file_path` (required): Path to .txt or .json file
- `title` (optional): Meeting title (defaults to filename)
- `date` (optional): Date in YYYY-MM-DD format (defaults to today)
- `attendees` (optional): Comma-separated attendee names
- `tags` (optional): Comma-separated tags

**Example:**
```
import_meeting_from_file(
  file_path="/path/to/meeting.txt",
  title="Product Planning",
  date="2026-04-01",
  attendees="Alice, Bob, Charlie",
  tags="product, planning"
)
```

### 2. `add_meeting_transcript`

Add a meeting directly with transcript text.

**Parameters:**
- `title` (required): Meeting title
- `transcript` (required): Full transcript text
- `date` (optional): Date in YYYY-MM-DD format
- `attendees` (optional): Comma-separated names
- `duration_minutes` (optional): Meeting duration
- `tags` (optional): Comma-separated tags

**Example:**
```
add_meeting_transcript(
  title="Daily Standup",
  transcript="Team discussed progress on feature X...",
  date="2026-04-05",
  attendees="John, Sarah",
  tags="standup, engineering"
)
```

### 3. `answer_meeting_question`

Search meetings and answer questions using keyword matching.

**Parameters:**
- `question` (required): Natural language question
- `meeting_id` (optional): Specific meeting ID to search
- `date` (optional): Filter by date (YYYY-MM-DD)
- `limit` (optional): Max results (default 5)

**Example:**
```
answer_meeting_question(
  question="What did we discuss about the payment integration?",
  date="2026-04-01"
)
```

### 4. `list_all_meetings`

List all stored meetings with basic metadata.

**Example:**
```
list_all_meetings()
```

### 5. `get_meeting_details`

Get full details of a specific meeting including complete transcript.

**Parameters:**
- `meeting_id` (required): The unique meeting ID

**Example:**
```
get_meeting_details(meeting_id="550e8400-e29b-41d4-a716-446655440000")
```

### 6. `delete_meeting`

Delete a meeting from storage.

**Parameters:**
- `meeting_id` (required): The unique meeting ID

**Example:**
```
delete_meeting(meeting_id="550e8400-e29b-41d4-a716-446655440000")
```

## Available Resources

### `meeting://{meeting_id}`

Access individual meeting data via URI.

**Example:**
```
meeting://550e8400-e29b-41d4-a716-446655440000
```

Returns the meeting as JSON.

### `meetings://list`

Access the meeting index via URI.

**Example:**
```
meetings://list
```

Returns all meeting metadata as JSON.

## Data Storage

Meetings are stored in `data/meetings/` with the following structure:

```
data/meetings/
├── index.json              # Lightweight metadata index
├── {uuid-1}.json          # Individual meeting files
├── {uuid-2}.json
└── ...
```

### Meeting JSON Format

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Product Launch Planning",
  "date": "2026-04-01",
  "timestamp": "2026-04-01T14:30:00",
  "duration_minutes": 60,
  "attendees": [
    {
      "name": "Alice Johnson",
      "email": "alice@example.com",
      "role": "Product Manager"
    }
  ],
  "tags": ["product", "launch"],
  "transcript": "Full meeting transcript...",
  "summary": "Optional summary",
  "action_items": ["Task 1", "Task 2"]
}
```

## Example Workflows

### Import and Query Meetings

1. **Import a meeting from file:**
   ```
   "Import the meeting transcript from ~/meetings/planning_session.txt with the title 'Q2 Planning' and attendees 'Alice, Bob, Charlie'"
   ```

2. **List all meetings:**
   ```
   "Show me all stored meetings"
   ```

3. **Ask a question:**
   ```
   "What action items were discussed in meetings about payment integration?"
   ```

4. **Get specific meeting details:**
   ```
   "Show me the full transcript of meeting <meeting-id>"
   ```

### Adding Meetings Programmatically

```
"Add a new meeting with the title 'Sprint Retrospective' from today with the following transcript: [paste transcript]"
```

## Search Algorithm

The search engine uses keyword-based relevance scoring:

- **Exact phrase match**: +10 points
- **Title keyword match**: +5 points per keyword
- **Transcript keyword frequency**: +0.5 points per occurrence
- **Attendee name match**: +3 points per keyword
- **Tag match**: +2 points per keyword

Results are ranked by relevance score and include contextual excerpts from transcripts.

## Development

### Project Structure

```
meeting-notes-mcp/
├── src/
│   ├── __init__.py
│   ├── server.py          # FastMCP server with tools and resources
│   ├── models.py          # Data models (Meeting, Attendee)
│   ├── storage.py         # JSON storage layer
│   └── search.py          # Question answering engine
├── data/
│   └── meetings/          # Stored meeting JSON files
├── tests/
│   ├── __init__.py
│   └── fixtures/          # Sample meeting files
├── pyproject.toml         # Project metadata
├── requirements.txt       # Dependencies
└── README.md
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/ tests/
```

### Type Checking

```bash
mypy src/
```

## Troubleshooting

### Server Not Appearing in Claude Desktop

1. Check that the configuration file path is correct
2. Verify the Python path points to the correct location
3. Restart Claude Desktop completely
4. Check Claude Desktop logs for errors

### Import Errors

1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Verify Python version is 3.10 or higher: `python --version`
3. Check that you're in the correct directory

### Search Not Returning Results

1. Verify meetings are imported: use `list_all_meetings()`
2. Try broader search terms (the engine uses keyword matching)
3. Check meeting dates if using date filters

## Limitations

- **Keyword-based search**: Uses simple keyword matching, not semantic search
- **No speaker attribution**: Transcripts are plain text without speaker labels
- **File-based storage**: Not suitable for thousands of meetings (consider SQLite for scale)
- **No real-time updates**: Changes require reloading the index

## Future Enhancements

- Semantic search using embeddings (e.g., sentence-transformers)
- Speaker diarization and attribution
- Automatic summarization using LLMs
- SQLite backend for better scalability
- Real-time meeting transcription integration
- Export to various formats (PDF, Markdown, etc.)

## License

MIT License - Feel free to use and modify for your needs.

## Contributing

This is a demonstration/educational project. Feel free to fork and extend it for your use cases.

## References

- [Model Context Protocol](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [FastMCP Documentation](https://gofastmcp.com)
- [Fireflies.ai](https://fireflies.ai) (inspiration)
