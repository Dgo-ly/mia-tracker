"""Validate published balances in integer kopecks, without director data."""
from datetime import datetime


def verify(data):
    current, previous = (datetime.strptime(data[k], "%d.%m.%Y") for k in ("date","priorDate"))
    orgs = data["orgs"]
    if current <= previous or len(orgs) != 5 or len({o["org"] for o in orgs}) != 5:
        raise ValueError("Check period and entities")
    for org in orgs:
        if not org["rows"] or len(org["prior"]) != 2:
            raise ValueError("Missing balances")
        if any(type(x) is not int or x < 0 for x in org["prior"]):
            raise ValueError("Invalid previous balance")
        for name, p, d in org["rows"]:
            if not name.strip() or any(type(x) is not int or x < 0 for x in (p,d)):
                raise ValueError("Invalid supplier balance")
        for i,k in enumerate(("p","d"),1):
            if sum(r[i] for r in org["rows"]) != org[k]:
                raise ValueError("Unbalanced entity")
