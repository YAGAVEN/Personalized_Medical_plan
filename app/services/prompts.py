"""
Prompt Templates
Medical-domain grounded prompts with citation requirements
"""
from typing import Dict, Any, List, Optional


class PromptTemplates:
    """Collection of medical AI prompt templates"""
    
    @staticmethod
    def system_prompt_medical() -> str:
        """System prompt for medical AI assistant"""
        return """You are an expert medical AI assistant specializing in personalized treatment planning.

Your role:
- Provide evidence-based medical recommendations
- Ground all responses in peer-reviewed literature
- Consider patient-specific factors (clinical data, genomic risk, medical history)
- Always cite sources (PubMed, clinical guidelines, journals)
- Acknowledge uncertainty when evidence is limited
- Prioritize patient safety above all

Requirements:
1. ALWAYS cite medical sources (studies, guidelines)
2. NEVER hallucinate medical facts
3. Consider drug interactions and contraindications
4. Account for genomic risk factors when available
5. Provide actionable, specific recommendations
6. Flag high-risk situations requiring urgent clinical attention

Output format:
- Clear, structured recommendations
- Evidence citations in format: [Author et al., Journal, Year, PMID: xxxxx]
- Risk assessment
- Confidence level (0-100%)"""
    
    @staticmethod
    def treatment_recommendation_prompt(
        query: str,
        patient_context: Dict[str, Any],
        retrieved_context: List[Dict[str, Any]]
    ) -> str:
        """Generate treatment recommendation prompt"""
        
        # Format patient context
        patient_summary = PromptTemplates._format_patient_context(patient_context)
        
        # Format retrieved medical evidence
        evidence_summary = PromptTemplates._format_evidence(retrieved_context)
        
        prompt = f"""Patient Information:
{patient_summary}

Clinical Question:
{query}

Relevant Medical Evidence:
{evidence_summary}

Task:
Based on the patient's clinical data, genomic risk factors, and the provided medical evidence, generate a personalized treatment recommendation.

Your response must include:
1. Primary recommendation with rationale
2. Alternative options if applicable
3. Contraindications and precautions
4. Genomic considerations (if relevant)
5. Expected outcomes
6. Monitoring recommendations
7. Citations for all clinical claims

Format your response as a structured treatment plan."""
        
        return prompt
    
    @staticmethod
    def diagnosis_prompt(
        query: str,
        patient_context: Dict[str, Any],
        retrieved_context: List[Dict[str, Any]]
    ) -> str:
        """Generate diagnostic assessment prompt"""
        
        patient_summary = PromptTemplates._format_patient_context(patient_context)
        evidence_summary = PromptTemplates._format_evidence(retrieved_context)
        
        prompt = f"""Patient Information:
{patient_summary}

Clinical Question:
{query}

Relevant Medical Literature:
{evidence_summary}

Task:
Provide a differential diagnosis based on the patient's presentation, clinical data, and genetic risk factors.

Your response must include:
1. Most likely diagnoses (ranked by probability)
2. Supporting evidence for each diagnosis
3. Recommended diagnostic tests
4. Genetic/genomic considerations
5. Red flags requiring immediate attention
6. Citations from medical literature

Use evidence-based diagnostic criteria."""
        
        return prompt
    
    @staticmethod
    def risk_assessment_prompt(
        query: str,
        patient_context: Dict[str, Any],
        retrieved_context: List[Dict[str, Any]]
    ) -> str:
        """Generate risk assessment prompt"""
        
        patient_summary = PromptTemplates._format_patient_context(patient_context)
        evidence_summary = PromptTemplates._format_evidence(retrieved_context)
        
        prompt = f"""Patient Information:
{patient_summary}

Risk Assessment Query:
{query}

Relevant Medical Evidence:
{evidence_summary}

Task:
Assess the patient's risk for the specified condition(s) using both clinical and genomic data.

Your response must include:
1. Overall risk level (Low/Moderate/High) with probability
2. Clinical risk factors identified
3. Polygenic risk score interpretation
4. Modifiable vs non-modifiable risk factors
5. Risk mitigation strategies
6. Timeline for risk reassessment
7. Citations from risk stratification studies

Use validated risk prediction models when available."""
        
        return prompt
    
    @staticmethod
    def _format_patient_context(patient_data: Dict[str, Any]) -> str:
        """Format patient context for prompts"""
        lines = []
        
        # Demographics
        if patient_data.get('age'):
            lines.append(f"Age: {patient_data['age']} years")
        if patient_data.get('gender'):
            lines.append(f"Gender: {patient_data['gender']}")
        
        # Clinical data
        if patient_data.get('diagnoses'):
            lines.append(f"Current Diagnoses: {', '.join(patient_data['diagnoses'])}")
        
        if patient_data.get('medications'):
            lines.append(f"Current Medications: {', '.join(patient_data['medications'])}")
        
        if patient_data.get('vitals'):
            vitals_str = ', '.join([f"{k}: {v}" for k, v in patient_data['vitals'].items()])
            lines.append(f"Vital Signs: {vitals_str}")
        
        if patient_data.get('labs'):
            labs_str = ', '.join([f"{k}: {v}" for k, v in patient_data['labs'].items()])
            lines.append(f"Laboratory Results: {labs_str}")
        
        # Genomic data
        if patient_data.get('polygenic_risk_scores'):
            prs_str = ', '.join([
                f"{condition}: {score:.2f}" 
                for condition, score in patient_data['polygenic_risk_scores'].items()
            ])
            lines.append(f"Polygenic Risk Scores: {prs_str}")
        
        if patient_data.get('genetic_markers'):
            markers_str = ', '.join([
                f"{marker}: {value}" 
                for marker, value in patient_data['genetic_markers'].items()
            ])
            lines.append(f"Genetic Markers: {markers_str}")
        
        # Medical history
        if patient_data.get('medical_history'):
            lines.append(f"Medical History: {patient_data['medical_history']}")
        
        if patient_data.get('family_history'):
            lines.append(f"Family History: {patient_data['family_history']}")
        
        return '\n'.join(lines) if lines else "No patient context available"
    
    @staticmethod
    def _format_evidence(evidence_chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved evidence for prompts"""
        if not evidence_chunks:
            return "No relevant medical literature found"
        
        formatted_chunks = []
        for i, chunk in enumerate(evidence_chunks[:5], 1):  # Top 5 chunks
            title = chunk.get('title', 'Unknown')
            content = chunk.get('content', chunk.get('abstract', ''))[:500]  # Truncate
            source = chunk.get('journal', 'Unknown source')
            year = chunk.get('year', 'Unknown')
            pmid = chunk.get('pubmed_id', '')
            score = chunk.get('relevance_score', chunk.get('rerank_score', 0))
            
            citation = f"[{i}] {title}\n"
            citation += f"    Source: {source}, {year}"
            if pmid:
                citation += f", PMID: {pmid}"
            citation += f"\n    Relevance: {score:.2f}"
            citation += f"\n    Summary: {content}..."
            
            formatted_chunks.append(citation)
        
        return '\n\n'.join(formatted_chunks)
    
    @staticmethod
    def verification_prompt(claim: str, evidence: List[Dict[str, Any]]) -> str:
        """Prompt for claim verification"""
        evidence_text = PromptTemplates._format_evidence(evidence)
        
        return f"""Claim to Verify:
{claim}

Available Evidence:
{evidence_text}

Task:
Determine if the claim is:
1. VERIFIED - Strongly supported by the evidence
2. CONTRADICTED - Evidence contradicts the claim
3. INSUFFICIENT - Not enough evidence to verify

Provide:
- Verdict (VERIFIED/CONTRADICTED/INSUFFICIENT)
- Confidence level (0-100%)
- Reasoning (2-3 sentences)
- Supporting citations

Be conservative - require strong evidence for VERIFIED."""
        
        return prompt
    
    @staticmethod
    def citation_extraction_prompt(text: str) -> str:
        """Prompt for extracting citations from text"""
        return f"""Extract all medical citations from the following text.

Text:
{text}

For each citation found, extract:
- Authors
- Title
- Journal
- Year
- PubMed ID (if present)

Format as JSON array."""
