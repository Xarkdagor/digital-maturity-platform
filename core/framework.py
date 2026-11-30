"""Maturity framework: dimensions, sub-areas, survey questions, levels and initiatives.

Everything the rest of the app needs to know about *what we measure* lives here,
so the framework can be changed without touching scoring or UI code.
"""

# --- 1. Dimensions -> sub-areas -> survey questions (each answered 1-5) -------------
FRAMEWORK = {
    "People": {
        "Digital skills": [
            "Most staff are confident using the digital tools their job requires.",
            "Staff receive regular training on new digital tools.",
            "We can hire or develop digital talent when we need it, including outside metro cities.",
            "Employees know where to get help when a digital tool fails.",
        ],
        "Change readiness": [
            "Staff understand why digital changes are being made.",
            "Employees are involved in the design of new ways of working.",
            "Past digital changes were adopted with little resistance.",
            "There are clear channels to give feedback on changes.",
        ],
        "Leadership and culture": [
            "Senior leaders actively sponsor digital initiatives.",
            "There is a funded digital strategy with named owners, aligned to national programmes such as Digital India where relevant.",
            "Experimentation and learning from failure are encouraged.",
            "Digital goals are part of performance reviews.",
        ],
        "Collaboration": [
            "Teams share information through common digital platforms.",
            "Remote and hybrid work is well supported, including reliable connectivity for staff outside metro cities.",
            "Cross-department projects run smoothly.",
            "Knowledge is documented and easy to find.",
        ],
    },
    "Process": {
        "Process automation": [
            "Routine tasks are automated rather than done by hand.",
            "Approvals and workflows run in digital systems, not paper or email.",
            "Processes are documented and regularly reviewed.",
            "GST invoices and e-way bills are generated from our systems without manual re-entry.",
        ],
        "Data-driven decisions": [
            "Decisions are backed by data and dashboards.",
            "Key performance indicators are defined and tracked.",
            "Data is trusted and consistent across teams.",
            "Staff can get the data they need without long waits.",
        ],
        "Customer experience": [
            "Customers can complete key tasks digitally, including UPI payments and in their regional language.",
            "Customer feedback is collected and acted on digitally.",
            "Service quality is measured in near real time.",
            "Customer data is joined up across touchpoints.",
        ],
        "Governance and agility": [
            "We have clear policies for personal data that meet the Digital Personal Data Protection (DPDP) Act, 2023.",
            "New initiatives can move from idea to pilot quickly.",
            "Digital projects have clear owners and success measures.",
            "Risks of digital change are reviewed regularly.",
        ],
    },
    "Technology": {
        "Cloud and infrastructure": [
            "Core systems run on modern, scalable infrastructure.",
            "Cloud services are used where they make sense, with data hosted in India where required.",
            "Systems have high availability and tested backups.",
            "Legacy systems are being retired or modernised.",
        ],
        "Data and analytics platforms": [
            "Data is stored in a central, well-managed platform.",
            "Analytics and reporting tools are widely available.",
            "Advanced analytics or AI are used in some processes.",
            "Data quality is monitored and improved.",
        ],
        "Cybersecurity": [
            "Access to systems is controlled and regularly reviewed.",
            "Staff receive security awareness training.",
            "Security incidents are detected and reported as required by CERT-In directions (within 6 hours).",
            "Security is considered when new tools are chosen.",
        ],
        "Integration and tooling": [
            "Systems exchange data automatically through APIs, e.g. with GST, banking and e-KYC services.",
            "Teams have the right software for their work.",
            "Duplicate or overlapping tools are rationalised.",
            "New tools can be added without major disruption.",
        ],
    },
}

DIMENSIONS = list(FRAMEWORK.keys())

# --- 2. Maturity levels (lower bound of each band on the 1-5 scale) ---------------
LEVELS = [
    (1.0, "Initial", "Ad hoc, mostly manual, depends on individuals."),
    (2.0, "Developing", "Pockets of good practice, not yet consistent."),
    (3.0, "Defined", "Standard practices exist and are widely followed."),
    (4.0, "Managed", "Measured, controlled and improved with data."),
    (4.5, "Optimised", "Continuously improving and a source of advantage."),
]

LEVEL_NAMES = [name for _, name, _ in LEVELS]


def level_for(score: float) -> str:
    """Return the maturity level name for a 1-5 score."""
    name = LEVELS[0][1]
    for lower, level_name, _ in LEVELS:
        if score >= lower:
            name = level_name
    return name


def level_description(name: str) -> str:
    return next(desc for _, n, desc in LEVELS if n == name)


# --- 3. Initiatives: what we recommend when a sub-area falls short -----------------
# effort / impact: 1 (low) to 5 (high). hours_saved: staff hours saved per week at full
# closure of the gap. cost: one-off cost estimate in Indian rupees (INR). change_action: the
# people-side step that makes the change stick.
INITIATIVES = {
    "Digital skills": dict(
        title="Role-based digital skills programme (e.g. NASSCOM FutureSkills Prime courses)", effort=2, impact=4,
        hours_saved=40, cost=250000,
        change_action="Run short role-based training and name a digital champion per team."),
    "Change readiness": dict(
        title="Change-readiness and communication plan in English and regional languages", effort=2, impact=4,
        hours_saved=20, cost=150000,
        change_action="Explain the 'why', involve staff early and set up a feedback channel."),
    "Leadership and culture": dict(
        title="Digital leadership sponsorship and strategy", effort=3, impact=5,
        hours_saved=30, cost=500000,
        change_action="Appoint an executive sponsor and link digital goals to reviews."),
    "Collaboration": dict(
        title="Shared collaboration and knowledge platform", effort=2, impact=3,
        hours_saved=50, cost=350000,
        change_action="Move team knowledge to one platform and train teams to use it."),
    "Process automation": dict(
        title="Workflow automation including GST e-invoicing and e-way bill integration", effort=3, impact=5,
        hours_saved=120, cost=1000000,
        change_action="Involve process owners in mapping steps before automating them."),
    "Data-driven decisions": dict(
        title="KPI framework and self-service dashboards", effort=3, impact=4,
        hours_saved=60, cost=650000,
        change_action="Agree KPIs with managers and train them to read dashboards."),
    "Customer experience": dict(
        title="Digital customer channels with UPI payments and regional-language support", effort=4, impact=4,
        hours_saved=70, cost=1300000,
        change_action="Pilot with one customer group and publish early results."),
    "Governance and agility": dict(
        title="DPDP Act compliance and digital governance framework", effort=2, impact=3,
        hours_saved=24, cost=400000,
        change_action="Publish simple policies and a clear route from idea to pilot."),
    "Cloud and infrastructure": dict(
        title="Cloud migration of priority systems to India-region (MeitY-empanelled) cloud", effort=5, impact=5,
        hours_saved=100, cost=2800000,
        change_action="Communicate downtime plans and train IT staff on cloud operations."),
    "Data and analytics platforms": dict(
        title="Central data platform and analytics tooling", effort=4, impact=5,
        hours_saved=90, cost=2000000,
        change_action="Appoint data owners and train analysts on the new platform."),
    "Cybersecurity": dict(
        title="Access control, CERT-In-ready incident response and security awareness", effort=2, impact=5,
        hours_saved=16, cost=400000,
        change_action="Run phishing simulations and short awareness sessions for all staff."),
    "Integration and tooling": dict(
        title="API integration with GST, banking and e-KYC services; tool rationalisation", effort=4, impact=4,
        hours_saved=80, cost=1400000,
        change_action="Consult users before retiring tools and provide migration support."),
}

# ADKAR change-management stage, chosen from the sub-area score.
ADKAR_STAGES = [
    (1.0, "Awareness", "Build awareness of why the change is needed."),
    (2.0, "Desire", "Build desire: show what is in it for staff."),
    (3.0, "Knowledge and Ability", "Train people and give them time to practise."),
    (4.0, "Reinforcement", "Reinforce: recognise successes and lock in habits."),
]


def adkar_stage(score: float) -> str:
    stage = ADKAR_STAGES[0][1]
    for lower, name, _ in ADKAR_STAGES:
        if score >= lower:
            stage = name
    return stage


def all_questions():
    """Yield (question_id, dimension, subarea, text) for every question."""
    qid = 0
    for dim, subs in FRAMEWORK.items():
        for sub, questions in subs.items():
            for text in questions:
                qid += 1
                yield qid, dim, sub, text
