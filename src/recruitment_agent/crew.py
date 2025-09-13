from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

# Defining the RecruitmentAgent crew
@CrewBase
class RecruitmentAgent():
    """RecruitmentAgent crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Configuration for agents and tasks
    @agent
    def job_description_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['job_description_analyzer'], # type: ignore[index]
            verbose=True
        )

    @agent
    def resume_screener(self) -> Agent:
        return Agent(
            config=self.agents_config['resume_screener'], # type: ignore[index]
            verbose=True
        )
    
    @agent
    def candidate_ranker(self) -> Agent:
        return Agent(
            config=self.agents_config['candidate_ranker'], # type: ignore[index]
            verbose=True
        )
    
    @agent
    def recruitment_reporter(self) -> Agent:
        return Agent(
            config=self.agents_config['recruitment_reporter'], # type: ignore[index]
            verbose=True
        )

    # Defining tasks for the recruitment process
    @task
    def analyze_job_description_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_job_description_task'], # type: ignore[index]
        )
    
    @task
    def screen_resumes_task(self) -> Task:
        return Task(
            config=self.tasks_config['screen_resumes_task'], # type: ignore[index]
        )
    
    @task
    def rank_candidates_task(self) -> Task:
        return Task(
            config=self.tasks_config['rank_candidates_task'], # type: ignore[index]
        )

    @task
    def generate_recruitment_report_task(self) -> Task:
        return Task(
            config=self.tasks_config['generate_recruitment_report_task'], # type: ignore[index]
            output_file='report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the RecruitmentAgent crew"""
 
        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            
        )
