from dataclasses import dataclass
from typing import List, Set, Dict, Any, Optional, Union

@dataclass
class Rule:
    """represents a logical rule in the knowledge base"""
    antecedents: List[str]
    consequent: str
    priority: int = 0  # used in tie-breaking
    name: str = "" # nice for tracing / debugging

class ForwardChainingEngine:
    def __init__(self, rules: List[Rule]):
        self.rules = rules # rules
        self.initial_facts: Set[str] = set() # need to keep the initial facts
        self.facts: Set[str] = set() # set of facts (initial + updates: working memory)
        self.trace: List[Dict[str, Any]] = [] # a list of dictionaries to keep track of the trace
        self._step = 0 # keep track of the step
        self._fact_step: Dict[str, int] = {f: 0 for f in self.facts} # helper table to track when each fact was added. All initial facts have step 0

    def assert_facts(self, initial: List[str]) -> None:
        """Store initial facts into the working memory."""
        self.facts.update(initial)
        self.initial_facts = set(self.facts) # save initial facts for bookkeeping

    def can_fire(self, rule: Rule) -> bool:
        """Return True if all antecedents are true and consequent not yet known. i.e. check if we can fire this rule"""
        return all(f in self.facts for f in rule.antecedents) and rule.consequent not in self.facts

    def build_agenda(self) -> List[Rule]:
        """Rules whose antecedents are known and whose consequent is new. i.e. these are the rules that we can fire"""
        return [r for r in self.rules if self.can_fire(r)]

    def select_rule(self, agenda: List[Rule]) -> Optional[Rule]:
        """ conflict resolution (tie-breaking). i.e. we are sorting the list of rules to fire. """
        if not agenda: # empty agenda!
            return None

        # policy: Pick the rule with the highest priority, if tied the most conditions, if tied the alphabetically earliest name
        agenda.sort(key = lambda r: (-r.priority, -len(r.antecedents), r.name))
        return agenda[0]


    def fire(self, rule: Rule):
        """ firing & tracing """
        self._step += 1 # the step the rule was fired
        self.facts.add(rule.consequent) # add the consequent to the working memory
        self._fact_step[rule.consequent] = self._step # show what step this consequent is added

        self.trace.append({
            "step": self._step, # step rules is used
            "rule": rule.name or repr(rule), # name of the rule
            "added": rule.consequent, # added consequent
            "because": list(rule.antecedents), # what antecedents are used
        })

    def run(self, max_steps: int = 10_000)->None:
        """ Fire rules as long as antecedents requirement is met. """
        
        while True:
            agenda = self.build_agenda() # build list of rules we can fire
            
            if not agenda:
                break # empty agenda. 

            rule = self.select_rule(agenda) # select a rule to fire based on the ordering
            
            if rule is None:
                break # no rule to fire   

            self.fire(rule) # fire the rule

            if self._step >= max_steps:
                # safety valve to avoid accidental infinite loops
                break

    def conclusions(self)->Dict[str, Union[List[str], List[Dict[str, Any]]]]:
        """ needed for the pytest """
        
        return {
            "derived_recs": [s for s in self.facts if s.startswith("recommend:")],
            "derived_specs": [s for s in self.facts if s.startswith("spec:")],
            "trace:": self.trace
        }

    def print_conclusion(self)->None:
        """ print conclusions. Order show when rules were fired"""

        print("\n")
        print("Initial facts given by the user:", ", ".join(self.initial_facts))
        print("Derived recommendations:", ", ".join([s for s in self.facts if s.startswith("recommend:")]))
        print("Derived specifications:", ", ".join([s for s in self.facts if s.startswith("spec:")]))
        print("\n")
        for t in self.trace:
            print(f"Step {t['step']}: {t['rule']} -> +{t['added']} because {t['because']}")

        
        