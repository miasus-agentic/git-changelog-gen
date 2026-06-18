"""Parse git commits into structured data."""

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Commit:
    """Represents a parsed git commit."""

    hash: str
    author: str
    date: datetime
    message: str
    type: Optional[str] = None
    scope: Optional[str] = None
    description: str = ""
    body: str = ""
    breaking: bool = False

    @property
    def short_hash(self) -> str:
        return self.hash[:7]

    @property
    def formatted_date(self) -> str:
        return self.date.strftime("%Y-%m-%d")


# Conventional commit pattern: type(scope)!: description
COMMIT_PATTERN = re.compile(
    r"^(?P<type>[a-z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r":\s*"
    r"(?P<description>.+)$"
)

# Commit type to emoji mapping
TYPE_EMOJIS = {
    "feat": "🚀",
    "fix": "🐛",
    "docs": "📚",
    "chore": "🔧",
    "refactor": "♻️",
    "test": "🧪",
    "ci": "⚙️",
    "perf": "⚡",
    "style": "💄",
    "build": "📦",
    "revert": "⏪",
}

# Human-readable type labels
TYPE_LABELS = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "docs": "Documentation",
    "chore": "Maintenance",
    "refactor": "Refactoring",
    "test": "Tests",
    "ci": "CI/CD",
    "perf": "Performance",
    "style": "Styling",
    "build": "Build",
    "revert": "Reverts",
}

# Type display order
TYPE_ORDER = [
    "feat",
    "fix",
    "perf",
    "refactor",
    "docs",
    "test",
    "ci",
    "build",
    "style",
    "chore",
    "revert",
]


class CommitParser:
    """Parse raw git log output into Commit objects."""

    def parse_line(self, line: str) -> Optional[Commit]:
        """Parse a single git log line in format: hash|author|date|message."""
        parts = line.strip().split("|", 3)
        if len(parts) < 4:
            return None

        hash_str, author, date_str, message = parts

        try:
            date = datetime.fromisoformat(date_str.strip())
        except ValueError:
            try:
                date = datetime.strptime(date_str.strip(), "%Y-%m-%d %H:%M:%S %z")
            except ValueError:
                return None

        commit = Commit(
            hash=hash_str.strip(),
            author=author.strip(),
            date=date,
            message=message.strip(),
        )

        self._parse_conventional(commit)
        return commit

    def _parse_conventional(self, commit: Commit) -> None:
        """Extract type, scope, and description from conventional commit format."""
        match = COMMIT_PATTERN.match(commit.message)
        if match:
            commit.type = match.group("type")
            commit.scope = match.group("scope")
            commit.breaking = bool(match.group("breaking"))
            commit.description = match.group("description")
        else:
            commit.description = commit.message

    def parse_multiple(self, lines: list[str]) -> list[Commit]:
        """Parse multiple git log lines."""
        commits = []
        for line in lines:
            line = line.strip()
            if line:
                commit = self.parse_line(line)
                if commit:
                    commits.append(commit)
        return commits

    def get_emoji(self, commit_type: str) -> str:
        """Get emoji for a commit type."""
        return TYPE_EMOJIS.get(commit_type, "📝")

    def get_label(self, commit_type: str) -> str:
        """Get human-readable label for a commit type."""
        return TYPE_LABELS.get(commit_type, commit_type.title())

    def sort_types(self, types: list[str]) -> list[str]:
        """Sort commit types in conventional order."""
        order = {t: i for i, t in enumerate(TYPE_ORDER)}
        return sorted(types, key=lambda t: order.get(t, 999))
