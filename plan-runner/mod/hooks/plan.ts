import type { Plan, Task } from '../types'

// Split a table row into cells; pipes inside `code` or escaped as \| stay in their cell.
function cells(line: string): string[] {
  let out = ''
  let quoted = false
  for (let i = 0; i < line.length; i++) {
    const c = line[i] ?? ''
    if (c === '`') quoted = !quoted
    if (c === '\\' && line[i + 1] === '|') { out += '\u0001'; i++; continue }
    out += c === '|' && quoted ? '\u0001' : c
  }
  return out.split('|').map(s => s.trim().replace(/\u0001/g, '|'))
}

// The milestone to show: the one holding an In progress/In review task, else the
// first with unfinished tasks. undefined when the plan has no tasks or is finished.
export function parsePlan(slug: string, text: string): Plan | undefined {
  let title = slug
  const milestones: { id: string; heading: string; tasks: Task[] }[] = []
  for (const line of text.split('\n')) {
    const t = /^# (.+)/.exec(line)
    if (t && title === slug) title = (t[1] ?? '').trim()
    const m = /^## (M\d+):\s*(.*)/.exec(line)
    if (m) { milestones.push({ id: m[1] ?? '', heading: (m[2] ?? '').trim(), tasks: [] }); continue }
    const ms = milestones[milestones.length - 1]
    if (ms && /^\| *T\d+ *\|/.test(line)) {
      const f = cells(line)
      ms.tasks.push({ ref: `${ms.id}/${f[1]}`, doText: f[2] ?? '', status: f[f.length - 2] ?? '' })
    }
  }
  const all = milestones.flatMap(m => m.tasks)
  const active = all.find(t => t.status === 'In progress' || t.status === 'In review')
  const current = active
    ? milestones.find(m => m.tasks.includes(active))
    : milestones.find(m => m.tasks.some(t => t.status !== 'Done'))
  if (!current) return undefined
  // Progress line written by plan-runner: "- <date> M1 branch plan/<slug>/m1 → <base>, PR <url>"
  const pr = [...text.matchAll(/^- \S+ (M\d+) branch \S+ → .*?PR (\S+)/gm)]
    .filter(x => x[1] === current.id).pop()?.[2]
  return {
    slug, title, milestone: current.id, heading: current.heading, tasks: current.tasks,
    done: all.filter(t => t.status === 'Done').length, total: all.length,
    activeRef: active?.ref, pr,
  }
}
