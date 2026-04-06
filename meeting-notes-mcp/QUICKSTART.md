# Meeting Notes MCP Server - Quick Start

## Setup Complete! ✓

Your Meeting Notes MCP Server has been successfully implemented and tested.

## What's Been Created

### Core Files
- **src/server.py** - FastMCP server with 6 tools and 2 resources
- **src/models.py** - Meeting and Attendee data models
- **src/storage.py** - JSON file-based storage layer
- **src/search.py** - Keyword-based search engine

### Configuration
- **requirements.txt** - Dependencies (mcp>=1.7.1)
- **pyproject.toml** - Project metadata and build configuration
- **.gitignore** - Excludes data/ and Python artifacts

### Sample Data
- **tests/fixtures/sample_meeting.txt** - Plain text meeting transcript
- **tests/fixtures/sample_meeting.json** - Structured meeting with metadata
- **data/meetings/** - Storage directory (currently has 2 test meetings)

### Documentation
- **README.md** - Comprehensive documentation
- **QUICKSTART.md** - This file

## Quick Test (Already Done)

✓ Dependencies installed in virtual environment
✓ Core modules import successfully
✓ Storage and search tested
✓ Sample meetings imported and searchable

## Next Steps

### 1. Configure Claude Desktop

Edit your Claude Desktop config file:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "meeting-notes": {
      "command": "python3",
      "args": [
        "/Users/devanshishah/Desktop/Trying/venv/bin/python",
        "/Users/devanshishah/Desktop/Trying/meeting-notes-mcp/src/server.py"
      ]
    }
  }
}
```

**Note:** The paths above use the virtual environment Python to ensure dependencies are available.

### 2. Restart Claude Desktop

After saving the config, completely quit and restart Claude Desktop.

### 3. Verify Connection

Look for:
- Hammer icon (🔨) in Claude Desktop indicating MCP tools are available
- "meeting-notes" in the list of connected MCP servers

### 4. Try It Out

In Claude Desktop, try these commands:

**List existing meetings:**
```
Show me all my meetings
```

**Search meetings:**
```
What was discussed about the CI/CD pipeline?
```

**Get full meeting details:**
```
Show me the full transcript of meeting f0c0f481-540b-4afe-8daf-4951dcc3d63b
```

**Import a new meeting:**
```
Import the meeting from /Users/devanshishah/Desktop/Trying/meeting-notes-mcp/tests/fixtures/sample_meeting.txt
```

**Add a new meeting directly:**
```
Add a new meeting titled "Budget Review" with the following transcript: [paste your transcript]
```

## Available Tools Summary

1. **import_meeting_from_file** - Import from .txt or .json
2. **add_meeting_transcript** - Add meeting directly
3. **answer_meeting_question** - Search with natural language
4. **list_all_meetings** - Show all meetings
5. **get_meeting_details** - Get full transcript
6. **delete_meeting** - Remove a meeting

## Resources

- `meeting://{meeting_id}` - Access individual meeting JSON
- `meetings://list` - Access meeting index JSON

## Testing with MCP Inspector

For debugging and testing tools individually:

```bash
cd /Users/devanshishah/Desktop/Trying/meeting-notes-mcp
source ../venv/bin/activate
npx @modelcontextprotocol/inspector python src/server.py
```

This opens a web UI where you can test each tool.

## Current Storage

You have 2 test meetings already stored:
- **Engineering Team Standup** (2026-04-05)
- **Product Launch Planning** (2026-04-01)

These are in `data/meetings/` and can be queried or deleted.

## Troubleshooting

### Tools not appearing in Claude Desktop
1. Check the config file path is correct
2. Verify the Python and script paths are absolute
3. Check Claude Desktop logs for errors
4. Ensure virtual environment has mcp installed

### Import errors
```bash
cd /Users/devanshishah/Desktop/Trying
source venv/bin/activate
python -c "import mcp; print('MCP OK')"
```

### Permission errors
Ensure the data/meetings directory is writable:
```bash
chmod -R u+w /Users/devanshishah/Desktop/Trying/meeting-notes-mcp/data
```

## Clean Up Test Data

To start fresh:
```bash
cd /Users/devanshishah/Desktop/Trying/meeting-notes-mcp
rm -rf data/meetings/*.json
python -c "from src.storage import MeetingStorage; MeetingStorage().list_meetings()"
```

## Development

### Run tests manually
```bash
source ../venv/bin/activate
python -m pytest tests/
```

### Format code
```bash
source ../venv/bin/activate
black src/ tests/
```

## What's Next?

This is a working demonstration server. To make it production-ready:

1. **Add semantic search** - Use embeddings instead of keywords
2. **Add speaker labels** - Parse transcripts with speaker attribution
3. **Auto-summarization** - Use LLM to generate summaries
4. **Database backend** - Migrate from JSON to SQLite for scale
5. **Real-time sync** - Integrate with actual meeting transcription APIs

## Support

- [MCP Documentation](https://modelcontextprotocol.io)
- [FastMCP Guide](https://gofastmcp.com)
- [Python SDK](https://github.com/modelcontextprotocol/python-sdk)

---

**Status:** ✅ Ready to use with Claude Desktop
**Last Updated:** 2026-04-06
