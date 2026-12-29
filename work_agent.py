#!/usr/bin/env python3
"""Engineering Work Hub V1: dependency-free Markdown task manager."""
import argparse
import datetime as dt
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / '03-Tasks'
STATUSES = ('inbox', 'todo', 'in-progress', 'blocked', 'waiting', 'done')
PRIORITIES = ('P0', 'P1', 'P2', 'P3')
FIELDS = ('id', 'title', 'project', 'status', 'priority', 'created', 'due', 'completed', 'next_action')

def today(): return dt.date.today()
def date_value(s):
    if not s: return None
    return dt.date.fromisoformat(s)
def clean(s):
    s = str(s).replace('\r', ' ').replace('\n', ' ').strip()
    if any(x in s for x in ('\x00', '---')): raise ValueError('Unsupported metadata characters')
    return s

def atomwrite(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.tmp-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
        os.replace(name, path)
    finally:
        if os.path.exists(name): os.unlink(name)

def parse(path):
    text = path.read_text(encoding='utf-8')
    m = re.match(r'\A---\n(.*?)\n---\n', text, re.S)
    if not m: raise ValueError(f'Invalid frontmatter: {path.name}')
    data = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k,v = line.split(':',1)
            if k.strip() in FIELDS: data[k.strip()] = v.strip().strip('"').strip("'")
    return data, text[m.end():]

def serialize(data, body):
    return '---\n' + ''.join(f'{k}: "{clean(data.get(k, ""))}"\n' for k in FIELDS) + '---\n' + body

def records():
    result=[]
    for p in sorted(TASKS.glob('TASK-*.md')):
        data,body=parse(p);data['_path']=p;data['_body']=body;result.append(data)
    return result

def get_task(id):
    if not re.fullmatch(r'TASK-\d{3,}', id): raise ValueError('Invalid task ID')
    p=TASKS/(id+'.md')
    if not p.exists(): raise ValueError(f'Unknown task: {id}')
    d,b=parse(p);return p,d,b

def project_slug(name):
    slug=re.sub(r'[^a-zA-Z0-9_-]+','-',name).strip('-')[:70]
    return slug or 'Unnamed'

def project_note(name):
    p=ROOT/'02-Projects'/ (project_slug(name)+'.md')
    if not p.exists(): atomwrite(p, f'# {name}\n\n## Objective\n\n## Milestones\n\n## Risks and blockers\n\n## Links\n')

def init(_):
    for folder in ['00-Dashboard','01-Inbox','02-Projects','03-Tasks','04-Daily','05-Knowledge','06-Achievements','07-Reports/Weekly','07-Reports/Monthly','08-Templates','09-Automation']:
        (ROOT/folder).mkdir(parents=True,exist_ok=True)
    print('Vault initialized:',ROOT)

def add(a):
    init_silent()
    if not a.title.strip() or not a.project.strip(): raise ValueError('Title and project cannot be empty')
    if a.due: date_value(a.due)
    ids=[int(x['_path'].stem.split('-')[1]) for x in records()]
    id=f'TASK-{max(ids,default=0)+1:03d}'
    data=dict(id=id,title=a.title,project=a.project,status=a.status,priority=a.priority,created=today().isoformat(),due=a.due or '',completed='',next_action=a.next_action or '')
    body=f'\n# {clean(a.title)}\n\n## Objective\n\n## Progress\n- [ ] First step\n\n## Notes\n\n## Evidence / links\n'
    atomwrite(TASKS/(id+'.md'),serialize(data,body));project_note(a.project)
    print('Created',id)

def init_silent():
    TASKS.mkdir(parents=True,exist_ok=True)

def update(a):
    p,d,b=get_task(a.id)
    for field in ['status','priority','due','next_action']:
        v=getattr(a,field,None)
        if v is not None:
            if field=='due': v='' if v.lower()=='none' else v;date_value(v)
            d[field]=v
    if a.status=='done' and not d.get('completed'): d['completed']=today().isoformat()
    if a.status and a.status!='done': d['completed']=''
    atomwrite(p,serialize(d,b));print('Updated',a.id)

def rank(d):
    due=date_value(d.get('due',''))
    return (int(d.get('priority','P3')[1]),0 if due and due<today() else 1,due or dt.date.max,d['id'])

def active(): return [d for d in records() if d.get('status')!='done']
def row(d): return f"{d['id']:9} {d.get('priority',''):3} {d.get('status',''):12} {d.get('due','-') or '-':10} {d.get('project','')[:22]:22} {d.get('title','')}"
def listing(a):
    items=records()
    if a.status: items=[d for d in items if d.get('status')==a.status]
    if a.project: items=[d for d in items if a.project.lower() in d.get('project','').lower()]
    print('ID        PRI STATUS       DUE        PROJECT                TITLE')
    for d in sorted(items,key=rank):print(row(d))
    print(f'{len(items)} task(s)')

def show(a):
    p,d,b=get_task(a.id);print(p);print(serialize(d,b))

def focus():
    return sorted([d for d in active() if d.get('status') in ('todo','in-progress','inbox')],key=rank)[:3]

def daily(_):
    items=focus();p=ROOT/'04-Daily'/f'{today()}.md'
    lines=[f'# Daily Plan: {today()}','','## Top 3 priorities']
    lines += [f'- [ ] [[{d["id"]}]] {d["title"]} ({d["priority"]}; due {d.get("due") or "none"}) | Next: {d.get("next_action") or "Define next action"}' for d in items] or ['- No actionable tasks']
    lines+=['','## Blocked / Waiting']
    lines += [f'- [[{d["id"]}]] {d["title"]} ({d["status"]})' for d in active() if d.get('status') in ('blocked','waiting')] or ['- None']
    lines+=['','## Notes / End-of-day reflection','','']
    if p.exists():
        print('Daily plan already exists; not overwriting:',p)
    else: atomwrite(p,'\n'.join(lines));print('Created:',p)
    for d in items:print(row(d))

def dashboard(_):
    items=records();counts={s:sum(d.get('status')==s for d in items) for s in STATUSES}
    lines=['# Engineering Work Hub','',f'Updated: {today()}','','## Status overview']
    lines += [f'- {s}: **{n}**' for s,n in counts.items()]
    lines+=['','## Today\n']
    lines += [f'- [[{d["id"]}]] {d["title"]} ({d["priority"]})' for d in focus()] or ['- Nothing queued']
    lines+=['','## Blocked / Waiting']
    lines += [f'- [[{d["id"]}]] {d["title"]} ({d["status"]})' for d in items if d.get('status') in ('blocked','waiting')] or ['- None']
    lines+=['','## Active projects']
    for name in sorted(set(d.get('project','') for d in items if d.get('status')!='done')):
        n=sum(d.get('project')==name and d.get('status')!='done' for d in items)
        lines.append(f'- [[{project_slug(name)}|{name}]]: {n} open')
    lines+=['','## Shortcuts','- [[01-Inbox/Inbox|Inbox]]','- [[00-Dashboard/Live-Tasks|Live Tasks (optional Dataview)]]','']
    p=ROOT/'00-Dashboard/Home.md';atomwrite(p,'\n'.join(lines));print('Updated:',p)

def projects(_):
    for name in sorted(set(d.get('project','') for d in records())):
        ds=[d for d in records() if d.get('project')==name]
        print(f'{name}: {sum(d.get("status")=="done" for d in ds)}/{len(ds)} done')

def report(a):
    if a.kind=='weekly':
        day=date_value(a.week) if a.week else today()
        start=day-dt.timedelta(days=day.weekday());end=start+dt.timedelta(days=6)
        path=ROOT/'07-Reports/Weekly'/f'{start}.md';title=f'Weekly Report: {start} to {end}'
    else:
        month=a.month or today().strftime('%Y-%m')
        start=dt.date.fromisoformat(month+'-01')
        end=(dt.date(start.year+1,1,1) if start.month==12 else dt.date(start.year,start.month+1,1))-dt.timedelta(days=1)
        path=ROOT/'07-Reports/Monthly'/f'{month}.md';title=f'Monthly Report: {month}'
    done=[d for d in records() if d.get('status')=='done' and d.get('completed') and start<=date_value(d['completed'])<=end]
    pending=active()
    lines=[f'# {title}','','## Completed tasks']
    lines += [f'- [[{d["id"]}]] {d["title"]} ({d["project"]})' for d in done] or ['- None recorded in this period']
    lines+=['','## In progress / next steps']
    lines += [f'- [[{d["id"]}]] {d["title"]}: {d.get("next_action") or "Define next action"}' for d in pending if d.get('status')=='in-progress'] or ['- None']
    lines+=['','## Blockers / waiting']
    lines += [f'- [[{d["id"]}]] {d["title"]} ({d["status"]})' for d in pending if d.get('status') in ('blocked','waiting')] or ['- None']
    lines+=['','## Outcomes / impact (review and complete manually)','','## Next period priorities','','']
    atomwrite(path,'\n'.join(lines));print('Generated:',path)

def check(_):
    errors=[]
    for d in records():
        for f in FIELDS:
            if f not in d:errors.append(f'{d["_path"].name}: missing {f}')
        if d.get('status') not in STATUSES:errors.append(f'{d["id"]}: bad status')
        if d.get('priority') not in PRIORITIES:errors.append(f'{d["id"]}: bad priority')
        for f in ('created','due','completed'):
            try:date_value(d.get(f,''))
            except ValueError:errors.append(f'{d["id"]}: invalid {f}')
    print('\n'.join(errors) if errors else 'OK: task metadata valid')
    if errors:sys.exit(1)

def main():
    parser=argparse.ArgumentParser(description='Engineering Work Hub V1')
    sub=parser.add_subparsers(dest='command',required=True)
    def cmd(name,func):p=sub.add_parser(name);p.set_defaults(func=func);return p
    cmd('init',init)
    p=cmd('add',add);p.add_argument('--title',required=True);p.add_argument('--project',required=True);p.add_argument('--priority',choices=PRIORITIES,default='P2');p.add_argument('--status',choices=STATUSES,default='todo');p.add_argument('--due',default='');p.add_argument('--next-action',default='')
    p=cmd('update',update);p.add_argument('id');p.add_argument('--status',choices=STATUSES);p.add_argument('--priority',choices=PRIORITIES);p.add_argument('--due');p.add_argument('--next-action')
    p=cmd('show',show);p.add_argument('id')
    p=cmd('list',listing);p.add_argument('--status',choices=STATUSES);p.add_argument('--project')
    cmd('today',daily);cmd('dashboard',dashboard);cmd('projects',projects);cmd('check',check)
    p=cmd('report',report);p.add_argument('kind',choices=['weekly','monthly']);p.add_argument('--week');p.add_argument('--month')
    a=parser.parse_args()
    try:a.func(a)
    except (ValueError,OSError) as e:parser.exit(2,f'Error: {e}\n')
if __name__=='__main__':main()
