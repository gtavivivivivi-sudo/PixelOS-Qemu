import json,os,time,urllib.request
R=os.environ['GITHUB_REPOSITORY']; RID=os.environ['RID']; T=os.environ['GH_TOKEN']; me='@'+R.split('/')[0]
def api(u,d=None):
    q=urllib.request.Request('https://api.github.com/repos/'+R+u,data=json.dumps(d).encode() if d else None,headers={'Authorization':'Bearer '+T})
    with urllib.request.urlopen(q,timeout=30) as r: return json.load(r)
WHAT=[('Free disk','🧹 чистит диск'),('Sync','⬇️ качает исходники'),('Restore','📦 распаковывает сохранённый out/'),('download-artifact','📥 скачивает out/'),('Unpack','📦 распаковывает out/'),('Build','🔨 собирает'),('Check images','🔎 проверяет образы'),('Pack out','🗜 упаковывает out/'),('upload-artifact','📤 загружает результат')]
issue=api('/issues',{'title':f'Прогресс сборки #{RID}','body':f'{me} слежу за запуском https://github.com/{R}/actions/runs/{RID}','assignees':[me[1:]]})['number']
seen=set(); end=time.time()+5.8*3600
while time.time()<end:
    try:
        run=api(f'/actions/runs/{RID}')
        for j in api(f'/actions/runs/{RID}/jobs')['jobs']:
            for s in j.get('steps',[]):
                label=next((v for k,v in WHAT if k in s['name']),None)
                if label and s['status']=='in_progress' and (j['id'],s['number']) not in seen:
                    seen.add((j['id'],s['number'])); api(f'/issues/{issue}/comments',{'body':f"{me} Этап {j['name']}: {label}"})
            if j['status']=='completed' and j['conclusion']!='skipped' and j['id'] not in seen:
                seen.add(j['id']); api(f'/issues/{issue}/comments',{'body':f"{me} Этап {j['name']}: {'✅ готов' if j['conclusion']=='success' else '❌ '+j['conclusion']}"})
        if run['status']=='completed': break
    except Exception as e: print(e)
    time.sleep(45)
