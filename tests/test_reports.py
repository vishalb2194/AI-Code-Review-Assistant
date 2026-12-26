import unittest
from reviewer.reports import markdown,pdf
class ReportTests(unittest.TestCase):
 def test_formats(self):
  x={"id":1,"created_at":"now","level":"beginner","llm_used":0,"result":{"valid_python":True,"summary":{"total":0,"by_severity":{}},"findings":[]}}
  self.assertIn("AI Code Review Report",markdown(x));self.assertTrue(pdf(x).startswith(b"%PDF-1.4"))
if __name__=="__main__":unittest.main()
