# Contributing to Podcast Picks Automation

Thank you for your interest in contributing to this project!

## Development Setup

1. Follow the setup instructions in `docs/SETUP_GUIDE.md`
2. Make sure all tests pass before submitting changes
3. Follow the coding standards described below

## Coding Standards

### Python (Backend & Scripts)

- Follow PEP 8 style guide
- Use type hints where applicable
- Document functions with docstrings
- Keep functions focused and small

### JavaScript/Svelte (Frontend)

- Use consistent indentation (tabs or 2 spaces)
- Follow component naming conventions
- Keep components focused on single responsibility
- Use meaningful variable names

## Project Structure

```
backend/     - FastAPI application for image rendering
frontend/    - SvelteKit application for UI
scripts/     - Data synchronization scripts
assets/      - Static assets and templates
docs/        - Documentation
```

## Making Changes

1. Create a feature branch from `main`
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes
   - Write clean, documented code
   - Add tests if applicable
   - Update documentation if needed

3. Test your changes
   ```bash
   # Backend
   cd backend
   pytest
   
   # Frontend
   cd frontend
   npm test
   ```

4. Commit your changes
   ```bash
   git add .
   git commit -m "feat: your feature description"
   ```

5. Push to your branch
   ```bash
   git push origin feature/your-feature-name
   ```

6. Create a Pull Request
   - Describe your changes
   - Link related issues
   - Request review from maintainers

## Commit Message Format

Use conventional commits format:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

Example:
```
feat: add support for MLB game rendering
fix: resolve date formatting issue in picks page
docs: update setup guide with new API requirements
```

## Adding New Sports

To add support for a new sport:

1. Create sync script in `scripts/sync_<sport>.py`
2. Add sport entry in database
3. Create image templates in `assets/templates/`
4. Update frontend filters and UI
5. Update documentation

## Testing

### Backend Tests

```bash
cd backend
source venv/bin/activate
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Manual Testing

1. Start both backend and frontend
2. Test complete workflow:
   - Select games
   - Create episode
   - Add picks
   - Generate images
   - View stats

## Documentation

When adding new features:

1. Update relevant README files
2. Update `docs/SETUP_GUIDE.md` if configuration changes
3. Add inline code comments for complex logic
4. Update API documentation if endpoints change

## Code Review Process

1. All changes require review before merging
2. Address review comments promptly
3. Keep PRs focused and reasonably sized
4. Ensure CI checks pass

## Questions?

If you have questions about contributing:
1. Check existing documentation
2. Search for similar issues/PRs
3. Ask in team channels
4. Create a discussion issue

## License

By contributing, you agree that your contributions will be licensed under the project's license.

---

Thank you for contributing! 🎉
