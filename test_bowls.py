import copy,json,unittest
from datetime import datetime,timezone
import bowls
class BowlTests(unittest.TestCase):
 def event(self,final=False):
  return {'id':'1','season':{'year':2026},'date':'2026-12-16T02:00Z','status':{'type':{'completed':final,'description':'Final' if final else 'Scheduled'}},'competitions':[{'notes':[{'headline':'Frisco Football Classic'}],'competitors':[{'team':{'location':'North Texas'},'score':'35','homeAway':'away'},{'team':{'location':'Buffalo'},'score':'14','homeAway':'home'}]}]}
 def test_future_games_hide_scores_and_classic_is_included(self):
  g=bowls.parse([self.event()])[0];self.assertTrue(all(t['score'] is None for t in g['teams']));self.assertFalse(g['final'])
 def test_final_scores_and_deduplication(self):
  e=self.event(True);g=bowls.parse([e,e]);self.assertEqual(len(g),1);self.assertEqual([t['score'] for t in g[0]['teams']],[35,14])
 def test_wrong_season_is_excluded(self):
  e=self.event();e['season']['year']=2025;self.assertEqual(bowls.parse([e]),[])
 def test_failed_refresh_preserves_schedule(self):
  previous={'games':bowls.parse([self.event()]),'updated_at':'saved'}
  def unavailable(_):raise ValueError('Unavailable')
  result=bowls.update(previous,unavailable,datetime.now(timezone.utc));self.assertEqual(result['games'],previous['games']);self.assertEqual(result['updated_at'],'saved');self.assertIn('warning',result)
if __name__=='__main__':unittest.main()
