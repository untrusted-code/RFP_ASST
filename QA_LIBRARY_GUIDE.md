# Q&A Library Template Guide

## Overview
The Q&A library is the heart of your RFP Assistant system. It contains your company's pre-approved, verbatim answers that will be used to automatically populate RFP responses.

## Important Rules

### 1. **VERBATIM ANSWERS ONLY**
- Answers are used exactly as written
- The AI will **NEVER** modify or paraphrase these answers
- Write them as you want them to appear in final RFPs

### 2. **BE SPECIFIC AND COMPLETE**
- Don't write vague answers like "We have several employees"
- Instead: "As of November 2024, our company employs 150 full-time employees across our headquarters and 3 regional offices"

### 3. **KEEP THEM CURRENT**
- Update regularly (quarterly recommended)
- Include dates/years when relevant
- Mark time-sensitive information clearly

## CSV Format

```csv
question,answer,category
"Question text here","Answer text here","category_name"
```

### Categories (Optional but Recommended)
- `company` - General company information
- `financial` - Revenue, budget, financial data
- `technical` - Technology stack, architecture, APIs
- `security` - Security measures, encryption
- `compliance` - Certifications, regulations, audits
- `support` - Customer support, training, SLAs
- `services` - Implementation, methodology, deliverables
- `pricing` - Pricing models, payment terms

## How to Use the Template

### Step 1: Open the Template
Open `my_company_qa_template.csv` in Excel or any text editor

### Step 2: Replace Placeholders
Replace each `[Replace with...]` section with your actual company information

**Example:**
```csv
BEFORE:
"What year was your company founded?","[Replace with founding year and brief history]",company

AFTER:
"What year was your company founded?","Acme Corporation was founded in 2015 and has been providing IT consulting services for 9 years, serving over 50 clients across the healthcare and financial services sectors.",company
```

### Step 3: Add Your Own Questions
Add rows for questions specific to your industry or common RFP topics you see

### Step 4: Review for Accuracy
- Have your legal/compliance team review
- Verify all numbers and dates
- Ensure alignment with marketing materials

### Step 5: Upload to System

#### Via API (Swagger UI):
1. Go to http://localhost:8000/docs
2. Find `POST /api/qa-library/upload`
3. Click "Try it out"
4. Upload your CSV file
5. Set `replace_existing=true` to clear sample data
6. Click "Execute"

#### Via Command Line:
```powershell
curl -X POST "http://localhost:8000/api/qa-library/upload?replace_existing=true" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@my_company_qa_template.csv"
```

## Tips for Writing Great Answers

### ✅ DO:
- Use specific numbers and metrics
- Include timeframes (Q4 2024, FY2023, etc.)
- Reference certifications and credentials
- Use professional, confident language
- Keep formatting consistent

### ❌ DON'T:
- Use vague terms ("many", "several", "various")
- Include placeholder text in production
- Make promises you can't keep
- Copy competitors' language
- Include sensitive internal information

## Example Quality Answers

### Poor Answer:
```
"We have good security."
```

### Excellent Answer:
```
"We implement a multi-layered security approach including: (1) 256-bit AES encryption for data at rest and TLS 1.3 for data in transit, (2) Regular third-party security audits conducted quarterly, (3) 24/7 Security Operations Center (SOC) monitoring, (4) Annual penetration testing by certified ethical hackers, and (5) Mandatory security awareness training for all employees."
```

## Maintenance Schedule

### Monthly:
- Review newly submitted RFPs for questions not in library
- Add new Q&A entries as needed

### Quarterly:
- Update time-sensitive information (employee counts, revenue, dates)
- Review all answers for accuracy
- Archive outdated entries

### Annually:
- Complete audit of entire library
- Update certifications and compliance information
- Refresh statistics and metrics

## Categories Breakdown

### Company Info
- Legal name, DUNS, EIN
- Founding date, history
- Employee count
- Office locations
- Mission/vision

### Financial
- Annual revenue
- Growth metrics
- Financial stability indicators
- Bonding capacity

### Technical
- Technology stack
- Cloud platforms
- APIs and integrations
- Architecture approach
- Scalability

### Security
- Encryption methods
- Security monitoring
- Incident response
- Access controls

### Compliance
- Certifications (SOC2, ISO, HIPAA, etc.)
- Privacy policies (GDPR, CCPA)
- Audit frequency
- Data handling

### Support
- Support hours
- Response time SLAs
- Training offerings
- Documentation

### Services
- Implementation process
- Project methodology
- Timeline estimates
- Deliverables

### Pricing
- Pricing models
- Payment terms
- Discounts available
- Contract terms

## Troubleshooting

### "My answers aren't being used"
- Check that questions are phrased similarly to RFP questions
- Verify CSV uploaded successfully
- Check confidence scores in results

### "Matches have low confidence"
- Question phrasing might be too different
- Consider adding alternate phrasings of the same Q&A
- Review your question text for clarity

### "Getting wrong answers"
- Questions may be too similar
- Review and disambiguate similar questions
- Add more context to question text

## Getting Help

For issues with:
- **CSV formatting**: Check for proper quote escaping
- **Upload errors**: Verify file is valid CSV with required columns
- **Matching quality**: Review question phrasing and similarity

---

**Remember:** The quality of your RFP responses depends entirely on the quality of your Q&A library. Invest time in creating comprehensive, accurate, well-written answers!
