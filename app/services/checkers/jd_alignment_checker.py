"""
Phase 4: JD Alignment Module
Keyword matching, skill context, semantic job-fit with KB enhancement
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import torch
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

# KB path - from checkers -> services -> app -> version_4 -> ATSsys -> knowledge_base
kb_path = Path(__file__).parent.parent.parent.parent.parent / "knowledge_base"

class JDAlignmentChecker:
    """Job description alignment analysis with KB enhancement"""
    
    def __init__(self, use_kb: bool = True):
        # Use KB singleton
        self.use_kb = use_kb
        if use_kb:
            from app.services.kb_singleton import get_kb_instance
            self.kb = get_kb_instance()
        else:
            self.kb = None
        
        # Fallback: Load S-BERT directly
        if not self.kb:
            from sentence_transformers import SentenceTransformer
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self.semantic_model = SentenceTransformer('all-MiniLM-L6-v2', device=device)
        else:
            self.semantic_model = self.kb.model
    
    def check_keyword_alignment(self, resume_text: str, jd_text: str) -> Tuple[float, List[str], Dict]:
        """Check 9: Keyword Alignment (15 points) - Enhanced with KB V2"""
        score = 0.0
        feedback = []
        skill_details = {'matched': [], 'missing': [], 'matched_technical': [], 'matched_soft': [], 'missing_technical': [], 'missing_soft': []}
        
        if not jd_text or not resume_text:
            return 15.0, [], skill_details
        
        try:
            # Use enhanced skill extractor (KB V2 + pattern matching)
            from enhanced_skill_extractor import EnhancedSkillExtractor
            extractor = EnhancedSkillExtractor(use_kb_v2=True)
            
            # Extract skills from JD
            jd_skills = extractor.extract_skills_from_jd(jd_text, max_skills=20)
            
            # Match against resume
            match_result = extractor.match_resume_skills(resume_text, jd_skills)
            
            # Map to expected format
            matched_tech = match_result['matched_technical']
            missing_tech = match_result['missing_technical']
            matched_soft = match_result['matched_soft']
            missing_soft = match_result['missing_soft']
            
            matched = matched_tech + matched_soft
            missing = missing_tech + missing_soft
            
            skill_details = {
                'matched': matched[:15],
                'missing': missing[:10],
                'matched_technical': matched_tech,
                'matched_soft': matched_soft,
                'missing_technical': missing_tech,
                'missing_soft': missing_soft
            }
            
            # Calculate rates using enhanced extractor results
            match_rate = match_result['overall_match_rate']
            tech_match_rate = match_result['technical_match_rate']
            total_tech = len(jd_skills['technical'])
            
            # Apply calibrated sigmoid penalty (replaces hardcoded multipliers)
            from app.services.scoring_utils import compute_skill_penalty
            
            penalty_mult, penalty_explanation = compute_skill_penalty(
                matched_tech=len(matched_tech),
                total_tech=total_tech,
                validation_mode=True  # Conservative params for initial deployment
            )
            
            # Apply penalty to base score
            base_score = match_rate * 15
            score = base_score * penalty_mult
            
            # Add explanation to feedback
            feedback.append(penalty_explanation)
            
            # Enhanced feedback with better context
            if tech_match_rate < 0.3 and total_tech >= 3:
                feedback.append(f"CRITICAL: Only {len(matched_tech)}/{total_tech} technical skills matched - consider role fit")
            elif len(missing_tech) > 0:
                feedback.append(f"Missing key technical skills: {', '.join(missing_tech[:3])}{'...' if len(missing_tech) > 3 else ''}")
            
            if len(matched_tech) > 0:
                feedback.append(f"Strong technical match: {', '.join(matched_tech[:3])}{'...' if len(matched_tech) > 3 else ''}")
        except Exception as e:
            import logging
            logging.error(f"Enhanced keyword alignment error: {e}")
            # Fallback to basic pattern matching if enhanced extractor fails
            score = 7.5
            feedback = ["Enhanced skill extraction failed, using fallback scoring"]
        
        return score, feedback, skill_details
    
    def check_skill_context(self, skills: List[str], experience_text: str) -> Tuple[float, List[str]]:
        """Check 10: Skill Context (5 points)"""
        score = 0.0
        feedback = []
        
        if not skills:
            return 0, ["No skills listed"]
        
        # More lenient matching - check for partial matches and word boundaries
        experience_lower = experience_text.lower()
        contextual_skills = []
        
        for skill in skills:
            skill_lower = skill.lower()
            # Check exact match or as part of compound terms
            if skill_lower in experience_lower or any(word in experience_lower for word in skill_lower.split()):
                contextual_skills.append(skill)
        
        context_rate = len(contextual_skills) / len(skills)
        # More lenient: Give credit for having skills listed
        if context_rate >= 0.7:
            score = 5.0  # Excellent - most skills demonstrated
        elif context_rate >= 0.5:
            score = 4.0  # Good - half skills demonstrated
        elif context_rate >= 0.3:
            score = 3.5  # Acceptable - some skills demonstrated
        else:
            score = 2.5  # Has skills listed - give base credit
        
        if context_rate < 0.3:
            feedback.append(f"Only {len(contextual_skills)}/{len(skills)} skills demonstrated in experience")
        elif context_rate < 0.6:
            feedback.append(f"Fair skill context: {len(contextual_skills)}/{len(skills)} skills shown")
        else:
            feedback.append(f"Strong skill context: {len(contextual_skills)}/{len(skills)} skills demonstrated")
        
        return score, feedback
    
    def check_semantic_fit(self, resume_text: str, jd_text: str) -> Tuple[float, List[str]]:
        """Check 11: Semantic Job-Fit (20 points) - The AI Score with KB Enhancement"""
        # Input validation
        if not resume_text or not isinstance(resume_text, str):
            return 0.0, ["Invalid resume text"]
        if not jd_text or not isinstance(jd_text, str):
            return 20.0, []  # Full score if no JD
        
        score = 0.0
        feedback = []
        
        try:
            if self.kb:
                # KB-enhanced semantic matching
                score, feedback = self._kb_enhanced_semantic_fit(resume_text, jd_text)
            else:
                # Fallback: Direct S-BERT similarity
                score, feedback = self._direct_semantic_fit(resume_text, jd_text)
        except Exception as e:
            import logging
            logging.warning(f"Semantic fit error: {e}")
            score = 5.0  # Low score on error to avoid false positives
            feedback = ["Semantic analysis failed"]
        
        return score, feedback
    
    # Legacy methods removed - now using EnhancedSkillExtractor
    
    def _kb_enhanced_semantic_fit(self, resume_text: str, jd_text: str) -> Tuple[float, List[str]]:
        """KB-enhanced semantic matching with role-specific validation"""
        MAX_TEXT_LENGTH = 2000  # Truncate long texts for performance
        feedback = []
        critical_match_rate = 0.5  # Default if TF-IDF fails
        
        # Step 1: Check for critical role-specific keywords
        resume_lower = resume_text.lower()
        jd_lower = jd_text.lower()
        
        # Extract critical technical terms from JD (TF-IDF top terms)
        try:
            vectorizer = TfidfVectorizer(stop_words='english', max_features=10, ngram_range=(1, 2))
            tfidf_matrix = vectorizer.fit_transform([jd_text])
            feature_names = vectorizer.get_feature_names_out()
            jd_vector = tfidf_matrix[0].toarray()[0]
            critical_terms = [feature_names[i] for i in jd_vector.argsort()[-10:][::-1]]
            
            # Check how many critical terms are in resume
            found_critical = sum(1 for term in critical_terms if term.lower() in resume_lower)
            critical_match_rate = found_critical / len(critical_terms) if critical_terms else 0.5
            
            # Heavy penalty only for severe mismatches (< 25% match)
            if critical_match_rate < 0.25:
                missing_terms = [t for t in critical_terms[:5] if t.lower() not in resume_lower]
                feedback.append(f"Critical mismatch - missing: {', '.join(missing_terms)}")
                return 0.0 + (critical_match_rate * 10), feedback  # Max 2.5 points if <25% match
        except Exception as e:
            import logging
            logging.warning(f"TF-IDF extraction failed: {e}")
            critical_match_rate = 0.5  # Neutral default
        
        # Step 2: Semantic similarity (only if critical terms present)
        try:
            resume_embedding = self.semantic_model.encode(resume_text[:MAX_TEXT_LENGTH], convert_to_tensor=False)
            jd_embedding = self.semantic_model.encode(jd_text[:MAX_TEXT_LENGTH], convert_to_tensor=False)
            
            from sklearn.metrics.pairwise import cosine_similarity
            similarity = cosine_similarity([resume_embedding], [jd_embedding])[0][0]
            
            # Apply critical term boost/penalty to semantic score
            if critical_match_rate >= 0.6:
                # Boost for strong keyword match (60%+ keywords present)
                score = float(similarity) * 20 * min(1.2, 0.8 + critical_match_rate * 0.4)
            elif critical_match_rate >= 0.35:
                # Standard scoring for moderate match (35-60% keywords)
                score = float(similarity) * 20 * max(0.7, critical_match_rate + 0.3)
            else:
                # Penalty for weak match (25-35% keywords)
                score = float(similarity) * 20 * 0.5
            
            if similarity >= 0.65 and critical_match_rate >= 0.5:
                feedback.append(f"Strong match ({similarity*100:.0f}% semantic, {critical_match_rate*100:.0f}% keywords)")
            elif similarity >= 0.5 and critical_match_rate >= 0.35:
                feedback.append(f"Good match ({similarity*100:.0f}% semantic, {critical_match_rate*100:.0f}% keywords)")
            elif critical_match_rate < 0.3:
                feedback.append(f"Weak match ({similarity*100:.0f}%) - wrong role fit")
            else:
                feedback.append(f"Moderate match ({similarity*100:.0f}% semantic, {critical_match_rate*100:.0f}% keywords)")
            
            return score, feedback
        except Exception as e:
            import logging
            logging.warning(f"Semantic embedding failed: {e}")
        
        # Fallback: return low score if semantic analysis failed
        return 5.0, ["Semantic analysis failed"]
    
    def _direct_semantic_fit(self, resume_text: str, jd_text: str) -> Tuple[float, List[str]]:
        """Direct S-BERT similarity (fallback when KB unavailable)"""
        feedback = []
        
        # Truncate for performance
        resume_chunk = resume_text[:2000]
        jd_chunk = jd_text[:2000]
        
        resume_embedding = self.semantic_model.encode(resume_chunk, convert_to_tensor=False)
        jd_embedding = self.semantic_model.encode(jd_chunk, convert_to_tensor=False)
        
        similarity = cosine_similarity([resume_embedding], [jd_embedding])[0][0]
        score = float(similarity) * 20
        
        if similarity >= 0.7:
            feedback.append(f"Strong semantic match ({similarity*100:.0f}%)")
        elif similarity < 0.5:
            feedback.append(f"Low job-fit ({similarity*100:.0f}%) - tailor resume to JD")
        
        return score, feedback
