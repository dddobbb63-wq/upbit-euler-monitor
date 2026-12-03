import json
import unittest
from unittest.mock import patch

from flow_ledger import decision, summarize, verified_remote_index

T = 1800000


def prediction(now, changed=True):
    a='KRW-A'; b='KRW-B'
    return {'cutoff':T,'generated_at':now,'rows':[
        {'asset':a,'flow_bonus':0.,'flow_status':'observed','book_status':'observed'},
        {'asset':b,'flow_bonus':4.,'flow_status':'observed','book_status':'observed'},
        {'asset':'KRW-C','flow_bonus':None,'flow_status':'unavailable','book_status':'unavailable'},
    ],'status':'ready','rankings':{'domestic_all':[a],'domestic_common':[a],
        'flow_common':[b if changed else a]}, 'competitive':True,'rank_changed':changed}


class LedgerTest(unittest.TestCase):
    def entry(self, artifact, pub, changed=True):
        data={'raw':1}
        with patch('flow_ledger.assemble',return_value=prediction(T+1,changed)):
            m=decision(data,T+1)
        return dict(snapshot=data,decision=m,receipt=dict(artifact_id=artifact,published_at=pub,
                                                          sha256='sha256:'+'a'*64))

    def test_one_earliest_cutoff_regardless_of_input_order(self):
        early,late=self.entry(2,T+2),self.entry(1,T+3)
        with patch('flow_ledger.assemble',return_value=prediction(T+1)):
            out=summarize([late,early,early])
        self.assertEqual(out['kept_artifacts'],[2])
        self.assertEqual(out['unique_cutoffs'],1)
        self.assertEqual(out['duplicate_receipts_ignored'],1)
        self.assertEqual(out['states'],{'different_picks':1})
        self.assertEqual(out['distinct_changed_days'],1)
        self.assertEqual(early['decision']['rows'][2]['reason'],'not_comparable_data_not_verified')

    def test_tampering_and_late_publication_fail(self):
        v=self.entry(1,T+601)
        with self.assertRaisesRegex(ValueError,'chronology'):
            summarize([v])
        v=self.entry(1,T+2);v['decision']['status']='same_pick'
        with patch('flow_ledger.assemble',return_value=prediction(T+1)):
            with self.assertRaisesRegex(ValueError,'reproduce'):
                summarize([v])

    def test_same_picks_are_not_changed_samples(self):
        v=self.entry(1,T+2,False)
        with patch('flow_ledger.assemble',return_value=prediction(T+1,False)):
            out=summarize([v])
        self.assertEqual(out['states'],{'same_pick':1})
        self.assertEqual(out['distinct_changed_days'],0)
        self.assertFalse(out['promotion_allowed'])

    def test_remote_index_only_counts_verified_default_branch_publication(self):
        valid = dict(id=2, repository={'id': 6}, head_repository={'id': 6},
                     head_branch='main', event='schedule', conclusion='success',
                     path='.github/workflows/flow-decision-ledger.yml', run_started_at='1970-01-21T20:00:00Z')
        others = [dict(valid,id=3,event='pull_request'),dict(valid,id=4,head_repository={'id':7})]
        local = self.entry(9,T+2)
        from datetime import datetime,timezone
        t = lambda n: datetime.fromtimestamp(n,timezone.utc).isoformat()
        valid['run_started_at'] = t(T)
        receipt = dict(id=9,digest='sha256:'+'a'*64,created_at=t(T+1))
        members = {k:json.dumps(local[k]).encode() for k in ('snapshot','decision')}
        members = {k+'.json':v for k,v in members.items()}
        with patch('flow_ledger.assemble',return_value=prediction(T+1)), \
             patch('flow_ledger.api',side_effect=[{'id':6,'default_branch':'main'},
                                                  {'workflow_runs':others+[valid]}]), \
             patch('flow_ledger.artifacts',return_value=[receipt]) as artifacts, \
             patch('flow_ledger.download',return_value=(receipt,b'zip')), \
             patch('flow_ledger.members',return_value=members):
            out=verified_remote_index('owner/repo',1)
        self.assertEqual(artifacts.call_count,1)
        self.assertEqual(out['kept_artifacts'],[9])
        self.assertEqual(out['excluded'],{'nonproduction_capture_workflow':2})
