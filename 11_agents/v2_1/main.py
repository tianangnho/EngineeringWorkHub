"""V2.1: draft review, explicit application, backup, audit and project summary."""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent  # this version's folder
AGENTS=HERE.parent  # 11_agents (shared code in AGENTS/common)
ROOT=AGENTS.parent  # vault root (work_agent.py, skills/, 03-Tasks/ ...)
sys.path[:0]=[str(ROOT),str(AGENTS/'common')]
import work_agent as work

HERE=Path(__file__).resolve().parent
DRAFTS=ROOT/'10-AI-Drafts'
LOG=ROOT/'11-AI-History/events.jsonl'
BACKUPS=ROOT/'11-AI-History/backups'

def drafts():
    out=[]
    for p in sorted(DRAFTS.glob('*.md'),reverse=True):
        text=p.read_text(encoding='utf-8')
        m=re.search(r'^<!-- AI-META (\{[^\n]*\}) -->$',text,re.M)
        if m:
            try:meta=json.loads(m.group(1))
            except json.JSONDecodeError:continue
            if meta.get('task_id'):out.append((p,meta,text))
    return out

def events():
    if not LOG.exists():return []
    result=[]
    for line in LOG.read_text(encoding='utf-8').splitlines():
        try:result.append(json.loads(line))
        except json.JSONDecodeError:pass
    return result

def log(event):
    event['at']=dt.datetime.now().isoformat(timespec='seconds')
    LOG.parent.mkdir(parents=True,exist_ok=True)
    with LOG.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')

def find(id):
    work.get_task(id)
    applied={e.get('draft') for e in events() if e.get('action')=='apply'}
    for p,m,text in drafts():
        if m.get('task_id')==id and p.name not in applied:return p,m,text
    raise ValueError('No unapplied linked AI draft for '+id+'. Run agent.ps1 --version v2 breakdown '+id)

def suggestion(text):
    return text.split('<!-- AI-META',1)[0].split('> AI-generated suggestion. Verify before using.',1)[-1].strip()

def preview(id):
    p,m,text=find(id)
    print('Draft:',p.name,'\nTask:',id,'\nType:',m.get('command'))
    print('\n--- Suggested content (not yet applied) ---\n'+suggestion(text))
    print('\nOnly the task Notes section will be appended. Status, due date and metadata remain unchanged.')

def apply(id,yes=False):
    p,m,text=find(id)
    if m.get('command')!='breakdown':raise ValueError('Only breakdown drafts can be applied to tasks. Other drafts remain suggestions.')
    task_path,data,body=work.get_task(id)
    preview(id)
    if not yes:
        answer=input('\nAppend this AI suggestion to task notes? Type YES: ').strip()
        if answer!='YES':print('Cancelled');return
    stamp=dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    BACKUPS.mkdir(parents=True,exist_ok=True)
    backup=BACKUPS/f'{id}-{stamp}.md'
    shutil.copy2(task_path,backup)
    section=f'\n## AI breakdown suggestion ({dt.date.today()})\n\nSource: [[{p.stem}]]\n\n'+suggestion(text)+'\n'
    work.atomwrite(task_path,work.serialize(data,body+section))
    event={'action':'apply','task_id':id,'project':data.get('project',''),'draft':p.name,'backup':str(backup.relative_to(ROOT))}
    log(event)
    project_log(data.get('project',''),f'- {dt.datetime.now().isoformat(timespec="minutes")}: Applied breakdown from [[{p.stem}]] to [[{id}]] (backup: `{backup.name}`).')
    print('Applied; backup:',backup)

def project_log(project,line):
    if not project:return
    folder=ROOT/'02-Projects'/work.project_slug(project)
    folder.mkdir(parents=True,exist_ok=True)
    p=folder/'Activity-Log.md'
    with p.open('a',encoding='utf-8') as f:
        if p.stat().st_size==0:f.write(f'# Activity Log: {project}\n\n')
        f.write(line+'\n')

def project(name):
    ds=[d for d in work.records() if d.get('project','').casefold()==name.casefold()]
    if not ds:raise ValueError('No tasks found for project: '+name)
    name=ds[0]['project'];folder=ROOT/'02-Projects'/work.project_slug(name)
    folder.mkdir(parents=True,exist_ok=True)
    lines=[f'# Project summary: {name}','','## Tasks']
    lines += [f'- [[{d["id"]}]] {d["title"]} | {d.get("status")} | {d.get("priority")} | Next: {d.get("next_action") or "TBD"}' for d in ds]
    lines+=['','## AI activity (linked drafts)']
    lines += [f'- [[{p.stem}]] ({m.get("command")}) for [[{m["task_id"]}]]' for p,m,_ in drafts() if m.get('project')==name] or ['- None']
    lines+=['','## Applied changes']
    lines += [f'- {e["at"]}: [[{e["task_id"]}]] from `{e["draft"]}`' for e in events() if e.get('action')=='apply' and e.get('project')==name] or ['- None']
    out=folder/'Tasks.md';work.atomwrite(out,'\n'.join(lines)+'\n');print('Updated:',out)

def main():
    ap=argparse.ArgumentParser(description='V2.1 safe AI draft review')
    sub=ap.add_subparsers(dest='cmd',required=True)
    sub.add_parser('pending');p=sub.add_parser('preview');p.add_argument('id')
    p=sub.add_parser('apply');p.add_argument('id');p.add_argument('--yes',action='store_true',help='Explicit noninteractive approval')
    sub.add_parser('history');p=sub.add_parser('project');p.add_argument('name')
    a=ap.parse_args()
    try:
        if a.cmd=='pending':
            applied={e.get('draft') for e in events() if e.get('action')=='apply'}
            for p,m,_ in drafts():print(('APPLIED' if p.name in applied else 'PENDING'),m.get('task_id'),m.get('command'),p.name)
        elif a.cmd=='preview':preview(a.id)
        elif a.cmd=='apply':apply(a.id,a.yes)
        elif a.cmd=='history':
            for e in events():print(json.dumps(e,ensure_ascii=False))
        elif a.cmd=='project':project(a.name)
    except (ValueError,OSError) as e:ap.exit(2,f'Error: {e}\n')
if __name__=='__main__':main()
