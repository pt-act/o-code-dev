import { promises as fs } from "fs"
import path from "path"

type UsesRef = {
  file: string
  lineNumber: number
  line: string
  owner: string
  repo: string
  ref: string
}

/**
 * Check that all GitHub Actions in .github/workflows are pinned to a full commit SHA.
 *
 * Fails if it finds any line like:
 *   uses: owner/repo@v3
 *   uses: owner/repo@latest
 *
 * Allowed:
 *   - Local actions: uses: ./.github/actions/...
 *   - Lines using expressions: uses: ${{ ... }}
 *   - Refs that are 40-character hex SHAs.
 */
async function main() {
  const workflowsDir = path.join(".github", "workflows")
  let entries: string[]
  try {
    entries = await fs.readdir(workflowsDir)
  } catch (err) {
    console.error(`Unable to read ${workflowsDir}:`, err)
    process.exit(1)
  }

  const workflowFiles = entries.filter((f) => f.endsWith(".yml") || f.endsWith(".yaml"))
  const violations: UsesRef[] = []

  for (const file of workflowFiles) {
    const fullPath = path.join(workflowsDir, file)
    const content = await fs.readFile(fullPath, "utf8")
    const lines = content.split("\n")

    lines.forEach((line, index) => {
      const parsed = parseUses(line)
      if (!parsed) return
      const { owner, repo, ref } = parsed

      // If ref is already a full SHA, it's fine.
      if (/^[0-9a-f]{40}$/.test(ref)) return

      violations.push({
        file: fullPath,
        lineNumber: index + 1,
        line,
        owner,
        repo,
        ref,
      })
    })
  }

  if (violations.length > 0) {
    console.error("Found GitHub Actions not pinned to a commit SHA:")
    for (const v of violations) {
      console.error(
        `  ${v.file}:${v.lineNumber}: uses: ${v.owner}/${v.repo}@${v.ref} (line: ${v.line.trim()})`,
      )
    }
    console.error("\nRun script/pin-actions.ts to pin actions automatically, then commit the changes.")
    process.exit(1)
  }

  console.log("All GitHub Actions are pinned to commit SHAs.")
}

function parseUses(line: string): { owner: string; repo: string; ref: string } | null {
  const trimmed = line.trim()
  if (!trimmed.startsWith("uses:")) return null

  // Skip expressions and local actions
  if (trimmed.includes("${{") || trimmed.includes("./")) return null

  // Match: uses: owner/repo@ref
  const match = trimmed.match(/^uses:\s*([a-zA-Z0-9_.-]+)\/([a-zA-Z0-9_.-]+)@([^\s#]+)\s*(#.*)?$/)
  if (!match) return null

  const [, owner, repo, ref] = match
  return { owner, repo, ref }
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})