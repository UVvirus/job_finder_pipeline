"""One-time seed: writes a manually-merged ResumeProfile built from two source
resumes (AI Engineer framing + Security Engineer framing of the same underlying
experience) without requiring an Anthropic API call. Every bullet below is a
deduplicated, truthful union of what appears in at least one of the two source
PDFs at /home/you_we/Downloads/resume_2025/ — nothing invented.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import SessionLocal
from app.resume.parser import extract_text, save_profile
from app.resume.schema import (
    Accomplishment,
    Contact,
    EducationEntry,
    ExperienceEntry,
    ResumeProfileData,
    SkillGroup,
)

SOURCE_PATHS = [
    "/home/you_we/Downloads/resume_2025/Yuvarajan_ai_engineer.pdf",
    "/home/you_we/Downloads/resume_2025/Yuvarajan_security_engineer.pdf",
]

DATA = ResumeProfileData(
    summary=(
        "Software engineer with 5+ years of experience spanning AI engineering and "
        "security engineering. Builds LLM-powered applications, agentic workflows, and "
        "AI systems using Python and modern generative AI frameworks (LangChain, "
        "LangGraph, RAG, MCP), alongside vulnerability research, authentication "
        "security, and vulnerability intelligence tooling. Experienced with AWS, "
        "Docker, and FastAPI, with a track record of identifying security "
        "vulnerabilities, building production-oriented AI assurance solutions, and "
        "developing scalable software to automate security and data workflows."
    ),
    skills=[
        SkillGroup(
            category="Cybersecurity",
            items=[
                "Vulnerability Research",
                "Vulnerability Assessment",
                "Source Code Review",
                "Threat Modelling",
                "AI Security",
                "OWASP LLM Top 10",
                "CTF",
            ],
        ),
        SkillGroup(
            category="AI Engineering & Evaluation",
            items=[
                "LLM Evaluation",
                "AI Observability",
                "Hallucination Detection",
                "Model/Data Drift",
                "AI Quality Assurance",
                "AI Security",
                "OWASP LLM Top 10",
            ],
        ),
        SkillGroup(
            category="Generative AI & Agentic AI",
            items=[
                "LLM Applications",
                "AI Agents",
                "Agentic Workflows",
                "RAG",
                "MCP",
                "LangChain",
                "LangGraph",
                "LLM Tool Calling",
                "Knowledge Graphs",
                "Graphify",
                "LLM Security",
            ],
        ),
        SkillGroup(
            category="Programming & Backend",
            items=["Python", "FastAPI", "REST APIs", "gRPC"],
        ),
        SkillGroup(
            category="Cloud & Infrastructure",
            items=[
                "AWS (EC2, S3, SQS, Lambda, Batch, ECS, Elasticsearch)",
                "Docker",
                "CI/CD",
            ],
        ),
        SkillGroup(
            category="Databases",
            items=["MongoDB", "MySQL", "PostgreSQL", "BigQuery"],
        ),
        SkillGroup(
            category="Tools",
            items=["Git", "Claude Code", "Cursor", "Postman", "Control-M"],
        ),
    ],
    experience=[
        ExperienceEntry(
            title="Senior Software Engineer",
            company="Tata Consultancy Services (TCS)",
            client_or_product="Client: United Services Automobile Association (USAA)",
            location="Chennai",
            start_date="01/2026",
            end_date="Present",
            bullets=[
                "Identified and validated a privilege-escalation vulnerability in an "
                "enterprise Citrix environment through hands-on security testing, "
                "leveraging WSL to escalate from standard user access to root "
                "privileges and helping strengthen endpoint security controls.",
                "Built an AI-assisted JWT security skill using LLM tooling to automate "
                "authentication troubleshooting across JWT claims, token expiry, "
                "authorization headers, middleware behavior, and access/refresh-token "
                "flows; validated the solution by solving 7/7 JWT security labs.",
                "Engineered a security knowledge graph using Graphify to connect JWT "
                "concepts, authentication flows, vulnerabilities, and attack patterns, "
                "providing structured context to the AI skill, enabling faster "
                "identification of relevant attack patterns and reducing the time "
                "required to solve subsequent security labs.",
                "Built a continuous-assurance framework for deployed AI systems "
                "covering observability, evaluation, model/data drift, hallucination, "
                "bias, and production-quality signals; developed the solution during "
                "the TCS AI Friday Hackathon, winning the weekly round and advancing "
                "to the regional finals.",
                "Deployed and configured OpenClaw on AWS EC2 to build and experiment "
                "with autonomous AI workflows, gaining hands-on experience with agent "
                "deployment, tool execution, and AI-agent infrastructure.",
            ],
        ),
        ExperienceEntry(
            title="Software Engineer",
            company="Securin Labs Inc.",
            client_or_product="Product: Vulnerability Intelligence (VI)",
            location="IIT-M Research Park",
            start_date="10/2023",
            end_date="01/2026",
            bullets=[
                "Engineered an AI-powered web-scraping pipeline using Python and "
                "LLM-based extraction to parse unstructured HTML and automatically "
                "identify relevant information and security data, achieving 5x faster "
                "data ingestion and expanding coverage across multiple sources.",
                "Architected a scalable vulnerability-intelligence data pipeline using "
                "Python, AWS, BigQuery, and MongoDB to ingest and process 10M+ "
                "open-source dependency data points from deps.dev, building the data "
                "infrastructure for large-scale dependency analysis.",
                "Optimized large-scale CVE processing by 90% through batch-processing "
                "redesign, enabling 10,000 CVEs to be processed every 2 hours and "
                "reducing end-to-end processing time from 3 weeks to 7 days.",
                "Built an AWS SQS-based failure-detection mechanism to monitor "
                "ingestion workloads and incoming message volumes, automatically "
                "triggering alerts when thresholds were exceeded and improving the "
                "reliability and availability of large-scale data-processing "
                "pipelines.",
                "Automated data collection and normalization using Python, "
                "integrating external data sources and persisting structured, "
                "normalized datasets in MongoDB and MySQL for downstream "
                "vulnerability analysis.",
                "Collaborated with security researchers and cross-functional "
                "engineering teams to develop and maintain data-driven capabilities "
                "for the Vulnerability Intelligence product.",
            ],
        ),
        ExperienceEntry(
            title="Security Engineer",
            company="DeTaSecure",
            client_or_product="Product: GETSecured",
            location="Bangalore",
            start_date="04/2021",
            end_date="04/2023",
            bullets=[
                "Developed and deployed Python-based security applications for "
                "GETSecured, gaining hands-on experience building and delivering "
                "production software in a security-product environment.",
                "Designed and implemented REST APIs using FastAPI and MongoDB for "
                "user authentication and application data, establishing a scalable "
                "backend foundation for the GETSecured platform.",
                "Containerized applications using Docker, standardizing deployment "
                "across environments and simplifying application delivery and "
                "scaling.",
                "Conducted vulnerability assessments and security testing to "
                "identify potential security risks and strengthen the security "
                "posture of the product.",
            ],
        ),
    ],
    education=[
        EducationEntry(
            degree="Bachelor of Engineering, Mechanical Engineering",
            institution="Anna University, Trichy",
            detail="Final Grade: 79.4%",
            date="03/2020",
        ),
    ],
    accomplishments=[
        Accomplishment(
            title="TCS AI Friday Hackathon Winner",
            issuer="TCS",
            detail="Awarded for building an exceptional AI solution for the problem statement.",
        ),
        Accomplishment(
            title="Rockstar Rookie Award",
            issuer="Securin",
            detail="Recognized for outstanding performance and contributions within the first year of joining.",
        ),
    ],
    contact=Contact(
        name="Yuvarajan S",
        email="yuvarajanprof@gmail.com",
        phone="+91-7708624396",
        linkedin="linkedin.com/in/s-yuvarajan",
        links=["medium.com/@UVvirus"],
    ),
)


def main() -> None:
    raw_text = "\n\n".join(
        f"=== {Path(p).name} ===\n{extract_text(p)}" for p in SOURCE_PATHS
    )

    db = SessionLocal()
    try:
        profile = save_profile(
            db,
            DATA,
            source_filename=", ".join(Path(p).name for p in SOURCE_PATHS),
            source_format="pdf",
            raw_extracted_text=raw_text,
        )
        print(f"Saved ResumeProfile id={profile.id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
