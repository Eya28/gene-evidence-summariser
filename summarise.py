# Gene summary: look up a gene in a public database, then ask an AI to summarise it.
# Run it with:  python summarise.py METTL3

import json
import sys
import urllib.request

gene = sys.argv[1] if len(sys.argv) > 1 else "METTL3"   # the gene name you typed


def ask(address, message):
    """Send a message to a website and return its answer (this is the only function)."""
    request = urllib.request.Request(
        address, json.dumps(message).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(request, timeout=600))


DATABASE = "https://api.platform.opentargets.org/api/v4/graphql"

# STEP 1: find the gene's ID number in the database
question = """query($name: String!) {
  search(queryString: $name, entityNames: ["target"], page: {index: 0, size: 5}) {
    hits { id name }
  }
}"""
answer = ask(DATABASE, {"query": question, "variables": {"name": gene}})
hits = answer["data"]["search"]["hits"]
gene_id = [h["id"] for h in hits if h["name"].upper() == gene.upper()][0]

# STEP 2: ask the database what it knows about that ID
question = """query($id: String!) {
  target(ensemblId: $id) {
    functionDescriptions
    mousePhenotypes { modelPhenotypeLabel }
    safetyLiabilities { event }
    drugAndClinicalCandidates { rows { maxClinicalStage drug { name } } }
  }
}"""
answer = ask(DATABASE, {"query": question, "variables": {"id": gene_id}})
target = answer["data"]["target"]

# STEP 3: put the facts into labelled boxes ("no data" if a box is empty)
facts = {
    "FUNCTION": target["functionDescriptions"] or "no data",
    "MOUSE": [p["modelPhenotypeLabel"] for p in target["mousePhenotypes"] or []] or "no data",
    "SAFETY": target["safetyLiabilities"] or "no data",
    "DRUGS": (target["drugAndClinicalCandidates"] or {}).get("rows") or "no data",
}

# STEP 4: ask the AI (running on your computer) to summarise ONLY these facts
instructions = (
    f"Summarise the benefits and risks of targeting {gene}. Use ONLY the facts below. "
    "End every sentence with the label of its box, for example [MOUSE]. "
    "If a box says 'no data', say so.\n\n" + json.dumps(facts, indent=1))
reply = ask("http://localhost:11434/api/generate",
            {"model": "llama3.2", "prompt": instructions, "stream": False})

# STEP 5: save the facts and the summary so you can compare them
json.dump(facts, open(f"{gene}_facts.json", "w"), indent=2)
open(f"{gene}_summary.md", "w").write(reply["response"] + "\n")
print(reply["response"])
