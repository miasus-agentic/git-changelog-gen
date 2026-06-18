# git-changelog-gen

A Python CLI tool that parses git commit history and generates beautiful changelogs in Markdown format.

## Features

- Parses conventional commits (`feat:`, `fix:`, `docs:`, `chore:`, etc.)
- Groups changes by type with emoji indicators
- Generates clean Markdown output
- Supports date range filtering
- Customizable output format
- Works with any git repository

## Installation

```bash
pip install git-changelog-gen
```

Or install from source:

```bash
git clone https://github.com/miasus-agentic/git-changelog-gen.git
cd git-changelog-gen
pip install -e .
```

## Usage

Generate a changelog for the current repository:

```bash
git-changelog-gen
```

Specify a custom output file:

```bash
git-changelog-gen -o CHANGELOG.md
```

Generate changelog for a specific date range:

```bash
git-changelog-gen --since 2024-01-01 --until 2024-12-31
```

Generate changelog between two tags:

```bash
git-changelog-gen --from v1.0.0 --to v2.0.0
```

## Output Format

The generated changelog follows this structure:

```markdown
# Changelog

## [Unreleased] - 2024-03-15

### 🚀 Features
- Add user authentication system
- Implement dark mode toggle

### 🐛 Bug Fixes
- Fix login redirect loop
- Resolve memory leak in dashboard

### 📚 Documentation
- Update API documentation
- Add contributing guidelines

### 🔧 Maintenance
- Upgrade dependencies
- Refactor database queries
```

## Commit Convention

This tool works best with [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `chore:` - Maintenance tasks
- `refactor:` - Code refactoring
- `test:` - Test additions/changes
- `ci:` - CI/CD changes
- `perf:` - Performance improvements

## API Usage

```python
from git_changelog_gen import ChangelogGenerator

generator = ChangelogGenerator(repo_path=".")
changelog = generator.generate()
print(changelog)
```

## License

MIT License - see [LICENSE](LICENSE) for details.
