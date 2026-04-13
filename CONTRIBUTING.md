# Contributing to QA Security Platform

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

Be respectful and constructive in all interactions. We value:
- Inclusivity and respect
- Constructive feedback
- Collaborative problem-solving

## Getting Started

### 1. Fork & Clone

```bash
git clone https://github.com/YOUR_USERNAME/qa-security-platform.git
cd qa-security-platform
git remote add upstream https://github.com/ORIGINAL_OWNER/qa-security-platform.git
```

### 2. Create Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bug fixes:
git checkout -b fix/your-bug-fix
```

### 3. Set Up Development Environment

```bash
make install
make setup
make start
```

## Development Guidelines

### Code Style

We use automated tools to maintain code style:

**Python (Backend):**
- Use Ruff for linting: `make lint`
- Use Black for formatting: `make format`
- Target 100 character line length
- Write docstrings in Google style

**TypeScript/React (Frontend):**
- Use ESLint and Prettier
- Maintain consistent naming conventions
- Write clear component names and prop types

### Commit Messages

Use conventional commit format:

```
feat: Add new feature
fix: Fix bug
docs: Update documentation
style: Fix code style
refactor: Refactor code
test: Add tests
chore: Update dependencies
```

Example:
```bash
git commit -m "feat(scans): add ability to pause running scans"
git commit -m "fix(auth): resolve JWT token expiration issue"
```

### Branch Naming

- Feature: `feature/description`
- Bug fix: `fix/description`
- Documentation: `docs/description`
- Chore: `chore/description`

Example:
```bash
git checkout -b feature/zap-advanced-settings
git checkout -b fix/database-connection-pool
```

## Testing

### Backend Tests

```bash
# Run all tests
make test

# Run specific test file
cd backend && pytest tests/test_auth.py -v

# Run with coverage
cd backend && pytest --cov=app tests/
```

### Frontend Tests

```bash
# Run Next.js tests
npm run test

# Run with coverage
npm run test:coverage
```

### Pre-commit Checks

Before committing, run:

```bash
make lint
make test
```

## Pull Request Process

### 1. Sync with Main

```bash
git fetch upstream
git rebase upstream/main
```

### 2. Push Your Branch

```bash
git push origin feature/your-feature-name
```

### 3. Create Pull Request

- Go to GitHub and create a PR
- Fill in the PR template completely
- Link related issues: "Fixes #123"
- Add description of changes
- Add screenshots for UI changes

### 4. PR Checklist

Before requesting review, ensure:

- [ ] Code follows style guidelines
- [ ] All tests pass (`make test`)
- [ ] New features have tests
- [ ] Documentation is updated
- [ ] No console errors or warnings
- [ ] Commit messages are clear
- [ ] No merge conflicts

### 5. Address Review Comments

- Respond to all comments
- Make requested changes
- Push updates (don't force push)
- Re-request review when ready

## Areas to Contribute

### High Priority

- [ ] Improve ZAP integration
  - Better vulnerability classification
  - Custom scan profiles
  - Integration with ORM patterns

- [ ] Enhance Locust integration
  - Custom load test scenarios
  - Better metrics visualization
  - Performance optimization

- [ ] Frontend improvements
  - Better report visualization
  - Real-time scan progress
  - Export capabilities (PDF, CSV)

### Medium Priority

- [ ] Database
  - Query optimization
  - Index improvements
  - Migration tools

- [ ] Security
  - Penetration testing
  - Vulnerability scanning
  - Security audit logging

### Documentation

- [ ] API documentation
- [ ] User guides
- [ ] Deployment guides
- [ ] Architecture diagrams

## Feature Development

### Before Starting

1. Open an issue describing your feature
2. Get feedback from maintainers
3. Discuss design approach
4. Get approval to start work

### Implementation

1. Create feature branch
2. Write tests first (TDD)
3. Implement feature
4. Add documentation
5. Create PR with screenshots/demos

### After Merging

1. Celebrate! 🎉
2. Update release notes
3. Announce to community

## Bug Reporting

### Issue Template

```markdown
**Describe the bug**
Clear description of what's broken

**Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. Error occurs

**Expected behavior**
What should happen

**Actual behavior**
What actually happens

**Environment**
- OS: [e.g. macOS 13.1]
- Browser: [e.g. Chrome 120]
- Backend: [e.g. Python 3.11]

**Screenshots**
[If applicable]

**Logs**
[Paste relevant logs]
```

## Review Process

### What Maintainers Look For

- Code quality and style
- Test coverage
- Documentation completeness
- Security implications
- Performance impact
- Backward compatibility

### Timeline

- Small PRs (<100 lines): 24-48 hours
- Medium PRs (100-500 lines): 48-72 hours
- Large PRs (500+ lines): Split into smaller PRs

## Release Process

We follow semantic versioning: `MAJOR.MINOR.PATCH`

- `MAJOR`: Incompatible API changes
- `MINOR`: New features (backward compatible)
- `PATCH`: Bug fixes

## Documentation

### Types of Documentation

1. **Code Comments**: Explain *why*, not *what*
2. **Docstrings**: Google style for functions
3. **README**: Overview and quick start
4. **Architecture**: Design decisions
5. **API Docs**: Auto-generated from OpenAPI

### Writing Standards

- Clear and concise
- Use examples
- Include expected output
- Add diagrams where helpful
- Update when code changes

## Security

### Reporting Vulnerabilities

DO NOT open a public issue for security vulnerabilities.

Email: security@qaplatform.dev

Include:
- Description of vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Performance

### Benchmarking

For performance-sensitive changes:

```bash
# Backend
cd backend && python3 -m cProfile main.py

# Frontend
npm run build
npm run analyze
```

### Guidelines

- Don't optimize prematurely
- Measure before and after
- Document trade-offs
- Consider mobile performance

## Questions?

- Check existing documentation
- Search closed issues
- Ask in discussions
- Email: dev@qaplatform.dev

## Recognition

Contributors are recognized in:
- CONTRIBUTORS.md
- Release notes
- GitHub contributors page

Thank you for contributing! 🚀
