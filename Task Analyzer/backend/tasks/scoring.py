from datetime import date

class CircularDependencyError(Exception):
    pass

def detect_cycle(tasks_by_id):
    visited = {}
    def dfs(node):
        if node not in tasks_by_id:
            return False
        if visited.get(node) == 'visiting':
            return True
        if visited.get(node) == 'done':
            return False
        visited[node] = 'visiting'
        for dep in tasks_by_id[node].get('dependencies', []):
            if dfs(dep):
                return True
        visited[node] = 'done'
        return False
    for nid in tasks_by_id:
        if dfs(nid):
            return True
    return False

def normalize(value, minv, maxv):
    if maxv == minv:
        return 0.0
    return max(0.0, min(1.0, (value - minv) / (maxv - minv)))

def compute_scores(tasks, weights=None, strategy='smart'):
    if weights is None:
        weights = {'urgency': 0.4,'importance': 0.3,'effort': 0.15,'dependency': 0.15}
    today = date.today()
    tasks_by_id={}
    for t in tasks:
        tid=str(t.get('id',t.get('title')))
        tasks_by_id[tid]={**t,'id':tid}
    if detect_cycle(tasks_by_id):
        raise CircularDependencyError('Circular dependency detected')
    urg, imps, effs, deps = [],[],[],[]
    for t in tasks_by_id.values():
        due=t.get('due_date')
        if due is None:
            days=365
        else:
            if isinstance(due,str):
                y,m,d=map(int,due.split('-'))
                from datetime import date as _d
                due=_d(y,m,d)
            days=(due-today).days
        urg.append(days)
        imps.append(t.get('importance',5))
        effs.append(max(0.1,float(t.get('estimated_hours',1.0))))
        deps.append(len(t.get('dependencies',[])))
    min_d,max_d=min(urg),max(urg)
    min_i,max_i=min(imps),max(imps)
    min_e,max_e=min(effs),max(effs)
    min_dp,max_dp=min(deps),max(deps)
    results=[]
    for t in tasks_by_id.values():
        days=t.get('due_date')
        u=1-normalize(max(-30,min(365,urg.pop(0))),-30,365)
        i=normalize(t.get('importance',5),min_i,max_i)
        e=1-normalize(float(t.get('estimated_hours',1)),min_e,max_e)
        d=normalize(len(t.get('dependencies',[])),min_dp,max_dp if max_dp!=min_dp else min_dp+1)
        w=dict(weights)
        if strategy=='fastest':
            w['effort']=0.4; w['importance']=0.15
        elif strategy=='impact':
            w['importance']=0.6; w['effort']=0.05
        elif strategy=='deadline':
            w['urgency']=0.7
        total=sum(w.values())
        for k in w: w[k]/=total
        score=u*w['urgency']+i*w['importance']+e*w['effort']+d*w['dependency']
        results.append({
            'id':t['id'],'title':t.get('title'),
            'due_date':t.get('due_date'),
            'estimated_hours':t.get('estimated_hours',1.0),
            'importance':t.get('importance',5),
            'dependencies':t.get('dependencies',[]),
            'score':round(score,4),
            'rationale':f"urgency={u:.2f}, importance={i:.2f}, effort={e:.2f}, dependency={d:.2f}"
        })
    results.sort(key=lambda x:x['score'], reverse=True)
    return results
