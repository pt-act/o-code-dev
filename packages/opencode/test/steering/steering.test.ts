import { describe, expect, test } from "bun:test"
import { Steering } from "../../src/steering"
import { Instance } from "../../src/project/instance"
import { tmpdir } from "../fixture/fixture"
import path from "path"
import fs from "fs/promises"

describe("steering.list", () => {
  test("returns empty array when no steering files exist", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.list()
        expect(files).toEqual([])
      },
    })
  })

  test("discovers workspace steering files", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nTest product.")
        await Bun.write(path.join(steeringDir, "custom.md"), "# Custom\n\nTest custom.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.list()
        expect(files.length).toBe(2)

        const product = files.find(f => f.name === "product")
        expect(product).toBeDefined()
        expect(product?.scope).toBe("workspace")
        expect(product?.isFoundational).toBe(true)

        const custom = files.find(f => f.name === "custom")
        expect(custom).toBeDefined()
        expect(custom?.scope).toBe("workspace")
        expect(custom?.isFoundational).toBe(false)
      },
    })
  })

  test("discovers AGENTS.md at workspace root", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        await Bun.write(path.join(dir, "AGENTS.md"), "# Agents\n\nTest agents file.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.list()
        expect(files.length).toBe(1)

        const agents = files.find(f => f.name === "AGENTS")
        expect(agents).toBeDefined()
        expect(agents?.scope).toBe("workspace")
        expect(agents?.id).toBe("AGENTS.md")
      },
    })
  })

  test("discovers nested steering files", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const nestedDir = path.join(dir, ".opencode", "steering", "features")
        await fs.mkdir(nestedDir, { recursive: true })
        await Bun.write(path.join(nestedDir, "auth.md"), "# Auth Feature")
        await Bun.write(path.join(nestedDir, "dashboard.md"), "# Dashboard Feature")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.list()
        expect(files.length).toBe(2)

        const auth = files.find(f => f.id === "features/auth.md")
        expect(auth).toBeDefined()
        expect(auth?.name).toBe("auth")

        const dashboard = files.find(f => f.id === "features/dashboard.md")
        expect(dashboard).toBeDefined()
      },
    })
  })
})

describe("steering.load", () => {
  test("loads steering file content", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nThis is the product description.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.load()
        expect(files.length).toBe(1)
        expect(files[0].content).toContain("This is the product description.")
      },
    })
  })

  test("resolves file references", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })

        // Create a referenced file
        await Bun.write(path.join(dir, "package.json"), '{"name": "test-package"}')

        // Create steering file with reference
        await Bun.write(
          path.join(steeringDir, "tech.md"),
          "# Tech Stack\n\nPackage config: #[[file:package.json]]"
        )
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.load()
        expect(files.length).toBe(1)
        expect(files[0].references.length).toBe(1)
        expect(files[0].references[0].resolved).toBe(true)
        expect(files[0].references[0].content).toContain("test-package")
      },
    })
  })

  test("handles unresolved file references", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })

        // Create steering file with reference to non-existent file
        await Bun.write(
          path.join(steeringDir, "tech.md"),
          "# Tech Stack\n\nMissing: #[[file:nonexistent.json]]"
        )
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.load()
        expect(files.length).toBe(1)
        expect(files[0].references.length).toBe(1)
        expect(files[0].references[0].resolved).toBe(false)
        expect(files[0].references[0].error).toContain("File not found")
      },
    })
  })

  test("blocks file references outside workspace", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })

        // Create steering file with reference to file outside workspace
        await Bun.write(
          path.join(steeringDir, "tech.md"),
          "# Tech Stack\n\nEvil: #[[file:/etc/passwd]]"
        )
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.load()
        expect(files.length).toBe(1)
        expect(files[0].references.length).toBe(1)
        expect(files[0].references[0].resolved).toBe(false)
        expect(files[0].references[0].error).toContain("escapes workspace")
      },
    })
  })
})

describe("steering.getContext", () => {
  test("returns empty string when no files exist", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const context = await Steering.getContext()
        expect(context).toBe("")
      },
    })
  })

  test("formats context with steering tags", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nTest content.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const context = await Steering.getContext()
        expect(context).toContain("<steering>")
        expect(context).toContain("</steering>")
        expect(context).toContain("## Steering: product (Workspace)")
        expect(context).toContain("Test content.")
      },
    })
  })

  test("sorts foundational files before custom", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "zzz-custom.md"), "# Custom File")
        await Bun.write(path.join(steeringDir, "product.md"), "# Product File")
        await Bun.write(path.join(steeringDir, "aaa-custom.md"), "# Another Custom")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const context = await Steering.getContext()
        const productIndex = context.indexOf("product")
        const customZIndex = context.indexOf("zzz-custom")
        const customAIndex = context.indexOf("aaa-custom")

        // Foundational (product) should come before custom files
        expect(productIndex).toBeLessThan(customZIndex)
        expect(productIndex).toBeLessThan(customAIndex)

        // Custom files should be sorted alphabetically
        expect(customAIndex).toBeLessThan(customZIndex)
      },
    })
  })

  test("inlines resolved file references", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })

        await Bun.write(path.join(dir, "config.json"), '{"version": "1.0"}')
        await Bun.write(
          path.join(steeringDir, "tech.md"),
          "# Tech\n\nConfig: #[[file:config.json]]"
        )
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const context = await Steering.getContext()
        expect(context).toContain('<referenced-file path="config.json">')
        expect(context).toContain('"version": "1.0"')
        expect(context).toContain('</referenced-file>')
      },
    })
  })
})

describe("steering.get", () => {
  test("gets specific file by id", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nContent.")
        await Bun.write(path.join(steeringDir, "tech.md"), "# Tech\n\nTech content.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const file = await Steering.get("product.md")
        expect(file).toBeDefined()
        expect(file?.name).toBe("product")
        expect(file?.content).toContain("Content.")
      },
    })
  })

  test("gets file by name without extension", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nContent.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const file = await Steering.get("product")
        expect(file).toBeDefined()
        expect(file?.name).toBe("product")
      },
    })
  })

  test("returns undefined for non-existent file", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const file = await Steering.get("nonexistent.md")
        expect(file).toBeUndefined()
      },
    })
  })
})

describe("steering.create", () => {
  test("creates new steering file in workspace", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const file = await Steering.create("custom.md", "workspace")

        expect(file.name).toBe("custom")
        expect(file.scope).toBe("workspace")
        expect(file.isFoundational).toBe(false)

        // Verify file was created
        const content = await Bun.file(file.path).text()
        expect(content).toContain("# custom")
      },
    })
  })

  test("throws if file already exists", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "existing.md"), "# Existing")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        await expect(Steering.create("existing.md", "workspace")).rejects.toThrow("already exists")
      },
    })
  })
})

describe("steering.validate", () => {
  test("validates successfully with no files", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const result = await Steering.validate()
        expect(result.valid).toBe(true)
        expect(result.errors.length).toBe(0)
        expect(result.warnings.length).toBe(0)
      },
    })
  })

  test("validates successfully with valid files", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Product\n\nValid content.")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const result = await Steering.validate()
        expect(result.valid).toBe(true)
        expect(result.errors.length).toBe(0)
      },
    })
  })

  test("reports errors for unresolved references", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(
          path.join(steeringDir, "tech.md"),
          "# Tech\n\nBroken: #[[file:missing.json]]"
        )
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const result = await Steering.validate()
        expect(result.valid).toBe(false)
        expect(result.errors.length).toBe(1)
        expect(result.errors[0].file).toBe("tech.md")
        expect(result.errors[0].message).toContain("File not found")
      },
    })
  })

  test("reports warnings for oversized files", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        // Create a file larger than 1MB
        const largeContent = "x".repeat(1024 * 1024 + 100)
        await Bun.write(path.join(steeringDir, "large.md"), largeContent)
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const result = await Steering.validate()
        expect(result.warnings.length).toBe(1)
        expect(result.warnings[0].file).toBe("large.md")
        expect(result.warnings[0].message).toContain("exceeds size limit")
      },
    })
  })
})

describe("steering.init", () => {
  test("creates workspace directory with template files", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        await Steering.init("workspace")

        const steeringDir = path.join(tmp.path, ".opencode", "steering")

        // Verify directory was created
        const stat = await fs.stat(steeringDir)
        expect(stat.isDirectory()).toBe(true)

        // Verify template files were created
        const productContent = await Bun.file(path.join(steeringDir, "product.md")).text()
        expect(productContent).toContain("Product Overview")

        const techContent = await Bun.file(path.join(steeringDir, "tech.md")).text()
        expect(techContent).toContain("Technical Stack")

        const structureContent = await Bun.file(path.join(steeringDir, "structure.md")).text()
        expect(structureContent).toContain("Project Structure")
      },
    })
  })

  test("does not overwrite existing files on init", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        const steeringDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(steeringDir, { recursive: true })
        await Bun.write(path.join(steeringDir, "product.md"), "# Custom Product Content")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        await Steering.init("workspace")

        // Verify original file was not overwritten
        const productContent = await Bun.file(path.join(tmp.path, ".opencode", "steering", "product.md")).text()
        expect(productContent).toBe("# Custom Product Content")

        // Verify other templates were created
        const techContent = await Bun.file(path.join(tmp.path, ".opencode", "steering", "tech.md")).text()
        expect(techContent).toContain("Technical Stack")
      },
    })
  })
})

describe("steering.workspaceDir", () => {
  test("returns correct workspace steering directory", async () => {
    await using tmp = await tmpdir({ git: true })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const dir = Steering.workspaceDir()
        expect(dir).toBe(path.join(tmp.path, ".opencode", "steering"))
      },
    })
  })
})

describe("steering scope precedence", () => {
  test("workspace files override global files with same id", async () => {
    await using tmp = await tmpdir({
      git: true,
      init: async (dir) => {
        // Create workspace steering file
        const workspaceDir = path.join(dir, ".opencode", "steering")
        await fs.mkdir(workspaceDir, { recursive: true })
        await Bun.write(path.join(workspaceDir, "product.md"), "# Workspace Product")
      },
    })
    await Instance.provide({
      directory: tmp.path,
      fn: async () => {
        const files = await Steering.list()

        // Only workspace file should be present
        const products = files.filter(f => f.id === "product.md")
        expect(products.length).toBe(1)
        expect(products[0].scope).toBe("workspace")
      },
    })
  })
})
