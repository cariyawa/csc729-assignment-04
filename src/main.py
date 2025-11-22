from kb_loader import load_rules
from engine import ForwardChainingEngine, Rule
from typing import List, Set, Dict, Any
from pathlib import Path


def ask_yes_no(prompt: str) -> bool:
    """Display the yes/no question"""

    while True:
        ans = input(f"{prompt} (y/n): ").strip().lower()
        
        if ans in ['y', 'yes']:
            return True
        elif ans in ['n', 'no']:
            return False
        
        print("Please enter y or n.")


def ask_choice(prompt: str, choices: List[str])->str:
    """Display the choice question"""

    print(prompt)
    
    for i, c in enumerate(choices, 1):
        print(f"{i}. {c}")
    
    while True:
        try:
            sel = int(input("Select option number: "))
            
            if 1 <= sel <= len(choices):
                return choices[sel - 1]
        except ValueError:
            pass
        print("Invalid input. Try again.")


def collect_initial_facts()->List[str]:
    initial_facts = []
    
    # budget
    budget = ask_choice("Select your budget level:", ["low", "medium", "high"])
    initial_facts.append(f"budget_{budget}")

    # yes/no questions
    if ask_yes_no("Do you need it to be portable?"):
        initial_facts.append("portable")

    if ask_yes_no("Do you need long battery life?"):
        initial_facts.append("long_battery")

    if ask_yes_no("Will you use it for gaming?"):
        initial_facts.append("gaming")

    if ask_yes_no("Will you use it for creative work (video, design, etc.)?"):
        initial_facts.append("creative_work")

    if ask_yes_no("Is it only for office work?"):
        initial_facts.append("office_only")

    if ask_yes_no("Do you travel often?"):
        initial_facts.append("travel_often")

    if ask_yes_no("Do you prefer a large screen?"):
        initial_facts.append("large_screen")

    if ask_yes_no("Do you need AI acceleration (GPU/NPU)?"):
        initial_facts.append("needs_ai_accel")

    # OS preference
    os_choice = ask_choice("Preferred operating system:", ["windows", "macos", "linux"])
    initial_facts.append(f"pref_os_{os_choice}")

    return initial_facts

def main():
    file_path = Path(__file__).parent/ "kb" / "laptop_rules.json"
    rules = load_rules(str(file_path)) # load rules
    eng = ForwardChainingEngine(rules)  # create engine with rules
    initial_facts = collect_initial_facts() # collect initial facts
    # ------------------------------------------------------------------------------------------
    # For testing only!!!

    #  initial_facts = ["budget_high","portable","long_battery","creative_work","large_screen","travel_often","needs_ai_accel","pref_os_macos"]
    # ------------------------------------------------------------------------------------------
    eng.assert_facts(initial_facts)  # assert facts
    eng.run()  # run the engine
    eng.print_conclusion() # print conclusions


if __name__ == "__main__":
    main()
    