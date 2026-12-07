# not published: pipeline only keeps roles whose postings were opened; kept for a follow-up after a browser read
W='https://wellfound.com/jobs/'
def wc(title,co,url,posted,loc,sal,fit,gaps,exp='Not read (unchecked)'):
    return dict(tier='stretch',url=url,title=title,company=co,location_as_stated=loc,posted=posted,salary_as_shown=sal,
      experience_asked=exp,found_via='Wellfound (signed-in browser pass)',
      verified='Listed in the signed-in Wellfound search on 2026-12-07; the posting page was not opened by this run (Wellfound answers scripts with HTTP 403).',
      fit=fit,gaps=gaps,unchecked=True)
extra_jobs=[
 wc('Founding AI Engineer (AI Agents)','BuildG',W+'5242570-founding-ai-engineer-ai-agents','2026-12-07','Remote (Everywhere)','$10-12k',
    'Title is AI agents engineering: matches the Agentic AI Workflow Engine capstone and the Kwara LLM steps in the n8n loan pipeline.',
    'Founding role with pay shown as $10-12k, so expect to own the whole stack with little senior support; years asked and the Kenya hiring rule were not read from the posting.'),
 wc('Agentic AI Engineer','Vashistha Consulting Group',W+'5086022-agentic-ai-engineer','2026-12-06','Remote (Everywhere)','INR 30-45L',
    'Agentic AI / LLM role: matches the Agentic AI Workflow Engine capstone and Kwara LLM integrations.',
    'Seniority is not verified: INR 30-45 lakh suggests a mid or senior level, and you have about 1 year of experience; the posting text was not read.'),
 wc('Agentic AI Developer','DC Tech Consulting',W+'5175112-agentic-ai-developer','2026-12-03','Remote (Everywhere)','Not shown',
    'Agentic AI / LLM developer role: matches the Agentic AI Workflow Engine capstone and the Kwara n8n automation work.',
    'Seniority and years asked were not read from the posting, and no salary is shown.'),
 wc('Product Engineer','SendURL',W+'5158934-product-engineer','2026-12-02','Remote (Everywhere)','$120-150k',
    'Product / full-stack engineer role: matches React/TypeScript and Python APIs from Kwara and the capstone.',
    '$120-150k suggests a mid to senior bar, and you have about 1 year of experience; the stack and years asked were not read from the posting.'),
 wc('Next.js Developer','AIKing Solutions',W+'5238073-next-js-developer','2026-12-05','Remote (Everywhere)','INR 1-1.2L',
    'Next.js / React role: matches your React/TypeScript work on Strathmover and BedSense.',
    'Pay shown is INR 1-1.2 lakh, so check it is workable; years asked and any equity were not read from the posting.'),
 wc('Python Developer','WafyNet',W+'5243232-python-developer','2026-12-07','Remote (Everywhere); Chennai','INR 3-4L',
    'Python role at a small AI jobs startup: matches your Python APIs at Kwara.',
    'Pay shown is INR 3-4 lakh, and the Chennai mention means the Kenya hiring rule is unconfirmed; years asked were not read.'),
 wc('Founding Product Engineer, New AI Venture (Remote)','EcoPackables',W+'5238410-founding-product-engineer-new-ai-venture-remote','2026-12-06','Remote (Everywhere)','$80-140k',
    'Product engineering at a new AI venture: matches full-stack and LLM work from the capstone and Kwara.',
    'Founding role with a wide pay band ($80-140k), which usually means an experienced hire; the posting text was not read.'),
]
