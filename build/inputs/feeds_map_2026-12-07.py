# executed inside 2026-12-07.py; uses roles, cov, feed_jobs, feed_health, extra_cov, extra_jobs, extra_src
M='https://www.myjobmag.co.ke/job/'
def fj(t,c,u,p,dl,src,loc,fn,applied=False):
    return dict(title=t,company=c,location=loc,source=src,url=u,posted=p,salary_as_shown='Not shown',deadline=dl,employer_deadline=dl,fit_note=fn,already_applied=applied)
feed_jobs=[
 fj('Junior AI Product Development Specialist','KiliMax Software',M+'junior-ai-product-development-specialist-kilimax-software','2026-11-19','Not shown','MyJobMag personalised','Nairobi','Junior AI product role, 0-3 years; already applied 20 Nov.',True),
 fj('Software Developer Intern','Softclans Technologies Limited',M+'software-developer-intern-softclans-technologies-limited-8','2026-11-25','2026-12-09','MyJobMag personalised','Kenya','Software developer internship; already applied 26 Nov.',True),
 fj('Associate Programmer - Graduate Training Programme','Tamu Group',M+'associate-programmer-graduate-training-programme-tamu-group','2026-11-13','2026-11-27','MyJobMag personalised','Nairobi','Graduate programmer role; closed 27 Nov and already applied 16 Nov.',True),
 fj('AI & Automation Engineer','BURN Manufacturing','https://www.fuzu.com/kenya/job/computers-software-development?filters[country_id]=1&filters[job_id]=1077750&page=2','2026-12-02','2026-12-09','Fuzu','Ruiru','AI and automation role; already applied 1 Dec.',True),
]
feed_health={'MyJobMag personalised':{'pulled':5*25,'pulled_is_approximate':True,'kept':3,'signed_in':True,'error':None},
             'Fuzu':{'pulled':3*25,'pulled_is_approximate':True,'kept':1,'signed_in':True,'error':None}}
extra_cov=[
 {'source':'MyJobMag personalised (browser)','read':5,'total':5,'unit':'pages','complete':True,'note':'Pages 6 to 11 were also read; mostly non-tech roles'},
 {'source':'Fuzu (browser)','read':3,'total':3,'unit':'pages','complete':True,'note':'IT category read to the last page'},
 {'source':'Wellfound (browser)','read':75,'total':None,'unit':'results','complete':False,'note':'Read newest-first to the 7-day boundary, with the 7 fitting job pages opened in the browser. Wellfound shows 421 results in total, which are not date-filtered, so the older ones were not read'},
]
extra_src=['MyJobMag personalised (signed-in browser)','Fuzu (signed-in browser)','Wellfound (signed-in browser, remote everywhere)']
def wc(tier,title,co,url,posted,loc,sal,exp,fit,gaps,deadline='Not shown'):
    return dict(tier=tier,url=url,title=title,company=co,location_as_stated=loc,posted=posted,
      salary_as_shown=sal,experience_asked=exp,found_via='Wellfound (signed-in browser pass)',
      verified='Wellfound posting opened in the signed-in browser on 2026-12-07; Apply button live, Actively Hiring.',
      hand_checked='Posting checked 7 Dec',fit=fit,gaps=gaps,employer_deadline=deadline)
W='https://wellfound.com/jobs/'
extra_jobs=[
 wc('top','Python Developer','WafyNet',W+'5243232-python-developer','2026-12-07',
    'Onsite or remote; Chennai; hires remotely Everywhere','INR 3L-4L, no equity','1+ years',
    'Wants Python with Django, Flask or FastAPI, REST APIs, MySQL, Postgres or Mongo, Git, and a CS or IT degree: matches Python APIs and PostgreSQL at Kwara, and a BSc in Informatics and Computer Science from Strathmore. Asks 1+ years: you have about 1 year (Kwara, Mar-Sep 2026, plus the Chumz attachment).',
    'Pay is INR 3-4 lakh with no equity. The preferred timezone is Maldives Time (UTC+5), two hours ahead of Nairobi. The listing is also onsite or remote in Chennai, though it says it hires remotely Everywhere.',
    '2027-01-10'),
 wc('top','Next.js Developer','AIKing Solutions',W+'5238073-next-js-developer','2026-12-05',
    'Pune, Maharashtra (remote listed in the title); Kenya hiring not confirmed on the posting','INR 1L-1.2L, no equity','1-3 years (freshers with strong projects may apply)',
    'Wants JavaScript or TypeScript, React, Next.js, Tailwind, REST APIs, Firebase/Firestore and Git, and says freshers with strong projects may apply: matches React and TypeScript on Strathmover and BedSense, and about 1 year of full-stack work at Kwara. Node, Postgres and LLM APIs are listed as nice to have, which you also have from Kwara and the capstone.',
    'Kenya is not named on the posting (the location shown is Pune, with remote in the title), so confirm they will hire from Nairobi before applying. Pay is shown as INR 1-1.2 lakh with no equity; check whether that is monthly or yearly and whether it works for you.'),
 wc('stretch','Product Engineer','SendURL',W+'5158934-product-engineer','2026-12-02',
    'Remote only; hires remotely Everywhere (page title lists New York City; company text says built in Ranchi, India)','$120k-$150k','2+ years',
    'Wants 2+ years building web products with strong TypeScript, React/Next.js, Node/Express, SQL/Postgres and REST APIs: matches React and TypeScript on Strathmover and BedSense, and Python APIs and PostgreSQL at Kwara. MCP is also listed, which you used in the Agentic AI Workflow Engine capstone.',
    'Asks 2+ years of experience: you have about 1 year (Kwara, Mar-Sep 2026, plus the Chumz attachment). Node/Express is named and is not a primary stack on your CV (your backend work is Python). AWS or Cloudflare is nice to have and not on your CV.'),
 wc('stretch','Founding Product Engineer, New AI Venture (Remote)','EcoPackables',W+'5238410-founding-product-engineer-new-ai-venture-remote','2026-12-06',
    'Remote only; hires remotely Everywhere','$80k-$140k plus equity in the new venture','2+ years',
    'Wants full-stack TypeScript and Python, React, and LLM APIs with tool calling and agents: matches React and TypeScript on Strathmover and BedSense, Python APIs at Kwara, and the Agentic AI Workflow Engine capstone. You have shipped work to show (BedSense, the Fintech Wallet Prototype).',
    'Asks 2+ years of experience: you have about 1 year (Kwara, Mar-Sep 2026, plus the Chumz attachment). Realtime voice is named and is not on your CV. The application also asks for a link to something you have built and 3-5 sentences about it. This is a founding role, so expect to own a wide scope with little senior support.'),
 wc('stretch','Agentic AI Engineer','Vashistha Consulting Group',W+'5086022-agentic-ai-engineer','2026-12-06',
    'Remote only; company Bengaluru; hires remotely Everywhere','INR 30L-45L, equity 1.0%-2.0%','3-10 years',
    'Wants Python, LLM multi-agent work, RAG and tool calling: matches the Agentic AI Workflow Engine capstone and the LLM steps in Kwara\'s n8n loan pipeline. Preferred tools include LangChain, LlamaIndex and Hugging Face, which overlap with agent and LLM work you have already done.',
    'Asks 3-10 years of software engineering experience and ownership of a production system: you have about 1 year (Kwara, Mar-Sep 2026, plus the Chumz attachment). Preferred timezone is Maldives Time (UTC+5). Pay is INR 30-45 lakh plus 1-2% equity, which is set for a mid or senior hire.'),
 wc('stretch','Agentic AI Developer','DC Tech Consulting',W+'5175112-agentic-ai-developer','2026-12-03',
    'Remote only; company Bangalore Urban; hires remotely Everywhere','Not shown','4+ years',
    'Wants strong Python, REST APIs, GenAI/LLMs and agentic workflows, with LangChain, LangGraph, MCP or RAG preferred: matches Python APIs at Kwara, the n8n LLM pipeline steps, and the Agentic AI Workflow Engine capstone (including MCP).',
    'Asks 4+ years of development experience: you have about 1 year (Kwara, Mar-Sep 2026, plus the Chumz attachment). Docker and Kubernetes are listed and are not on your CV. The work sits in a SIEM/ITSM security-operations context, which you have not done. Preferred timezone is Eastern Time, which is 8 hours behind Nairobi.'),
]
