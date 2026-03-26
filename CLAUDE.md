# Planventure — Travel Planning REST API

## Overview

Planventure is a travel planning application that lets users
create trips, add destinations, manage itineraries, and share
plans with friends. It has a Flask backend REST API and a React frontend.

## Tech Stack

- Backend: Python 3.11, Flask, SQLAlchemy, Flask-JWT-Extended
- Frontend: React 18, Tailwind CSS
- Database: SQLite (development), PostgreSQL (production)
- Authentication: JWT tokens
- Testing: pytest (backend), Jest (frontend)
- Package Manager: pip (backend), npm (frontend)

## Project Structure

- /backend — Flask REST API (all server-side code)
- /frontend — React single-page application
- /tests — All automated tests (unit + integration)
- /docs — Project documentation
- /scripts — Setup and utility scripts
- /data — Database migrations and sample data
- /.claude — Claude Code configuration
- /.github — CI/CD pipeline configuration

## Key Commands

- Start backend: cd backend && flask run --debug
- Start frontend: cd frontend && npm start
- Run all tests: pytest -v
- Run linter: flake8 backend/
- Run single test: pytest tests/unit/test_file.py -v
- Install backend: pip install -r requirements.txt
- Install frontend: cd frontend && npm install

## Coding Standards

- Python: snake_case for functions/variables, PascalCase for classes
- JavaScript: camelCase for functions/variables, PascalCase for components
- Every API route MUST have input validation
- Every new feature MUST include at least one test
- Functions should be no longer than 30 lines
- Always add docstrings to Python functions
- Always add JSDoc comments to JavaScript functions

## API Conventions

- All endpoints prefixed with /api/v1/
- Response format: {"data": ..., "error": null, "message": "success"}
- Use proper HTTP status codes (200, 201, 400, 401, 404, 500)
- Protected routes use @jwt_required() decorator
- Pagination: ?page=1&per_page=20

## Git Workflow

- Main branch: main (always deployable)
- Feature branches: feature/<feature-name>
- Bug fix branches: fix/<bug-description>
- Commit messages: Use conventional commits (feat:, fix:, docs:, test:)
- Never commit directly to main — always use Pull Requests

## Rules — DO NOT

- NEVER modify .env files
- NEVER commit secrets, API keys, or passwords
- NEVER delete migration files
- NEVER skip writing tests for new features
