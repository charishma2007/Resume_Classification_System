from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def create_resume_pdf(filename, name, title, email, summary, skills, experience):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, name)
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 70, f"{title} | Email: {email} | Location: San Francisco, CA")
    
    c.setLineWidth(1)
    c.line(50, height - 80, width - 50, height - 80)
    
    y = height - 105
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Professional Summary")
    y -= 18
    c.setFont("Helvetica", 10)
    for line in summary:
        c.drawString(50, y, line)
        y -= 14
        
    y -= 10
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Core Technical Skills")
    y -= 18
    c.setFont("Helvetica", 10)
    for line in skills:
        c.drawString(50, y, line)
        y -= 14
        
    y -= 10
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Professional Experience")
    y -= 18
    for job in experience:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, job["role_company"])
        y -= 14
        c.setFont("Helvetica", 10)
        for bullet in job["bullets"]:
            c.drawString(60, y, f"• {bullet}")
            y -= 14
        y -= 8
        
    c.save()
    print(f"Generated PDF: {filename}")

os.makedirs("sample_resumes", exist_ok=True)

# 1. DevOps Engineer
create_resume_pdf(
    "sample_resumes/devops_engineer_sample.pdf",
    "Marcus Vance",
    "Senior DevOps Engineer",
    "marcus.vance@cloudops-example.com",
    [
        "Experienced DevOps Specialist with over 6 years of expertise building automated CI/CD pipelines,",
        "orchestrating production Kubernetes clusters, and codifying infrastructure with Terraform."
    ],
    [
        "Cloud & Infrastructure: AWS, Docker, Kubernetes (EKS), Terraform, Helm, Linux, Bash",
        "CI/CD & Automation: Jenkins, GitHub Actions, GitLab CI, ArgoCD, Ansible",
        "Observability: Prometheus, Grafana, Alertmanager, ELK Stack, Datadog"
    ],
    [
        {
            "role_company": "Lead DevOps Engineer | CloudScale Systems (2021 - Present)",
            "bullets": [
                "Architected multi-region Kubernetes clusters with Helm and ArgoCD GitOps pipelines.",
                "Engineered automated Terraform IaC modules reducing deployment times by 65%.",
                "Built full-stack observability with Prometheus and Grafana for 99.99% uptime."
            ]
        }
    ]
)

# 2. Cybersecurity Analyst
create_resume_pdf(
    "sample_resumes/cybersecurity_analyst_sample.pdf",
    "Elena Rostova",
    "Cybersecurity Analyst & SOC Lead",
    "elena.rostova@secops-example.com",
    [
        "Certified Cybersecurity Analyst with 5+ years specializing in Security Operations Center (SOC) analysis,",
        "SIEM threat intelligence correlation, vulnerability assessment, and proactive incident response."
    ],
    [
        "Security Operations: SIEM, Splunk, Microsoft Sentinel, Wireshark, SOC Triage",
        "Offensive & Defensive: Penetration Testing, Metasploit, Burp Suite, Nessus, Firewalls",
        "Standards & Frameworks: NIST CSF, MITRE ATT&CK, ISO 27001, OWASP Top 10"
    ],
    [
        {
            "role_company": "Senior SOC Analyst | CyberShield Defense (2020 - Present)",
            "bullets": [
                "Led incident response and digital forensics across enterprise hybrid cloud environments.",
                "Configured Splunk SIEM alert correlation rules reducing false alarms by 75%.",
                "Conducted regular vulnerability assessments with Nessus and remediated CVE risks."
            ]
        }
    ]
)

# 3. UI/UX Designer
create_resume_pdf(
    "sample_resumes/uiux_designer_sample.pdf",
    "Jordan Hayes",
    "Lead UI/UX Product Designer",
    "jordan.hayes@design-example.com",
    [
        "User-centered UI/UX Designer with 6+ years creating intuitive, beautiful digital interfaces.",
        "Specialized in design systems, high-fidelity Figma prototyping, wireframing, and user research."
    ],
    [
        "Design Tools: Figma, Adobe XD, Sketch, InVision, Illustrator, Photoshop",
        "Methodologies: User Research, Usability Testing, Wireframing, Prototyping, Design Systems",
        "Frontend Knowledge: HTML5, CSS3, Responsive Design, Design Tokens, WCAG Accessibility"
    ],
    [
        {
            "role_company": "Lead Product Designer | Studio Pixel & Co. (2021 - Present)",
            "bullets": [
                "Spearheaded comprehensive enterprise SaaS dashboard redesign in Figma improving retention by 42%.",
                "Built accessible multi-brand design system with 250+ modular components and tokens.",
                "Conducted qualitative usability testing sessions with 50+ enterprise users."
            ]
        }
    ]
)
