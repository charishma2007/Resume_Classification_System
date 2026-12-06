import re
from typing import Dict, List, Set, Tuple

# Comprehensive taxonomy of skills mapped to categories
SKILL_TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": [r"\bpython\b", r"\bpy\b"],
        "JavaScript": [r"\bjavascript\b", r"\bjs\b"],
        "TypeScript": [r"\btypescript\b", r"\bts\b"],
        "Java": [r"\bjava\b(?!\s*script)"],
        "C++": [r"(?<![a-zA-Z0-9])c\+\+(?![a-zA-Z0-9])", r"\bcpp\b"],
        "C#": [r"(?<![a-zA-Z0-9])c#(?![a-zA-Z0-9])", r"\bcsharp\b"],
        "C": [r"(?<![a-zA-Z0-9])c(?![a-zA-Z0-9\+#])"],
        "Go": [r"\bgolang\b", r"\bgo\s+lang\b", r"(?<=\b)(?<![a-zA-Z])go(?=\s+(?:developer|backend|code|programming|concurrency|routines))"],
        "Rust": [r"\brust\b"],
        "Ruby": [r"\bruby\b"],
        "PHP": [r"\bphp\b"],
        "Swift": [r"\bswift\b"],
        "Kotlin": [r"\bkotlin\b"],
        "Dart": [r"\bdart\b"],
        "Scala": [r"\bscala\b"],
        "R": [r"\br\s+(?:programming|scripting|language)\b", r"\bprogramming\s+in\s+r\b"],
        "SQL": [r"\bsql\b(?!\s*server)"],
        "HTML5": [r"\bhtml5?\b"],
        "CSS3": [r"\bcss3?\b", r"\bsass\b", r"\bscss\b"],
        "Bash/Shell": [r"\bbash\b", r"\bshell\s+script(?:ing)?\b", r"\bpowershell\b"],
    },
    "Frameworks & Libraries": {
        "React": [r"\breact(?:\.js|js)?\b"],
        "Next.js": [r"\bnext(?:\.js|js)?\b"],
        "Node.js": [r"\bnode(?:\.js|js)?\b"],
        "Express.js": [r"\bexpress(?:\.js|js)?\b"],
        "Vue.js": [r"\bvue(?:\.js|js)?\b"],
        "Angular": [r"\bangular(?:\.js|js)?\b"],
        "FastAPI": [r"\bfastapi\b"],
        "Flask": [r"\bflask\b"],
        "Django": [r"\bdjango\b"],
        "Spring Boot": [r"\bspring\s*boot\b", r"\bspring\s*framework\b"],
        "ASP.NET": [r"\basp\.net\b", r"\b\.net\s*core\b", r"\bdotnet\b"],
        "Flutter": [r"\bflutter\b"],
        "React Native": [r"\breact[\s-]native\b"],
        "Tailwind CSS": [r"\btailwind(?:\s*css)?\b"],
        "Redux": [r"\bredux\b", r"\bredux[\s-]toolkit\b"],
        "GraphQL": [r"\bgraphql\b"],
        "REST API": [r"\brestful\b", r"\brest\s*api(?:s)?\b", r"\brest\s*architecture\b"],
    },
    "Databases & Storage": {
        "PostgreSQL": [r"\bpostgres(?:ql)?\b"],
        "MySQL": [r"\bmysql\b"],
        "MongoDB": [r"\bmongo(?:db)?\b"],
        "Redis": [r"\bredis\b"],
        "Elasticsearch": [r"\belasticsearch\b", r"\belastic\s+search\b"],
        "SQLite": [r"\bsqlite3?\b"],
        "Cassandra": [r"\bcassandra\b"],
        "DynamoDB": [r"\bdynamodb\b"],
        "Oracle DB": [r"\boracle(?:\s*db|\s*database)?\b"],
        "SQL Server": [r"\bsql\s*server\b", r"\bmssql\b"],
        "Firebase": [r"\bfirebase\b", r"\bfirestore\b"],
    },
    "Cloud & DevOps": {
        "AWS": [r"\baws\b", r"\bamazon\s+web\s+services\b", r"\bec2\b", r"\bs3\b", r"\blambda\b"],
        "Azure": [r"\bazure\b", r"\bmicrosoft\s+azure\b"],
        "GCP": [r"\bgcp\b", r"\bgoogle\s+cloud(?:platform)?\b"],
        "Docker": [r"\bdocker\b"],
        "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
        "Terraform": [r"\bterraform\b"],
        "Ansible": [r"\bansible\b"],
        "CI/CD": [r"\bci[\/\s_-]?cd\b", r"\bcontinuous\s+integration\b"],
        "Jenkins": [r"\bjenkins\b"],
        "GitHub Actions": [r"\bgithub\s*actions\b"],
        "GitLab CI": [r"\bgitlab\s*ci\b"],
        "Nginx": [r"\bnginx\b"],
        "Linux": [r"\blinux\b", r"\bubuntu\b", r"\bcentos\b", r"\bdebian\b"],
    },
    "Machine Learning & NLP": {
        "scikit-learn": [r"\bscikit[\s_-]learn\b", r"\bsklearn\b"],
        "TensorFlow": [r"\btensorflow\b", r"\btf\b(?!\s*idf)"],
        "PyTorch": [r"\bpytorch\b", r"\btorch\b"],
        "Keras": [r"\bkeras\b"],
        "Pandas": [r"\bpandas\b"],
        "NumPy": [r"\bnumpy\b"],
        "SciPy": [r"\bscipy\b"],
        "Natural Language Processing": [r"\bnlp\b", r"\bnatural\s+language\s+processing\b"],
        "Computer Vision": [r"\bcomputer\s+vision\b", r"\bopencv\b"],
        "Large Language Models": [r"\bllm(?:s)?\b", r"\blarge\s+language\s+models?\b"],
        "Hugging Face": [r"\bhugging\s*face\b", r"\btransformers\b"],
        "BERT": [r"\bbert\b(?!\s*algorithm)"],
        "Deep Learning": [r"\bdeep\s+learning\b"],
        "Machine Learning": [r"\bmachine\s+learning\b", r"\bml\b"],
        "XGBoost": [r"\bxgboost\b"],
        "LightGBM": [r"\blightgbm\b"],
        "Statistical Modeling": [r"\bstatistical\s+modeling\b", r"\bstatistics\b"],
        "Data Mining": [r"\bdata\s+mining\b"],
    },
    "Tools & Platforms": {
        "Git": [r"\bgit\b(?!\s*lab\s*ci|\s*hub\s*actions)"],
        "GitHub": [r"\bgithub\b"],
        "GitLab": [r"\bgitlab\b"],
        "Bitbucket": [r"\bbitbucket\b"],
        "Jira": [r"\bjira\b"],
        "Postman": [r"\bpostman\b"],
        "Swagger": [r"\bswagger\b", r"\bopenapi\b"],
        "Apache Spark": [r"\b(?:apache\s+)?spark\b", r"\bpyspark\b"],
        "Apache Kafka": [r"\b(?:apache\s+)?kafka\b"],
        "Apache Airflow": [r"\b(?:apache\s+)?airflow\b"],
        "Snowflake": [r"\bsnowflake\b"],
        "Databricks": [r"\bdatabricks\b"],
        "Tableau": [r"\btableau\b"],
        "Power BI": [r"\bpower\s*bi\b"],
        "Webpack": [r"\bwebpack\b"],
        "Vite": [r"\bvite(?:\.js)?\b"],
    },
    "Cybersecurity & Infrastructure": {
        "SIEM": [r"\bsiem\b"],
        "Splunk": [r"\bsplunk\b"],
        "Wireshark": [r"\bwireshark\b"],
        "Metasploit": [r"\bmetasploit\b"],
        "Burp Suite": [r"\bburp\s*suite\b"],
        "Penetration Testing": [r"\bpenetration\s+testing\b", r"\bpen\s+testing\b"],
        "Incident Response": [r"\bincident\s+response\b"],
        "Vulnerability Assessment": [r"\bvulnerability\s+(?:assessment|scanning)\b"],
        "SOC": [r"\bsoc\b(?:\s+(?:analyst|operations))?"],
        "Firewalls": [r"\bfirewalls?\b"],
        "Zero Trust": [r"\bzero\s+trust\b"],
    },
    "QA & Test Automation": {
        "Selenium": [r"\bselenium(?:\s+webdriver)?\b"],
        "Cypress": [r"\bcypress(?:\.io)?\b"],
        "Playwright": [r"\bplaywright\b"],
        "Test Automation": [r"\btest\s+automation\b", r"\bautomated\s+testing\b"],
        "JUnit": [r"\bjunit\b"],
        "TestNG": [r"\btestng\b"],
        "Apache JMeter": [r"\b(?:apache\s+)?jmeter\b"],
        "Cucumber / BDD": [r"\bcucumber\b", r"\bbdd\b"],
        "Regression Testing": [r"\bregression\s+testing\b"],
    },
    "UI/UX & Product Design": {
        "Figma": [r"\bfigma\b"],
        "Adobe XD": [r"\badobe\s+xd\b"],
        "Sketch": [r"\bsketch\b(?!\s*up)"],
        "Wireframing": [r"\bwirefram(?:e|es|ing)\b"],
        "Prototyping": [r"\bprototyp(?:e|es|ing)\b"],
        "User Research": [r"\buser\s+research\b"],
        "Usability Testing": [r"\busability\s+testing\b"],
        "Design Systems": [r"\bdesign\s+systems?\b"],
        "Interaction Design": [r"\binteraction\s+design\b", r"\bixd\b"],
    },
    "Other Technical Skills": {
        "Microservices": [r"\bmicroservices?\b"],
        "System Design": [r"\bsystem\s+design\b"],
        "Distributed Systems": [r"\bdistributed\s+systems?\b"],
        "Agile/Scrum": [r"\bagile\b", r"\bscrum\b"],
        "Unit Testing": [r"\bunit\s+test(?:ing)?\b", r"\bjtest\b", r"\bpytest\b"],
        "Object-Oriented Programming": [r"\boop\b", r"\bobject[\s-]oriented\b"],
        "ETL Pipelines": [r"\betl\b", r"\bdata\s+pipelines?\b"],
        "Database Administration": [r"\bdatabase\s+administration\b", r"\bdba\b"],
        "High Availability": [r"\bhigh\s+availability\b", r"\bha\s+clusters?\b"],
        "Disaster Recovery": [r"\bdisaster\s+recovery\b"],
    }
}

# Inverted mapping: canonical_name -> (category, compiled_regexes)
COMPILED_SKILLS: List[Tuple[str, str, List[re.Pattern]]] = []

for category, skills in SKILL_TAXONOMY.items():
    for canonical_name, patterns in skills.items():
        compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
        COMPILED_SKILLS.append((canonical_name, category, compiled))

def extract_evidence_snippet(raw_text: str, match_span: Tuple[int, int]) -> str:
    """Extract a concise readable context snippet (~100-140 chars) around a match."""
    start_pos, end_pos = match_span
    # Expand boundaries to sentence or word breaks
    left = max(0, start_pos - 50)
    right = min(len(raw_text), end_pos + 60)
    
    snippet = raw_text[left:right].strip()
    # Replace linebreaks with single space
    snippet = re.sub(r"\s+", " ", snippet)
    
    if left > 0:
        snippet = "..." + snippet
    if right < len(raw_text):
        snippet = snippet + "..."
    return snippet

def extract_skills_from_text(raw_text: str) -> Tuple[Dict[str, List[str]], List[str], Dict[str, str]]:
    """
    Extracts technical skills from text using token-aware regexes and canonical aliases.
    
    Returns:
        skills_by_category: {Category: [Skill1, Skill2]}
        all_skills: [CanonicalSkillNames]
        evidence_snippets: {SkillName: 'Excerpt from resume text...'}
    """
    skills_by_cat: Dict[str, List[str]] = {cat: [] for cat in SKILL_TAXONOMY.keys()}
    found_skills: Set[str] = set()
    evidence: Dict[str, str] = {}
    
    for canonical_name, category, patterns in COMPILED_SKILLS:
        for p in patterns:
            match = p.search(raw_text)
            if match:
                found_skills.add(canonical_name)
                if canonical_name not in skills_by_cat[category]:
                    skills_by_cat[category].append(canonical_name)
                if canonical_name not in evidence:
                    evidence[canonical_name] = extract_evidence_snippet(raw_text, match.span())
                break
                
    # Filter empty categories
    cleaned_by_cat = {cat: skills for cat, skills in skills_by_cat.items() if len(skills) > 0}
    sorted_all = sorted(list(found_skills))
    
    return cleaned_by_cat, sorted_all, evidence

def match_target_skills(candidate_skills: List[str], target_skills: List[str]) -> Tuple[List[str], List[str]]:
    """
    Compares candidate's extracted skills with target skills list.
    Supports canonicalization and aliases.
    
    Returns:
        matched: List of matched target skills
        missing: List of missing target skills
    """
    if not target_skills:
        return [], []
        
    candidate_skills_lower = {s.lower() for s in candidate_skills}
    matched = []
    missing = []
    
    for target in target_skills:
        target_clean = target.strip()
        if not target_clean:
            continue
            
        target_lower = target_clean.lower()
        
        # Check direct or canonical match
        is_matched = False
        if target_lower in candidate_skills_lower:
            is_matched = True
        else:
            # Check against compiled patterns for target
            for canonical, _, patterns in COMPILED_SKILLS:
                if target_lower == canonical.lower():
                    if canonical.lower() in candidate_skills_lower:
                        is_matched = True
                    break
                # Check if target matches any alias
                for p in patterns:
                    if p.search(target_clean):
                        if canonical.lower() in candidate_skills_lower:
                            is_matched = True
                        break
                if is_matched:
                    break
                    
        if is_matched:
            matched.append(target_clean)
        else:
            missing.append(target_clean)
            
    return matched, missing
