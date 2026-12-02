"""MCP tools for saving and reading study progress."""
from mcp.server.fastmcp import FastMCP
from std_db import get_quiz_results, save_quiz_result

mcp = FastMCP("Study Assistant")


@mcp.tool()
def record_quiz_result(topic: str, score: int, total_questions: int, topics_to_review: str = "") -> str:
    """Save a student's quiz score and topics to review."""
    save_quiz_result(topic, score, total_questions, topics_to_review)
    return "Quiz result saved."


@mcp.tool()
def recent_quiz_results(limit: int = 10) -> str:
    """Return recent saved quiz results."""
    rows = get_quiz_results(limit)
    if not rows:
        return "No quiz results have been saved yet."
    return "\n".join(
        f"{topic}: {score}/{total}; review: {review or 'none'}; {created}"
        for topic, score, total, review, created in rows
    )


if __name__ == "__main__":
    mcp.run()
