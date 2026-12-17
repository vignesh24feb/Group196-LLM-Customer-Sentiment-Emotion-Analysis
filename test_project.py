import unittest
from analyzer import preprocess,_validate
class Tests(unittest.TestCase):
 def test_preprocessing(self):
  x=[{'conversation_id':'a','messages':[{'speaker':'customer','text':' hi '},{'speaker':'agent','text':None}]},{'conversation_id':'a','messages':[{'speaker':'customer','text':'duplicate'}]}]
  self.assertEqual(preprocess(x),[{'conversation_id':'a','messages':[{'speaker':'customer','text':'hi'}]}])
 def test_escalation_requires_evidence(self):
  row={'conversation_id':'x','messages':[{'speaker':'customer','text':'Unresolved three times'}]}
  d={'message_analysis':[{'sentiment':'Negative','emotion':'frustration','confidence':.8,'evidence':'Unresolved'}],'conversation_sentiment':'Negative','sentiment_trend':'unchanged','issue_category':'billing','escalation_flag':True,'escalation_reason':'repeated contacts','escalation_evidence':[],'conditional_acceptance':False,'summary':'Issue remains open'}
  with self.assertRaises(ValueError):_validate(d,row)
if __name__=='__main__':unittest.main()
