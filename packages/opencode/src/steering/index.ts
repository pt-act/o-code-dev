import z from "zod"
import path from "path"
import fs from "fs/promises"
import { Log } from "../util/log"
import { Global } from "../global"
import { Instance } from "../project/instance"
import { Filesystem } from "../util/filesystem"
import { TEMPLATES } from "./templates"

export namespace Steering {
  const log = Log.create({ service: "steering" })

  // Maximum file size (1MB)
  const MAX_FILE_SIZE = 1024 * 1024

  // File reference pattern: #[[file:path/to/file.ext]]
  const FILE_REFERENCE_PATTERN = /#\[\[file:([^\]]+)\]\]/g

  // Scopes for steering files
  export type Scope = "global" | "workspace"

  // Steering file info
  export const FileInfo = z.object({
    id: z.string(),
    name: z.string(),
    path: z.string(),
    scope: z.enum(["global", "workspace"]),
    isFoundational: z.boolean(),
    size: z.number(),
  })
  export type FileInfo = z.infer<typeof FileInfo>

  // File reference info
  export const FileReference = z.object({
    path: z.string(),
    resolved: z.boolean(),
    content: z.string().optional(),
    error: z.string().optional(),
  })
  export type FileReference = z.infer<typeof FileReference>

  // Loaded steering file with content
  export const LoadedFile = FileInfo.extend({
    content: z.string(),
    references: z.array(FileReference),
  })
  export type LoadedFile = z.infer<typeof LoadedFile>

  // Validation result
  export const ValidationResult = z.object({
    valid: z.boolean(),
    errors: z.array(
      z.object({
        file: z.string(),
        message: z.string(),
        line: z.number().optional(),
      })
    ),
    warnings: z.array(
      z.object({
        file: z.string(),
        message: z.string(),
      })
    ),
  })
  export type ValidationResult = z.infer<typeof ValidationResult>

  // Foundational file names
  const FOUNDATIONAL_FILES = new Set(["product.md", "tech.md", "structure.md"])

  // Directory paths
  export function globalDir(): string {
    return path.join(Global.Path.config, "steering")
  }

  export function workspaceDir(): string {
    return path.join(Instance.directory, ".opencode", "steering")
  }

  // Instance state for caching
  export const state = Instance.state(async () => {
    const files = await discover()
    const loaded = await loadAll(files)
    return {
      files: loaded,
      loadedAt: Date.now(),
    }
  })

  // Public API

  export async function load(): Promise<LoadedFile[]> {
    const s = await state()
    return s.files
  }

  export async function getContext(): Promise<string> {
    const { files } = await state()

    if (files.length === 0) {
      return ""
    }

    const sections: string[] = []

    // Sort files: global foundational, global custom, workspace foundational, workspace custom
    const sorted = [...files].sort((a, b) => {
      // Workspace after global
      if (a.scope !== b.scope) {
        return a.scope === "global" ? -1 : 1
      }
      // Foundational before custom
      if (a.isFoundational !== b.isFoundational) {
        return a.isFoundational ? -1 : 1
      }
      // Alphabetical
      return a.id.localeCompare(b.id)
    })

    for (const file of sorted) {
      const scopeLabel = file.scope === "global" ? "Global" : "Workspace"
      const header = `## Steering: ${file.name} (${scopeLabel})`

      let content = file.content

      // Inline resolved file references
      for (const ref of file.references) {
        if (ref.resolved && ref.content) {
          const refBlock = `\n\n<referenced-file path="${ref.path}">\n${ref.content}\n</referenced-file>\n`
          content = content.replace(`#[[file:${ref.path}]]`, refBlock)
        } else if (ref.error) {
          content = content.replace(`#[[file:${ref.path}]]`, `[Reference error: ${ref.error}]`)
        }
      }

      sections.push(`${header}\n\n${content}`)
    }

    return `<steering>\n${sections.join("\n\n---\n\n")}\n</steering>`
  }

  export async function reload(): Promise<LoadedFile[]> {
    const files = await discover()
    const loaded = await loadAll(files)
    return loaded
  }

  export async function list(): Promise<FileInfo[]> {
    const files = await discover()
    return files
  }

  export async function get(filename: string): Promise<LoadedFile | undefined> {
    const { files } = await state()
    return files.find((f) => f.id === filename || f.name === filename)
  }

  export async function create(filename: string, scope: Scope): Promise<FileInfo> {
    const dir = scope === "global" ? globalDir() : workspaceDir()
    const filePath = path.join(dir, filename)

    // Ensure directory exists
    await fs.mkdir(dir, { recursive: true })

    // Don't overwrite existing files
    if (await Bun.file(filePath).exists()) {
      throw new Error(`Steering file already exists: ${filePath}`)
    }

    // Create empty file with header
    const name = path.basename(filename, ".md")
    const content = `# ${name}\n\n<!-- Add your steering content here -->\n`
    await Bun.file(filePath).write(content)

    const stat = await Bun.file(filePath).stat()

    return {
      id: filename,
      name,
      path: filePath,
      scope,
      isFoundational: FOUNDATIONAL_FILES.has(path.basename(filename).toLowerCase()),
      size: stat.size,
    }
  }

  export async function validate(): Promise<ValidationResult> {
    const files = await discover()
    const errors: ValidationResult["errors"] = []
    const warnings: ValidationResult["warnings"] = []

    for (const file of files) {
      // Check file size
      if (file.size > MAX_FILE_SIZE) {
        warnings.push({
          file: file.id,
          message: `File exceeds size limit (${(file.size / 1024 / 1024).toFixed(2)}MB > 1MB)`,
        })
      }

      // Load and check references
      try {
        const loaded = await loadFile(file)

        for (const ref of loaded.references) {
          if (!ref.resolved) {
            errors.push({
              file: file.id,
              message: ref.error || `Failed to resolve reference: ${ref.path}`,
            })
          }
        }
      } catch (e) {
        errors.push({
          file: file.id,
          message: `Failed to load file: ${e instanceof Error ? e.message : String(e)}`,
        })
      }
    }

    return {
      valid: errors.length === 0,
      errors,
      warnings,
    }
  }

  export async function init(scope: Scope): Promise<void> {
    const dir = scope === "global" ? globalDir() : workspaceDir()

    // Create directory
    await fs.mkdir(dir, { recursive: true })

    // Create template files (don't overwrite existing)
    for (const [filename, content] of Object.entries(TEMPLATES)) {
      const filePath = path.join(dir, filename)
      if (!(await Bun.file(filePath).exists())) {
        await Bun.file(filePath).write(content)
        log.info("created steering file", { path: filePath })
      }
    }
  }

  // Internal functions

  async function discover(): Promise<FileInfo[]> {
    const files: FileInfo[] = []
    const seen = new Set<string>()

    // Discover workspace files first (higher priority)
    const workspaceFiles = await discoverInDir(workspaceDir(), "workspace")
    for (const file of workspaceFiles) {
      files.push(file)
      seen.add(file.id)
    }

    // Discover global files (skip if workspace has same relative path)
    const globalFiles = await discoverInDir(globalDir(), "global")
    for (const file of globalFiles) {
      if (!seen.has(file.id)) {
        files.push(file)
      }
    }

    // Add AGENTS.md files
    await discoverAgentsMd(files, seen)

    return files
  }

  async function discoverInDir(dir: string, scope: Scope): Promise<FileInfo[]> {
    const files: FileInfo[] = []
    const glob = new Bun.Glob("**/*.md")

    try {
      for await (const relativePath of glob.scan({
        cwd: dir,
        absolute: false,
        followSymlinks: true,
      })) {
        const absolutePath = path.join(dir, relativePath)
        const stat = await Bun.file(absolutePath).stat().catch(() => null)

        if (!stat) continue

        files.push({
          id: relativePath,
          name: path.basename(relativePath, ".md"),
          path: absolutePath,
          scope,
          isFoundational: FOUNDATIONAL_FILES.has(path.basename(relativePath).toLowerCase()),
          size: stat.size,
        })
      }
    } catch (e) {
      // Directory doesn't exist or permission denied
      log.debug("failed to scan steering directory", { dir, error: e })
    }

    return files
  }

  async function discoverAgentsMd(files: FileInfo[], seen: Set<string>): Promise<void> {
    // Workspace AGENTS.md at root
    const workspaceAgents = path.join(Instance.directory, "AGENTS.md")
    try {
      if (await Bun.file(workspaceAgents).exists()) {
        const stat = await Bun.file(workspaceAgents).stat()
        if (!seen.has("AGENTS.md")) {
          files.push({
            id: "AGENTS.md",
            name: "AGENTS",
            path: workspaceAgents,
            scope: "workspace",
            isFoundational: false,
            size: stat.size,
          })
          seen.add("AGENTS.md")
        }
      }
    } catch (e) {
      log.debug("failed to check workspace AGENTS.md", { error: e })
    }

    // Global AGENTS.md in steering directory
    const globalAgents = path.join(globalDir(), "AGENTS.md")
    try {
      if (!seen.has("AGENTS.md") && (await Bun.file(globalAgents).exists())) {
        const stat = await Bun.file(globalAgents).stat()
        files.push({
          id: "AGENTS.md",
          name: "AGENTS",
          path: globalAgents,
          scope: "global",
          isFoundational: false,
          size: stat.size,
        })
      }
    } catch (e) {
      log.debug("failed to check global AGENTS.md", { error: e })
    }
  }

  async function loadAll(files: FileInfo[]): Promise<LoadedFile[]> {
    const loaded: LoadedFile[] = []

    for (const file of files) {
      try {
        const loadedFile = await loadFile(file)
        loaded.push(loadedFile)
      } catch (e) {
        log.warn("failed to load steering file", { path: file.path, error: e })
      }
    }

    return loaded
  }

  async function loadFile(file: FileInfo): Promise<LoadedFile> {
    let content = await Bun.file(file.path).text()

    // Check size limit
    if (file.size > MAX_FILE_SIZE) {
      log.warn("steering file exceeds size limit, truncating", {
        path: file.path,
        size: file.size,
        limit: MAX_FILE_SIZE,
      })
      content = content.slice(0, MAX_FILE_SIZE) + "\n\n[Content truncated due to size limit]"
    }

    // Resolve file references
    const references = await resolveReferences(content, file)

    return {
      ...file,
      content,
      references,
    }
  }

  async function resolveReferences(
    content: string,
    file: FileInfo,
    visited: Set<string> = new Set()
  ): Promise<FileReference[]> {
    const references: FileReference[] = []
    const matches = content.matchAll(FILE_REFERENCE_PATTERN)

    for (const match of matches) {
      const refPath = match[1].trim()
      const absolutePath = path.isAbsolute(refPath)
        ? refPath
        : path.join(Instance.directory, refPath)

      // Check for circular references
      if (visited.has(absolutePath)) {
        references.push({
          path: refPath,
          resolved: false,
          error: "Circular reference detected",
        })
        continue
      }

      // Security check: ensure file is within workspace
      if (!Filesystem.contains(Instance.directory, absolutePath)) {
        references.push({
          path: refPath,
          resolved: false,
          error: "Path escapes workspace directory",
        })
        continue
      }

      try {
        const refContent = await Bun.file(absolutePath).text()
        references.push({
          path: refPath,
          resolved: true,
          content: refContent,
        })
      } catch (e) {
        references.push({
          path: refPath,
          resolved: false,
          error: `File not found: ${refPath}`,
        })
        log.warn("failed to resolve file reference", {
          steering: file.path,
          reference: refPath,
        })
      }
    }

    return references
  }
}
