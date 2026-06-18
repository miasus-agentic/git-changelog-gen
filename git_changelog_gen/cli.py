"""Command-line interface for git-changelog-gen."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .generator import ChangelogGenerator


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="git-changelog-gen",
        description="Generate beautiful changelogs from git commit history.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  git-changelog-gen                           Generate changelog for current repo
  git-changelog-gen -o CHANGELOG.md           Save to file
  git-changelog-gen --since 2024-01-01        Since specific date
  git-changelog-gen --from v1.0.0 --to v2.0.0  Between tags
  git-changelog-gen --group-by date           Group by date instead of type
  git-changelog-gen --stats                   Show repository statistics
        """,
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output file path (default: stdout)",
    )

    parser.add_argument(
        "-r", "--repo",
        type=str,
        default=".",
        help="Path to git repository (default: current directory)",
    )

    parser.add_argument(
        "--since",
        type=str,
        help="Start date in YYYY-MM-DD format",
    )

    parser.add_argument(
        "--until",
        type=str,
        help="End date in YYYY-MM-DD format",
    )

    parser.add_argument(
        "--from",
        dest="from_ref",
        type=str,
        help="Starting git ref (tag, branch, or commit)",
    )

    parser.add_argument(
        "--to",
        dest="to_ref",
        type=str,
        help="Ending git ref (tag, branch, or commit)",
    )

    parser.add_argument(
        "--title",
        type=str,
        default="Changelog",
        help="Changelog title (default: 'Changelog')",
    )

    parser.add_argument(
        "--group-by",
        choices=["type", "date"],
        default="type",
        help="Group commits by type or date (default: type)",
    )

    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show repository statistics instead of changelog",
    )

    return parser


def format_stats(stats: dict) -> str:
    """Format statistics as a readable string."""
    if "error" in stats:
        return f"Error: {stats['error']}"

    lines = [
        "# Repository Statistics",
        "",
        f"Total commits: {stats['total_commits']}",
        f"First commit: {stats['first_commit']}",
        "",
        "## Top Contributors",
        "",
    ]

    for author in stats.get("authors", []):
        lines.append(f"- {author['name']}: {author['commits']} commits")

    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_path = Path(args.repo).resolve()
    if not (repo_path / ".git").exists():
        print(f"Error: '{repo_path}' is not a git repository", file=sys.stderr)
        return 1

    generator = ChangelogGenerator(repo_path=str(repo_path))

    if args.stats:
        stats = generator.generate_stats()
        output = format_stats(stats)
    else:
        output = generator.generate(
            since=args.since,
            until=args.until,
            from_ref=args.from_ref,
            to_ref=args.to_ref,
            title=args.title,
            group_by=args.group_by,
        )

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(output)
        print(f"Changelog written to {output_path}")
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
