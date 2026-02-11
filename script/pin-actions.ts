import { promises as fs } from "fs"
import path from "path"

type UsesRef = {
  line: string
  owner: string
  repo: string
  ref: string
}

/**
 * Pin GitHub Actions in .github/workflows to specific commit SHAs.
 *
 * - Scans .github/workflows/*.yml for "uses: owner/repo@ref".
 * - Resolves tags/refs to SHAs via GitHub REST API.
 * - Rewrites "uses: owner/repo@ref" to "uses: owner/repo@sha # ref".
 *
 * Requirements:
 * - GITHUB_TOKEN must be set with at least public-repo scope for public actions.
 *
 * This script is intentionally conservative:
 * - It skips local actions (./.github/actions/...) and composite "uses" with expressions.
 * - It only touches lines where the ref is a simple literal (no ${{ }}).
 */
async function main() {
  const token = process.env.GITHUB_TOKEN
  if (!token) {
    console.error("GITHUB_TOKEN is required to pin actions.")
    process.exit(1)
  }

  const workflowsDir = path.join(".github", "workflows")
  const entries = await fs.readdir(workflowsDir)
  const workflowFiles = entries.filter((f) => f.endsWith(".yml") || f.endsWith(".yaml"))

  const cache = new Map<string, string>() // key: owner/repo@ref, value: sha

  for (const file of workflowFiles) {
    const fullPath = path.join(workflowsDir, file)
    const original = await fs.readFile(fullPath, "utf8")
    const lines = original.split("\n")
    let changed = false

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i]
      const uses = parseUses(line)
      if (!uses) continue

      const { owner, repo, ref } = uses
      const key = `${owner}/${repo}@${ref}`

      try {
        const sha = await resolveRefToSha({ owner, repo, ref, token, cache })
        if (!sha) continue

        // Avoid pinning if the line already uses a SHA
        if (/^[0-9a-f]{40}$/.test(ref)) continue

        const indentation = line.match(/^\s*/)![0]
        const comment = `# ${ref}`
        const newLine = `${indentation}uses: ${owner}/${repo}@${sha} ${comment}`

        if (newLine !== line) {
          lines[i] = newLine
          changed = true
        }
      } catch (err: any) {
        console.warn(`Warning: failed to resolve ${key}: ${err?.message ?? String(err)}`)
      }
    }

    if (changed) {
      const updated = lines.join("\n")
      await fs.writeFile(fullPath, updated, "utf8")
      console.log(`Updated: ${fullPath}`)
    } else {
      console.log(`No changes: ${fullPath}`)
    }
  }
}

/**
 * Parse a "uses: owner/repo@ref" line.
 */
function parseUses(line: string): UsesRef | null {
  const trimmed = line.trim()
  if (!trimmed.startsWith("uses:")) return null

  // Skip expressions and local actions
  if (trimmed.includes("${{") || trimmed.includes("./")) return null

  // Match: uses: owner/repo@ref
  const match = trimmed.match(/^uses:\s*([a-zA-Z0-9_.-]+)\/([a-zA-Z0-9_.-]+)@([^\s#]+)\s*(#.*)?$/)
  if (!match) return null

  const [, owner, repo, ref] = match
  return {
    line,
    owner,
    repo,
    ref,
  }
}

async function resolveRefToSha(params: {
  owner: string
  repo: string
  ref: string
  token: string
  cache: Map<string, string>
}): Promise<string | null> {
  const { owner, repo, ref, token, cache } = params
  const key = `${owner}/${repo}@${ref}`
  if (cache.has(key)) return cache.get(key) || null

  const headers = {
    Authorization: `Bearer ${token}`,
    "User-Agent": "opencode-pin-actions-script",
    Accept: "application/vnd.github+json",
  }

  // Heuristic: try tag, then branch.
  const candidates = [
    `https://api.github.com/repos/${owner}/${repo}/git/ref/tags/${encodeURIComponent(ref)}`,
    `https://api.github.com/repos/${owner}/${repo}/git/ref/heads/${encodeURIComponent(ref)}`,
  ]

  for (const url of candidates) {
    const res = await fetch(url, { headers })
    if (res.status === 404) continue
    if (!res.ok) {
      const body = await safeText(res)
      throw new Error(`Failed to resolve ${key} via ${url}: ${res.status} ${res.statusText} ${body}`)
    }

    const data: any = await res.json()
    // Tag or branch ref may have object.sha or directly sha
    const sha =
      (data.object && typeof data.object.sha === "string" && data.object.sha) ||
      (typeof data.sha === "string" && data.sha) ||
      null

    if (sha && /^[0-9a-f]{40}$/.test(sha)) {
      cache.set(key, sha)
      return sha
    }
  }

  cache.set(key, "")
  return null
}

async function safeText(res: Response): Promise<string> {
  try {
    return await res.text()
  } catch {
    return ""
  }
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})