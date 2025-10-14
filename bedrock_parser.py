"""
AWS Bedrock LaTeX Resume Parser

Uses AWS Bedrock with Claude 3 to parse LaTeX resumes and extract meaningful content.
Focuses on extracting actual achievements, skills, and experience for job matching.
"""

import json
import boto3
from typing import Dict, List
from dataclasses import dataclass, asdict
import re

@dataclass
class ExperienceEntry:
    """Represents work experience with actual content"""
    company: str
    position: str
    duration: str
    location: str
    technologies: List[str]  # Technologies used
    description: str  # All bullet points and achievements

@dataclass
class ProjectEntry:
    """Represents a project with technical details"""
    name: str
    duration: str
    description: str  # All project details and achievements
    technologies: List[str]  # Technologies used

@dataclass
class ResumeData:
    """Complete resume data extracted by LLM"""
    name: str
    contact_info: Dict[str, str]
    summary: str
    work_experience: List[ExperienceEntry]
    projects: List[ProjectEntry]
    technical_skills: List[str]
    key_achievements: List[str]  # Top achievements across all experience
    education: List[Dict[str, str]]

class BedrockResumeParser:
    """AWS Bedrock-based resume parser using Claude 3"""
    
    def __init__(self, region_name: str = "us-east-1"):
        """Initialize Bedrock client"""
        self.region_name = region_name
        self.bedrock_client = None
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"
        
        try:
            self.bedrock_client = boto3.client(
                'bedrock-runtime',
                region_name=region_name
            )
            print(f"✅ AWS Bedrock client initialized for region: {region_name}")
        except Exception as e:
            print(f"❌ Failed to initialize Bedrock client: {e}")
            print("Please ensure AWS credentials are configured and Bedrock is enabled in your region")
            raise
    
    def parse_file(self, file_path: str) -> ResumeData:
        """Parse LaTeX resume file using AWS Bedrock"""
        print(f"🤖 Parsing LaTeX file with AWS Bedrock: {file_path}")
        
        # Read the LaTeX file
        with open(file_path, 'r', encoding='utf-8') as f:
            latex_content = f.read()
        
        # Clean LaTeX to make it more readable for LLM
        clean_latex = self._clean_latex_for_llm(latex_content)
        # print(clean_latex)
        
        # Extract structured data using Claude 3
        resume_data = self._extract_with_claude(clean_latex)
        
        print(f"✅ Successfully parsed resume for: {resume_data.name}")
        return resume_data
    
    def _clean_latex_for_llm(self, latex_content: str) -> str:
        """Clean LaTeX content to make it more readable for LLM"""
        # Remove LaTeX document structure
        text = latex_content
        
        # Remove document class and packages
        text = re.sub(r'\\documentclass.*?\\begin\{document\}', '', text, flags=re.DOTALL)
        text = re.sub(r'\\end\{document\}.*', '', text, flags=re.DOTALL)
        text = re.sub(r'\\usepackage.*?\n', '', text)
        text = re.sub(r'\\input.*?\n', '', text)
        
        # Convert sections to readable format
        text = re.sub(r'\\section\{([^}]+)\}', r'\n\n=== \1 ===\n', text)
        text = re.sub(r'\\subsection\{([^}]+)\}', r'\n--- \1 ---\n', text)
        
        # Convert resume items to bullet points BEFORE removing other commands
        text = re.sub(r'\\resumeItem\{([^}]+)\}', r'• \1', text)
        text = re.sub(r'\\resumeItemListStart', '', text)
        text = re.sub(r'\\resumeItemListEnd', '', text)
        
        # Clean up commands but keep content
        text = re.sub(r'\\textbf\{([^}]+)\}', r'**\1**', text)  # Bold
        text = re.sub(r'\\textit\{([^}]+)\}', r'*\1*', text)  # Italic
        text = re.sub(r'\\textnormal\{([^}]+)\}', r'\1', text)  # Normal text
        text = re.sub(r'\\href\{[^}]+\}\{([^}]+)\}', r'\1', text)  # Links
        
        # Remove other LaTeX commands (but preserve content we already converted)
        text = re.sub(r'\\[a-zA-Z]+\{[^}]*\}', '', text)
        text = re.sub(r'\\[a-zA-Z]+', '', text)
        
        # Clean up formatting
        text = re.sub(r'[{}]', '', text)  # Remove braces
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'\n\s*\n', '\n\n', text)  # Multiple newlines to double
        
        return text.strip()
    
    def _extract_with_claude(self, clean_latex: str) -> ResumeData:
        """Extract structured data using Claude 3"""
        
        # Create prompt for Claude
        prompt = f"""
You are an expert resume parser. Parse the following LaTeX resume content and extract structured information for job matching.

Resume Content:
{clean_latex}

Please extract the following information and return it as a JSON object:

{{
    "name": "Full name of the candidate",
    "contact_info": {{
        "email": "email address",
        "phone": "phone number",
        "location": "city, state/country",
        "github": "GitHub username if mentioned",
        "linkedin": "LinkedIn username if mentioned"
    }},
    "summary": "Professional summary or objective (2-3 sentences)",
    "work_experience": [
        {{
            "company": "Company name",
            "position": "Job title",
            "duration": "Start date - End date",
            "location": "City, State/Country",
            "technologies": ["Python", "AWS", "Machine Learning", "Docker"],
            "description": "All bullet points and achievements mentioned under this company/position"
        }}
    ],
    "projects": [
        {{
            "name": "Project name",
            "duration": "Start date - End date",
            "description": "All bullet points and achievements mentioned under this project",
            "technologies": ["Python", "AWS", "TensorFlow", "Docker"],

        }}
    ],
    "technical_skills": [
        "Skills mentioned under the Technical Skills section"
    ],
    "key_achievements": [
        "Key achievements mentioned under the Key Achievements section"
    ],
    "education": [
        {{
            "institution": "University name",
            "degree": "Degree name",
            "duration": "Start year - End year",
            "gpa": "GPA if mentioned"
        }}
    ]
}}

Focus on:
1. TECHNOLOGIES: List all technical skills and tools used
2. DESCRIPTIONS: What was actually built or accomplished
5. Keep it SIMPLE and FOCUSED on job matching content

Return ONLY the JSON object, no other text.
"""

        try:
            # Call Claude 3 via Bedrock
            response = self.bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4000,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            claude_response = response_body['content'][0]['text']
            
            print("🤖 Claude 3 response received")
            print(f"📝 Raw response length: {len(claude_response)} characters")
            print(f"📝 First 500 chars: {claude_response[:500]}")
            
            # Extract JSON from response
            json_start = claude_response.find('{')
            json_end = claude_response.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = claude_response[json_start:json_end]
                print(f"📝 Extracted JSON: {json_str[:200]}...")
                resume_dict = json.loads(json_str)
                
                # Convert to ResumeData object
                return self._dict_to_resume_data(resume_dict)
            else:
                raise ValueError("No valid JSON found in Claude response")
                
        except Exception as e:
            print(f"❌ Error calling Claude 3: {e}")
            # Fallback to basic parsing
            return self._fallback_parsing(clean_latex)
    
    def _dict_to_resume_data(self, data: Dict) -> ResumeData:
        """Convert dictionary to ResumeData object"""
        # Convert work experience
        work_experience = []
        for exp in data.get('work_experience', []):
            work_experience.append(ExperienceEntry(
                company=exp.get('company', ''),
                position=exp.get('position', ''),
                duration=exp.get('duration', ''),
                location=exp.get('location', ''),
                technologies=exp.get('technologies', []),
                description=exp.get('description', '')
            ))
        
        # Convert projects
        projects = []
        for proj in data.get('projects', []):
            projects.append(ProjectEntry(
                name=proj.get('name', ''),
                duration=proj.get('duration', ''),
                description=proj.get('description', ''),
                technologies=proj.get('technologies', []),
            ))
        
        return ResumeData(
            name=data.get('name', 'Unknown'),
            contact_info=data.get('contact_info', {}),
            summary=data.get('summary', ''),
            work_experience=work_experience,
            projects=projects,
            technical_skills=data.get('technical_skills', []),
            key_achievements=data.get('key_achievements', []),
            education=data.get('education', [])
        )
    
    def _fallback_parsing(self, clean_latex: str) -> ResumeData:
        """Fallback parsing if Claude fails"""
        print("⚠️ Using fallback parsing")
        
        return ResumeData(
            name="Unknown",
            contact_info={},
            summary="",
            work_experience=[],
            projects=[],
            technical_skills=[],
            key_achievements=[],
            education=[]
        )
    
    def save_data(self, output_file: str):
        """Save parsed data to JSON file"""
        if not hasattr(self, 'resume_data'):
            raise ValueError("No resume data to save. Parse a file first.")
        
        # Convert to dictionary for JSON serialization
        data_dict = asdict(self.resume_data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Resume data saved to: {output_file}")

# Test function
def test_bedrock_parser():
    """Test the Bedrock parser"""
    try:
        parser = BedrockResumeParser()
        
        # Parse the LaTeX file
        resume_data = parser.parse_file("Aud.tex")
        parser.resume_data = resume_data
        
        # Save parsed data
        parser.save_data("bedrock_parsed_resume.json")
        
        print("\n✅ AWS Bedrock parser test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ AWS Bedrock parser test failed: {e}")
        return False

if __name__ == "__main__":
    test_bedrock_parser()
