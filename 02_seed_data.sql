-- ============================================================================
-- RFP Assistant - Seed Data (Phase 0)
-- ============================================================================
-- Sample data for testing and development
-- Includes 20 Q&A pairs covering common RFP topics
-- ============================================================================

-- Clear existing data (development/testing only)
TRUNCATE TABLE qa_library RESTART IDENTITY CASCADE;
TRUNCATE TABLE stakeholders RESTART IDENTITY CASCADE;

-- ============================================================================
-- Q&A LIBRARY SEED DATA
-- ============================================================================
-- 20 sample Q&A pairs covering common RFP topics
-- These represent the type of approved verbatim answers that would be uploaded
-- ============================================================================

INSERT INTO qa_library (question, answer, category) VALUES

-- Company Information
(
    'What is your company''s annual revenue?',
    'Our company''s annual revenue for fiscal year 2024 was $50 million, representing a 15% year-over-year growth from the previous fiscal year.',
    'financial'
),
(
    'How many employees does your company have?',
    'As of October 2024, our company employs 150 full-time employees across our headquarters and regional offices, with an additional 25 contract specialists supporting specific projects.',
    'company'
),
(
    'What year was your company founded?',
    'Our company was founded in 2010 and has been serving clients in the technology sector for over 14 years.',
    'company'
),
(
    'Where is your company headquarters located?',
    'Our company headquarters is located at 123 Technology Drive, Rock Hill, South Carolina 29730, United States.',
    'company'
),

-- Security & Compliance
(
    'Describe your company''s cybersecurity approach.',
    'We implement a multi-layered security approach including: (1) 256-bit AES encryption for data at rest and TLS 1.3 for data in transit, (2) Regular third-party security audits conducted quarterly, (3) 24/7 Security Operations Center (SOC) monitoring, (4) Annual penetration testing by certified ethical hackers, and (5) Mandatory security awareness training for all employees.',
    'security'
),
(
    'What compliance certifications does your company hold?',
    'Our company maintains the following compliance certifications: SOC 2 Type II (renewed annually), ISO 27001 (Information Security Management), HIPAA compliance for healthcare data handling, and GDPR compliance for European data protection requirements. All certifications are current and available for review upon request.',
    'compliance'
),
(
    'How do you handle data privacy?',
    'Data privacy is a core principle of our operations. We follow a privacy-by-design approach, implementing data minimization, purpose limitation, and strict access controls. All customer data is encrypted both in transit and at rest, with access limited to authorized personnel on a need-to-know basis. We maintain comprehensive data processing agreements and comply with GDPR, CCPA, and other applicable privacy regulations.',
    'compliance'
),
(
    'What is your disaster recovery plan?',
    'Our disaster recovery plan includes: (1) Automated daily backups with 30-day retention, (2) Geographically distributed data centers in multiple availability zones, (3) Recovery Time Objective (RTO) of 4 hours and Recovery Point Objective (RPO) of 1 hour, (4) Quarterly disaster recovery drills and annual full-scale tests, and (5) Documented runbooks for all critical systems with designated recovery teams.',
    'security'
),

-- Technical Capabilities
(
    'What cloud platforms does your solution support?',
    'Our solution is cloud-agnostic and supports deployment on AWS (Amazon Web Services), Microsoft Azure, and Google Cloud Platform (GCP). We also offer hybrid cloud and on-premises deployment options to meet specific security or regulatory requirements.',
    'technical'
),
(
    'What programming languages and frameworks do you use?',
    'Our technology stack includes: Backend development in Python (FastAPI, Django) and Node.js, Frontend development using React and TypeScript, Database technologies including PostgreSQL, MongoDB, and Redis, and Infrastructure-as-Code using Terraform and Kubernetes for orchestration.',
    'technical'
),
(
    'What APIs and integrations do you offer?',
    'We provide comprehensive RESTful APIs with full documentation, webhook support for real-time event notifications, and pre-built integrations with major platforms including Salesforce, Microsoft 365, Google Workspace, and Slack. Custom integrations can be developed based on client requirements using our Integration SDK.',
    'technical'
),

-- Service & Support
(
    'What are your support hours and response times?',
    'We offer tiered support: (1) Standard Support: Business hours (8 AM - 6 PM ET, Monday-Friday) with 8-hour response time, (2) Premium Support: Extended hours (6 AM - 10 PM ET, 7 days/week) with 4-hour response time, and (3) Enterprise Support: 24/7/365 coverage with 1-hour response time for critical issues and dedicated support team.',
    'support'
),
(
    'Do you provide training for users?',
    'Yes, we provide comprehensive training programs including: Initial onboarding training for all users, Administrator training for system configuration and management, Quarterly webinars on new features and best practices, Self-paced e-learning modules available 24/7, and Custom training sessions tailored to your specific workflows and use cases.',
    'support'
),
(
    'What is your implementation timeline?',
    'Our standard implementation timeline is 8-12 weeks from contract signing to go-live, structured in four phases: (1) Discovery and Planning (2 weeks), (2) Configuration and Customization (3-4 weeks), (3) Testing and User Training (2-3 weeks), and (4) Deployment and Go-Live (1 week). Accelerated timelines are available for urgent requirements.',
    'services'
),

-- Pricing & Contracts
(
    'What is your pricing model?',
    'We offer flexible pricing options: (1) Subscription-based: Annual or monthly subscriptions with per-user or per-feature pricing, (2) Usage-based: Pay for actual usage with volume discounts, (3) Enterprise licensing: Unlimited users with fixed annual fee, and (4) Hybrid models: Combination of subscription and usage-based pricing. All pricing includes standard support, updates, and security patches.',
    'pricing'
),
(
    'What payment terms do you offer?',
    'We accept payment via check, ACH transfer, wire transfer, and major credit cards. Standard payment terms are Net 30 from invoice date. For annual subscriptions, we offer a 10% discount for payment in advance. Extended payment terms and milestone-based payments are available for enterprise contracts.',
    'pricing'
),

-- Experience & References
(
    'Can you provide client references?',
    'Yes, we can provide references from clients in similar industries. We have successfully delivered solutions for Fortune 500 companies, mid-market enterprises, and government agencies. References will include contact information for clients who have agreed to participate in reference calls, along with case studies demonstrating measurable results and successful implementations.',
    'company'
),
(
    'What is your track record with similar projects?',
    'We have successfully completed over 200 similar projects in the past five years, with a 98% client satisfaction rate and 95% on-time, on-budget delivery record. Our average client retention rate is 92%, and 40% of our new business comes from referrals and repeat clients.',
    'company'
),

-- Scalability & Performance
(
    'How does your solution scale?',
    'Our solution is built on a microservices architecture that scales horizontally to handle increased load. We support: (1) Auto-scaling infrastructure that automatically adjusts resources based on demand, (2) Load balancing across multiple servers and regions, (3) Proven performance handling 10,000+ concurrent users and 1 million+ transactions per day, and (4) No degradation in performance as data volume grows, with successful deployments managing petabytes of data.',
    'technical'
),
(
    'What are your system uptime guarantees?',
    'We provide a 99.9% uptime SLA (Service Level Agreement), which translates to less than 9 hours of downtime per year. Our infrastructure includes redundant systems, automatic failover, and 24/7 monitoring. In the event of SLA breach, we provide service credits as outlined in our standard contract terms. Historical uptime data is available for review.',
    'technical'
);

-- ============================================================================
-- STAKEHOLDERS SEED DATA
-- ============================================================================
-- Sample stakeholders representing different expertise areas
-- ============================================================================

INSERT INTO stakeholders (name, email, phone, title, department, expertise, contact_info, notes, active) VALUES

(
    'John Doe',
    'john.doe@company.com',
    '(803) 555-0101',
    'Chief Information Security Officer',
    'Security',
    'Cybersecurity, compliance certifications, data privacy, security audits, HIPAA, GDPR, SOC 2, ISO 27001, disaster recovery, incident response',
    'Office: Building A, Room 305 | Extension: x5555',
    'Primary contact for all security-related questions, compliance certifications, and data protection inquiries. Available for urgent security matters 24/7.',
    true
),

(
    'Jane Smith',
    'jane.smith@company.com',
    '(803) 555-0102',
    'Chief Financial Officer',
    'Finance',
    'Financial reporting, annual revenue, budgeting, pricing models, payment terms, contract negotiations, financial compliance',
    'Office: Building B, Room 201 | Extension: x5102',
    'Contact for financial questions, pricing proposals, payment terms, and revenue-related inquiries. Available during business hours.',
    true
),

(
    'Robert Johnson',
    'robert.johnson@company.com',
    '(803) 555-0103',
    'Chief Technology Officer',
    'Technology',
    'Cloud platforms, technical architecture, APIs, integrations, scalability, system performance, development frameworks, database technologies',
    'Office: Building A, Room 401 | Extension: x5401',
    'Primary technical contact for architecture questions, platform capabilities, integrations, and scalability discussions.',
    true
),

(
    'Sarah Williams',
    'sarah.williams@company.com',
    '(803) 555-0104',
    'VP of Customer Success',
    'Customer Support',
    'Support services, training programs, implementation timelines, SLAs, customer satisfaction, onboarding',
    'Office: Building C, Room 150 | Extension: x5150',
    'Contact for support-related questions, training programs, implementation schedules, and customer service policies.',
    true
),

(
    'Michael Brown',
    'michael.brown@company.com',
    '(803) 555-0105',
    'VP of Legal & Compliance',
    'Legal',
    'Contract terms, legal compliance, data processing agreements, terms of service, liability, intellectual property, regulatory compliance',
    'Office: Building B, Room 310 | Extension: x5310',
    'Contact for legal questions, contract terms, compliance requirements, and regulatory matters. Requires 48-hour notice for detailed legal reviews.',
    true
);

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Count records in each table
SELECT 'qa_library' as table_name, COUNT(*) as record_count FROM qa_library
UNION ALL
SELECT 'stakeholders' as table_name, COUNT(*) as record_count FROM stakeholders;

-- Preview Q&A library data
SELECT id, LEFT(question, 50) as question_preview, category
FROM qa_library
ORDER BY category, id
LIMIT 10;

-- Preview stakeholders data
SELECT id, name, title, department
FROM stakeholders
ORDER BY name;

-- ============================================================================
-- END OF SEED DATA
-- ============================================================================
