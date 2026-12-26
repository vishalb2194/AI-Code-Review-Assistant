import unittest
from reviewer.analyzer import analyze_python
class AnalyzerTests(unittest.TestCase):
 def test_valid(self): self.assertTrue(analyze_python("x=1")["valid_python"])
 def test_syntax(self): self.assertFalse(analyze_python("def f(:")["valid_python"])
 def test_eval(self): self.assertIn("PYSEC001",[x["id"] for x in analyze_python("x=eval(y)")["findings"]])
 def test_mutable_default(self): self.assertIn("PYBUG001",[x["id"] for x in analyze_python("def f(x=[]): return x")["findings"]])
 def test_bare_except(self): self.assertIn("PYBUG002",[x["id"] for x in analyze_python("try:\n x()\nexcept:\n pass")["findings"]])
 def test_secret_not_echoed(self): self.assertNotIn("very-secret-value",str(analyze_python('API_KEY="very-secret-value"')))
if __name__=="__main__":unittest.main()
