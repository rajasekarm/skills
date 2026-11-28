import { expect, test } from 'claude-code/testing'

const PLAN = `# Fix report 404

## M1: Unknown report ids return 404

| Task | Do | Req | Files | Depends | Verify | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Add lookup guard | R1 | \`a.ts\` | None | \`jest a \\| tee\` → pass | Done |
| T2 | Return 404 with \`a|b\` body | R1 | \`b.ts\` | T1 | jest b → pass | In review |

## M2: Callers see the error

| Task | Do | Req | Files | Depends | Verify | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | Show error toast | R2 | \`c.ts\` | M1/T2 | manual | Draft |

## Progress

- 2026-11-28 M1 branch plan/fix-404/m1 → main, PR https://github.com/o/r/pull/9
- 2026-11-28 M1/T1 Done — jest a → pass (committed)
`
const DONE = PLAN.replace('In review', 'Done').replace('| Draft |', '| Done |')

const PANE = {
  plugin: 'plan-panel', component: 'Pane', requestId: 'plan-panel',
  props: { title: 'Plan', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 20 }, view: {} },
} as const

function fakeRepo(on: any, text: string) {
  on('command.register', () => ({ value: { command: 'plan-panel' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('session.start', (_: unknown, e: { cwd: string }) => ({ cwd: e.cwd }))
  on('session.root', () => ({ value: '/repo' }))
  on('fs.exists', () => ({ value: true }))
  on('fs.list', () => ({ value: [{ name: 'fix-404', kind: 'dir' }] }))
  on('fs.read', () => ({ value: text }))
  on('clock.every', () => ({ value: undefined }))
}

test('shows the active milestone, its tasks, and the PR, on every surface', async ($, on) => {
  fakeRepo(on, PLAN)
  await $.session.start({ cwd: '/repo', surface: 'desktop', isInteractive: true })

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect((await ui.find({ type: 'Text', text: /done ·/ }))?.text).toBe('1/3 done · M1: Unknown report ids return 404')
    expect((await ui.find({ type: 'Text', text: /M1\/T2/ }))?.text).toBe('◎ M1/T2 In review — Return 404 with `a|b` body')
    expect((await ui.find({ type: 'Text', text: /M1\/T1/ }))?.text).toBe('✓ M1/T1 Done — Add lookup guard')
    expect((await ui.find({ type: 'Link' }))?.text).toBe('https://github.com/o/r/pull/9M1 PR') // kit reports href + label
    await ui.unmount()
  }
})

test('a finished plan shows the empty state', async ($, on) => {
  fakeRepo(on, DONE)
  await $.session.start({ cwd: '/repo', surface: 'desktop', isInteractive: true })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect((await ui.find({ type: 'Text' }))?.text).toBe('No unfinished plan in docs/plans.')
  await ui.unmount()
})
