"""Hand-authored synthetic text corpus, not real client transcripts."""
DATA = {
"action": """I will send the revised proposal by Friday
Please prepare a draft of the test plan
Can you update the dashboard before tomorrow
We need to book the client demo
Ravi will fix the broken export this afternoon
I'll email the meeting notes to the team
Let's schedule another meeting next week
Please review the merge request by Monday
Sara promised to share the updated budget
I can take responsibility for checking the logs
Assign the integration task to Carlos
Maya should run the migration checklist
Will you take care of the invoice reconciliation
I am going to document the new endpoint
The next step is to send the onboarding instructions
We must finish the accessibility audit
Lena will create the acceptance criteria
I'll follow up with the legal team
Please collect the feedback from the pilot users
I will test the backup and report the results
Ahmed can put together the sprint estimate
Let's confirm the API contract with the vendor
Nina is responsible for preparing the customer walkthrough
Update the dependency list and notify the developers
I'll arrange for the staging environment to be refreshed
Make sure the monitoring alerts are configured
We should prepare a short implementation plan
I will own the action to check the database indexes
The finance team will send the corrected report by Tuesday
Please remove the obsolete test accounts
Can you prepare the release notes
I will share the integration checklist
We need to set up a training session
Please investigate the timeout in the payment flow
Omar will write the user-facing troubleshooting guide
I'll validate the file format and publish a sample
The next step is to gather the contract requirements
Please assign someone to check the failed deployment
I will send the revised technical design by 2027-01-05
I'll verify the test coverage and respond next week""",
"decision": """We've decided to use PostgreSQL for the new service
The team approved the design
We agreed to launch on Tuesday
The proposal was accepted by everyone
The budget is approved for this quarter
We chose to keep the existing authentication system
The agreed approach is to use a shared service
We will go with option B
The final decision is to archive the old reports
Let's settle on the smaller pilot scope
The board voted to approve the project
It is settled: the current deadline stands
We've confirmed that the launch will be limited to one region
The stakeholders agreed on the priorities
We selected the managed database option
The change request was approved
Decision: we are postponing the release
The product team agreed not to support offline mode
We concluded that the old API must remain
The team approved the architecture diagram
We agreed that the beta will be invite only
The final choice is the cloud deployment
We decided the manual review stays in place
The contract terms were approved
We have agreed to use the staging instance for demonstrations
Option A has been chosen
Everyone agreed to retain the existing sign in flow
The approved scope excludes billing
The committee accepted the security plan
The manager confirmed the proposed migration date
We decided to keep the current design
We chose a short trial instead of a full rollout""",
"question": """What is the status of the payment service?
How many customers are affected?
Have we received any feedback from the test users?
Do we know why the import failed?
When does the current contract expire?
Is there a backup plan?
Which API version are we using?
Can the application handle larger files?
Does anyone know the exact cost?
Are the credentials still valid?
What happens if the database connection drops?
Has the client accepted the change?
How much capacity is available in production?
Is the configuration correct?
Where is the latest report stored?
Could the deadline be moved?
Who is responsible for the current system?
Why was the deployment unsuccessful?
Have we considered the compliance requirements?
Do we have access to the source material?
Can the service run in the client's environment?
What are the next available dates?
Is there an alternative to this library?
Would the new process require additional training?
What is the total number of records?
How do we measure the response time?
Are there any remaining questions?
Is the meeting still happening?
Does this feature require a new account?
Have all departments been informed?
How long does the migration take?
When will the support agreement be ready?""",
"risk": """The dependency is blocking the release
There is a risk that the deadline will slip
The payment gateway is currently unavailable
We are concerned about missing permissions
The import process might fail if the file is too large
The old server is running out of disk space
The vendor has not supplied the required credentials
The project is at risk due to staff shortages
Security approval is still pending
An unresolved defect prevents the workflow from finishing
The connection has been unstable all week
There is no fallback if the API goes offline
We're blocked until the client approves access
We may exceed the allocated budget
The integration keeps timing out
The dataset contains sensitive personal information
The release is delayed because testing is incomplete
The firewall is preventing the connection
The required documentation is missing
The primary contact is unavailable
There is a concern about incorrect user permissions
The repository is missing its model weights
The backup has not completed successfully
The API limit could slow down the service
The new change might introduce a compatibility issue
There is a vulnerability in the old dependency
No one has verified the recovery steps
The report cannot be generated until the data arrives
The client has not returned the signed agreement
The monitoring alerts stopped working
The previous test found a major error
Data access is blocked until approval""",
"context": """Good morning everyone
Thanks for joining the call
The dashboard currently contains three sections
The customer operates two regional offices
The system uses Python and a relational database
Last month we processed around a hundred records
The project started in early November
The last report covered the first quarter
I tested the import yesterday
The existing documentation is in the shared folder
Today's agenda includes a technical walkthrough
The client has a small support team
There are two environments: staging and production
We've completed the initial interviews
The dataset has been anonymised for this test
The document contains a list of user requirements
The logs show several completed requests
This is the weekly engineering sync
The original application was built with Java
I joined the team a few months ago
We previously ran a small internal pilot
Our website already has a contact form
The prototype is available in the testing environment
The test account has basic user permissions
The UI has a separate admin section
The deployment was successful yesterday
The team spent last week on bug fixes
Our users currently work on desktop computers
The mapping file contains user identifiers
The system exposes a REST endpoint
The meeting is being recorded for internal use
The operations team owns the existing integration
We reviewed the old workflow yesterday"""
}
TRAIN={k:v.splitlines() for k,v in DATA.items()}
HOLDOUT=[
("action","I'll prepare a sample CSV by Thursday"),("action","Please open a ticket for the regression"),("action","Jon will complete the review before Monday"),("action","We need to send the security checklist"),("action","Can you update the project schedule"),
("decision","We agreed on a read-only pilot"),("decision","The group approved the simpler option"),("decision","Our decision is to keep the old interface"),("decision","The proposed timeline has been accepted"),("decision","We selected the single tenant configuration"),
("question","How many workflows are in the first phase?"),("question","Is the report ready?"),("question","Where does the existing service store its logs?"),("question","Do we know which database version is installed?"),("question","What is the agreed budget?"),
("risk","The migration is blocked by a missing token"),("risk","There is a risk of losing the audit history"),("risk","The vendor endpoint is unavailable"),("risk","The server may run out of memory"),("risk","We are waiting for approval of access"),
("context","The application currently supports PDF files"),("context","Yesterday I joined a workshop"),("context","The client has ten active users"),("context","The initial migration happened last week"),("context","This is our monthly review")]
