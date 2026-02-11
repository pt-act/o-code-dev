import { Steering } from "../../steering"
import { cmd } from "./cmd"
import * as prompts from "@clack/prompts"
import { UI } from "../ui"
import { Instance } from "../../project/instance"
import os from "os"

export const SteeringCommand = cmd({
  command: "steering",
  describe: "manage steering files for project context",
  builder: (yargs) =>
    yargs
      .command(SteeringListCommand)
      .command(SteeringShowCommand)
      .command(SteeringInitCommand)
      .command(SteeringValidateCommand)
      .demandCommand(),
  async handler() {},
})

export const SteeringListCommand = cmd({
  command: "list",
  aliases: ["ls"],
  describe: "list all active steering files",
  async handler() {
    await Instance.provide({
      directory: process.cwd(),
      async fn() {
        UI.empty()
        prompts.intro("Steering Files")

        const files = await Steering.list()

        if (files.length === 0) {
          prompts.log.warn("No steering files found.")
          prompts.log.info("Run 'opencode steering init' to create template files.")
          prompts.outro("")
          return
        }

        const globalFiles = files.filter((f) => f.scope === "global")
        const workspaceFiles = files.filter((f) => f.scope === "workspace")

        if (globalFiles.length > 0) {
          const homedir = os.homedir()
          const globalDir = Steering.globalDir()
          const displayDir = globalDir.startsWith(homedir)
            ? globalDir.replace(homedir, "~")
            : globalDir

          prompts.log.step(`Global ${UI.Style.TEXT_DIM}(${displayDir})`)
          for (const file of globalFiles) {
            const tag = file.isFoundational ? ` ${UI.Style.TEXT_DIM}[foundational]` : ""
            prompts.log.info(`  ${file.id}${tag}`)
          }
        }

        if (workspaceFiles.length > 0) {
          prompts.log.step(`Workspace ${UI.Style.TEXT_DIM}(.opencode/steering/)`)
          for (const file of workspaceFiles) {
            const tag = file.isFoundational ? ` ${UI.Style.TEXT_DIM}[foundational]` : ""
            prompts.log.info(`  ${file.id}${tag}`)
          }
        }

        prompts.outro(`${files.length} file${files.length === 1 ? "" : "s"}`)
      },
    })
  },
})

export const SteeringShowCommand = cmd({
  command: "show <file>",
  describe: "show content of a steering file",
  builder: (yargs) =>
    yargs.positional("file", {
      describe: "steering file name or id",
      type: "string",
      demandOption: true,
    }),
  async handler(args) {
    await Instance.provide({
      directory: process.cwd(),
      async fn() {
        UI.empty()

        const file = await Steering.get(args.file)

        if (!file) {
          prompts.log.error(`Steering file not found: ${args.file}`)
          process.exit(1)
        }

        prompts.intro(`${file.id} ${UI.Style.TEXT_DIM}(${file.scope})`)
        console.log("")
        console.log(file.content)

        if (file.references.length > 0) {
          console.log("")
          prompts.log.step("File References")
          for (const ref of file.references) {
            if (ref.resolved) {
              prompts.log.success(`  ${ref.path}`)
            } else {
              prompts.log.error(`  ${ref.path}: ${ref.error}`)
            }
          }
        }

        prompts.outro("")
      },
    })
  },
})

export const SteeringInitCommand = cmd({
  command: "init",
  describe: "initialize steering directory with template files",
  builder: (yargs) =>
    yargs.option("global", {
      alias: "g",
      describe: "initialize global steering directory",
      type: "boolean",
      default: false,
    }),
  async handler(args) {
    await Instance.provide({
      directory: process.cwd(),
      async fn() {
        UI.empty()
        const scope = args.global ? "global" : "workspace"

        prompts.intro(`Initialize ${scope} steering`)

        await Steering.init(scope)

        const dir = scope === "global" ? Steering.globalDir() : Steering.workspaceDir()
        const homedir = os.homedir()
        const displayDir = dir.startsWith(homedir) ? dir.replace(homedir, "~") : dir

        prompts.log.success(`Created steering directory: ${displayDir}`)
        prompts.log.info("Template files created: product.md, tech.md, structure.md")
        prompts.outro("Done")
      },
    })
  },
})

export const SteeringValidateCommand = cmd({
  command: "validate",
  describe: "validate all steering files",
  async handler() {
    await Instance.provide({
      directory: process.cwd(),
      async fn() {
        UI.empty()
        prompts.intro("Validate Steering Files")

        const result = await Steering.validate()

        if (result.valid) {
          prompts.log.success("All steering files are valid")
        } else {
          prompts.log.error("Validation failed")
          for (const error of result.errors) {
            const line = error.line ? `:${error.line}` : ""
            prompts.log.error(`  ${error.file}${line}: ${error.message}`)
          }
        }

        if (result.warnings.length > 0) {
          prompts.log.step("Warnings")
          for (const warning of result.warnings) {
            prompts.log.warn(`  ${warning.file}: ${warning.message}`)
          }
        }

        prompts.outro(result.valid ? "Done" : "Fix errors and try again")

        if (!result.valid) {
          process.exit(1)
        }
      },
    })
  },
})
