"""
Working LaTeX Resume Updater

A working approach to update bullet points in LaTeX resume files.
"""

import re
import shutil
from pathlib import Path
from typing import List, Tuple

class WorkingLaTeXUpdater:
    """Working LaTeX updater for bullet point replacement"""
    
    def __init__(self, source_file: str):
        """Initialize with source LaTeX file"""
        self.source_file = source_file
        self.backup_file = f"{Path(source_file).stem}_backup.tex"
        self.updated_file = f"{Path(source_file).stem}_updated.tex"
        
    def create_backup(self) -> str:
        """Create a backup copy of the original file"""
        shutil.copy2(self.source_file, self.backup_file)
        print(f"📁 Backup created: {self.backup_file}")
        return self.backup_file
    
    def find_all_bullet_points(self) -> List[Tuple[str, str, int, str]]:
        """Find all bullet points in the resume"""
        with open(self.source_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        bullets = []
        
        # Split content by resumeSubheading to find sections
        sections = re.split(r'\\resumeSubheading', content)
        
        for section in sections[1:]:  # Skip first empty section
            # Extract company name from first line
            lines = section.strip().split('\n')
            if not lines:
                continue
                
            # Find company name in first line
            company_match = re.search(r'\{([^}]+)\}', lines[0])
            if not company_match:
                continue
                
            company = company_match.group(1).strip()
            
            # Find position in subsequent lines
            position = "Unknown"
            for line in lines[1:4]:  # Check first few lines
                pos_match = re.search(r'\\textnormal\{([^}]+)\}', line)
                if pos_match:
                    position = pos_match.group(1).strip()
                    break
            
            # Find all resumeItem commands in this section
            item_pattern = r'\\resumeItem\s*\{([^}]+)\}'
            items = list(re.finditer(item_pattern, section))
            
            for i, item in enumerate(items):
                bullet_content = item.group(1).strip()
                bullets.append((company, position, i, bullet_content))
        
        return bullets
    
    def show_all_bullets(self):
        """Display all bullet points organized by company"""
        bullets = self.find_all_bullet_points()
        
        print("\n📋 All Bullet Points in Resume:")
        print("=" * 80)
        
        current_company = None
        for company, position, index, content in bullets:
            if company != current_company:
                print(f"\n🏢 {company} - {position}")
                print("-" * 60)
                current_company = company
            
            print(f"{index + 1}. {content}")
    
    def update_bullet_by_content(self, old_content: str, new_content: str) -> bool:
        """Update a bullet point by matching its exact content"""
        with open(self.source_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Escape special regex characters in the old content
        escaped_old = re.escape(old_content)
        
        # Find the pattern
        pattern = rf'\\resumeItem\s*\{{{escaped_old}\}}'
        
        if not re.search(pattern, content):
            print(f"❌ Bullet point not found: {old_content[:50]}...")
            return False
        
        # Replace the content
        new_content_escaped = new_content.replace('\\', '\\\\')
        new_pattern = f'\\\\resumeItem{{{new_content_escaped}}}'
        
        updated_content = re.sub(pattern, new_pattern, content)
        
        # Write to updated file
        with open(self.updated_file, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        print(f"✅ Updated bullet point")
        print(f"📝 Old: {old_content[:80]}...")
        print(f"📝 New: {new_content[:80]}...")
        print(f"💾 Updated file saved: {self.updated_file}")
        
        return True
    
    def update_bullet_by_company_and_index(self, company: str, bullet_index: int, new_content: str) -> bool:
        """Update a bullet point by company name and index"""
        bullets = self.find_all_bullet_points()
        
        # Find bullets for the specific company
        company_bullets = [(comp, pos, idx, content) for comp, pos, idx, content in bullets if comp == company]
        
        if not company_bullets:
            print(f"❌ Company '{company}' not found")
            print("Available companies:")
            for comp, pos, idx, content in bullets:
                if comp != company_bullets[-1][0] if company_bullets else True:
                    print(f"  - {comp}")
            return False
        
        if bullet_index >= len(company_bullets):
            print(f"❌ Bullet index {bullet_index} out of range. Found {len(company_bullets)} bullets for {company}")
            return False
        
        _, _, _, old_content = company_bullets[bullet_index]
        return self.update_bullet_by_content(old_content, new_content)

def test_working_updater():
    """Test the working LaTeX updater"""
    updater = WorkingLaTeXUpdater("Aud.tex")
    
    # Create backup
    updater.create_backup()
    
    # Show all bullets
    updater.show_all_bullets()
    
    # Example: Update first bullet for Schizophrenia & Psychosis Action Alliance
    print("\n🔄 Updating first bullet for Schizophrenia & Psychosis Action Alliance...")
    
    new_content = "Scraped public housing data from multiple sources using image processing and CNN, generating image embeddings for automated document classification and data extraction"
    
    success = updater.update_bullet_by_company_and_index(
        "Schizophrenia \\& Psychosis Action Alliance", 
        0,  # First bullet point
        new_content
    )
    
    if success:
        print("✅ Update completed!")
        print(f"📁 Original: {updater.source_file}")
        print(f"📁 Backup: {updater.backup_file}")
        print(f"📁 Updated: {updater.updated_file}")

if __name__ == "__main__":
    test_working_updater()
