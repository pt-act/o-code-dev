export const TEMPLATES: Record<string, string> = {
  "product.md": `# Product Overview

<!-- Describe your product's purpose and goals -->

## Purpose
What problem does this project solve?

## Target Users
Who is this project for?

## Key Features
- Feature 1
- Feature 2

## Business Objectives
What are the success metrics?
`,

  "tech.md": `# Technical Stack

<!-- Define your project's technical foundation -->

## Frameworks & Libraries
- Framework: 
- UI Library: 
- Database: 

## Development Tools
- Package Manager: 
- Build Tool: 
- Testing: 

## Technical Constraints
- Minimum Node version: 
- Browser support: 
`,

  "structure.md": `# Project Structure

<!-- Document your project organization -->

## Directory Layout
\`\`\`
src/
  components/    # UI components
  lib/           # Shared utilities
  routes/        # Page routes
\`\`\`

## Naming Conventions
- Components: PascalCase
- Files: kebab-case
- Variables: camelCase

## Import Patterns
- Use relative imports for local modules
- Use aliases for common paths
`,
}
