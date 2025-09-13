import sys
import os
from dotenv import load_dotenv
import streamlit as st
import io

# PDF processing imports
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

# Alternative PDF processing
try:
    import fitz  # PyMuPDF
    PYMUPDF_SUPPORT = True
except ImportError:
    PYMUPDF_SUPPORT = False

# Word document processing
try:
    import docx
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False

# Add the src directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(current_dir)
project_root = os.path.dirname(src_dir)

sys.path.insert(0, src_dir)
sys.path.insert(0, os.path.join(src_dir, 'recruitment_agent'))

# Load environment variables
load_dotenv()

try:
    from main import run_with_inputs, process_uploaded_files
    import_success = True
except Exception as e:
    import_success = False
    import_error = str(e)
    
    def run_with_inputs(inputs):
        return f"Import error: {str(e)}"

def extract_text_from_pdf(file):
    """Extract text from PDF file using available libraries"""
    text = ""
    
    # Try PyMuPDF first (usually better text extraction)
    if PYMUPDF_SUPPORT:
        try:
            # Read file content
            file_content = file.read()
            file.seek(0)  # Reset file pointer
            
            # Open PDF with PyMuPDF
            pdf_document = fitz.open(stream=file_content, filetype="pdf")
            
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text += page.get_text()
                text += "\n\n"  # Add spacing between pages
            
            pdf_document.close()
            return text.strip()
            
        except Exception as e:
            st.warning(f"PyMuPDF extraction failed: {e}, trying PyPDF2...")
    
    # Fallback to PyPDF2
    if PDF_SUPPORT:
        try:
            # Reset file pointer
            file.seek(0)
            
            # Create PDF reader
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Extract text from all pages
            for page in pdf_reader.pages:
                text += page.extract_text()
                text += "\n\n"  # Add spacing between pages
            
            return text.strip()
            
        except Exception as e:
            st.error(f"PyPDF2 extraction failed: {e}")
            return ""
    
    # No PDF support available
    st.error("PDF processing libraries not installed. Please install PyPDF2 or PyMuPDF.")
    return ""

def extract_text_from_docx(file):
    """Extract text from DOCX file"""
    if not DOCX_SUPPORT:
        st.error("DOCX processing not available. Please install python-docx.")
        return ""
    
    try:
        # Read the docx file
        doc = docx.Document(file)
        
        # Extract text from all paragraphs
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        return text.strip()
        
    except Exception as e:
        st.error(f"Error extracting text from DOCX: {e}")
        return ""

def extract_text_from_file(file):
    """Extract text from uploaded file based on file type"""
    
    if file.type == "text/plain":
        # Plain text file
        try:
            return str(file.read(), "utf-8")
        except Exception as e:
            st.error(f"Error reading text file: {e}")
            return ""
    
    elif file.type == "application/pdf":
        # PDF file
        return extract_text_from_pdf(file)
    
    elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        # DOCX file
        return extract_text_from_docx(file)
    
    else:
        # Try to read as text (fallback)
        try:
            return str(file.read(), "utf-8")
        except Exception as e:
            st.error(f"Unsupported file type {file.type}: {e}")
            return ""

st.set_page_config(
    page_title="AI Recruitment Agent", 
    page_icon="🎯", 
    layout="wide"
)

# Header
st.title("🎯 AI Recruitment Agent")
st.markdown("**Intelligent Resume Screening & Candidate Ranking System**")

# Sidebar status
with st.sidebar:
    st.header("🔧 System Status")
    if import_success:
        st.success("✅ System Ready")
    else:
        st.error("❌ System Error")
        st.code(import_error)
    
    # Show file processing capabilities
    st.markdown("---")
    st.header("📄 File Support")
    st.write("✅ Text files (.txt)")
    
    if PDF_SUPPORT or PYMUPDF_SUPPORT:
        st.write("✅ PDF files (.pdf)")
        if PYMUPDF_SUPPORT:
            st.caption("Using PyMuPDF")
        elif PDF_SUPPORT:
            st.caption("Using PyPDF2")
    else:
        st.write("❌ PDF files (.pdf)")
        st.caption("Install PyPDF2 or PyMuPDF")
    
    if DOCX_SUPPORT:
        st.write("✅ Word files (.docx)")
    else:
        st.write("❌ Word files (.docx)")
        st.caption("Install python-docx")
    
    st.markdown("---")
    st.header("📋 How It Works")
    st.markdown("""
    1. **Upload Job Description** - Provide the job posting
    2. **Upload Resumes** - Add candidate resume files  
    3. **Generate Report** - Get AI-powered analysis
    4. **Review Rankings** - See candidate scores & recommendations
    """)

# Main interface
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📄 Job Description")
    
    # Job description input options
    job_input_method = st.radio(
        "How would you like to provide the job description?",
        ["Upload File", "Paste Text"]
    )
    
    job_description = ""
    
    if job_input_method == "Upload File":
        job_file = st.file_uploader(
            "Upload Job Description", 
            type=['txt', 'pdf', 'docx'],
            help="Upload a text file, PDF, or Word document containing the job description"
        )
        
        if job_file is not None:
            try:
                job_description = extract_text_from_file(job_file)
                
                if job_description:
                    st.success(f"✅ Job description loaded ({len(job_description)} characters)")
                    st.text_area("Preview:", job_description[:300] + "...", disabled=True)
                else:
                    st.error("Failed to extract text from the file.")
                    
            except Exception as e:
                st.error(f"Error reading job description file: {e}")
    
    else:  # Paste Text
        job_description = st.text_area(
            "Paste Job Description Here:",
            height=300,
            placeholder="Paste the complete job description including requirements, responsibilities, and qualifications..."
        )
    
with col2:
    st.header("📄 Candidate Resumes")
    
    resume_files = st.file_uploader(
        "Upload Resume Files", 
        type=['txt', 'pdf', 'docx'],
        accept_multiple_files=True,
        help="Upload multiple resume files. Supported formats: TXT, PDF, DOCX"
    )
    
    resume_texts = []
    
    if resume_files:
        st.write(f"**{len(resume_files)} resume(s) uploaded:**")
        
        for i, resume_file in enumerate(resume_files, 1):
            try:
                resume_content = extract_text_from_file(resume_file)
                
                if resume_content:
                    resume_texts.append(resume_content)
                    
                    with st.expander(f"📄 {resume_file.name} ({len(resume_content)} chars)"):
                        st.text_area(f"Preview:", resume_content[:200] + "...", disabled=True, key=f"resume_preview_{i}")
                else:
                    st.error(f"Failed to extract text from {resume_file.name}")
                    
            except Exception as e:
                st.error(f"Error reading {resume_file.name}: {e}")

# Analysis Section
st.markdown("---")
st.header("🤖 AI Analysis")

if job_description and resume_texts:
    st.success(f"✅ Ready to analyze: 1 job description + {len(resume_texts)} resume(s)")
    
    if st.button("🚀 Generate Recruitment Report", type="primary", use_container_width=True):
        with st.spinner("🧠 AI agents are analyzing job requirements and candidate profiles..."):
            
            # Show progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Prepare inputs
                status_text.text("📋 Preparing job analysis...")
                progress_bar.progress(25)
                
                inputs = process_uploaded_files(job_description, resume_texts)
                
                status_text.text("🔍 Analyzing job requirements...")
                progress_bar.progress(50)
                
                # Run the analysis
                status_text.text("👥 Screening candidate resumes...")
                progress_bar.progress(75)
                
                result = run_with_inputs(inputs)
                
                status_text.text("📊 Generating final report...")
                progress_bar.progress(100)
                
                # Clear progress indicators
                progress_bar.empty()
                status_text.empty()
                
                # Display results
                st.success("✅ Analysis Complete!")
                
                # Show the report
                st.markdown("## 📋 Recruitment Report")
                st.markdown(result)
                
                # Download option
                st.download_button(
                    label="⬇️ Download Report (Markdown)",
                    data=str(result),
                    file_name=f"recruitment_report_{st.session_state.get('report_counter', 1)}.md",
                    mime="text/markdown",
                    use_container_width=True
                )
                
                # Increment report counter
                if 'report_counter' not in st.session_state:
                    st.session_state.report_counter = 1
                else:
                    st.session_state.report_counter += 1
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.info("Please check your inputs and try again.")

else:
    # Show what's missing
    missing_items = []
    if not job_description:
        missing_items.append("Job Description")
    if not resume_texts:
        missing_items.append("Resume Files")
    
    st.warning(f"⚠️ Please provide: {', '.join(missing_items)}")

# Installation Instructions
if not (PDF_SUPPORT or PYMUPDF_SUPPORT) or not DOCX_SUPPORT:
    st.markdown("---")
    st.header("📦 Installation Instructions")
    st.markdown("To enable full file format support, install the following packages:")
    
    install_commands = []
    if not (PDF_SUPPORT or PYMUPDF_SUPPORT):
        install_commands.append("# For PDF support (choose one):")
        install_commands.append("pip install PyPDF2")
        install_commands.append("# OR (recommended for better text extraction):")
        install_commands.append("pip install PyMuPDF")
    
    if not DOCX_SUPPORT:
        install_commands.append("# For Word document support:")
        install_commands.append("pip install python-docx")
    
    if install_commands:
        st.code("\n".join(install_commands))

# Sample Data Section
st.markdown("---")
st.header("🧪 Try Sample Data")
st.markdown("Don't have data ready? Try our sample job description and resumes:")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📄 Load Sample Job", use_container_width=True):
        st.session_state.sample_job = """
**Software Engineer - AI/ML**

**Company:** TechCorp Inc.

**Job Description:**
We are seeking a talented Software Engineer with expertise in AI/ML to join our innovative team. You will be responsible for developing and deploying machine learning models that drive our product features.

**Key Responsibilities:**
- Design and implement machine learning algorithms
- Collaborate with data scientists and product teams
- Deploy models to production environments
- Optimize model performance and scalability
- Participate in code reviews and technical discussions

**Required Skills:**
- 3+ years of software development experience
- Strong proficiency in Python
- Experience with ML frameworks (TensorFlow, PyTorch, scikit-learn)
- Knowledge of cloud platforms (AWS, GCP, or Azure)
- Understanding of software engineering best practices
- Experience with version control (Git)

**Preferred Qualifications:**
- Master's degree in Computer Science, Engineering, or related field
- Experience with Docker and Kubernetes
- Knowledge of data engineering tools
- Previous experience in a startup environment
- Strong communication and collaboration skills

**Benefits:**
- Competitive salary and equity
- Health, dental, and vision insurance
- Flexible work arrangements
- Professional development opportunities
        """
        st.success("✅ Sample job description loaded! Scroll up to see it.")

with col2:
    if st.button("👤 Load Sample Resumes", use_container_width=True):
        st.session_state.sample_resumes = [
            """
JOHN SMITH
Software Engineer | john.smith@email.com | (555) 123-4567

EXPERIENCE:
Senior Software Engineer | DataTech Solutions (2020-Present)
- Developed ML models using Python and TensorFlow for customer analytics
- Deployed models to AWS using Docker and Kubernetes
- Led a team of 3 engineers in building data pipeline infrastructure
- Improved model accuracy by 25% through feature engineering

Software Engineer | StartupXYZ (2018-2020)
- Built web applications using Python Flask and React
- Implemented REST APIs and database optimization
- Collaborated with product team on feature development

EDUCATION:
Master of Science in Computer Science | Stanford University (2018)
Bachelor of Science in Engineering | UC Berkeley (2016)

SKILLS:
- Python, Java, JavaScript
- TensorFlow, PyTorch, scikit-learn
- AWS, Docker, Kubernetes
- Git, Jenkins, SQL
            """,
            """
SARAH JOHNSON
AI/ML Engineer | sarah.johnson@email.com | (555) 987-6543

EXPERIENCE:
Machine Learning Engineer | AI Innovations (2019-Present)
- Designed and implemented deep learning models for computer vision
- Experience with PyTorch and TensorFlow for model development
- Deployed models using Google Cloud Platform and Kubernetes
- Published 3 research papers on machine learning optimization

Data Scientist | Analytics Corp (2017-2019)
- Developed predictive models for business intelligence
- Worked with large datasets using Python and R
- Created data visualizations and reports for stakeholders

EDUCATION:
PhD in Machine Learning | MIT (2017)
Bachelor of Science in Mathematics | Harvard University (2013)

SKILLS:
- Python, R, SQL
- PyTorch, TensorFlow, Keras
- GCP, AWS, Docker
- Research and publication experience
            """,
            """
MIKE CHEN
Full Stack Developer | mike.chen@email.com | (555) 456-7890

EXPERIENCE:
Full Stack Developer | WebDev Co (2020-Present)
- Built web applications using React, Node.js, and Python
- Implemented user authentication and payment systems
- Worked with PostgreSQL and MongoDB databases
- Experience with deployment on Heroku and Netlify

Junior Developer | CodeCraft (2019-2020)
- Developed mobile apps using React Native
- Assisted with backend API development
- Participated in agile development processes

EDUCATION:
Bachelor of Science in Computer Science | UCLA (2019)
Coding Bootcamp Certificate | General Assembly (2018)

SKILLS:
- JavaScript, Python, HTML/CSS
- React, Node.js, Express
- PostgreSQL, MongoDB
- Basic machine learning knowledge (self-taught)
            """
        ]
        st.success("✅ Sample resumes loaded! Scroll up to upload them.")

with col3:
    if st.button("🚀 Run Sample Analysis", use_container_width=True):
        if hasattr(st.session_state, 'sample_job') and hasattr(st.session_state, 'sample_resumes'):
            with st.spinner("Running sample analysis..."):
                inputs = process_uploaded_files(st.session_state.sample_job, st.session_state.sample_resumes)
                result = run_with_inputs(inputs)
                
                st.success("✅ Sample Analysis Complete!")
                st.markdown("## 📋 Sample Recruitment Report")
                st.markdown(result)
        else:
            st.warning("Please load sample job and resumes first!")

# Footer
st.markdown("---")
st.markdown("*AI Recruitment Agent - Powered by CrewAI & Advanced Language Models*")