# CONTEXT.md — Project Context for AI Coding Agents

Agents read this file before they touch your code. Replace every [bracketed]
line with real details; `aiskills doctor` warns while placeholders remain.

## Project Overview

**Name:** [Your project name]

**Purpose:** [One paragraph: what the project does and who uses it]

**Status:** [e.g., prototype, beta, in production since 2025]

## Architecture

**Type:** [e.g., Next.js web app + FastAPI backend + PostgreSQL]

**Entry points:** [main files or services an agent should read first]

**Key directories:** [what lives where]

## Conventions

- Language and style: [e.g., TypeScript strict, Ruff, 100-char lines]
- Tests: [framework, where tests live, how to run them]
- Branching and commits: [e.g., feature branches, Conventional Commits]

## Constraints

- [Things an agent must never change without asking, e.g. billing code, migrations]
- [Performance, cost, or compliance limits]

## Security Requirements

- Never commit secrets or `.env` files.
- [Auth model, data that must never be logged, approval rules]

## Deployment

- [How the project is built, deployed and rolled back]
