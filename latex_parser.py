"""
LaTeX Resume Parser

Parses LaTeX resume files and extracts structured data for analysis.
Focuses on extracting key sections: Education, Experience, Skills, Projects.
"""

import re
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class EducationEntry:
    """Represents an education entry"""
    institution: str
    degree: str
    duration: str
    gpa: str
    courses: List[str]

@dataclass
class ExperienceEntry:
    """Represents a work experience entry"""
    company: str
    position: str
    duration: str
    location: str
    bullets: List[str]

@dataclass
class SkillCategory:
    """Represents a skill category"""
    category: str
    skills: List[str]

@dataclass
class ProjectEntry:
    """Represents a project entry"""
    name: str
    duration: str
    description: List[str]

@dataclass
class ResumeData:
    """Complete resume data structure"""
    name: str
    contact_info: Dict[str, str]
    education: List[EducationEntry]
    experience: List[ExperienceEntry]
    skills: List[SkillCategory]
    projects: List[ProjectEntry]
    raw_text: str

class LaTeXResumeParser:
    """Parser for LaTeX resume files"""
    
    def __init__(self):
        self.raw_text = ""
        self.resume_data = None
    
    def parse_file(self, file_path: str) -> ResumeData:
        """Parse LaTeX resume file and return structured data"""
        print(f"📄 Parsing LaTeX file: {file_path}")
        
        # Read the file
        with open(file_path, 'r', encoding='utf-8') as f:
            self.raw_text = f.read()
        
        # Extract structured data
        resume_data = ResumeData(
            name=self._extract_name(),
            contact_info=self._extract_contact_info(),
            education=self._extract_education(),
            experience=self._extract_experience(),
            skills=self._extract_skills(),
            projects=self._extract_projects(),
            raw_text=self.raw_text
        )
        
        self.resume_data = resume_data
        print(f"✅ Successfully parsed resume for: {resume_data.name}")
        return resume_data
    
    def _extract_name(self) -> str:
        """Extract candidate name from LaTeX"""
        # Look for the name in the heading section
        name_pattern = r'\\Huge\\scshape\s+([^\\\\]+)'
        match = re.search(name_pattern, self.raw_text, re.DOTALL)
        
        if match:
            name = match.group(1).strip()
            # Clean up LaTeX commands and extra characters
            name = re.sub(r'\\[a-zA-Z]+', '', name)
            name = re.sub(r'[{}]', '', name)  # Remove braces
            return name
        
        return "Unknown"
    
    def _extract_contact_info(self) -> Dict[str, str]:
        """Extract contact information"""
        contact_info = {}
        
        # Extract email
        email_pattern = r'\\href\{mailto:([^}]+)\}'
        email_match = re.search(email_pattern, self.raw_text)
        if email_match:
            contact_info['email'] = email_match.group(1)
        
        # Extract phone
        phone_pattern = r'\\faPhone\\s+\(([^)]+)\)'
        phone_match = re.search(phone_pattern, self.raw_text)
        if phone_match:
            contact_info['phone'] = phone_match.group(1)
        
        # Extract location
        location_pattern = r'\\faMapMarker\\s+([^~]+)'
        location_match = re.search(location_pattern, self.raw_text)
        if location_match:
            contact_info['location'] = location_match.group(1).strip()
        
        # Extract GitHub
        github_pattern = r'\\href\{https://github\.com/([^}]+)\}'
        github_match = re.search(github_pattern, self.raw_text)
        if github_match:
            contact_info['github'] = github_match.group(1)
        
        # Extract LinkedIn
        linkedin_pattern = r'\\href\{http://www\.linkedin\.com/in/([^}]+)/\}'
        linkedin_match = re.search(linkedin_pattern, self.raw_text)
        if linkedin_match:
            contact_info['linkedin'] = linkedin_match.group(1)
        
        return contact_info
    
    def _extract_education(self) -> List[EducationEntry]:
        """Extract education section"""
        education = []
        
        # Find education section
        education_section = self._extract_section('EDUCATION')
        if not education_section:
            return education
        
        # Split by resumeSubheading to get individual entries
        entries = re.split(r'\\resumeSubheading', education_section)[1:]  # Skip first empty part
        
        # Process education entries
        
        for entry in entries:
            try:
                # Extract institution (first {})
                institution_match = re.search(r'\{([^}]+)\}', entry)
                if not institution_match:
                    continue
                institution = institution_match.group(1).strip()
                
                # Extract duration (second {})
                duration_match = re.search(r'\{([^}]+)\}', entry[institution_match.end():])
                if not duration_match:
                    continue
                duration = duration_match.group(1).strip()
                
                # Extract degree (third {})
                degree_match = re.search(r'\{([^}]+)\}', entry[institution_match.end() + duration_match.end():])
                if not degree_match:
                    continue
                degree = degree_match.group(1).strip()
                
                # Extract GPA (fourth {})
                gpa_match = re.search(r'\{([^}]+)\}', entry[institution_match.end() + duration_match.end() + degree_match.end():])
                if not gpa_match:
                    continue
                gpa = gpa_match.group(1).strip()
                
                # Clean up LaTeX commands
                institution = re.sub(r'\\[a-zA-Z]+', '', institution)
                degree = re.sub(r'\\[a-zA-Z]+', '', degree)
                degree = re.sub(r'\\textbf\{([^}]+)\}', r'\1', degree)  # Keep bold text
                gpa = re.sub(r'\\[a-zA-Z]+', '', gpa)
                gpa = re.sub(r'\\textnormal\{([^}]+)\}', r'\1', gpa)  # Keep textnormal content
                
                # Extract courses
                courses = self._extract_courses_from_education(education_section, institution)
                
                education.append(EducationEntry(
                    institution=institution,
                    degree=degree,
                    duration=duration,
                    gpa=gpa,
                    courses=courses
                ))
                
                # Successfully parsed education entry
                
            except Exception as e:
                print(f"   ❌ Error parsing education entry: {e}")
                continue
        
        return education
    
    def _extract_courses_from_education(self, education_section: str, institution: str) -> List[str]:
        """Extract relevant courses from education section"""
        courses = []
        
        # Look for resumeItem with courses
        course_pattern = r'\\resumeItem\{[^}]*Relevant Courses[^}]*:\s*([^}]+)\}'
        course_match = re.search(course_pattern, education_section)
        
        if course_match:
            course_text = course_match.group(1)
            # Clean up LaTeX commands
            course_text = re.sub(r'\\[a-zA-Z]+', '', course_text)
            # Split by comma and clean
            courses = [course.strip() for course in course_text.split(',')]
        
        return courses
    
    def _extract_experience(self) -> List[ExperienceEntry]:
        """Extract work experience section"""
        experience = []
        
        # Find experience section
        experience_section = self._extract_section('WORK EXPERIENCE')
        if not experience_section:
            return experience
        
        # Split by resumeSubheading to get individual entries
        entries = re.split(r'\\resumeSubheading', experience_section)[1:]  # Skip first empty part
        
        # Process experience entries
        
        for entry in entries:
            try:
                # Extract company (first {})
                company_match = re.search(r'\{([^}]+)\}', entry)
                if not company_match:
                    continue
                company = company_match.group(1).strip()
                
                # Extract duration (second {})
                duration_match = re.search(r'\{([^}]+)\}', entry[company_match.end():])
                if not duration_match:
                    continue
                duration = duration_match.group(1).strip()
                
                # Extract position (third {})
                position_match = re.search(r'\{([^}]+)\}', entry[company_match.end() + duration_match.end():])
                if not position_match:
                    continue
                position = position_match.group(1).strip()
                
                # Extract location (fourth {})
                location_match = re.search(r'\{([^}]+)\}', entry[company_match.end() + duration_match.end() + position_match.end():])
                if not location_match:
                    continue
                location = location_match.group(1).strip()
                
                # Clean up LaTeX commands
                company = re.sub(r'\\[a-zA-Z]+', '', company)
                position = re.sub(r'\\[a-zA-Z]+', '', position)
                position = re.sub(r'\\textbf\{([^}]+)\}', r'\1', position)  # Keep bold text
                location = re.sub(r'\\[a-zA-Z]+', '', location)
                location = re.sub(r'\\textnormal\{([^}]+)\}', r'\1', location)  # Keep textnormal content
                
                # Extract bullets for this experience
                bullets = self._extract_bullets_for_experience(experience_section, company)
                
                experience.append(ExperienceEntry(
                    company=company,
                    position=position,
                    duration=duration,
                    location=location,
                    bullets=bullets
                ))
                
                # Successfully parsed experience entry
                
            except Exception as e:
                print(f"   ❌ Error parsing experience entry: {e}")
                continue
        
        return experience
    
    def _extract_bullets_for_experience(self, experience_section: str, company: str) -> List[str]:
        """Extract bullet points for a specific experience"""
        bullets = []
        
        # Find the section for this company
        company_pattern = r'\\resumeSubheading\s*\{{' + re.escape(company) + r'\}.*?\\resumeItemListEnd'
        company_section = re.search(company_pattern, experience_section, re.DOTALL)
        
        if company_section:
            company_text = company_section.group(0)
            
            # Extract resumeItem bullets
            bullet_pattern = r'\\resumeItem\s*\{([^}]+)\}'
            bullet_matches = re.findall(bullet_pattern, company_text)
            
            for bullet in bullet_matches:
                # Clean up LaTeX commands
                clean_bullet = re.sub(r'\\[a-zA-Z]+', '', bullet)
                clean_bullet = re.sub(r'\\textbf\{([^}]+)\}', r'\1', clean_bullet)  # Keep bold text
                bullets.append(clean_bullet.strip())
        
        return bullets
    
    def _extract_skills(self) -> List[SkillCategory]:
        """Extract technical skills section"""
        skills = []
        
        # Find skills section
        skills_section = self._extract_section('TECHNICAL SKILLS')
        if not skills_section:
            return skills
        
        # Extract skill categories
        skill_pattern = r'\\resumeItem\{\\textbf\{([^}]+)\}\{:([^}]+)\}\}'
        matches = re.findall(skill_pattern, skills_section)
        
        for match in matches:
            category = match[0].strip()
            skill_text = match[1].strip()
            
            # Clean up LaTeX commands
            category = re.sub(r'\\[a-zA-Z]+', '', category)
            skill_text = re.sub(r'\\[a-zA-Z]+', '', skill_text)
            
            # Split skills by comma
            skill_list = [skill.strip() for skill in skill_text.split(',')]
            
            skills.append(SkillCategory(
                category=category,
                skills=skill_list
            ))
        
        return skills
    
    def _extract_projects(self) -> List[ProjectEntry]:
        """Extract projects section"""
        projects = []
        
        # Find projects section
        projects_section = self._extract_section('PROJECTS')
        if not projects_section:
            return projects
        
        # Extract project entries
        project_pattern = r'\\resumeProjectHeading\s*\{([^}]+)\}\s*\{([^}]+)\}'
        matches = re.findall(project_pattern, projects_section, re.DOTALL)
        
        for match in matches:
            name = match[0].strip()
            duration = match[1].strip()
            
            # Clean up LaTeX commands
            name = re.sub(r'\\[a-zA-Z]+', '', name)
            duration = re.sub(r'\\[a-zA-Z]+', '', duration)
            
            # Extract project description
            description = self._extract_project_description(projects_section, name)
            
            projects.append(ProjectEntry(
                name=name,
                duration=duration,
                description=description
            ))
        
        return projects
    
    def _extract_project_description(self, projects_section: str, project_name: str) -> List[str]:
        """Extract description for a specific project"""
        description = []
        
        # Find the section for this project
        project_pattern = r'\\resumeProjectHeading\s*\{{' + re.escape(project_name) + r'\}.*?\\resumeItemListEnd'
        project_section = re.search(project_pattern, projects_section, re.DOTALL)
        
        if project_section:
            project_text = project_section.group(0)
            
            # Extract resumeItem descriptions
            desc_pattern = r'\\resumeItem\{\}([^\\]+)'
            desc_matches = re.findall(desc_pattern, project_text)
            
            for desc in desc_matches:
                # Clean up LaTeX commands
                clean_desc = re.sub(r'\\[a-zA-Z]+', '', desc)
                clean_desc = re.sub(r'\\textbf\{([^}]+)\}', r'\1', clean_desc)  # Keep bold text
                description.append(clean_desc.strip())
        
        return description
    
    def _extract_section(self, section_name: str) -> Optional[str]:
        """Extract a specific section from the LaTeX document"""
        section_pattern = rf'\\section\{{{section_name}\}}.*?(?=\\section\{{|\\end\{{document\}}|$)'
        match = re.search(section_pattern, self.raw_text, re.DOTALL)
        
        if match:
            section_content = match.group(0)
            return section_content
        return None
    
    def save_parsed_data(self, output_file: str):
        """Save parsed data to JSON file"""
        if not self.resume_data:
            raise ValueError("No resume data to save. Parse a file first.")
        
        # Convert to dictionary for JSON serialization
        data_dict = asdict(self.resume_data)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data_dict, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Parsed data saved to: {output_file}")
    
    def print_summary(self):
        """Print a summary of parsed data"""
        if not self.resume_data:
            print("No resume data available. Parse a file first.")
            return
        
        data = self.resume_data
        
        print(f"\n📋 Resume Summary for: {data.name}")
        print("=" * 50)
        
        print(f"\n📧 Contact Info:")
        for key, value in data.contact_info.items():
            print(f"  {key.title()}: {value}")
        
        print(f"\n🎓 Education ({len(data.education)} entries):")
        for edu in data.education:
            print(f"  • {edu.institution} - {edu.degree}")
            print(f"    Duration: {edu.duration}, GPA: {edu.gpa}")
            if edu.courses:
                print(f"    Courses: {', '.join(edu.courses[:3])}...")
        
        print(f"\n💼 Experience ({len(data.experience)} entries):")
        for exp in data.experience:
            print(f"  • {exp.position} at {exp.company}")
            print(f"    Duration: {exp.duration}, Location: {exp.location}")
            print(f"    Bullets: {len(exp.bullets)} items")
        
        print(f"\n🛠️ Skills ({len(data.skills)} categories):")
        for skill_cat in data.skills:
            print(f"  • {skill_cat.category}: {len(skill_cat.skills)} skills")
        
        print(f"\n🚀 Projects ({len(data.projects)} entries):")
        for project in data.projects:
            print(f"  • {project.name}")
            print(f"    Duration: {project.duration}")
            print(f"    Description: {len(project.description)} items")

# Test function
def test_parser():
    """Test the parser with the sample LaTeX file"""
    parser = LaTeXResumeParser()
    
    try:
        # Parse the LaTeX file
        resume_data = parser.parse_file("Aud.tex")
        
        # Print summary
        parser.print_summary()
        
        # Save parsed data
        parser.save_parsed_data("parsed_resume.json")
        
        print("\n✅ Parser test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Parser test failed: {e}")
        return False

if __name__ == "__main__":
    test_parser()
