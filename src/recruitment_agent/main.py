#!/usr/bin/env python
import sys
import warnings
from datetime import datetime
from recruitment_agent.crew import RecruitmentAgent

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def process_uploaded_files(job_description_text, resume_texts):
    """
    Process uploaded job description and resumes for the recruitment crew.
    
    Args:
        job_description_text (str): The job description content
        resume_texts (list): List of resume contents as strings
    
    Returns:
        dict: Formatted inputs for the crew
    """
    
    # Format resumes for processing
    formatted_resumes = []
    for i, resume in enumerate(resume_texts, 1):
        formatted_resumes.append(f"RESUME {i}:\n{resume}\n{'='*50}\n")
    
    resumes_combined = "\n".join(formatted_resumes)
    
    inputs = {
        'job_description': job_description_text,
        'resumes': resumes_combined,
        'current_year': str(datetime.now().year),
        'number_of_candidates': len(resume_texts)
    }
    
    return inputs


def run_with_inputs(inputs: dict):
    """
    Run the RecruitmentAgent crew with custom inputs.
    Used by the Streamlit app to pass job description and resumes.
    """
    try:
        print(f"DEBUG: Processing recruitment with inputs: {list(inputs.keys())}")
        
        # Check if we have the required inputs
        if 'job_description' not in inputs or 'resumes' not in inputs:
            return create_fallback_report(inputs)
        
        # Log input data for debugging
        print(f"DEBUG: Job description length: {len(inputs.get('job_description', ''))}")
        print(f"DEBUG: Resumes data length: {len(inputs.get('resumes', ''))}")
        
        result = RecruitmentAgent().crew().kickoff(inputs=inputs)
        return result
        
    except Exception as e:
        print(f"DEBUG: Error in crew execution: {e}")
        # Return a helpful error message instead of crashing
        return f"""
# Recruitment Analysis Error

**Error occurred while processing your recruitment request:**
{str(e)}

**Please check:**
- Job description is properly formatted
- Resume files are readable
- All required information is provided

**Debug Information:**
- Inputs received: {list(inputs.keys()) if inputs else 'None'}
- Job description provided: {'Yes' if inputs.get('job_description') else 'No'}
- Resumes provided: {'Yes' if inputs.get('resumes') else 'No'}
        """


def create_fallback_report(inputs):
    """Create a basic report when full processing fails"""
    
    job_desc = inputs.get('job_description', 'Not provided')
    resumes = inputs.get('resumes', 'Not provided')
    
    return f"""
# Recruitment Report - Basic Analysis

**Date:** {datetime.now().strftime('%Y-%m-%d')}

## Job Description Analysis

**Status:** {'✅ Received' if job_desc != 'Not provided' else '❌ Missing'}

{job_desc[:500] + '...' if len(job_desc) > 500 else job_desc}

## Resume Analysis  

**Status:** {'✅ Received' if resumes != 'Not provided' else '❌ Missing'}

**Number of Resumes:** {len(resumes.split('RESUME')) - 1 if resumes != 'Not provided' else 0}

## Next Steps

1. **Review Input Data:** Ensure job description and resumes are properly uploaded
2. **Check File Formats:** Make sure files are readable text formats
3. **Retry Analysis:** Once issues are resolved, regenerate the report

**Note:** This is a fallback report. For full analysis, please ensure all inputs are properly provided.
    """


def extract_text_from_file_content(file_content):
    """
    Extract text from uploaded file content
    This is a helper function for the Streamlit app
    """
    try:
        # If it's already a string, return it
        if isinstance(file_content, str):
            return file_content
        
        # If it's bytes, decode it
        if isinstance(file_content, bytes):
            return file_content.decode('utf-8')
        
        # If it has a read method, read it
        if hasattr(file_content, 'read'):
            content = file_content.read()
            if isinstance(content, bytes):
                return content.decode('utf-8')
            return content
        
        return str(file_content)
        
    except Exception as e:
        return f"Error reading file content: {str(e)}"


def run():
    """
    Run the crew with sample data for testing.
    """
    sample_job = """
    Software Engineer - AI/ML
    
    We are looking for a skilled Software Engineer with experience in AI/ML to join our team.
    
    Required Skills:
    - Python programming
    - Machine Learning frameworks (TensorFlow, PyTorch)
    - 3+ years software development experience
    - Bachelor's in Computer Science or related field
    
    Responsibilities:
    - Develop AI/ML models
    - Collaborate with data science team
    - Deploy models to production
    """
    
    sample_resumes = """
    RESUME 1:
    John Smith
    Software Engineer with 4 years experience in Python and machine learning.
    Education: BS Computer Science
    Skills: Python, TensorFlow, AWS, Git
    
    RESUME 2:
    Jane Doe  
    Data Scientist with 2 years experience in ML model development.
    Education: MS Data Science
    Skills: Python, PyTorch, SQL, Docker
    """
    
    inputs = {
        'job_description': sample_job,
        'resumes': sample_resumes,
        'current_year': str(datetime.now().year)
    }
    
    try:
        result = RecruitmentAgent().crew().kickoff(inputs=inputs)
        print(result)
    except Exception as e:
        print(f"An error occurred while running the crew: {e}")


def train():
    """Train the crew for a given number of iterations."""
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        RecruitmentAgent().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")


def replay():
    """Replay the crew execution from a specific task."""
    try:
        RecruitmentAgent().crew().replay(task_id=sys.argv[1])
    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")


def test():
    """Test the crew execution and returns the results."""
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }
    
    try:
        RecruitmentAgent().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")


# For testing
if __name__ == "__main__":
    run()