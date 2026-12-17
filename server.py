import json
from datetime import datetime
from pathlib import Path
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("notes")

NOTES_FILE = Path(__file__).parent / "data" / "notes.json"


def load_notes() -> list[dict]:
    if not NOTES_FILE.exists():
        return []
    return json.loads(NOTES_FILE.read_text(encoding="utf-8"))


def save_notes(notes: list[dict]) -> None:
    NOTES_FILE.parent.mkdir(exist_ok=True)
    NOTES_FILE.write_text(json.dumps(notes, indent=2), encoding="utf-8")


@mcp.tool()
def add_note(title: str, content: str) -> str:
    """Create a new note with a title and content."""
    notes = load_notes()
    note_id = max((n["id"] for n in notes), default=0) + 1
    notes.append({
        "id": note_id,
        "title": title,
        "content": content,
        "created": datetime.now().isoformat(timespec="seconds"),
    })
    save_notes(notes)
    return f"Note {note_id} created."


@mcp.tool()
def list_notes() -> str:
    """List all notes (id, title, created date)."""
    notes = load_notes()
    if not notes:
        return "No notes yet."
    return "\n".join(f"[{n['id']}] {n['title']} ({n['created']})" for n in notes)


@mcp.tool()
def read_note(note_id: int) -> str:
    """Read the full content of a note by its id."""
    for n in load_notes():
        if n["id"] == note_id:
            return f"{n['title']}\n\n{n['content']}"
    return f"No note with id {note_id}."


@mcp.tool()
def search_notes(query: str) -> str:
    """Search notes by keyword in title or content."""
    q = query.lower()
    hits = [n for n in load_notes()
            if q in n["title"].lower() or q in n["content"].lower()]
    if not hits:
        return "No matching notes."
    return "\n".join(f"[{n['id']}] {n['title']}" for n in hits)


@mcp.tool()
def delete_note(note_id: int) -> str:
    """Delete a note by its id."""
    notes = load_notes()
    remaining = [n for n in notes if n["id"] != note_id]
    if len(remaining) == len(notes):
        return f"No note with id {note_id}."
    save_notes(remaining)
    return f"Note {note_id} deleted."


if __name__ == "__main__":
    mcp.run()