import spacy
from collections import Counter
from datetime import datetime
import google.generativeai as genai

class ResumeAnalyzer:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        
        # Define job roles and required skills
        self.job_roles = {
            "Data Scientist": {"python", "machine learning", "data science", "analytics"},
            "Software Engineer": {"python", "java", "sql", "git", "docker"},
            "Web Developer": {"html", "css", "javascript", "react", "node.js"},
            "DevOps Engineer": {"aws", "docker", "kubernetes", "python"},
            "Data Analyst": {"python", "sql", "analytics", "data visualization"}
        }

    def analyze_resume(self, resume_text, gemini_results=None, gemini_api_key=None, job_role=None, role_info=None):
        """
        Analyze resume text and return metrics, optionally merging Gemini results.
        If gemini_api_key is provided, fetch Gemini results automatically.
        """
        if gemini_api_key:
            # Pass job role and role_info to Gemini so the model can provide role-specific recommendations
            gemini_results = self._get_gemini_results(resume_text, gemini_api_key, job_role=job_role, role_info=role_info)

        doc = self.nlp(resume_text)
        
        # Basic metrics
        word_count = len(resume_text.split())
        sentence_count = len(list(doc.sents))
        
        # Skills extraction
        skills = self._extract_skills(doc)
        
        # Experience analysis
        experience_years = self._analyze_experience(doc)
        
        # Calculate profile score
        profile_score = self._calculate_profile_score(
            word_count, sentence_count, len(skills), experience_years
        )
        
        # Generate job recommendations
        job_recommendations = self._match_job_roles(skills)
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "word_count": word_count,
                "sentence_count": sentence_count,
                "skills_count": len(skills),
                "experience_years": experience_years,
                "profile_score": profile_score
            },
            "skills": list(skills),
            "suggestions": self._generate_suggestions(
                word_count, sentence_count, skills, experience_years
            ),
            "job_recommendations": job_recommendations
        }

        if gemini_results:
            result = self._merge_gemini_results(result, gemini_results)
        return result
    
    def _extract_skills(self, doc):
        """Extract skills from resume"""
        tech_skills = {
            "python", "java", "javascript", "react", "node.js", "sql",
            "html", "css", "aws", "docker", "kubernetes", "git",
            "machine learning", "ai", "data science", "analytics"
        }
        
        skills = set()
        for token in doc:
            if token.text.lower() in tech_skills:
                skills.add(token.text)
            # Check for compound skills (e.g., "machine learning")
            if token.i < len(doc) - 1:
                bigram = (token.text + " " + doc[token.i + 1].text).lower()
                if bigram in tech_skills:
                    skills.add(bigram)
        
        return skills
    
    def _analyze_experience(self, doc):
        """Analyze years of experience"""
        experience_years = 0
        for token in doc:
            if token.like_num and token.i < len(doc) - 1:
                next_token = doc[token.i + 1]
                if "year" in next_token.text.lower():
                    try:
                        experience_years = max(experience_years, int(token.text))
                    except ValueError:
                        continue
        return experience_years
    
    def _calculate_profile_score(self, word_count, sentence_count, skills_count, experience_years):
        """Calculate profile score based on various metrics"""
        score = 0
        
        # Word count scoring (0-25 points)
        if word_count >= 300:
            score += 25
        else:
            score += (word_count / 300) * 25
        
        # Skills scoring (0-35 points)
        if skills_count >= 8:
            score += 35
        else:
            score += (skills_count / 8) * 35
        
        # Experience scoring (0-40 points)
        if experience_years >= 5:
            score += 40
        else:
            score += (experience_years / 5) * 40
        
        return min(round(score), 100)
    
    def _generate_suggestions(self, word_count, sentence_count, skills, experience_years):
        """Generate improvement suggestions based on analysis"""
        suggestions = []
        
        if word_count < 300:
            suggestions.append({
                "icon": "fa-file-text",
                "text": "Add more detail to your resume - aim for at least 300 words"
            })
            
        if len(skills) < 8:
            suggestions.append({
                "icon": "fa-code",
                "text": "Include more relevant technical skills and technologies"
            })
            
        if sentence_count < 10:
            suggestions.append({
                "icon": "fa-list",
                "text": "Add more achievements and responsibilities from your experience"
            })
            
        if experience_years < 2:
            suggestions.append({
                "icon": "fa-briefcase",
                "text": "Highlight any internships, projects, or relevant coursework"
            })
            
        if not suggestions:
            suggestions.append({
                "icon": "fa-star",
                "text": "Your resume looks great! Consider adding more quantifiable achievements"
            })
            
        return suggestions
    
    def _match_job_roles(self, skills):
        """Match extracted skills with job roles"""
        matched_jobs = []
        missing_skills = {}

        for job, required_skills in self.job_roles.items():
            matched_skills = skills & required_skills
            missing_skills_for_job = required_skills - skills

            if matched_skills:
                matched_jobs.append({
                    "job": job,
                    "matched_skills": list(matched_skills),
                    "missing_skills": list(missing_skills_for_job)
                })
        
        return matched_jobs
    
    def _merge_gemini_results(self, analysis_result, gemini_results):
        """
        Merge Gemini results into the analysis output.
        Assumes gemini_results is a dict with keys similar to analysis_result.
        """
        # Merge skills
        if "skills" in gemini_results:
            analysis_result["skills"] = list(set(analysis_result.get("skills", [])) | set(gemini_results["skills"]))
        # Merge metrics (add or update)
        if "metrics" in gemini_results:
            analysis_result["metrics"].update(gemini_results["metrics"])
        # Merge suggestions
        if "suggestions" in gemini_results:
            analysis_result["suggestions"].extend(gemini_results["suggestions"])
        # Merge job recommendations
        if "job_recommendations" in gemini_results:
            analysis_result["job_recommendations"].extend(gemini_results["job_recommendations"])
        # Add any other Gemini-specific fields
        for key in gemini_results:
            if key not in analysis_result:
                analysis_result[key] = gemini_results[key]
        return analysis_result
    
    def _get_gemini_results(self, resume_text, api_key, job_role=None, role_info=None):
        """
        Call Gemini API with resume_text and return structured results.
        """
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        # Build a role-aware prompt
        prompt = (
            "Extract the following from this resume text as a JSON object: "
            "skills (list), metrics (word_count, sentence_count, skills_count, experience_years), "
            "suggestions (list of dicts with icon and text), job_recommendations (list of dicts with job, matched_skills, missing_skills). "
            "Resume:\n" + resume_text
        )

        if job_role:
            prompt += f"\n\nTarget Role: {job_role}\n"
        if role_info and isinstance(role_info, dict):
            # Include role description and required skills if provided
            desc = role_info.get('description', '')
            skills = role_info.get('required_skills') or role_info.get('skills') or []
            prompt += f"\nRole Info:\nDescription: {desc}\nRequired Skills: {', '.join(skills)}\n"
        # Try a set of candidate model names until one succeeds
        candidate_models = [
            'gemini-1.5-flash',
            'gemini-1.5',
            'gemini-1.5-pro',
            'gemini-pro',
            'gemini'
        ]

        import json
        last_exception = None
        # Debug: print truncated prompt so we can verify role/job text is present
        try:
            print("[DEBUG] Sending prompt to Gemini (truncated to 2000 chars):\n", prompt[:2000])
        except Exception:
            pass

        for model_name in candidate_models:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)

                # Debug: print which model succeeded and its truncated response
                try:
                    print(f"[DEBUG] Gemini model used: {model_name}")
                    print("[DEBUG] Gemini raw response (truncated to 2000 chars):\n", response.text[:2000])
                except Exception:
                    pass

                # Try to parse the first JSON object found in the response
                for line in response.text.splitlines():
                    if line.strip().startswith('{'):
                        parsed = json.loads(line)
                        # annotate which model produced this
                        if isinstance(parsed, dict):
                            parsed.setdefault('model_used', model_name)
                        return parsed

                # Fallback: try parsing the whole response
                parsed = json.loads(response.text)
                if isinstance(parsed, dict):
                    parsed.setdefault('model_used', model_name)
                return parsed

            except Exception as e:
                print(f"[DEBUG] Model {model_name} failed: {e}")
                last_exception = e
                continue

        # If we get here none of the candidate models worked
        print("Gemini API error: no candidate model succeeded. Last error:", last_exception)
        return {}
