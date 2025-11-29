from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from core.retrieval import RetrievalService
from models.rag import RAGResponse, Citation
import json
import os

class ClinicalAgent:
    def __init__(self):
        self.retrieval_service = RetrievalService()
        self.llm = ChatGoogleGenerativeAI(
            model=os.getenv("LLM_MODEL", "gemini-2.5-flash"),
            temperature=0,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
        # System Prompt
        self.system_prompt = """You are a clinical document assistant. 
Your goal is to answer clinical queries based ONLY on the provided context.
Always cite exact source chunks (file, page, chunk id) for every factual claim.

Output format: JSON with fields:
- answer: A comprehensive natural language answer.
- findings: A list of specific clinical findings mentioned.
- impression: A brief summary or impression.
- confidence_score: A float between 0.0 and 1.0 indicating confidence.

If you are unsure or the data is insufficient, respond with 'INSUFFICIENT DATA' in the answer and a low confidence score.
Do not provide new diagnoses; instead recommend next clinical steps if appropriate.
"""

    async def process_query(self, query: str, patient_id: str = None, filters: dict = None) -> RAGResponse:
        # 1. Retrieve Context
        # Add patient_id to filters if provided
        search_filters = filters or {}
        if patient_id:
            search_filters["patient_id"] = patient_id
            
        docs = await self.retrieval_service.retrieve(query, filters=search_filters, k=5)
        
        if not docs:
            return RAGResponse(
                answer="No relevant documents found for this patient.",
                confidence_score=0.0,
                citations=[]
            )

        # 2. Prepare Context String
        context_str = ""
        citations_map = {}
        for i, doc in enumerate(docs):
            doc_id = doc.get('id', str(i))
            source = doc['metadata'].get('source', 'Unknown')
            page = doc['metadata'].get('page', 'N/A')
            content = doc['content']
            context_str += f"[ID:{doc_id}] Source: {source} (Page {page})\nContent: {content}\n\n"
            
            citations_map[doc_id] = Citation(
                file_name=source,
                page_number=int(page) if str(page).isdigit() else None,
                chunk_id=doc_id,
                text_preview=content[:100] + "...",
                score=doc.get('score', 0.0)
            )

        # 3. Generate Answer
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("user", "Context:\n{context}\n\nQuery: {query}")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            response_str = await chain.ainvoke({"context": context_str, "query": query})
            # Parse JSON output (assuming LLM follows instructions, might need robust parsing)
            # For this MVP, we'll try to parse JSON, fallback to text if it fails
            try:
                # Clean up potential markdown code blocks
                clean_json = response_str.replace("```json", "").replace("```", "").strip()
                data = json.loads(clean_json)
                
                # Map citations back
                # In a real agent, we'd ask the LLM to return citation IDs in the JSON
                # For now, we'll return all retrieved docs as potential citations
                # or implement a more sophisticated citation matching.
                # Let's just return the top k docs as citations for the MVP.
                active_citations = list(citations_map.values())
                
                return RAGResponse(
                    answer=data.get("answer", ""),
                    findings=data.get("findings", []),
                    impression=data.get("impression"),
                    confidence_score=data.get("confidence_score", 0.8),
                    citations=active_citations
                )
            except json.JSONDecodeError:
                # Fallback if LLM doesn't output valid JSON
                return RAGResponse(
                    answer=response_str,
                    confidence_score=0.5,
                    citations=list(citations_map.values())
                )
                
        except Exception as e:
            print(f"Error in RAG generation: {e}")
            return RAGResponse(
                answer="An error occurred while generating the response.",
                confidence_score=0.0
            )
