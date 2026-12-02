import type { Milestone, Plan, Requirement } from '../types'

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

// No task tables yet: a plan-writer draft (Planning). Otherwise the milestone to show:
// the one holding an In progress/In review task, else the first with unfinished tasks.
// undefined when the plan is empty or finished.
export function parsePlan(slug: string, text: string): Plan | undefined {
  let title = slug
  const milestones: Milestone[] = []
  const requirements: Requirement[] = []
  const questions: string[] = []
  let section = ''
  for (const line of text.split('\n')) {
    const t = /^# (.+)/.exec(line)
    if (t && title === slug) title = (t[1] ?? '').trim()
    const sec = /^## (.+)/.exec(line)
    if (sec) section = (sec[1] ?? '').trim()
    if (section === 'Requirements') {
      // Older plans end a requirement with " — Confirmed (`file:line`)" or " — Assumed"; drop it.
      const req = /^- (R\d+):\s*(.+?)(?:\s+—\s+(?:Confirmed|Assumed)\b.*)?$/.exec(line)
      const last = requirements[requirements.length - 1]
      if (req) requirements.push({ id: req[1] ?? '', text: req[2] ?? '', cases: 0, unknown: 0 })
      else if (last && /^\s+- /.test(line)) {
        last.cases++
        if (/→\s*\?|\?\s*$/.test(line)) last.unknown++
      }
    }
    if (section === 'Open questions') {
      const q = /^- (.+)/.exec(line)
      if (q && !/^None\b/.test(q[1] ?? '')) questions.push((q[1] ?? '').trim())
    }
    const m = /^## (M\d+):\s*(.*)/.exec(line)
    if (m) { milestones.push({ id: m[1] ?? '', heading: (m[2] ?? '').trim(), tasks: [] }); continue }
    const ms = milestones[milestones.length - 1]
    if (ms && /^\| *T\d+ *\|/.test(line)) {
      const f = cells(line)
      ms.tasks.push({ ref: `${ms.id}/${f[1]}`, doText: f[2] ?? '', status: f[f.length - 2] ?? '' })
    }
  }
  const all = milestones.flatMap(m => m.tasks)
  if (!all.length) {
    return requirements.length || questions.length
      ? { phase: 'planning', slug, title, requirements, questions }
      : undefined
  }
  const active = all.find(t => t.status === 'In progress' || t.status === 'In review')
  const current = active
    ? milestones.find(m => m.tasks.includes(active))
    : milestones.find(m => m.tasks.some(t => t.status !== 'Done'))
  if (!current) return undefined
  // Progress line written by plan-runner: "- <date> M1 branch plan/<slug>/m1 → <base>, PR <url>"
  for (const x of text.matchAll(/^- \S+ (M\d+) branch \S+ → .*?PR (\S+)/gm)) {
    const ms = milestones.find(m => m.id === x[1])
    if (ms) ms.pr = x[2]
  }
  return {
    phase: 'running', slug, title, current: current.id, milestones,
    done: all.filter(t => t.status === 'Done').length, total: all.length,
    activeRef: active?.ref,
  }
}
