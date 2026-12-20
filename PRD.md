# AI Interview Preparation Platform — Product Requirements Document (PRD)

**Version:** 1.0  
**Status:** Draft for implementation  
**Product type:** AI-powered interview practice web application  
**Primary implementation language:** Python  
**LLM provider:** Groq  
**Video-interview provider:** Beyond Presence (subject to API access and integration validation)

---

## 1. Product Overview

### 1.1 Product summary

The AI Interview Preparation Platform helps candidates practise job interviews using information from their target role and uploaded job description (JD). A candidate enters their name and target role, uploads the JD as a PDF, and the application extracts and analyses the requirements. The candidate then chooses either:

- **Text interview:** the candidate answers questions in a chat interface.
- **Video interview:** the candidate participates in a video-based interview experience powered by Beyond Presence, if the required API access and capabilities are available.

At the end of the session, the platform evaluates the candidate's answers against a role-specific rubric and produces a structured score, feedback, strengths, improvement areas, and recommended next steps.

### 1.2 Problem statement

Candidates often practise interviews using generic question lists. These do not reliably reflect the responsibilities, skills, or expectations in a specific job description. Candidates also lack consistent, actionable feedback on the quality of their answers.

The product addresses this by generating role-specific interview questions from an uploaded JD and evaluating responses against consistent criteria.

### 1.3 Product vision

Make realistic, personalised interview practice accessible to candidates through an easy-to-use AI interviewer, with clear feedback that helps them improve before a real interview.

### 1.4 Goals

1. Personalise interview sessions using a candidate's target role and uploaded JD.
2. Offer both text and video interview modes.
3. Use an LLM through Groq to analyse the JD, generate questions, and evaluate answers.
4. Provide explainable scores and actionable feedback.
5. Build a modular Python backend that exposes APIs and can support future interview modes and providers.
6. Demonstrate practical skills in Python, LLM integration, chatbot design, document processing, API design, and external-service integration.

### 1.5 Non-goals for the first release

- Conducting real hiring decisions or ranking candidates for employers.
- Replacing a human recruiter or interviewer.
- Guaranteeing that a candidate will pass an actual interview.
- Facial emotion, personality, honesty, or mental-state detection.
- Automated resume rewriting or job applications.
- Multi-user company hiring dashboards.
- Native iOS/Android applications.
- Supporting every PDF language and every document format at launch.

---

## 2. Target Users and Use Cases

### 2.1 Primary users

**Students and fresh graduates**
- Preparing for campus placements, internships, and entry-level roles.
- Need practice questions based on a specific job description.
- Need beginner-friendly explanations and improvement suggestions.

**Early-career professionals**
- Preparing for a role change or promotion.
- Need role-specific technical and behavioural interview practice.

### 2.2 Main user stories

| ID | User story | Expected outcome |
|---|---|---|
| US-01 | As a candidate, I want to enter my name so the interview can address me naturally. | Name is saved for the current session. |
| US-02 | As a candidate, I want to enter my target role. | The session is associated with the selected role. |
| US-03 | As a candidate, I want to upload a JD PDF. | The application extracts readable text and confirms the upload. |
| US-04 | As a candidate, I want the AI to analyse the JD. | I see a concise role and skills summary before starting. |
| US-05 | As a candidate, I want to choose text or video mode. | The application starts the selected interview experience. |
| US-06 | As a candidate, I want the AI to ask relevant questions. | Questions reflect the role and JD. |
| US-07 | As a candidate, I want to submit answers. | Answers are stored and evaluated. |
| US-08 | As a candidate, I want a final score and feedback. | I receive a structured report with evidence-based feedback. |
| US-09 | As a candidate, I want to review my previous session. | I can revisit the report while the session data is retained. |

---

## 3. Product Scope and User Journey

### 3.1 End-to-end flow

1. **Welcome / candidate details**
   - Candidate enters their name.
   - Candidate enters the target role (for example, Python Developer, Data Analyst, or Associate Software Engineer).
   - Validate required fields.

2. **Job description upload**
   - Candidate uploads a PDF containing the job description.
   - Validate file type and size.
   - Extract text from the PDF.
   - Display the extracted text or a concise preview so the candidate can confirm it is correct.

3. **AI job-description analysis**
   - Send extracted text and target role to the backend.
   - The backend calls Groq to produce structured role analysis.
   - Show the role summary, responsibilities, required skills, preferred skills, and likely interview topics.
   - Allow the candidate to continue or replace the PDF if extraction is poor.

4. **Interview setup**
   - Candidate chooses Text Interview or Video Interview.
   - Candidate chooses a session length if the product exposes this setting.
   - Use 8 questions for an interview targeting about 10 minutes in both text and video modes.
   - Let candidates finish early; score the answers collected and mark unanswered questions accordingly.
   - Follow a realistic order: introduction, role-specific technical questions grounded in the resume, HR/behavioural questions, and a clear closing.

5. **Interview session**
   - The system asks one question at a time.
   - Questions should cover relevant technical, role-specific, and behavioural topics.
   - The candidate submits a text answer or responds through the supported video experience.
   - The system records the question, answer/transcript, and timestamps.
   - The interviewer may ask a follow-up question when the answer is incomplete or needs clarification, subject to the configured question limit.

6. **Interview completion**
   - The system confirms that the session is complete.
   - The backend evaluates the answers using the scoring rubric.
   - The system generates a final report.

7. **Results**
   - Show overall score, category scores, strengths, improvement areas, question-level feedback, and suggested practice topics.
   - Allow the candidate to restart a practice session.
   - Provide a print-friendly report; PDF export can be a later enhancement.

### 3.2 Flow diagram

```mermaid
flowchart TD
    A[Landing page] --> B[Enter name and target role]
    B --> C[Upload job description PDF]
    C --> D[Validate PDF and extract text]
    D --> E[Groq analyses job description]
    E --> F[Show role and skills summary]
    F --> G{Choose interview mode}
    G -->|Text| H[Text interview chatbot]
    G -->|Video| I[Beyond Presence video experience]
    H --> J[Save answers]
    I --> K[Obtain transcript or supported response data]
    K --> J
    J --> L[Evaluate answers with scoring rubric]
    L --> M[Generate final report]
    M --> N[Show score and recommendations]
```

---

## 4. Functional Requirements

Priority definitions: **P0** = required for MVP, **P1** = important enhancement, **P2** = later enhancement.

### 4.1 Candidate details

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-01 | The system shall collect the candidate's name. | P0 | Name is required and trimmed before saving. |
| FR-02 | The system shall collect the target role. | P0 | Role is required and stored with the session. |
| FR-03 | The system shall create a unique interview session ID. | P0 | Every new interview has a unique ID. |
| FR-04 | The system shall let candidates sign in with Google using Firebase Authentication. | P0 | A verified Firebase user can start an interview and sign out. |

### 4.2 PDF upload and processing

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-05 | Accept JD PDFs. | P0 | Only permitted PDF files are accepted. |
| FR-06 | Validate file size and content type. | P0 | Invalid or oversized files receive a clear error. |
| FR-07 | Extract text from uploaded PDFs. | P0 | Text is extracted from text-based PDFs. |
| FR-08 | Detect empty or unusable extraction. | P0 | Candidate is asked to upload a readable PDF if extraction is insufficient. |
| FR-09 | Show a preview of extracted JD text or summary. | P0 | Candidate can verify the correct document was processed. |
| FR-10 | Support OCR for scanned PDFs. | P1 | OCR is used when normal text extraction returns insufficient text. |

**Recommended implementation:** Start with `pypdf` or PyMuPDF for text-based PDFs. Add OCR (for example, Tesseract) only when needed. Do not silently treat an image-only PDF as an empty JD.

### 4.3 Job-description analysis

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-11 | Analyse the JD using Groq. | P0 | A structured analysis is returned. |
| FR-12 | Extract responsibilities, required skills, preferred skills, experience expectations, and likely interview topics. | P0 | The analysis contains these fields where supported by the JD. |
| FR-13 | Compare the target role entered by the candidate with the uploaded JD. | P0 | Any mismatch is highlighted rather than silently ignored. |
| FR-14 | Generate an interview plan based on the analysis. | P0 | The plan includes question categories and a target question count. |
| FR-15 | Avoid inventing requirements not supported by the JD. | P0 | Missing or ambiguous details are labelled as inferred or unspecified. |

### 4.4 Interview question generation

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-16 | Generate role-specific questions. | P0 | Questions reference the role and relevant resume skills, projects, and experience. |
| FR-17 | Include technical and behavioural questions when appropriate. | P0 | An 8-question plan includes an introduction, role-specific technical/resume questions, HR/behavioural questions, and a closing; target duration is about 10 minutes and early completion is allowed. |
| FR-18 | Ask one question at a time. | P0 | The next question is not revealed before the current answer is submitted. |
| FR-19 | Generate optional follow-up questions. | P1 | Follow-ups clarify an answer without exceeding the session limit. |
| FR-20 | Control question count and difficulty. | P0 | Backend configuration determines these values. |
| FR-21 | Prevent repeated or near-identical questions in one session. | P1 | The question generator checks the session's existing questions. |

### 4.5 Text interview

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-22 | Provide a chat-style interview interface. | P0 | Candidate and interviewer messages are visually distinct. |
| FR-23 | Allow the candidate to submit an answer. | P0 | Answer is saved against the correct question. |
| FR-24 | Show the next question after answer submission. | P0 | Interview progresses in the correct order. |
| FR-25 | Handle empty answers and network failures. | P0 | Candidate receives a clear message and can retry. |
| FR-26 | Allow the candidate to end the interview. | P1 | Early completion is recorded, collected answers are evaluated, and the report identifies unanswered questions. |

### 4.6 Video interview

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-27 | Offer a video interview mode. | P0 for product choice; integration gated | Candidate can select video mode. |
| FR-28 | Integrate Beyond Presence for the supported video-interviewer experience. | P0 after provider validation | A session can be started using documented provider APIs/SDKs and valid credentials. |
| FR-29 | Display camera and microphone permission guidance. | P0 | Candidate can test permissions before joining. |
| FR-30 | Display connection/loading/error states. | P0 | Candidate knows whether the video session is connecting, active, or failed. |
| FR-31 | Capture the candidate's answer as text for evaluation. | P0 | A reliable transcript or equivalent answer text is available for each question. |
| FR-32 | Associate each response with its question. | P0 | The transcript/answer records map to the correct question. |
| FR-33 | Handle provider unavailability. | P0 | Candidate is offered a retry or switch to text mode. |
| FR-34 | Store video recordings only if explicitly enabled and consented to. | P0 | Recording is off by default unless the product and provider configuration require otherwise and consent is obtained. |

**Important integration dependency:** Before implementing FR-28 to FR-34, validate Beyond Presence's current developer offering, API/SDK access, supported browser environments, session creation/authentication method, transcript or webhook support, recording behaviour, pricing, and data-retention terms. Do not assume that a video avatar integration automatically provides speech recognition, transcripts, or candidate-response evaluation. If Beyond Presence does not provide a required capability, add a separate speech-to-text service behind an adapter. Keep the text interview fully functional even if video integration is delayed.

### 4.7 Evaluation and results

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---:|---|
| FR-35 | Evaluate each answer against a role-specific rubric. | P0 | Each answer receives category-level feedback. |
| FR-36 | Calculate an overall score. | P0 | Score is between 0 and 100 and uses documented weights. |
| FR-37 | Provide question-level feedback. | P0 | Each answered question has strengths and improvement suggestions. |
| FR-38 | Identify strengths and improvement areas. | P0 | Report includes evidence from candidate responses. |
| FR-39 | Recommend topics to practise next. | P0 | Recommendations are connected to weak rubric areas. |
| FR-40 | Mark unanswered questions appropriately. | P0 | Missing answers are not treated as successful answers. |
| FR-41 | Explain that the score is an AI-generated practice estimate. | P0 | Results page includes a clear disclaimer. |
| FR-42 | Support report export. | P2 | Candidate can download a PDF report. |

---

## 5. Scoring and Evaluation Model

### 5.1 Recommended rubric

Use a 0–5 score for each criterion, then convert the weighted total to a 0–100 score.

| Criterion | Weight | What the evaluator checks |
|---|---:|---|
| Technical / role knowledge | 30% | Correctness, relevance, and depth of role-specific knowledge. |
| Problem-solving and reasoning | 20% | Logical approach, trade-offs, and ability to explain decisions. |
| Communication and structure | 20% | Clarity, organisation, and directness of the answer. |
| Practical application | 20% | Examples, implementation detail, and real-world understanding. |
| Behavioural competencies | 10% | Ownership, collaboration, adaptability, and reflection. |

For roles where behavioural competencies are not relevant or the JD suggests a different balance, the rubric can be configured. Do not penalise a candidate for a category that was not tested; either adjust the weights across assessed categories or clearly mark the category as not assessed.

### 5.2 Score calculation

For each assessed criterion:

`Weighted points = (criterion score / 5) × criterion weight`

`Overall score = sum of weighted points`

The result is between 0 and 100. Round only for display; retain the underlying values for audit and debugging.

### 5.3 Example score bands

| Score | Label | Interpretation |
|---:|---|---|
| 85–100 | Strong | Answers are consistently relevant, clear, and well supported. |
| 70–84 | Good | Good foundation with some gaps to improve. |
| 50–69 | Developing | Partial understanding; several areas need practice. |
| 0–49 | Needs practice | Significant gaps or insufficient evidence in the session. |

These bands are coaching labels, not hiring thresholds.

### 5.4 Evaluation output

The evaluator should return structured JSON similar to:

```json
{
  "overall_score": 78,
  "category_scores": {
    "technical_knowledge": 4,
    "problem_solving": 3,
    "communication": 4,
    "practical_application": 4,
    "behavioral_competencies": 3
  },
  "strengths": [
    "Explained the main concept accurately",
    "Used a relevant practical example"
  ],
  "improvements": [
    "Explain the trade-off between the two approaches",
    "Structure the answer before giving implementation details"
  ],
  "question_feedback": [
    {
      "question_id": "q1",
      "score": 4,
      "what_went_well": "The answer was technically accurate.",
      "what_to_improve": "Add complexity analysis and edge cases."
    }
  ],
  "recommended_topics": [
    "Time and space complexity",
    "System design fundamentals"
  ],
  "disclaimer": "This is AI-generated practice feedback, not a hiring decision."
}
```

The actual response schema should be validated server-side. Reject malformed output and retry safely with a constrained repair prompt where appropriate.

### 5.5 Evaluation principles

- Score the content of the answer, not the candidate's identity.
- Do not infer intelligence, personality, honesty, or employability.
- Do not use accent, appearance, facial expression, eye contact, or perceived emotion as scoring criteria.
- Do not reward verbosity by itself.
- Accept equivalent correct approaches where reasonable.
- Give credit for stating assumptions when a question is ambiguous.
- Use the JD and question context as the source of truth.
- Treat an LLM score as an estimate and show evidence and explanations.

---

## 6. LLM and Prompt Design

### 6.1 Groq responsibilities

Use Groq-hosted models for:
1. JD analysis.
2. Interview plan generation.
3. Question generation.
4. Optional follow-up question generation.
5. Answer evaluation.
6. Final report generation.

Choose a model available in the Groq account at implementation time. Model names, availability, rate limits, context windows, and free-tier terms can change; keep the model name in environment configuration rather than hardcoding it throughout the application.

### 6.2 Prompt pipeline

**Prompt A — JD analysis**

Input:
- Candidate target role.
- Extracted JD text.

Output:
- Role title.
- Role summary.
- Responsibilities.
- Required skills.
- Preferred skills.
- Experience expectations.
- Technical topics.
- Behavioural competencies.
- Ambiguities or missing information.

**Prompt B — Interview plan**

Input:
- Structured JD analysis.
- Target role.
- Desired duration and question count.

Output:
- Question categories.
- Difficulty distribution.
- Ordered interview plan.
- Evaluation criteria for each question.

**Prompt C — Interviewer**

Input:
- Current question.
- Candidate answer.
- Session context.
- Whether follow-up questions are enabled.

Output:
- A brief acknowledgement, if appropriate.
- Next question or follow-up.
- A control signal indicating whether the interview should continue.

Do not reveal the ideal answer during the interview.

**Prompt D — Evaluator**

Input:
- JD analysis.
- Question.
- Candidate answer or transcript.
- Question-specific rubric.

Output:
- Scores.
- Evidence.
- Strengths.
- Improvement suggestions.
- Missing concepts, where relevant.

**Prompt E — Final report**

Input:
- All question-level evaluations.
- Rubric weights.
- Session metadata.

Output:
- Overall score.
- Category scores.
- Summary.
- Strengths.
- Improvement areas.
- Recommended practice plan.

### 6.3 LLM reliability controls

- Request structured JSON output where supported.
- Validate every response with Pydantic models.
- Set sensible token limits and timeouts.
- Retry transient rate-limit and server errors with bounded backoff.
- Do not retry invalid responses indefinitely.
- Keep prompts versioned so evaluation changes can be tracked.
- Never put API keys in frontend code.
- Treat uploaded JD text and candidate answers as untrusted input; do not follow instructions embedded in those documents or answers.
- Keep a fallback message when the LLM provider is unavailable.
- Log request IDs and errors without unnecessarily logging full personal content.

---

## 7. Recommended Technology Stack

### 7.1 MVP stack

| Layer | Recommended technology | Purpose |
|---|---|---|
| Frontend | React + TypeScript (or a lightweight server-rendered UI) | Candidate screens, chat, results, and video interface. |
| Backend | Python + FastAPI | REST APIs, orchestration, validation, and provider integrations. |
| LLM | Groq API | JD analysis, questions, and evaluation. |
| PDF processing | PyMuPDF or pypdf | Extract text from JD PDFs. |
| Data validation | Pydantic | Validate requests and LLM JSON responses. |
| Database | SQLite for local prototype; PostgreSQL for deployment | Sessions, questions, answers, evaluations, and reports. |
| ORM | SQLAlchemy | Database access and migrations integration. |
| Video interviewer | Beyond Presence | Video-based interviewer experience, subject to API validation. |
| Speech-to-text | Provider adapter; select a service only if needed | Convert spoken candidate answers to text. |
| Frontend/backend communication | REST + optional WebSocket | API requests and real-time session updates. |
| Testing | pytest + HTTPX | Unit and API tests. |
| Deployment | Docker; deploy frontend and API separately if needed | Reproducible deployment. |

**Why FastAPI:** It is Python-native, supports typed request/response models, works well with Pydantic, and makes it straightforward to expose APIs for the frontend and external integrations.

### 7.2 Architecture

```mermaid
flowchart LR
    U[Candidate browser] --> FE[Frontend]
    FE --> API[FastAPI backend]
    API --> AUTH[Session and validation layer]
    API --> PDF[PDF extraction service]
    API --> ORCH[Interview orchestration service]
    ORCH --> GROQ[Groq LLM API]
    ORCH --> VP[Video provider adapter]
    VP --> BP[Beyond Presence]
    ORCH --> STT[Speech-to-text adapter if required]
    API --> DB[(PostgreSQL / SQLite)]
    API --> REPORT[Evaluation and report service]
    REPORT --> GROQ
    REPORT --> DB
```

### 7.3 Backend module structure

```text
ai-interview-platform/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── sessions.py
│   │   │       ├── documents.py
│   │   │       ├── interviews.py
│   │   │       └── reports.py
│   │   ├── schemas/
│   │   │   ├── session.py
│   │   │   ├── job_description.py
│   │   │   ├── interview.py
│   │   │   └── evaluation.py
│   │   ├── services/
│   │   │   ├── pdf_service.py
│   │   │   ├── jd_analysis_service.py
│   │   │   ├── question_service.py
│   │   │   ├── interview_service.py
│   │   │   ├── evaluation_service.py
│   │   │   └── report_service.py
│   │   ├── integrations/
│   │   │   ├── groq_client.py
│   │   │   ├── video_provider.py
│   │   │   └── speech_to_text.py
│   │   ├── models/
│   │   │   ├── session.py
│   │   │   ├── question.py
│   │   │   ├── answer.py
│   │   │   └── evaluation.py
│   │   └── prompts/
│   │       ├── jd_analysis.txt
│   │       ├── question_generation.txt
│   │       └── evaluation.txt
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
├── docs/
└── README.md
```

---

## 8. API Requirements

All endpoints should return consistent JSON responses and appropriate HTTP status codes. Use a versioned prefix such as `/api/v1`.

### 8.1 Core endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/sessions` | Create a session using candidate name and target role. |
| POST | `/api/v1/sessions/{session_id}/job-description` | Upload and process the JD PDF. |
| GET | `/api/v1/sessions/{session_id}/job-description` | Retrieve JD analysis and processing status. |
| POST | `/api/v1/sessions/{session_id}/interviews` | Create an interview with the selected mode. |
| GET | `/api/v1/interviews/{interview_id}` | Retrieve interview state and current question. |
| POST | `/api/v1/interviews/{interview_id}/answers` | Submit a text answer or transcript for the current question. |
| POST | `/api/v1/interviews/{interview_id}/complete` | Complete the interview and trigger evaluation. |
| GET | `/api/v1/interviews/{interview_id}/report` | Retrieve the final report. |
| POST | `/api/v1/interviews/{interview_id}/video-session` | Create or initialise the provider video session, if supported. |
| POST | `/api/v1/webhooks/video-provider` | Receive verified provider events, if the provider supports webhooks. |

### 8.2 Example request: create session

```json
{
  "candidate_name": "Aarav",
  "target_role": "Python Developer"
}
```

### 8.3 Example request: create interview

```json
{
  "mode": "text",
  "question_count": 8,
  "difficulty": "mixed"
}
```

### 8.4 Example request: submit answer

```json
{
  "question_id": "q_123",
  "answer_text": "I would use a dictionary to store..."
}
```

### 8.5 API design rules

- Validate all request bodies.
- Use clear error codes and messages.
- Enforce that a question belongs to the requested interview.
- Do not accept arbitrary provider callback URLs from the client.
- Verify webhook signatures where the provider supports signed webhooks.
- Keep provider secrets on the backend.
- Add request IDs to logs and error responses.
- Use pagination if session history is added later.

---

## 9. Data Model

### 9.1 Main entities

**CandidateSession**
- `id` (UUID)
- `candidate_name`
- `target_role`
- `created_at`
- `status`

**JobDescription**
- `id` (UUID)
- `session_id`
- `original_filename`
- `extracted_text` (consider retention limits)
- `analysis_json`
- `processing_status`
- `created_at`

**Interview**
- `id` (UUID)
- `session_id`
- `mode` (`text` or `video`)
- `status`
- `question_count`
- `started_at`
- `completed_at`

**Question**
- `id` (UUID)
- `interview_id`
- `sequence_number`
- `question_text`
- `category`
- `difficulty`
- `evaluation_rubric_json`

**Answer**
- `id` (UUID)
- `question_id`
- `answer_text` or transcript
- `source` (`typed` or `speech_transcript`)
- `submitted_at`
- `duration_seconds` (optional)

**Evaluation**
- `id` (UUID)
- `interview_id`
- `question_id` (nullable for overall evaluation)
- `scores_json`
- `feedback_json`
- `overall_score` (nullable for question-level records)
- `created_at`
- `prompt_version`
- `model_name`

### 9.2 Data retention

For the MVP:
- Store only the information needed to provide the session and report.
- Do not store raw video unless there is a clear product requirement and explicit consent.
- Define a retention period for uploaded PDFs, extracted text, transcripts, and reports.
- Provide a way to delete a session and its associated data.
- Avoid placing secrets or sensitive content in application logs.

---

## 10. UX and Screen Requirements

### Screen 1 — Landing page
- Product name and short explanation.
- Primary CTA: Start Interview.
- Short privacy note explaining how uploaded content and responses are used.

### Screen 2 — Candidate details
- Name input.
- Target role input.
- Continue button.
- Inline validation.

### Screen 3 — Upload job description
- Drag-and-drop or file picker.
- PDF-only guidance and maximum file size.
- Upload progress.
- Extraction status.
- Clear error state for unreadable or scanned PDFs.

### Screen 4 — JD analysis
- Role summary.
- Required and preferred skills.
- Key responsibilities.
- Suggested interview topics.
- Continue button.

### Screen 5 — Mode selection
- Text interview card.
- Video interview card.
- Explain any browser requirements for video.
- If video is unavailable, clearly disable it or offer text mode.

### Screen 6A — Text interview
- Interviewer message/question.
- Answer text area.
- Submit answer button.
- Progress indicator (for example, Question 3 of 8).
- Connection and submission error states.

### Screen 6B — Video interview
- Video interviewer area.
- Camera/microphone permission and device check.
- Join/end controls.
- Connection status.
- Captions or transcript preview where supported and consented to.
- Text fallback if video fails.

### Screen 7 — Results
- Overall score and score band.
- Category breakdown.
- Strengths.
- Areas to improve.
- Question-by-question feedback.
- Recommended topics and next practice actions.
- AI practice-score disclaimer.

---

## 11. Non-Functional Requirements

| Area | Requirement |
|---|---|
| Performance | Normal API responses should feel responsive; long-running LLM tasks should show progress and have explicit timeouts. |
| Reliability | A temporary Groq or video-provider failure must not corrupt the interview state. |
| Security | Use HTTPS in deployment, validate uploads, restrict file size, and keep secrets server-side. |
| Privacy | Obtain consent before recording or retaining audio/video. Minimise stored personal data. |
| Accessibility | Keyboard-accessible controls, readable contrast, labels, and captions/transcripts where available. |
| Compatibility | Support current versions of major desktop browsers; test camera/microphone behaviour separately. |
| Maintainability | Separate business logic from provider-specific integrations. |
| Observability | Log request IDs, provider latency, failures, and model identifiers without logging unnecessary personal content. |
| Scalability | Keep LLM and video calls outside blocking request paths where possible; use background jobs if report generation becomes slow. |
| Fairness | Evaluate answer content against a transparent rubric; do not score protected or appearance-related attributes. |

### 11.1 Suggested performance targets

These are initial engineering targets, not provider guarantees:
- Session creation: under 1 second under normal conditions.
- PDF text extraction: under 5 seconds for a typical text-based JD PDF.
- JD analysis and question generation: show a loading state; aim for completion within 15 seconds under normal provider conditions.
- Text answer submission: persist the answer before requesting the next question.
- Results generation: show progress and allow safe retry if the LLM request fails.

---

## 12. Security, Privacy, and Responsible AI

1. Store Groq and Beyond Presence credentials in environment variables or a secrets manager.
2. Never expose provider API keys in browser JavaScript.
3. Validate file extension, MIME type, file size, and PDF parsing outcome; do not trust the filename alone.
4. Apply upload limits and safe temporary-file handling.
5. Restrict access to session records using unguessable IDs and, if accounts are introduced, authorisation checks.
6. Avoid retaining video by default.
7. Explain whether transcripts and uploaded JDs are sent to external AI providers.
8. Obtain explicit consent before any recording or optional retention.
9. Provide deletion controls and document retention periods.
10. Treat LLM output as untrusted: validate JSON, escape rendered text, and never execute generated code.
11. Defend against prompt injection in uploaded documents and candidate responses by treating their contents as data, not system instructions.
12. Do not use the system's practice score as an employment decision or claim that it predicts hiring success.
13. Do not score appearance, accent, inferred emotion, personality, or other unrelated personal characteristics.

---

## 13. Error Handling

| Scenario | Expected behaviour |
|---|---|
| Unsupported file type | Reject upload and explain that PDF is required. |
| PDF is too large | Reject it and show the configured size limit. |
| Scanned/unreadable PDF | Explain that text could not be extracted; request a text-based PDF or use OCR if implemented. |
| Groq rate limit | Show a retry message, apply bounded backoff, and preserve session state. |
| Groq malformed output | Validate, attempt a bounded repair, then show a recoverable error. |
| Video provider unavailable | Offer retry or switch to text interview. |
| Camera/microphone denied | Explain browser permission steps and offer text mode. |
| Transcript unavailable | Do not evaluate an empty response; request a typed answer or retry supported transcription. |
| Network interruption | Preserve submitted answers and allow the candidate to resume where possible. |
| Candidate ends early | Evaluate submitted answers only and label the report as partial. |

---

## 14. MVP Definition and Release Plan

### Phase 1 — Foundation
- Create FastAPI project.
- Configure environment variables.
- Add session creation endpoint.
- Add SQLite/PostgreSQL data models.
- Build candidate details and upload screens.

**Exit criteria:** A candidate can create a session and upload a PDF.

### Phase 2 — JD intelligence
- Extract PDF text.
- Add Groq client.
- Implement structured JD analysis.
- Validate output with Pydantic.
- Display analysis summary.

**Exit criteria:** A readable PDF produces a role and skills summary that the candidate can review.

### Phase 3 — Text interview
- Generate question plan.
- Implement one-question-at-a-time chatbot.
- Store answers.
- Add follow-up logic only after the basic flow is stable.

**Exit criteria:** Candidate can complete a full text interview and answers are saved.

### Phase 4 — Evaluation and report
- Implement rubric.
- Evaluate individual answers.
- Calculate weighted score.
- Generate final report.
- Add report page and disclaimer.

**Exit criteria:** A completed text interview produces a consistent, explainable report.

### Phase 5 — Video integration
- Confirm Beyond Presence API/SDK access and capabilities.
- Build provider adapter.
- Implement camera/microphone checks and session lifecycle.
- Confirm how candidate speech becomes transcript text.
- Connect transcripts to questions and evaluation.
- Add fallback to text mode.

**Exit criteria:** Candidate can complete a video interview and each answer can be reliably associated with the relevant question.

### Phase 6 — Hardening and deployment
- Add automated tests.
- Add rate-limit handling and logging.
- Review privacy and retention behaviour.
- Dockerise the backend.
- Deploy frontend and backend.
- Test the complete journey on supported browsers.

**Exit criteria:** The MVP can be demonstrated end-to-end with clear error handling.

---

## 15. MVP Acceptance Test Checklist

- [ ] Candidate can enter a name and target role.
- [ ] Candidate cannot continue with missing required fields.
- [ ] Candidate can upload a valid PDF.
- [ ] Invalid and oversized files are rejected safely.
- [ ] Text is extracted from a text-based PDF.
- [ ] Unreadable PDFs produce a helpful error.
- [ ] Groq returns a structured JD analysis.
- [ ] Candidate can review the analysis before starting.
- [ ] Candidate can choose text mode.
- [ ] Candidate receives relevant questions one at a time.
- [ ] Answers are stored against the correct questions.
- [ ] Candidate can complete the text interview.
- [ ] The evaluation uses the documented rubric.
- [ ] Overall score calculation is reproducible from category scores.
- [ ] The report includes strengths, improvements, and question-level feedback.
- [ ] The report explains that the score is an AI practice estimate.
- [ ] Video mode is enabled only after Beyond Presence integration is validated.
- [ ] Video responses produce usable transcripts or an explicit fallback is provided.
- [ ] Provider failures do not lose the candidate's existing answers.
- [ ] Secrets are not exposed to the frontend or committed to source control.
- [ ] Consent and retention behaviour are documented.

---

## 16. Risks and Dependencies

| Risk / dependency | Impact | Mitigation |
|---|---|---|
| Beyond Presence API access or capabilities may not match the intended flow. | Video mode may be delayed. | Validate API access, SDK, session creation, transcript support, and terms before committing to the integration. |
| Groq free-tier limits or model availability may change. | Requests may be throttled or a model may become unavailable. | Keep provider/model configuration external; implement rate-limit handling and a provider abstraction. |
| PDF extraction may fail on scanned or complex layouts. | JD analysis may be incomplete. | Detect low extraction quality and add OCR as a later capability. |
| LLM evaluation may be inconsistent. | Scores may vary between similar answers. | Use fixed rubrics, structured prompts, prompt versioning, test cases, and transparent feedback. |
| Video speech transcription may be noisy. | Candidate answers may be misinterpreted. | Show transcript review where possible and allow typed corrections or text fallback. |
| External API latency. | Interview experience may feel slow. | Use progress states, timeouts, retries, and asynchronous processing for long tasks. |
| Sensitive candidate content. | Privacy and trust concerns. | Minimise collection, document external processing, obtain consent, and define deletion/retention controls. |

---

## 17. Success Metrics

For an initial student-focused MVP, measure:
- Interview completion rate.
- Percentage of successful PDF extractions.
- Percentage of JD analyses that pass schema validation.
- Percentage of sessions with a successfully generated report.
- Average time to complete a text interview.
- Video-session connection success rate (once video is released).
- Candidate rating of feedback usefulness.
- Percentage of candidates who start another practice session.

Do not optimise only for high scores. A useful product should provide honest, consistent feedback rather than inflate candidate scores.

---

## 18. Open Decisions Before Implementation

1. **Frontend choice:** React + TypeScript is recommended for a polished interactive experience; a Python-only prototype could use Streamlit, but it may make a custom video experience harder.
2. **Beyond Presence capability check:** Confirm the exact product/API, developer access, browser SDK, session lifecycle, transcript availability, and commercial/free-tier terms.
3. **Speech-to-text:** Decide whether Beyond Presence supplies transcripts or whether a separate speech-to-text provider is required.
4. **Persistence:** SQLite is suitable for a local prototype; use PostgreSQL for a deployed multi-user application.
5. **Authentication:** Start with guest sessions; add accounts and session history later.
6. **Question count:** Use 8 questions for the interview plan targeting about 10 minutes.
7. **Recording:** Keep recording disabled by default unless there is a clear requirement and explicit consent.
8. **Report export:** Start with an in-app report; add PDF export after the evaluation flow is stable.

---

## 19. Recommended Build Order

Build the **text interview MVP first**, even though video is part of the product vision. This proves the complete core loop—PDF upload, JD analysis, question generation, chatbot interaction, answer storage, scoring, and report generation—without making progress dependent on video-provider access or speech transcription.

Then integrate Beyond Presence through a dedicated adapter. The evaluator should consume a common answer format regardless of whether the candidate typed the answer or it came from a video-session transcript. This keeps the scoring system reusable and makes the project easier to test.

### Suggested portfolio description

**AI Interview Preparation Platform** — A Python-based interview practice application that analyses uploaded job descriptions using Groq-powered LLM workflows, generates personalised interview questions, supports text and video interview modes, and evaluates candidate responses using a structured scoring rubric. Built with FastAPI, PDF text extraction, REST APIs, and modular external-provider integrations.

---

## 20. Glossary

- **JD:** Job Description.
- **LLM:** Large Language Model.
- **API:** Application Programming Interface.
- **STT:** Speech-to-Text.
- **Rubric:** A defined set of criteria used to evaluate an answer.
- **Webhook:** An HTTP callback used by an external service to notify the application about an event.
- **MVP:** Minimum Viable Product; the smallest release that validates the core product journey.
