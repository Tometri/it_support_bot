# Limitations and escalation path

## Hallucination risk

This chatbot is deliberately scoped to a small, curated knowledge base. It can still produce wrong or incomplete answers when a user asks about a topic outside the approved documents, uses vague wording, or describes a unique enterprise scenario. Always check the answer against the official support documentation where accuracy matters.

## What the bot should not handle

- Security incidents or credential theft
- HR or payroll issues
- System outages that require incident management
- Requests involving privileged access, data exports, or legal hold workflows
- Anything that requires live troubleshooting with device logs, network tracing, or direct admin actions

## Escalation path

Route unresolved or sensitive cases to the IT help desk or service desk with the following information:

- User account and device name
- Exact error code or screenshot
- Time when the issue occurred
- Steps already attempted
- Whether the problem is limited to one user or multiple users

## Recommended controls

- Keep the knowledge base reviewed and approved by IT staff
- Log questions and answers so administrators can spot poor responses
- Use human review for all high-impact or security-sensitive issues
- Add an explicit "not enough information" fallback when no relevant document matches the query
