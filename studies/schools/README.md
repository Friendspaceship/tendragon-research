# AI tools in schools

A qualitative reading exercise based on a public House of Lords exchange. The question is whether the minister described a unified approval list or a narrower certification proposal for higher-risk tools. The [opening packet](opening.json) presents one exchange. The [longer packet](sequence.json) puts it in the context of eight exchanges, including questions about certification, safeguards and evidence of effectiveness.

From the repository root, prepare the first reading:

```sh
python3 lab.py start .runs/schools-first studies/schools/opening.json --team human human --reviewer human
python3 lab.py packet .runs/schools-first
```

Have the two readers prepare their accounts separately. Submit each reader's local text to the assigned role using `python3 lab.py step .runs/schools-first ROLE --submit /path/to/reading.txt`, with role 1 or 2. Use the longer packet to ask which parts of the first reading should be amended or qualified. The packets are source materials and prepared questions. Findings from an independent reading round are still pending.

UK Parliament, House of Lords, *Artificial Intelligence Tools: Schools*, 26 October 2026, Hansard vol. 860, 2.52 pm. The packets contain edited summaries and marked short quotations. Contains Parliamentary information licensed under the Open Parliament Licence v3.0. [Official debate](https://hansard.parliament.uk/lords/2026-10-26/debates/BFD7956A-A455-46D7-A4F8-759400378B45/ArtificialIntelligenceToolsSchools) · [Licence](https://www.parliament.uk/site-information/copyright/open-parliament-licence/)
