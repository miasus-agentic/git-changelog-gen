"""git-changelog-gen: Generate beautiful changelogs from git history."""

__version__ = "0.1.0"

from .generator import ChangelogGenerator
from .parser import CommitParser

__all__ = ["ChangelogGenerator", "CommitParser"]
