export type Task = { ref: string; doText: string; status: string }
export type Plan = {
  slug: string
  title: string
  milestone: string
  heading: string
  tasks: Task[]
  done: number
  total: number
  activeRef?: string
  pr?: string
}

declare module 'claude-code' {
  interface PluginState {
    'plan-panel': { plan: Shaped<Plan | null> }
  }
}
