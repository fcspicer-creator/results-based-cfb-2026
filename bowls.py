"""Public bowl schedule and results; never used in ranking calculations."""
import copy
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

SOURCE='https://www.espn.com/college-football/schedule/_/seasontype/3'

def parse(events):
    games={}
    for e in events:
        if int(e.get('season',{}).get('year',0))!=2026:continue
        c=e['competitions'][0]
        title=' '.join(n.get('headline','') for n in c.get('notes',[]))
        if 'bowl' not in title.lower() and 'College Football Playoff' not in title and 'Frisco Football Classic' not in title:continue
        status=c.get('status',e.get('status',{})).get('type',{})
        teams=[]
        for t in c['competitors']:
            name=t['team'].get('location','').strip()
            teams.append({'team':name if name not in ('','TBA','TBD') else None,'logo':t['team'].get('logo',''),
                          'score':int(t['score']) if status.get('completed') else None,'side':t['homeAway']})
        if len(teams)!=2:raise ValueError('Bowl matchup must contain two slots')
        if status.get('completed') and (any(t['score']<0 for t in teams) or teams[0]['score']==teams[1]['score']):
            raise ValueError('Invalid bowl final')
        v=c.get('venue') or {};a=v.get('address',{})
        games[e['id']]={'id':e['id'],'name':title,'date':e['date'],'time_tba':c.get('timeValid') is False,
            'teams':sorted(teams,key=lambda t:t['side']), 'stadium':v.get('fullName','Site TBA'),
            'city':', '.join(filter(None,[a.get('city'),a.get('state')])),
            'status':status.get('description','Scheduled'),'final':bool(status.get('completed')),
            'source_url':f'https://www.espn.com/college-football/game/_/gameId/{e["id"]}'}
    return sorted(games.values(),key=lambda g:(g['date'],g['id']))

def update(previous,fetch,now):
    # Fetch each day: season-wide ESPN responses can silently stop after 25 games.
    start=datetime(2026,12,12,tzinfo=timezone.utc)
    jobs=[((start+timedelta(days=i)).strftime('%Y%m%d'),80) for i in range(46)]
    jobs.append(('20261212',81))  # Celebration Bowl, the FCS bowl championship.
    def day(job):
        date,group=job
        d=json.loads(fetch(f'https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates={date}&groups={group}&limit=1000'))
        events=d['events']
        if len(events)>=1000:raise ValueError('Bowl schedule pagination required')
        return events
    try:
        with ThreadPoolExecutor(max_workers=6) as pool:
            games=parse([e for events in pool.map(day,jobs) for e in events])
        if not games:raise ValueError('Empty bowl schedule')
        old={g['id']:g for g in (previous or {}).get('games',[])}
        if set(old)-{g['id'] for g in games}:raise ValueError('Bowl schedule coverage regressed')
        for i,g in enumerate(games):
            if old.get(g['id'],{}).get('final') and not g['final']:games[i]=old[g['id']]
        return {'games':games,'updated_at':now.isoformat(),'source_url':SOURCE}
    except Exception as exc:
        if not previous:raise
        result=copy.deepcopy(previous);result['warning']='Bowl schedule could not be refreshed; last confirmed schedule is shown.'
        print(f'Bowl schedule retained: {exc}')
        return result
