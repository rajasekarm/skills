import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import type { Plan } from '../types'
import { parsePlan } from './plan'

const PANE = 'plan-panel'
const TITLE = 'Plan'
const plan = atom({ plugin: 'plan-panel', key: 'plan' } as const, null, { shape: 'plan-1' })
const MARK: Record<string, string> = { Done: '✓', 'In progress': '▶', 'In review': '◎', Blocked: '✗' }

export const register: Register = on => {
  let opened = false

  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'plan-panel', description: 'Show the active plan-runner plan in a pane' })

    // Prefer a plan with a task In progress/In review, else the first unfinished one.
    const refresh = async () => {
      const dir = `${await $.session.root()}/docs/plans`
      const found: Plan[] = []
      if (await $.fs.exists(dir)) {
        for (const entry of await $.fs.list(dir)) {
          const file = `${dir}/${entry.name}/plan.md`
          if (entry.kind !== 'dir' || !(await $.fs.exists(file))) continue
          const p = parsePlan(entry.name, await $.fs.read(file))
          if (p) found.push(p)
        }
      }
      const pick = found.find(p => p.activeRef) ?? found[0] ?? null
      const before = await read($, plan)
      if (JSON.stringify(before) !== JSON.stringify(pick)) await update($, plan, () => pick)
      if (pick?.activeRef && !opened) { opened = true; void $.ui.open({ id: PANE, title: TITLE }) }
    }
    // ponytail: 3s polling of docs/plans; switch to a file watch if many plans make it slow
    await refresh()
    $.clock.every(3000, refresh)

    return next(e)
  })

  on('command.run', { command: 'plan-panel' }, async $ => {
    opened = true
    await $.ui.open({ id: PANE, title: TITLE })
    return { text: 'Plan pane opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Link } = $.ui.resolve(e)
    const p = await read($, plan)
    if (!p) return <Box><Text dimColor>No unfinished plan in docs/plans.</Text></Box>

    return (
      <Box flexDirection="column">
        <Text bold>{p.title}</Text>
        <Text dimColor>{`${p.done}/${p.total} done · ${p.milestone}: ${p.heading}`}</Text>
        {p.tasks.map(t => (
          <Text bold={t.ref === p.activeRef} dimColor={t.status === 'Done'}>
            {`${MARK[t.status] ?? '·'} ${t.ref} ${t.status} — ${t.doText}`}
          </Text>
        ))}
        {p.pr ? <Link href={p.pr}>{`${p.milestone} PR`}</Link> : <Text dimColor>No PR yet</Text>}
      </Box>
    )
  })
}
