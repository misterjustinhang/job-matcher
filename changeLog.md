# Changes:
No longer use job scheduler to populate database -> Instead, use new module called Job Caller.
Since I am no longer using the job scheduler to populate database with jobs, I do so with every resume upload.
Added module Job Caller to call jsearchAPI (for about 50 jobs) whenever resume is uploaded.
Made another module called query constructer that builds the query that will be given to Job Caller based on Resume given.
Removed text preprocessor module (Process data from Jsearch API inside embedding Model and resumeParser is enough for resume text).
Added Module that has the function to connect to database.

Embedding Model module has some changes:
- Generate hashes for jobs stored in database (only way I could make sure eliminate duplicates).
- Stores all relevant job data including job vectors to database.
- After generating resume vector, will perform cosine simiiliarity match query and will return top jobs.

API endpoints module is what calls all the other modules now. 