from dataclasses import dataclass


@dataclass(frozen=True)
class Article:
    article_id: str
    title: str
    category: str
    body: str


ARTICLES: list[Article] = [
    Article(
        "IT-001",
        "Password reset policy",
        "IT",
        "Employees can reset their password through the identity portal. If multi-factor authentication is unavailable, contact the service desk for identity verification before reset.",
    ),
    Article(
        "IT-002",
        "VPN troubleshooting",
        "IT",
        "VPN failures are commonly caused by expired credentials, blocked MFA prompts, or stale client sessions. Restart the VPN client, verify MFA, and check the status page before opening a ticket.",
    ),
    Article(
        "IT-003",
        "Laptop replacement eligibility",
        "IT",
        "Standard laptops are eligible for replacement after thirty-six months, device failure, or manager-approved role change requiring a different hardware profile.",
    ),
    Article(
        "IT-004",
        "Software installation requests",
        "IT",
        "Approved software is available in the self-service portal. Restricted software requires manager approval and security review before installation.",
    ),
    Article(
        "IT-005",
        "Email phishing response",
        "IT",
        "Report suspected phishing with the Report Phishing button. Do not click links, open attachments, or forward the message outside the security mailbox.",
    ),
    Article(
        "HR-001",
        "Annual leave policy",
        "HR",
        "Annual leave requests should be submitted in the HR portal at least five business days before the first day of absence. Manager approval is required.",
    ),
    Article(
        "HR-002",
        "Parental leave benefits",
        "HR",
        "Eligible employees may request parental leave after notifying HR and their manager. Documentation and expected leave dates must be submitted through the benefits portal.",
    ),
    Article(
        "HR-003",
        "Expense reimbursement",
        "HR",
        "Expense claims must include receipts, business purpose, cost center, and manager approval. Claims should be submitted within thirty days of the expense.",
    ),
    Article(
        "HR-004",
        "Remote work guidelines",
        "HR",
        "Hybrid and remote work arrangements depend on role eligibility, manager approval, secure network access, and compliance with local employment rules.",
    ),
    Article(
        "HR-005",
        "Payroll correction process",
        "HR",
        "Payroll discrepancies should be reported through the HR case portal with payslip details, affected pay period, and supporting documentation.",
    ),
    Article(
        "SEC-001",
        "Multi-factor authentication",
        "Security",
        "MFA is required for enterprise systems. Lost devices must be reported immediately so old authenticators can be revoked and identity can be reverified.",
    ),
    Article(
        "SEC-002",
        "Data classification",
        "Security",
        "Confidential data must be stored only in approved systems, shared with least privilege, and never copied to personal cloud storage or unmanaged devices.",
    ),
    Article(
        "FAC-001",
        "Badge access requests",
        "Facilities",
        "Badge access changes require manager approval and facilities validation. Temporary visitor access must include host name, location, and visit dates.",
    ),
    Article(
        "BEN-001",
        "Health benefits enrollment",
        "Benefits",
        "New hires must complete health benefits enrollment within the enrollment window. Qualified life events may allow mid-year changes with documentation.",
    ),
    Article(
        "TRN-001",
        "Mandatory compliance training",
        "Training",
        "Compliance training must be completed before the due date shown in the learning portal. Overdue training may restrict access to sensitive systems.",
    ),
]
