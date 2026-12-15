// Runs at every Jenkins start: defines the CI/CD job (diagram step 1: "configure the Jenkins server defining jobs").
// The job is "Pipeline script from SCM": Jenkins clones the GitHub repo and runs its Jenkinsfile.
import hudson.plugins.git.BranchSpec
import hudson.plugins.git.GitSCM
import hudson.triggers.SCMTrigger
import jenkins.model.Jenkins
import jenkins.model.JenkinsLocationConfiguration
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def j = Jenkins.get()
j.setNumExecutors(1)
def loc = JenkinsLocationConfiguration.get()
loc.setUrl('http://127.0.0.1:8095/')
loc.save()

def repo = System.getenv('P1_REPO_URL') ?: 'https://github.com/umer227/mlops-project-1.git'
def name = 'p1-flask-cicd'
def job = j.getItem(name) ?: j.createProject(WorkflowJob, name)
job.setDescription('MLOps Project 1: Git push -> Jenkins -> test -> train -> Docker build -> push to registry -> deploy Flask app')

def scm = new GitSCM(GitSCM.createRepoList(repo, null), [new BranchSpec('*/main')], null, null, [])
def flow = new CpsScmFlowDefinition(scm, 'Jenkinsfile')
flow.setLightweight(true)
job.setDefinition(flow)

// poll GitHub every minute: a new commit (git push) starts a build
if (!job.getTriggers().values().any { it instanceof SCMTrigger }) {
    job.addTrigger(new SCMTrigger('* * * * *'))
}
job.save()
j.save()
println "Job '${name}' defined from ${repo} (Jenkinsfile, branch main, Poll SCM every minute)"
