# Evidence checklist

There is no single required commit ID. A successful result has:

- A feature branch containing a focused version change.
- A reviewed diff and successful manifest format check.
- An annotated release tag naming a source revision.
- A separate faulty commit that makes the check fail.
- A revert commit that restores the valid state without rewriting earlier history.
- A short handover linking commands, observed results and limitations.

Do not claim that a source revert automatically rolls back a deployed application or restores a database. Those are separate operational actions.
