"""Generate changelogs from git repository history."""

import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Optional

from .parser import Commit, CommitParser, TYPE_EMOJIS


class ChangelogGenerator:
    """Generate Markdown changelogs from git history."""

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()
        self.parser = CommitParser()

    def _run_git(self, *args: str) -> str:
        """Run a git command and return output."""
        cmd = ["git", "-C", str(self.repo_path)] + list(args)
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def _get_commits(
        self,
        since: Optional[str] = None,
        until: Optional[str] = None,
        from_ref: Optional[str] = None,
        to_ref: Optional[str] = None,
    ) -> list[Commit]:
        """Get commits from git log."""
        fmt = "%H|%an|%aI|%s"

        args = ["log", f"--pretty=format:{fmt}"]

        if from_ref and to_ref:
            args.append(f"{from_ref}..{to_ref}")
        elif from_ref:
            args.append(f"{from_ref}..HEAD")

        if since:
            args.extend(["--since", since])
        if until:
            args.extend(["--until", until])

        try:
            output = self._run_git(*args)
        except subprocess.CalledProcessError:
            return []

        if not output:
            return []

        lines = output.split("\n")
        return self.parser.parse_multiple(lines)

    def _group_by_type(self, commits: list[Commit]) -> dict[str, list[Commit]]:
        """Group commits by their type."""
        groups = defaultdict(list)
        for commit in commits:
            key = commit.type or "other"
            groups[key].append(commit)
        return dict(groups)

    def _group_by_date(self, commits: list[Commit]) -> dict[str, list[Commit]]:
        """Group commits by date."""
        groups = defaultdict(list)
        for commit in commits:
            groups[commit.formatted_date].append(commit)
        return dict(groups)

    def generate(
        self,
        since: Optional[str] = None,
        until: Optional[str] = None,
        from_ref: Optional[str] = None,
        to_ref: Optional[str] = None,
        title: str = "Changelog",
        group_by: str = "type",
    ) -> str:
        """Generate a Markdown changelog.

        Args:
            since: Start date (YYYY-MM-DD)
            until: End date (YYYY-MM-DD)
            from_ref: Starting git ref (tag/branch/commit)
            to_ref: Ending git ref (tag/branch/commit)
            title: Changelog title
            group_by: Group commits by 'type' or 'date'

        Returns:
            Markdown formatted changelog string
        """
        commits = self._get_commits(since, until, from_ref, to_ref)

        if not commits:
            return f"# {title}\n\nNo commits found for the specified range.\n"

        lines = [f"# {title}", ""]

        # Determine section header
        if from_ref and to_ref:
            section = f"[{from_ref}..{to_ref}]"
        elif from_ref:
            section = "[Unreleased]"
        else:
            latest_date = max(c.date for c in commits)
            section = f"[Unreleased] - {latest_date.strftime('%Y-%m-%d')}"

        lines.append(f"## {section}")
        lines.append("")

        if group_by == "date":
            lines.extend(self._render_by_date(commits))
        else:
            lines.extend(self._render_by_type(commits))

        # Summary
        lines.append("---")
        lines.append("")
        lines.append(
            f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} "
            f"with git-changelog-gen*"
        )
        lines.append("")

        return "\n".join(lines)

    def _render_by_type(self, commits: list[Commit]) -> list[str]:
        """Render commits grouped by type."""
        lines = []
        groups = self._group_by_type(commits)
        sorted_types = self.parser.sort_types(list(groups.keys()))

        for commit_type in sorted_types:
            emoji = TYPE_EMOJIS.get(commit_type, "📝")
            label = self.parser.get_label(commit_type)
            type_commits = groups[commit_type]

            lines.append(f"### {emoji} {label}")
            lines.append("")

            for commit in type_commits:
                scope_prefix = f"**{commit.scope}**: " if commit.scope else ""
                breaking_prefix = "⚠️ " if commit.breaking else ""
                lines.append(
                    f"- {breaking_prefix}{scope_prefix}{commit.description} "
                    f"([{commit.short_hash}])"
                )

            lines.append("")

        # Uncategorized commits
        other_commits = [
            c for c in commits if c.type is None or c.type == "other"
        ]
        if other_commits:
            lines.append("### 📝 Other Changes")
            lines.append("")
            for commit in other_commits:
                lines.append(
                    f"- {commit.description} ([{commit.short_hash}])"
                )
            lines.append("")

        return lines

    def _render_by_date(self, commits: list[Commit]) -> list[str]:
        """Render commits grouped by date."""
        lines = []
        groups = self._group_by_date(commits)

        for date_str in sorted(groups.keys(), reverse=True):
            date_commits = groups[date_str]
            lines.append(f"### 📅 {date_str}")
            lines.append("")

            for commit in date_commits:
                emoji = TYPE_EMOJIS.get(commit.type, "📝")
                scope_prefix = f"**{commit.scope}**: " if commit.scope else ""
                lines.append(
                    f"- {emoji} {scope_prefix}{commit.description} "
                    f"([{commit.short_hash}] - {commit.author})"
                )

            lines.append("")

        return lines

    def generate_stats(self) -> dict:
        """Generate statistics about the repository."""
        try:
            total = self._run_git("rev-list", "--count", "HEAD")
            authors = self._run_git("shortlog", "-sn", "--no-merges", "HEAD")
            first_commit = self._run_git(
                "log", "--reverse", "--pretty=format:%aI", "--max-count=1"
            )
        except subprocess.CalledProcessError:
            return {"error": "Not a git repository"}

        author_list = []
        for line in authors.split("\n"):
            line = line.strip()
            if line:
                parts = line.split("\t", 1)
                if len(parts) == 2:
                    author_list.append({
                        "commits": int(parts[0].strip()),
                        "name": parts[1].strip(),
                    })

        return {
            "total_commits": int(total),
            "authors": author_list[:10],
            "first_commit": first_commit,
        }
