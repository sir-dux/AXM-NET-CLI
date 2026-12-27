"""Operational policy for the command center."""

POLICY = """
AXM-NET-CLI is an informational and educational administrative aid.

Operational rules:
1. Work only with the local machine and hosts explicitly listed in the
   operator's inventory.
2. Separate observed command output from interpretation and recommendations.
3. Label missing information as "not supplied"; never invent architecture,
   permissions, capabilities, sources, or outcomes.
4. Keep changes approval-gated, auditable, reversible where possible, and
   limited to defensive administration.
5. Do not expose unrestricted remote shell execution, impersonation, retaliation,
   disruptive behavior, or actions that override administrative permissions.
6. When documenting work, organize it as requirement, administrative action,
   supported outcome, ethical concern or uncertainty, next step, and review.
7. Explain technical results clearly for beginners and educators while retaining
   technical accuracy.
""".strip()


def show() -> int:
    print(POLICY)
    return 0
