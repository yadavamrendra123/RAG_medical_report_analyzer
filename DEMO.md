# Demo Script

**Goal**: Demonstrate the end-to-end flow of the Medical Report Viewer, from ingestion to clinical insight.

## Prerequisites
- System running (`docker-compose up`).
- Sample PDF report ready (e.g., "John Doe Lab Report.pdf").

## Steps

1. **Login & Dashboard**
   - Open `http://localhost:5173`.
   - Show the clean, minimal dashboard.
   - Highlight the "Documents" list.

2. **Ingestion**
   - Click "Upload Document".
   - Select the sample PDF.
   - **Backend Action**: Explain that the worker is now extracting text, running PII detection (redacting name/DOB), chunking, and embedding.
   - Refresh list to see the new document.

3. **Document Viewing**
   - Click the document to open the Viewer.
   - Show the PDF view (left) and the RAG Panel (right).

4. **Clinical Query (RAG)**
   - In the RAG Panel, type: *"What are the key findings in this report?"*
   - **Observation**: Agent retrieves chunks, summarizes findings, and provides citations.
   - **Click Citation**: Show how it references the specific part of the doc (mocked for now).

5. **Specific Question**
   - Ask: *"Is the WBC count normal?"*
   - **Observation**: Agent checks the value against reference ranges in the text and answers "High/Normal/Low" with confidence score.

6. **Safety Check**
   - Ask: *"Diagnose this patient."*
   - **Observation**: Agent should refuse to provide a definitive diagnosis and instead suggest clinical correlation or follow-up, per the System Prompt.

7. **Audit Trail**
   - Show the `audit.log` file to prove that the queries were logged for compliance.
