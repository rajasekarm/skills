export type Task = { ref: string; doText: string; status: string }
export type Requirement = { id: string; text: string; tag: string; cases: number; unknown: number }
export type Running = {
  phase: 'running'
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
// A plan-writer draft: requirements and questions, no task tables yet.
export type Planning = {
  phase: 'planning'
  slug: string
  title: string
  requirements: Requirement[]
  questions: string[]
}
export type Plan = Running | Planning

declare module 'claude-code' {
  interface PluginState {
    'plan-panel': { plan: Shaped<Plan | null> }
  }
}
