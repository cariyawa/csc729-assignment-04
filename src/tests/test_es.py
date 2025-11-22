import json
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1])) # add src to the current path

from engine import ForwardChainingEngine
from engine import Rule
from kb_loader import load_rules

@pytest.fixture(scope="function")
def engine():
    # """Create one engine instance for all tests."""
    file_path = str(Path(__file__).resolve().parents[1]/ "kb" / "laptop_rules.json")
    rules = load_rules(file_path)
    return ForwardChainingEngine(rules)

def load_test_cases():
    """Load test cases from the JSON file."""
    file_path = str(Path(__file__).parent / "test_cases.json")
    
    with open(file_path, "r") as f:
        return json.load(f)


@pytest.mark.parametrize("case", load_test_cases())
def test_forward_chaining_json(engine, case):
    """Generic test that uses JSON-driven inputs."""
   
    facts = set(case["facts"])
    derived_recs = set(case["derived_recs"])
    derived_specs = set(case["derived_specs"])
    

    engine.assert_facts(facts)
    engine.run()
    result = engine.conclusions()

    assert derived_recs == set(result["derived_recs"]), f"Failed in case {case['id']}"
    assert derived_specs == set(result["derived_specs"]), f"Failed in case {case['id']}"

