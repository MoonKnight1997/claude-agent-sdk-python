"""Document templates and guidelines for Employment Tribunal documents."""

from .types import DocumentType

# Core principles for all documents
CORE_PRINCIPLES = """
FIVE KEY PRINCIPLES FOR EMPLOYMENT TRIBUNAL DOCUMENTS:

1. CLEAR CHRONOLOGY AND FACTS
   - Present events in logical timeline with specific dates, times, and details
   - Tribunals handle multiple cases - they need to quickly understand what happened when
   - Avoid vague statements like "around this time" - be precise wherever possible

2. DIRECT ENGAGEMENT WITH THE LEGAL TEST
   - Structure arguments around specific elements of the legal claim
   - For discrimination: protected characteristic, less favourable treatment, causation
   - For unfair dismissal: dismissal occurred, reason, reasonableness
   - For reasonable adjustments: knowledge of disability, substantial disadvantage, reasonableness
   - Don't assume tribunal will connect dots - explicitly show how facts meet each element

3. DOCUMENTARY EVIDENCE REFERENCES
   - Cite specific documents in bundle with page numbers throughout
   - Every factual assertion that can be supported by documentary evidence should be
   - This builds credibility and makes it easy for tribunal to verify claims
   - Format: "As evidenced by [Document Description] at [Bundle Reference]"

4. PROPORTIONATE DETAIL
   - Balance comprehensiveness with readability
   - Include all material facts but avoid overwhelming tribunal with irrelevant detail
   - If something doesn't advance legal case or provide necessary context, consider removing
   - Each paragraph should have a purpose

5. PROFESSIONAL TONE AND STRUCTURE
   - Use clear headings and numbered paragraphs
   - Maintain neutral language even when describing egregious conduct
   - Emotional or hyperbolic language undermines credibility
   - Let facts speak for themselves
   - If conduct was discriminatory, tribunal will recognize it from measured presentation
"""

# ET1 Claim Form Template
ET1_TEMPLATE = """
EMPLOYMENT TRIBUNAL CLAIM FORM (ET1)

[Note: This template provides guidance for completing an ET1 claim form]

SECTION 1: CLAIMANT DETAILS
- Full name
- Address
- Date of birth
- Contact details

SECTION 2: RESPONDENT DETAILS
- Employer name
- Employer address
- ACAS Early Conciliation Certificate number

SECTION 3: EMPLOYMENT DETAILS
- Job title
- Employment start date
- Employment end date (if applicable)
- Notice period
- Current/final salary

SECTION 4: TYPE OF CLAIM
[Select all that apply]
- Unfair dismissal
- Discrimination (specify type)
- Breach of contract
- Unlawful deduction from wages
- Redundancy payment
- Other (specify)

SECTION 5: DETAILS OF CLAIM
[This is the key narrative section - 2-4 pages typically]

Structure:
1. Background (2-3 paragraphs)
   - Employment context
   - Claimant's role and responsibilities
   - Initial relationship with employer

2. Key Events (chronological, numbered paragraphs)
   - Each significant event with specific date
   - What happened, who was involved
   - Evidence references for each event

3. Legal Basis (for each claim type)
   - Why this meets the legal test
   - How facts satisfy each element
   - Protected characteristic (if discrimination)
   - Why treatment was unlawful

4. Outcome Sought
   - Reinstatement/re-engagement (if applicable)
   - Compensation (specify types of loss)
   - Other remedies

SECTION 6: REMEDY
- What you are seeking from the tribunal
- Financial compensation breakdown
- Reinstatement/re-engagement request if applicable
- Other remedies (e.g., recommendations)

Best Practices for ET1:
- Be clear and concise - tribunal will read many of these
- Focus on material facts, not opinions or emotions
- Include dates wherever possible
- Reference evidence where available
- Ensure claim is within jurisdiction (time limits, etc.)
- Address each element of the legal test
- Keep to page limits (usually 10 pages maximum)
"""

# Witness Statement Template
WITNESS_STATEMENT_TEMPLATE = """
WITNESS STATEMENT TEMPLATE

IN THE EMPLOYMENT TRIBUNAL

CASE NUMBER: [Insert when known]

BETWEEN:

[CLAIMANT NAME]                                                           Claimant

-and-

[RESPONDENT NAME]                                                        Respondent

WITNESS STATEMENT OF [WITNESS NAME]

I, [FULL NAME], of [ADDRESS], [OCCUPATION], make this statement in support of the Claimant's case. I understand that this statement will stand as my evidence in chief and may be referred to at the hearing.

STRUCTURE:

1. INTRODUCTION (Paragraphs 1-3)
   1.1. My name is [Name]. I am [age/role].
   1.2. I make this statement in support of [Claimant Name]'s claim against [Respondent].
   1.3. The facts in this statement are within my own knowledge unless stated otherwise,
        and are true to the best of my knowledge and belief.

2. BACKGROUND (Paragraphs 4-8)
   - Your relationship to the case
   - Your role/position
   - How you know the claimant
   - Relevant context about workplace

3. CHRONOLOGICAL ACCOUNT (Main body - numbered paragraphs)
   For each event:
   - Specific date (or best estimate)
   - What you witnessed/experienced
   - Who was present
   - What was said (direct quotes where possible)
   - Documentary evidence reference
   - Significance/impact observed

   Example format:
   [X]. On [DATE], I witnessed [EVENT]. Present were [NAMES]. [DESCRIPTION OF WHAT HAPPENED].
        This is evidenced by [EVIDENCE REFERENCE at BUNDLE PAGE]. [SIGNIFICANCE].

4. CONCLUSION (Final paragraphs)
   - Summary of key observations
   - Current position/impact observed

5. STATEMENT OF TRUTH
   I believe that the facts stated in this witness statement are true. I understand that
   proceedings for contempt of court may be brought against anyone who makes, or causes to
   be made, a false statement verified by a statement of truth without an honest belief in its truth.

   Signed: _________________

   Dated: _________________

Best Practices:
- First person, past tense
- One event per paragraph where possible
- Specific dates, not "sometime in"
- Direct quotes in quotation marks
- Evidence references throughout
- Numbered paragraphs for easy cross-reference
- Professional, factual tone
- No legal argument (save for submissions)
- Witness states facts, not opinions (unless expert)
"""

# Chronology Template
CHRONOLOGY_TEMPLATE = """
CHRONOLOGY/TIMELINE TEMPLATE

IN THE EMPLOYMENT TRIBUNAL

CASE NUMBER: [Insert when known]

CHRONOLOGY OF KEY EVENTS

[Claimant Name] v [Respondent Name]

This chronology sets out the key events relevant to the Claimant's case in date order.

FORMAT:

Date          |  Event                                    |  Evidence Reference
--------------------------------------------------------------------------
[DD/MM/YYYY] |  [Description of event]                   |  [Bundle ref: B/123]
[DD/MM/YYYY] |  [Description of event]                   |  [Bundle ref: B/145]

Or alternative paragraph format:

1. [DATE] - [EVENT DESCRIPTION]
   Evidence: [Bundle reference]
   Significance: [Why this matters to the case]

2. [DATE] - [EVENT DESCRIPTION]
   Evidence: [Bundle reference]
   Significance: [Why this matters to the case]

SECTIONS TO CONSIDER:

1. EMPLOYMENT HISTORY
   - Start of employment
   - Promotions/role changes
   - Key achievements
   - Performance reviews

2. RELEVANT BACKGROUND EVENTS
   - Disclosure of disability/protected characteristic
   - Requests for adjustments
   - Policies in place
   - Relevant communications

3. KEY EVENTS GIVING RISE TO CLAIM
   - Incidents of alleged discrimination/unfair treatment
   - Grievances raised
   - Investigations
   - Disciplinary processes
   - Dismissal (if applicable)

4. POST-TERMINATION EVENTS
   - Appeals
   - ACAS early conciliation
   - Mitigation efforts
   - Impact on claimant

Best Practices:
- Specific dates (day/month/year)
- If exact date unknown: "Between [DATE] and [DATE]" or "Approximately [DATE]"
- Brief but complete description
- Evidence reference for every entry where possible
- Highlight particularly significant events
- Use consistent date format throughout
- Include only material events (quality over quantity)
- Cross-reference to witness statements where helpful
- Consider separate chronologies for different issues if complex
"""

# Schedule of Loss Template
SCHEDULE_OF_LOSS_TEMPLATE = """
SCHEDULE OF LOSS TEMPLATE

IN THE EMPLOYMENT TRIBUNAL

CASE NUMBER: [Insert when known]

SCHEDULE OF LOSS

[Claimant Name] v [Respondent Name]

This schedule sets out the financial losses claimed by the Claimant.

STRUCTURE:

1. PAST LOSS OF EARNINGS
   (From [Termination Date] to [Date of Hearing])

   Net weekly wage:                                    £[X.XX]
   Weeks without work:                                 [X] weeks
   Gross loss:                                         £[X.XX]

   Less: Earnings in mitigation                        £([X.XX])
   Less: Benefits received (recoverable)*               £([X.XX])

   Net past loss of earnings:                          £[X.XX]

   Evidence: [Payslips at B/XX, P45 at B/XX, Job search records at B/XX]

2. FUTURE LOSS OF EARNINGS
   (Estimated period: [X] months/years)

   Basis of calculation: [Explain why this period is reasonable]

   Net weekly wage:                                    £[X.XX]
   Weeks of future loss:                               [X] weeks
   Future loss of earnings:                            £[X.XX]

   Evidence: [Medical reports at B/XX, Job search evidence at B/XX]

3. LOSS OF STATUTORY RIGHTS
   (Standard award for loss of protection against unfair dismissal)

   Loss of statutory rights:                           £[500.00]

4. PENSION LOSS

   Employer contribution rate:                         [X]%
   Period of loss:                                     [X] weeks
   Weekly pension loss:                                £[X.XX]
   Total pension loss:                                 £[X.XX]

   Evidence: [Pension documentation at B/XX]

5. LOSS OF BENEFITS

   [Company car/health insurance/other benefits]
   Value per week:                                     £[X.XX]
   Period of loss:                                     [X] weeks
   Total loss of benefits:                             £[X.XX]

6. EXPENSES INCURRED

   [Job search costs, medical expenses, etc.]
   Description:                                        Amount
   [Item]:                                            £[X.XX]
   Total expenses:                                     £[X.XX]

   Evidence: [Receipts at B/XX]

7. INJURY TO FEELINGS** (if applicable)

   For discrimination claims, compensation for injury to feelings.
   Vento band applied: [Lower/Middle/Upper]
   Award sought: £[X.XX]

   Basis: [Brief explanation of impact on feelings]
   Evidence: [Medical reports, impact statement]

8. PERSONAL INJURY** (if applicable)

   Award sought: £[X.XX]

   Evidence: [Medical reports at B/XX, GP records at B/XX]

9. AGGRAVATED DAMAGES** (if applicable)

   Award sought: £[X.XX]

   Basis: [Explanation of aggravating factors]

SUMMARY

Total past loss:                                       £[X.XX]
Total future loss:                                     £[X.XX]
Loss of statutory rights:                              £[X.XX]
Injury to feelings:                                    £[X.XX]
Personal injury:                                       £[X.XX]

TOTAL COMPENSATION SOUGHT:                             £[X.XX]

NOTES:
* Benefits received (JSA, Universal Credit) are deductible but will be recouped by DWP
** Not subject to statutory cap for discrimination claims
All other awards subject to statutory cap (currently £[XX,XXX] or 52 weeks' pay, whichever is lower)

Declaration of Mitigation:
The Claimant confirms reasonable steps have been taken to mitigate loss, including:
- [Job search activities]
- [Applications made]
- [Other mitigation efforts]

Evidence: [Job search log at B/XX]

Signed: _________________
Dated: _________________

Best Practices:
- Show all calculations clearly
- Break down each component
- Evidence reference for each figure
- Update before hearing with latest figures
- Include mitigation efforts
- Consider tax implications
- Be realistic (tribunals scrutinize inflated claims)
- Distinguish between claims with and without statutory cap
- Update regularly as situation changes
"""

# List of Issues Template
LIST_OF_ISSUES_TEMPLATE = """
LIST OF ISSUES TEMPLATE

IN THE EMPLOYMENT TRIBUNAL

CASE NUMBER: [Insert when known]

LIST OF ISSUES

[Claimant Name] v [Respondent Name]

This document sets out the issues the Tribunal will need to determine.

[Note: Often drafted jointly or at a preliminary hearing. If drafted by one party,
should still aim for neutral, objective framing]

STRUCTURE:

1. UNFAIR DISMISSAL (if applicable)

   1.1. Was the Claimant dismissed by the Respondent?

   1.2. If so, what was the reason for dismissal?
        1.2.1. Was it a potentially fair reason under s.98(1)-(2) ERA 1996?
        1.2.2. What was the principal reason?

   1.3. Was the dismissal fair or unfair under s.98(4) ERA 1996?
        1.3.1. Did the Respondent hold a genuine belief in the stated reason?
        1.3.2. Were there reasonable grounds for that belief?
        1.3.3. Did the Respondent carry out a reasonable investigation?
        1.3.4. Was the procedure followed fair?
        1.3.5. Was dismissal within the range of reasonable responses?

   1.4. If the dismissal was procedurally unfair, would the Claimant have been
        dismissed in any event if a fair procedure had been followed (Polkey)?
        If so, what reduction should be made?

2. DISABILITY DISCRIMINATION (if applicable)

   2.1. Status Questions:
        2.1.1. Did the Claimant have a disability as defined by s.6 Equality Act 2010?
        2.1.2. If so, when did the disability arise?
        2.1.3. Did the Respondent know, or ought reasonably to have known, that the
               Claimant was disabled?
        2.1.4. If so, from what date?

   2.2. Discrimination Arising from Disability (s.15 EA 2010):
        2.2.1. Did the Respondent treat the Claimant unfavourably?
        2.2.2. What was the unfavourable treatment?
        2.2.3. Was the unfavourable treatment because of something arising in
               consequence of the Claimant's disability?
        2.2.4. If so, was the treatment a proportionate means of achieving a
               legitimate aim?

   2.3. Failure to Make Reasonable Adjustments (s.20-21 EA 2010):
        2.3.1. Did the Respondent apply a provision, criterion or practice (PCP)?
        2.3.2. What was the PCP?
        2.3.3. Did the PCP put the Claimant at a substantial disadvantage compared
               to non-disabled persons?
        2.3.4. What was the substantial disadvantage?
        2.3.5. Did the Respondent know or ought reasonably to have known that the
               Claimant was likely to be placed at that disadvantage?
        2.3.6. What adjustments are alleged should have been made?
        2.3.7. Would those adjustments have been reasonable?
        2.3.8. Would those adjustments have removed the disadvantage?

   2.4. Harassment related to Disability (s.26 EA 2010):
        2.4.1. Did the Respondent engage in unwanted conduct?
        2.4.2. Was the conduct related to the Claimant's disability?
        2.4.3. Did the conduct have the purpose or effect of violating the
               Claimant's dignity or creating an intimidating, hostile, degrading,
               humiliating or offensive environment?

3. [OTHER DISCRIMINATION CLAIMS - adapt template above for relevant protected characteristic]

4. TIME LIMITS

   4.1. Were the claims presented within the applicable time limits?

   4.2. For any claims out of time:
        4.2.1. Was there a continuing act?
        4.2.2. If not, is it just and equitable to extend time?
        4.2.3. What are the relevant factors?

5. REMEDY

   5.1. If the claim(s) succeed, what compensation should be awarded?

   5.2. Past loss of earnings:
        5.2.1. What was the Claimant's net weekly wage?
        5.2.2. What period of past loss?
        5.2.3. What earnings in mitigation?
        5.2.4. What benefits received?

   5.3. Future loss of earnings:
        5.3.1. What is the appropriate period?
        5.3.2. What is the multiplicand?

   5.4. Pension loss?

   5.5. Loss of statutory rights?

   5.6. Injury to feelings (Vento):
        5.6.1. What is the appropriate band?
        5.6.2. What is the appropriate award within that band?

   5.7. Personal injury (if pleaded)?

   5.8. Should any ACAS uplift apply for unreasonable failure to follow ACAS Code?

   5.9. Should any Polkey reduction apply?

   5.10. Should any reduction apply for contributory conduct?

Best Practices:
- Frame as neutral questions the tribunal must answer
- Track the legal test for each claim type
- Break down complex legal tests into sub-issues
- Number clearly for easy reference
- Often agreed at preliminary hearing or via correspondence
- Forms roadmap for hearing
- Both parties should be able to recognize their case in the issues
- Update as case develops (with tribunal permission)
- Cross-reference to relevant law
"""

# Position Statement Template
POSITION_STATEMENT_TEMPLATE = """
POSITION STATEMENT TEMPLATE

IN THE EMPLOYMENT TRIBUNAL

CASE NUMBER: [Insert when known]

CLAIMANT'S POSITION STATEMENT FOR [PRELIMINARY/FINAL] HEARING

[Claimant Name] v [Respondent Name]

[Note: Position statements synthesize the facts, law, and evidence. They're your
advocacy document - this is where you make legal arguments]

STRUCTURE:

1. INTRODUCTION

   1.1. This is the Claimant's position statement for the [preliminary/final] hearing
        listed for [DATE].

   1.2. The hearing is to determine [brief summary of issues/purpose].

   1.3. The Claimant's position is that [brief summary of your case in 2-3 sentences].

2. FACTUAL BACKGROUND

   2.1. [Brief overview of employment relationship - 3-5 paragraphs]
        - When employment began
        - Role and responsibilities
        - Context relevant to claims

   2.2. [Chronological account of key events - structured by topic or strict chronology]
        - Use numbered sub-paragraphs
        - Specific dates
        - Evidence references
        - Professional, factual tone
        - Let the facts speak

   2.3. [Outcome: dismissal/resignation/ongoing]

3. LEGAL FRAMEWORK

   [For each claim type, set out the legal test]

   Example for Unfair Dismissal:

   3.1. Unfair Dismissal

        3.1.1. Under s.94 Employment Rights Act 1996, an employee has the right not
               to be unfairly dismissed.

        3.1.2. The test for unfair dismissal has two stages:
               (a) The Respondent must show a potentially fair reason under s.98(1)-(2);
               (b) The Tribunal must determine whether the dismissal was fair or unfair
                   under s.98(4), considering whether the Respondent acted reasonably in
                   treating that reason as sufficient and whether the decision fell within
                   the range of reasonable responses.

        3.1.3. The burden of proof regarding the reason is on the Respondent. The burden
               regarding reasonableness is neutral.

        3.1.4. In conduct cases, the Tribunal applies the Burchell test: did the Respondent
               have a genuine belief in guilt based on reasonable grounds following a
               reasonable investigation?

4. APPLICATION OF LAW TO FACTS

   [This is the heart of your submissions - link facts to legal test]

   4.1. [Claim Type]

        Element 1: [First element of legal test]

        4.1.1. The Claimant submits that [element 1 is satisfied because...]

        4.1.2. The facts supporting this are:
               (a) [Fact with evidence reference]
               (b) [Fact with evidence reference]
               (c) [Fact with evidence reference]

        4.1.3. [Further legal argument if needed]

        Element 2: [Second element of legal test]

        4.1.4. The Claimant submits that [element 2 is satisfied because...]

        [Continue for each element]

   4.2. [Address Respondent's likely arguments]

        4.2.1. The Respondent is likely to argue that [anticipated argument].

        4.2.2. However, this fails because:
               (a) [Factual/legal response]
               (b) [Evidence undermining their position]
               (c) [Legal authority if applicable]

5. EVIDENCE

   5.1. The Claimant relies on:
        (a) Witness statement of [Claimant Name] dated [DATE]
        (b) Witness statement of [Witness Name] dated [DATE]
        (c) Documents in the agreed bundle at pages [XX-XX]
        (d) [Any other evidence]

   5.2. Key documents include:
        (a) [Document description] at [Bundle reference] - shows [relevance]
        (b) [Document description] at [Bundle reference] - shows [relevance]

6. REMEDY (if applicable)

   6.1. If the claim succeeds, the Claimant seeks:
        (a) Compensatory award for financial losses (Schedule of Loss at £[X])
        (b) Injury to feelings award in the [lower/middle/upper] Vento band
        (c) [Other remedies]

   6.2. The Schedule of Loss is at [bundle reference/separate document].

   6.3. [Brief explanation of significant remedy points if needed]

7. CONCLUSION

   7.1. For the reasons set out above, the Claimant respectfully invites the Tribunal
        to find that:
        (a) [Finding sought on claim 1]
        (b) [Finding sought on claim 2]
        (c) [Award remedy as claimed]

[Name of Representative if applicable]
[Date]

Best Practices:
- Structured legal argument, not just facts
- Explicitly link facts to each element of legal test
- Evidence reference for every factual assertion
- Address weaknesses proactively
- Anticipate and rebut Respondent's arguments
- Professional, measured tone
- No hyperbole or emotional language
- Clear headings and numbering
- Cross-reference to bundle, witness statements, schedule of loss
- Cite relevant legal authorities (cases, statutes)
- Keep proportionate to complexity of case
- Update before hearing if facts change
"""


def get_template(document_type: DocumentType) -> str:
    """Get the template for a specific document type."""
    templates = {
        DocumentType.ET1: ET1_TEMPLATE,
        DocumentType.WITNESS_STATEMENT: WITNESS_STATEMENT_TEMPLATE,
        DocumentType.CHRONOLOGY: CHRONOLOGY_TEMPLATE,
        DocumentType.SCHEDULE_OF_LOSS: SCHEDULE_OF_LOSS_TEMPLATE,
        DocumentType.LIST_OF_ISSUES: LIST_OF_ISSUES_TEMPLATE,
        DocumentType.POSITION_STATEMENT: POSITION_STATEMENT_TEMPLATE,
    }
    return templates.get(document_type, "")


def get_document_guidelines(document_type: DocumentType) -> str:
    """Get specific guidelines for a document type."""
    guidelines = {
        DocumentType.ET1: """
        ET1 SPECIFIC GUIDELINES:
        - Keep to 10 pages maximum (tribunal guidance)
        - Focus on material facts that establish jurisdiction and merit
        - Include ACAS early conciliation certificate number
        - Ensure claim is within time limits (usually 3 months less 1 day from act complained of)
        - For each claim type, address the essential elements
        - Be clear about remedy sought
        - Attach schedule of loss if claiming compensation
        """,
        DocumentType.WITNESS_STATEMENT: """
        WITNESS STATEMENT SPECIFIC GUIDELINES:
        - First person throughout ("I saw...", "I said...")
        - Past tense for events, present tense for current opinion
        - Each paragraph should be one topic/event
        - Direct quotes in quotation marks
        - "I recall" or "I believe" for uncertain matters
        - No legal argument (that's for position statement)
        - State facts within your knowledge
        - If hearsay, make clear: "X told me that..."
        - Number paragraphs for easy cross-reference
        - Statement of truth at end
        """,
        DocumentType.CHRONOLOGY: """
        CHRONOLOGY SPECIFIC GUIDELINES:
        - Strictly date order (earliest first)
        - Specific dates (DD/MM/YYYY format)
        - Brief but complete descriptions
        - Evidence reference for each entry
        - Highlight particularly significant events
        - Include page references to witness statements if helpful
        - If complex case, consider separate chronologies for different issues
        - Quality over quantity - include only material events
        """,
        DocumentType.SCHEDULE_OF_LOSS: """
        SCHEDULE OF LOSS SPECIFIC GUIDELINES:
        - Show all calculations clearly
        - Update with latest figures before hearing
        - Include evidence reference for each figure
        - Distinguish between past and future loss
        - Note statutory cap (currently £115,115 or 52 weeks' pay, whichever lower)
        - Exception: discrimination claims not subject to cap
        - Include mitigation evidence
        - Be realistic (inflated claims damage credibility)
        - Consider tax implications for large awards
        - Update regularly as situation changes
        """,
        DocumentType.LIST_OF_ISSUES: """
        LIST OF ISSUES SPECIFIC GUIDELINES:
        - Frame as neutral questions for tribunal to answer
        - Track the legal test exactly
        - Often agreed with other side or set by tribunal
        - Use clear numbering for easy reference
        - Break complex tests into sub-issues
        - Include time limit issues if applicable
        - Cover all remedy issues
        - Both parties should recognize their case in the issues
        - Forms roadmap for hearing
        """,
        DocumentType.POSITION_STATEMENT: """
        POSITION STATEMENT SPECIFIC GUIDELINES:
        - This is your advocacy document
        - Link facts to legal test explicitly
        - Address each element of each claim
        - Anticipate and rebut opponent's arguments
        - Evidence reference for every assertion
        - Professional tone even when describing bad conduct
        - Cite relevant case law and statutes
        - Cross-reference to witness statements and documents
        - Keep proportionate to case complexity
        - Update if facts change before hearing
        - This is where you make legal arguments (not witness statement)
        """,
    }
    return guidelines.get(document_type, "")
