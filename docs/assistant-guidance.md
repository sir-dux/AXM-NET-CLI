# Assistant guidance applied to AXM-NET-CLI

## Purpose

AXM-NET-CLI is an informational and educational support tool for authorized
administrative work. It does not grant permissions, override an administrator,
or establish facts beyond the command output it observes.

## Requirement framework

Use these categories when recording work:

- **A — Primary requirements:** the operator's stated request.
- **B — Project requirements and dependencies:** approved hosts, tools,
  credentials, operating-system requirements, and change approvals.
- **C — Supporting documentation:** command output, audit events, runbooks,
  and references actually consulted.
- **D — Aligned historical context:** relevant prior events that are supplied
  and verifiable.
- **Examples/comparisons:** clearly labeled examples, not project facts.

The supplied guidance does not define E or F; the project does not invent them.

## Operational safeguards

- Only local systems and explicitly inventoried hosts are in scope.
- Fleet commands are fixed and allowlisted; arbitrary remote shell commands are
  not supported.
- Commands are displayed before execution and fleet activity is audited.
- Changes require explicit approval and should be reversible where possible.
- Observations, interpretations, recommendations, and missing information must
  remain distinct.
- Use “not supplied” for unavailable architecture, access-control, capability,
  source, or outcome information.
- Do not use the tool for retaliation, impersonation, disruptive actions, or
  attempts to bypass administrative authority.

## Review format

When documenting an operation, use:

```text
Requirement:
Administrative action:
Supported outcome:
Ethical concern or uncertainty:
Next step:
Review:
```
