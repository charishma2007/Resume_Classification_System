import os
import random
import pandas as pd

# Set deterministic seed for reproducibility
random.seed(42)

def generate_devops_resumes(count=48):
    intros = [
        "Results-oriented DevOps Engineer with over {exp} years of hands-on experience in automating, optimizing, and securing cloud infrastructure.",
        "Experienced DevOps Specialist with a proven track record of designing resilient CI/CD pipelines and scalable containerized environments.",
        "Passionate DevOps Engineer dedicated to streamlining software delivery lifecycles, reducing deployment friction, and enhancing system reliability.",
        "Senior DevOps and Site Reliability Engineer with extensive background in building automated cloud platforms, GitOps workflows, and observability suites.",
        "Dynamic DevOps Engineer skilled in bridge engineering between development and operations teams to accelerate product release velocities."
    ]
    
    cicd_tools = [
        "Jenkins, GitHub Actions, and GitLab CI",
        "GitLab CI/CD and ArgoCD for GitOps automated rollouts",
        "GitHub Actions, CircleCI, and Tekton pipelines",
        "Jenkins shared libraries and automated deployment pipelines with Spinnaker"
    ]
    
    iac_tools = [
        "Terraform and AWS CloudFormation for Infrastructure as Code (IaC)",
        "Terraform modules, Terragrunt, and Ansible playbooks",
        "declarative Terraform scripts and Ansible automation for multi-environment provisioning",
        "Pulumi and Terraform to orchestrate cloud resources reliably"
    ]
    
    k8s_skills = [
        "orchestrating microservices on Kubernetes (EKS, GKE) with Helm charts and Istio service mesh",
        "managing production Kubernetes clusters, configuring ingress controllers, and auto-scaling pods",
        "containerizing enterprise applications using Docker, deploying to Kubernetes, and managing secrets with HashiCorp Vault",
        "building fault-tolerant container workloads on Kubernetes, automating blue-green and canary deployments"
    ]
    
    monitoring_tools = [
        "Prometheus, Grafana, Alertmanager, and the ELK (Elasticsearch, Logstash, Kibana) stack",
        "Datadog, Prometheus, Grafana dashboards, and OpenTelemetry distributed tracing",
        "CloudWatch, New Relic, and Prometheus metrics for 24/7 proactive incident mitigation",
        "Grafana, Loki, Tempo, and Prometheus for unified logging and APM telemetry"
    ]
    
    achievements = [
        "Led the migration of legacy monolithic workloads into containerized Kubernetes microservices, slashing deployment cycle times by 65%.",
        "Designed and implemented zero-downtime canary deployment pipelines, reducing production incident rates by 40%.",
        "Engineered automated infrastructure provisioning with Terraform, reducing developer staging environment setup time from days to 15 minutes.",
        "Established centralized logging and real-time observability pipelines with Prometheus and Grafana, ensuring 99.99% system SLA uptime.",
        "Spearheaded DevSecOps initiatives by integrating SonarQube, Trivy, and Snyk security scans into the CI/CD pipeline.",
        "Optimized AWS cloud infrastructure spending through right-sizing compute instances and spot node provisioning, generating $120K annual cost savings."
    ]
    
    closing = [
        "Actively contributing to open-source DevOps utilities and staying current with modern cloud-native standards.",
        "Thriving in Agile and collaborative environments with cross-functional development, QA, and security teams.",
        "Dedicated to continuous integration best practices, infrastructure automation, and automated disaster recovery testing.",
        "Passionate about site reliability engineering (SRE), error budgets, and maintaining highly dependable enterprise systems."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        cicd = random.choice(cicd_tools)
        iac = random.choice(iac_tools)
        k8s = random.choice(k8s_skills)
        mon = random.choice(monitoring_tools)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 2) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {iac}, streamlining infrastructure lifecycle management across AWS and hybrid environments. "
            f"Expert in {cicd}, ensuring rapid, repeatable, and error-free software delivery. Highly experienced in {k8s}. "
            f"Robust monitoring and observability expertise utilizing {mon} to maintain peak platform health and rapid mean-time-to-recovery (MTTR). "
            f"Key accomplishments include: {ach1} Additionally, {ach2} {close}"
        )
        resumes.append(("DevOps Engineer", text))
    return resumes


def generate_data_engineer_resumes(count=48):
    intros = [
        "Strategic Data Engineer with over {exp} years of experience designing and managing robust enterprise data pipelines and analytics platforms.",
        "Seasoned Data Engineer with extensive expertise in building scalable ETL/ELT workflows, data lakehouses, and real-time streaming architectures.",
        "Data Engineer passionate about transforming massive unstructured and structured datasets into clean, reliable analytical assets.",
        "Senior Big Data Engineer skilled in architecting modern distributed data processing systems and high-throughput data pipelines.",
        "Results-focused Data Engineer adept at implementing cloud data warehouses, data governance frameworks, and data modeling strategies."
    ]
    
    etl_tools = [
        "Apache Spark, PySpark, and Apache Airflow for orchestration and batch processing",
        "Airflow DAG workflows, Spark streaming, and dbt (data build tool) for robust transformations",
        "AWS Glue, Apache Spark, and Prefect for end-to-end data pipeline management",
        "distributed computing with PySpark, Delta Lake, and Luigi workflow orchestration"
    ]
    
    streaming_tools = [
        "Apache Kafka and AWS Kinesis for real-time event streaming and ingestion",
        "Kafka clusters, Schema Registry, and Spark Structured Streaming for low-latency pipelines",
        "RabbitMQ and Kafka event streaming to feed real-time dashboards and machine learning pipelines",
        "high-throughput Kafka message brokers connected to downstream analytical stores"
    ]
    
    warehouse_tools = [
        "Snowflake, Google BigQuery, and AWS Redshift with optimized columnar partitioning and clustering",
        "Snowflake Data Cloud, PostgreSQL, and Databricks Lakehouse with Delta tables",
        "Databricks, Apache Iceberg, and AWS Redshift for multi-terabyte data warehousing",
        "Google BigQuery, ClickHouse, and modern dimensional modeling schemas (Star and Snowflake schemas)"
    ]
    
    achievements = [
        "Architected an automated ETL pipeline using Apache Spark and Airflow, processing over 10 TB of daily transaction records with sub-second latency.",
        "Designed and implemented a real-time event streaming platform with Apache Kafka, powering live analytics for 2 million active mobile users.",
        "Migrated legacy on-premise relational data warehouses to Snowflake and dbt, reducing query execution times by 75% and operational costs by 35%.",
        "Built centralized data lakehouse on Databricks utilizing Delta Lake, establishing ACID transactions and unified schema enforcement across 50+ source tables.",
        "Implemented automated data validation, quality checking, and anomaly alerts using Great Expectations and Airflow.",
        "Optimized complex SQL analytical transformations and materialized views, decreasing dashboard refresh latency from 45 minutes to 3 minutes."
    ]
    
    closing = [
        "Passionate about data mesh architecture, automated testing for data pipelines, and metadata governance.",
        "Collaborating closely with data scientists, BI analysts, and business stakeholders to drive data-driven decision making.",
        "Committed to clean code principles, robust error handling, and high-availability data infrastructure.",
        "Active participant in big data conferences and open-source distributed computing communities."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        etl = random.choice(etl_tools)
        stream = random.choice(streaming_tools)
        wh = random.choice(warehouse_tools)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 3) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {etl}, engineering reliable ingestion and data transformation workflows. "
            f"Specialized in event-driven streaming architectures with {stream}. Experienced in architecting enterprise cloud data warehouses on {wh}. "
            f"Strong command of advanced SQL, dimensional data modeling, database indexing, and performance tuning. "
            f"Notable career milestones include: {ach1} Furthermore, {ach2} {close}"
        )
        resumes.append(("Data Engineer", text))
    return resumes


def generate_cybersecurity_resumes(count=48):
    intros = [
        "Diligent Cybersecurity Analyst with over {exp} years of experience in threat intelligence, incident response, and network security operations.",
        "Certified Information Systems Security Professional with proven expertise in protecting enterprise infrastructure, cloud assets, and confidential data.",
        "Security Operations Center (SOC) Analyst skilled in proactive threat hunting, vulnerability management, and digital forensics.",
        "Senior Cybersecurity Engineer focused on building defensive security architectures, security automation, and compliance posture.",
        "Dedicated Cyber Defense Specialist adept at identifying security risks, mitigating zero-day exploits, and conducting penetration testing."
    ]
    
    siem_tools = [
        "Splunk Enterprise Security, IBM QRadar, and Microsoft Sentinel for real-time SIEM event correlation",
        "Splunk SIEM, Elastic Security, and Chronicle for automated log analysis and alert triage",
        "Microsoft Sentinel and Splunk dashboards to monitor security anomalies and suspicious network traffic",
        "QRadar and AlienVault SIEM for comprehensive log retention, correlation, and SOC ticketing"
    ]
    
    threat_tools = [
        "Wireshark packet analysis, Snort/Suricata IDS/IPS, and Zeek network monitoring",
        "CrowdStrike Falcon, SentinelOne, and Microsoft Defender for Endpoint (EDR) detection and isolation",
        "Nessus, Qualys, and OpenVAS for vulnerability scanning, CVE prioritization, and patch validation",
        "Burp Suite, Metasploit, and Nmap for penetration testing and web application vulnerability assessment"
    ]
    
    frameworks = [
        "NIST Cybersecurity Framework (CSF), MITRE ATT&CK matrix, ISO 27001, and CIS Controls",
        "SOC 2 compliance, GDPR, HIPAA data protection guidelines, and OWASP Top 10 mitigation",
        "MITRE ATT&CK framework mapping, Zero Trust architecture, and role-based access control (RBAC)",
        "NIST SP 800-53 security controls, incident handling lifecycle, and defense-in-depth principles"
    ]
    
    achievements = [
        "Spearheaded incident response for critical enterprise breaches, containing ransomware threats and reducing mean-time-to-detect (MTTD) by 50%.",
        "Implemented automated SIEM detection rules in Splunk and Sentinel, identifying APT activities and eliminating 80% of false-positive alerts.",
        "Executed comprehensive vulnerability scans and penetration tests across 500+ servers, discovering and remediating 40+ high-risk CVE vulnerabilities.",
        "Designed and deployed enterprise-wide Multi-Factor Authentication (MFA) and Zero Trust Network Access (ZTNA) policies.",
        "Led cross-functional phishing simulation campaigns and security awareness training, reducing employee click rates from 24% to 2.8%.",
        "Configured next-generation firewalls (Palo Alto Networks, Fortinet) and endpoint protection agents across hybrid cloud infrastructure."
    ]
    
    closing = [
        "Holding industry security certifications (CompTIA Security+, CEH, CISSP) with passion for continuous threat research.",
        "Dedicated to staying ahead of emerging ransomware tactics, nation-state threats, and social engineering vectors.",
        "Proven ability to communicate security risks and compliance requirements effectively to technical teams and executive leadership.",
        "Committed to rigorous post-incident forensic reviews and continual enhancement of defensive security playbooks."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        siem = random.choice(siem_tools)
        tools = random.choice(threat_tools)
        fw = random.choice(frameworks)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 1) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {siem}, leading 24/7 security monitoring, triage, and threat mitigation. "
            f"Expert in deploying and operating {tools} to safeguard hybrid enterprise perimeters. "
            f"Well-versed in governance standards including {fw}. "
            f"Demonstrated impact includes: {ach1} In addition, {ach2} {close}"
        )
        resumes.append(("Cybersecurity Analyst", text))
    return resumes


def generate_qa_resumes(count=48):
    intros = [
        "Detail-oriented QA / Automation Test Engineer with over {exp} years of experience designing robust test automation frameworks and ensuring software quality.",
        "Senior Software Development Engineer in Test (SDET) with strong expertise in end-to-end automated testing, API testing, and performance validation.",
        "Passionate Quality Assurance Engineer dedicated to elevating software excellence through modern test automation and continuous integration.",
        "Automation Test Lead adept at establishing test architectures for high-traffic web applications, microservices, and mobile platforms.",
        "Results-driven QA Automation Engineer proficient in functional, regression, integration, and load testing across agile delivery cycles."
    ]
    
    ui_tools = [
        "Selenium WebDriver with Java/Python, Cypress with TypeScript, and Playwright for fast cross-browser automation",
        "Cypress and Playwright test automation frameworks with modular Page Object Model (POM) design patterns",
        "Selenium Grid, Playwright, and TestNG for parallelized cross-browser and cross-platform regression test suites",
        "Playwright and Appium for unified web and mobile automation testing with automated screenshot reporting"
    ]
    
    api_tools = [
        "Postman, Newman, RestAssured, and PyTest for comprehensive REST API and schema validation testing",
        "RestAssured, Swagger API documentation, and Postman collections integrated into automated build pipelines",
        "PyTest API automation suites with mock services and contract testing using Pact",
        "Karate framework and Postman for automated integration and end-to-end API regression test execution"
    ]
    
    perf_tools = [
        "Apache JMeter and k6 for performance load testing, stress testing, and identifying database bottlenecks",
        "JMeter and Locust for simulating high-concurrency traffic spikes and evaluating API response latency",
        "k6 performance test scripts, Gatling, and Grafana dashboards for continuous load monitoring",
        "Apache JMeter for distributed load testing, benchmark profiling, and system endurance verification"
    ]
    
    achievements = [
        "Designed and implemented a hybrid test automation framework using Cypress and TypeScript, increasing automated test coverage from 30% to 92%.",
        "Integrated Selenium and Playwright test suites into Jenkins CI/CD pipelines, slashing QA regression testing cycles from 3 days to 45 minutes.",
        "Created an automated API test suite with RestAssured and Postman, preventing 150+ high-severity defects prior to production releases.",
        "Conducted extensive performance stress testing with Apache JMeter, pinpointing memory leaks and scaling capacity for 50,000 concurrent users.",
        "Authored comprehensive test plans, traceability matrices, and defect reports in Jira, fostering seamless engineering collaboration.",
        "Spearheaded Shift-Left testing practices and BDD implementations with Cucumber, aligning requirements across business and dev teams."
    ]
    
    closing = [
        "Passionate about test-driven development (TDD), behavior-driven development (BDD), and clean test code practices.",
        "Excels in collaborating with product managers and software engineers to deliver zero-defect software releases.",
        "Committed to exploratory testing alongside automated regression suites to guarantee exceptional user experiences.",
        "Continuously exploring next-generation test tooling and AI-driven quality assurance enhancements."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        ui = random.choice(ui_tools)
        api = random.choice(api_tools)
        perf = random.choice(perf_tools)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 4) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {ui}, delivering high-coverage test automation suites that run reliably across browsers. "
            f"Skilled in backend API validation using {api}. Experienced in performance and load testing using {perf}. "
            f"Strong knowledge of CI/CD integration, defect tracking in Jira, and Agile methodologies. "
            f"Key achievements include: {ach1} Furthermore, {ach2} {close}"
        )
        resumes.append(("QA / Automation Test Engineer", text))
    return resumes


def generate_uiux_resumes(count=48):
    intros = [
        "Creative and user-centric UI/UX Designer with over {exp} years of experience designing intuitive digital products, web apps, and mobile interfaces.",
        "Senior Product Designer passionate about translating complex user journeys into visually compelling, accessible, and delightful experiences.",
        "Lead UI/UX Designer with a strong track record of crafting scalable design systems and conducting rigorous user research.",
        "UX/UI Designer adept at bridging user needs with business goals through rapid wireframing, interactive prototyping, and data-informed design.",
        "Product Designer skilled in end-to-end design lifecycles, from user discovery and journey mapping to high-fidelity design and front-end developer handoff."
    ]
    
    design_tools = [
        "Figma, Adobe XD, and Sketch for high-fidelity UI design, component variants, and interactive clickable prototypes",
        "Figma design workflows, Auto Layout, interactive component variants, and design token libraries",
        "Figma, InVision, and Adobe Creative Suite (Photoshop, Illustrator) for comprehensive digital product design",
        "Figma, Principle, and Adobe XD for micro-interactions, motion design, and mobile-first responsive layouts"
    ]
    
    research_skills = [
        "user research methodologies including usability testing, user interviews, card sorting, and survey analysis",
        "qualitative interviews, heuristic evaluations, competitive bench-marking, and persona development",
        "moderated usability sessions, A/B testing analysis, and customer journey mapping",
        "contextual inquiry, UX audits, empathy mapping, and user testing using Maze and UserTesting.com"
    ]
    
    system_skills = [
        "building multi-brand design systems, tokenized UI component libraries, and WCAG 2.1 AA accessibility guidelines",
        "maintaining comprehensive Figma design systems, style guides, and developer handoff documentation with Zeplin and Storybook",
        "establishing modular component hierarchies, typography systems, color tokens, and responsive grid layouts",
        "creating accessible web interfaces complying with ADA and WCAG standards, verified through color contrast audits"
    ]
    
    achievements = [
        "Redesigned an enterprise SaaS application dashboard in Figma, increasing user engagement metrics by 45% and task completion rates by 38%.",
        "Built and maintained a scalable design system containing 200+ reusable components, accelerating cross-team product delivery by 50%.",
        "Conducted generative user research across 40+ key enterprise clients, uncovering critical friction points that guided the Q3 roadmap.",
        "Redesigned the mobile checkout onboarding flow, resulting in an 18% reduction in drop-off rates and $450K increased quarterly revenue.",
        "Collaborated seamlessly with frontend engineering teams, providing pixel-perfect design specs, CSS tokens, and responsive layout guidelines.",
        "Facilitated design sprint workshops with cross-functional stakeholders to align product vision and rapidly test wireframe concepts."
    ]
    
    closing = [
        "Passionate about modern typography, micro-interactions, dark mode aesthetics, and human-centered design principles.",
        "Strong advocate for digital accessibility (a11y), inclusive design, and continuous design iteration based on telemetry.",
        "Excels in fast-paced product environments, working hand-in-hand with product managers and engineers.",
        "Continuously active in design communities, design system conferences, and UX research mentorship."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        dt = random.choice(design_tools)
        rs = random.choice(research_skills)
        ss = random.choice(system_skills)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 2) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {dt}, creating intuitive user interfaces with pixel-perfect precision. "
            f"Deeply grounded in {rs} to validate concepts and drive evidence-based design iterations. "
            f"Specialized in {ss} to ensure unified visual identity and seamless developer handoffs. "
            f"Significant achievements include: {ach1} Additionally, {ach2} {close}"
        )
        resumes.append(("UI/UX Designer", text))
    return resumes


def generate_dba_resumes(count=48):
    intros = [
        "Accomplished Database Administrator (DBA) with over {exp} years of experience administering, securing, and tuning mission-critical enterprise database systems.",
        "Senior Database Administrator specializing in high availability, disaster recovery, query performance optimization, and large-scale data migrations.",
        "Dedicated DBA with deep expertise in managing relational and distributed database clusters in 24x7 high-throughput production environments.",
        "Database Administrator and Infrastructure Specialist proficient in PostgreSQL, Oracle, MySQL, and Microsoft SQL Server administration.",
        "Results-focused Database Administrator adept at automated backup strategies, replication topologies, database security, and schema management."
    ]
    
    db_engines = [
        "PostgreSQL, Oracle Database (12c/19c), and MySQL high-availability clusters",
        "PostgreSQL, MySQL, and Microsoft SQL Server with AlwaysOn Availability Groups",
        "Oracle Database with RAC (Real Application Clusters), Data Guard, and PostgreSQL",
        "PostgreSQL, Amazon RDS/Aurora, and MySQL with multi-region read replicas"
    ]
    
    tuning_skills = [
        "query execution plan analysis, index optimization (B-Tree, GiST, GIN), partitioning, and connection pool sizing (PgBouncer)",
        "AWR/ASH performance reports, execution plan tuning, memory buffer cache sizing, and lock contention resolution",
        "slow query log diagnostics, automated vacuuming configuration, and database indexing strategies",
        "profiling I/O bottlenecks, storage allocation optimization, and database parameter tuning for high concurrency"
    ]
    
    ha_skills = [
        "configuring streaming replication, automated failover with Patroni/Keepalived, and physical standby databases",
        "implementing Oracle Data Guard for disaster recovery, RMAN backup verification, and point-in-time recovery (PITR)",
        "designing automated backup and restore procedures with pgBackRest, AWS EBS snapshots, and logical export dumps",
        "multi-master clustering, cross-region replication, and zero-downtime database minor and major version upgrades"
    ]
    
    achievements = [
        "Administered 60+ production database instances supporting 10M+ daily transactions with 99.999% availability and zero data loss.",
        "Optimized slow SQL queries and missing indexes across core transactional tables, reducing query latency by 82% and CPU utilization by 40%.",
        "Spearheaded migration of 15 TB on-premise Oracle databases to Amazon RDS PostgreSQL with near-zero downtime.",
        "Engineered automated backup and disaster recovery drills utilizing RMAN and pgBackRest, slashing Recovery Time Objective (RTO) to under 15 minutes.",
        "Implemented database security hardening, TLS encryption at rest and in transit, and role-based privilege access auditing.",
        "Configured high-availability PostgreSQL clusters using Patroni, etcd, and HAProxy for automatic seamless failover."
    ]
    
    closing = [
        "Passionate about automated database maintenance scripts, telemetry monitoring, and proactive capacity planning.",
        "Experienced in working closely with backend engineering teams to review schemas and write high-performance queries.",
        "Dedicated to data integrity, compliance standards, and round-the-clock incident response in mission-critical deployments.",
        "Constantly evaluating emerging database engines, distributed SQL architectures, and cloud-native database innovations."
    ]
    
    resumes = []
    for i in range(count):
        exp = random.randint(3, 10)
        intro = random.choice(intros).format(exp=exp)
        dbs = random.choice(db_engines)
        tune = random.choice(tuning_skills)
        ha = random.choice(ha_skills)
        ach1 = achievements[i % len(achievements)]
        ach2 = achievements[(i + 3) % len(achievements)]
        close = random.choice(closing)
        
        text = (
            f"{intro} Proficient in {dbs}, ensuring optimal uptime, data integrity, and strict access controls. "
            f"Expert in {tune} to eliminate performance bottlenecks and scale throughput. "
            f"Specialized in high availability and disaster recovery architectures including {ha}. "
            f"Key accomplishments include: {ach1} Furthermore, {ach2} {close}"
        )
        resumes.append(("Database Administrator", text))
    return resumes


def main():
    csv_path = os.path.join(os.path.dirname(__file__), "Resume.csv")
    df_existing = pd.read_csv(csv_path)
    print(f"Existing dataset shape: {df_existing.shape}")
    print("Existing categories:\n", df_existing["Category"].value_counts())
    
    new_rows = []
    new_rows.extend(generate_devops_resumes(48))
    new_rows.extend(generate_data_engineer_resumes(48))
    new_rows.extend(generate_cybersecurity_resumes(48))
    new_rows.extend(generate_qa_resumes(48))
    new_rows.extend(generate_uiux_resumes(48))
    new_rows.extend(generate_dba_resumes(48))
    
    df_new = pd.DataFrame(new_rows, columns=["Category", "Resume"])
    print(f"Generated {len(df_new)} new resume rows across 6 new categories.")
    
    # Combine existing and new data
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    
    # Save back to Resume.csv
    df_combined.to_csv(csv_path, index=False)
    print(f"Updated Resume.csv saved! New shape: {df_combined.shape}")
    print("Combined categories:\n", df_combined["Category"].value_counts())

if __name__ == "__main__":
    main()
