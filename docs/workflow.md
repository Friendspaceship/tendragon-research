# Research workflow

Use [`lab.py`](../lab.py) to prepare a round with a question, a source packet and separate roles for readers and a reviewer. Start with the [Schools example](../studies/schools/README.md) to see the manual workflow without sending material to a provider.

1. Choose a question and identify the edition and scope of the source.
2. Give the same assigned packet to each reader separately. Collect their first readings before sharing them.
3. Give the reviewer the readings and source packet. Ask for a specific objection or correction grounded in the source.
4. Keep the original reading and revision available. Record the author's decision and its reason.

A run's local files preserve submissions, review and decision. After the independent readings and review have been submitted, use `python3 lab.py board RUN_FOLDER list` to list open threads. Keep run folders on your machine and outside versioned material. Independent reading depends on how the operator distributes the packets and collects the responses.

Manual use needs no provider. The optional adapters in [`providers.py`](../providers.py) can send an assigned packet to a configured model. Use those routes only for material you're authorized to send there.

## Evidence and source recovery

[`evidence.py`](../evidence.py) checks whether proposed verbatim passages occur in a UTF-8 source and can check that the source has the expected SHA-256. A match establishes the passage's presence in the supplied text. Assess its meaning and whether the passage supports the claim separately.

[`recovery.py`](../recovery.py) reads saved search events and reports whether the references you specified were recovered. [`editions.py`](../editions.py) lets you compare exact matches with explicitly linked editions. Keep the exact edition linked to each scientific claim. [`contracts.py`](../contracts.py) checks the structure of study and result files.
