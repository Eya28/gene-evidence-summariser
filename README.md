# Gene evidence summariser

Retrieves public evidence for a gene from the Open Targets database (function, mouse
phenotypes, safety records, drugs) and asks a local language model to summarise it.
My example: METTL3, an RNA methyltransferase.

## How it works
1. Look up the gene's ID in Open Targets.
2. Download the evidence for four topics.
3. Give it to a local model (llama3.2 via Ollama) with the instruction to use only these facts.
4. Save the facts and the summary so they can be compared by hand.

## Run
1. Install [Ollama](https://ollama.com) and run `ollama pull llama3.2`.
2. Run `python3 summarise.py METTL3`. 

Output: `METTL3_facts.json` (what the model was given) and `METTL3_summary.md` (what it wrote).

## Findings for METTL3
- Open Targets returned no mouse, safety or drug records for METTL3. 
- "No data" does not mean "no evidence" and must not be read as "safe". Other sources
  should be checked.
- The small model skipped some of the requested citations, and listed biological functions
  under "Benefits" without saying whether targeting them helps or harms which shows the limitation of such model. 


