export type Task = { ref: string; doText: string; status: string }
export type Requirement = { id: string; text: string; tag: string; cases: number; unknown: number }
export type Milestone = { id: string; heading: string; tasks: Task[]; pr?: string }
export type Running = {
  phase: 'running'
  slug: string
  title: string
  current: string
  milestones: Milestone[]
  done: number
  total: number
  activeRef?: string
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
    'plan-panel': { plan: Shaped<Plan | null>; frame: number }
  }
}
