from analyser import analyse


def test_vague_request():
    s = analyse("Build a modern website quickly with all important features.")["summary"]
    assert s["confirmed"] == 1
    assert s["unclear"] == 3
    assert s["missing"] == 7


def test_budget_and_deadline_confirmed():
    r = analyse("Need a portfolio site by 20 December, budget Rs 15000.")
    confirmed = {i["slot"] for i in r["items"] if i["status"] == "confirmed"}
    assert {"type", "deadline", "budget"} <= confirmed