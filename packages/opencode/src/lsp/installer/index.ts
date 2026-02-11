export { ComponentRegistry } from "./registry"
export type { ComponentRegistry as ComponentRegistryTypes } from "./registry"

export { ComponentInstaller } from "./installer"
export type { ComponentInstaller as ComponentInstallerTypes } from "./installer"

export { InstallManager } from "./manager"
export type { InstallManager as InstallManagerTypes } from "./manager"

export { HotReload } from "./hot-reload"
export type { HotReload as HotReloadTypes } from "./hot-reload"

import { HotReload } from "./hot-reload"

export function initializeInstaller(): void {
  HotReload.setupAutoReload()
}
