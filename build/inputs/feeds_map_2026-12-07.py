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
 {'source':'Wellfound (browser)','read':75,'total':None,'unit':'results','complete':False,'note':'Search read newest-first to the 7-day boundary (about 75 of 421 results, which are not date-filtered), but the individual job pages were not opened, so no Wellfound role is listed today'},
]
extra_src=['MyJobMag personalised (signed-in browser)','Fuzu (signed-in browser)','Wellfound (signed-in browser, remote everywhere)']
extra_jobs=[]
